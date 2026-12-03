# Study 2 final inferential models (frozen specification, 2 December 2026).
#
# Sections 3 and 4: pre-specified tests and secondary models.
# Section 5: scale reliability and inter-scale correlations.
# Section 6: exploratory models (6.2, 6.3, 6.6, 6.10) and the 2x2x2 models of the
# perception scales PPBE, ANT and trust (6.11, added and justified 3 December 2026).
# Not analysed: agency (collected, outside this paper's scope; 6.1 removed 3 December 2026).
#
# Usage: Rscript models.R DERIVED_DIR OUT_DIR

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2L) stop("Usage: Rscript models.R DERIVED_DIR OUT_DIR")
for (p in c("lme4", "jsonlite")) if (!requireNamespace(p, quietly = TRUE)) stop("Missing R package: ", p)

derived <- normalizePath(args[[1]], mustWork = TRUE)
out_dir <- file.path(args[[2]], "models")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

NAGQ <- 20L
NAGQ_CHECK <- 40L
MAXFUN <- 2e5

participants <- read.csv(file.path(derived, "participants.csv"), stringsAsFactors = FALSE)
trials <- read.csv(file.path(derived, "trials.csv"), stringsAsFactors = FALSE)

effect <- function(x) ifelse(x == 1, 0.5, -0.5)
trials$E <- effect(trials$explanation_present)
trials$A <- effect(trials$anthropomorphic)
trials$F <- effect(trials$forcing)
trials$phase_c <- ifelse(trials$phase == 2, 0.5, -0.5)
trials$position_c <- trials$trial_position - 3.5
trials$pid <- factor(trials$participant_code)

with_profile <- function(data, reference) {
  data$profile <- relevel(factor(data$reference), ref = reference)
  data
}

population <- function(name) {
  flag <- c(primary = "include_primary", sensitivity_a = "include_sensitivity_a",
            sensitivity_b = "include_sensitivity_b")[[name]]
  trials[trials[[flag]] == 1, , drop = FALSE]
}

# Fit with the pre-specified remedy: bobyqa, then Nelder_Mead, then (secondary
# models only) without the E:A term. Every remedy is recorded.
fit_glmer <- function(formula, data, nagq = NAGQ, allow_drop_ea = FALSE) {
  attempt <- function(f, optimizer) {
    warns <- character()
    fit <- withCallingHandlers(
      tryCatch(lme4::glmer(f, data = data, family = binomial(), nAGQ = nagq,
                           control = lme4::glmerControl(optimizer = optimizer,
                                                        optCtrl = list(maxfun = MAXFUN))),
               error = function(e) { warns <<- c(warns, conditionMessage(e)); NULL }),
      warning = function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
    list(fit = fit, warnings = warns)
  }
  ok <- function(r) !is.null(r$fit) && !any(grepl("converge|Hessian|failed", r$warnings, ignore.case = TRUE))
  r <- attempt(formula, "bobyqa"); remedy <- "none"
  if (!ok(r)) { r <- attempt(formula, "Nelder_Mead"); remedy <- "optimizer Nelder_Mead" }
  if (!ok(r) && allow_drop_ea) {
    formula <- update(formula, . ~ . - E:A)
    r <- attempt(formula, "bobyqa"); remedy <- "optimizer Nelder_Mead failed; E:A removed"
  }
  r$remedy <- remedy
  r$singular <- !is.null(r$fit) && lme4::isSingular(r$fit)
  r$n_trials <- nrow(data); r$n_participants <- length(unique(data$pid))
  r
}

coef_table <- function(r, model, population, nagq = NAGQ) {
  if (is.null(r$fit)) {
    return(data.frame(model = model, population = population, term = NA, estimate = NA, se = NA,
                      z = NA, p = NA, odds_ratio = NA, or_low = NA, or_high = NA, nAGQ = nagq,
                      n_trials = r$n_trials, n_participants = r$n_participants,
                      remedy = r$remedy, singular = NA,
                      warnings = paste(r$warnings, collapse = " | ")))
  }
  s <- summary(r$fit)$coefficients
  data.frame(model = model, population = population, term = rownames(s),
             estimate = s[, 1], se = s[, 2], z = s[, 3], p = s[, 4],
             odds_ratio = exp(s[, 1]), or_low = exp(s[, 1] - 1.96 * s[, 2]),
             or_high = exp(s[, 1] + 1.96 * s[, 2]), nAGQ = nagq,
             n_trials = r$n_trials, n_participants = r$n_participants,
             remedy = r$remedy, singular = r$singular,
             warnings = paste(unique(r$warnings), collapse = " | "), row.names = NULL)
}

linear_combination <- function(r, weights, label) {
  b <- lme4::fixef(r$fit); v <- as.matrix(vcov(r$fit))
  w <- setNames(rep(0, length(b)), names(b)); w[names(weights)] <- weights
  est <- sum(w * b); se <- sqrt(as.numeric(t(w) %*% v %*% w))
  data.frame(contrast = label, estimate = est, se = se, z = est / se,
             p = 2 * pnorm(-abs(est / se)), odds_ratio = exp(est),
             or_low = exp(est - 1.96 * se), or_high = exp(est + 1.96 * se))
}

write <- function(x, name) write.csv(x, file.path(out_dir, name), row.names = FALSE)
results <- list()
treatment <- ~ E + A + F + E:A + position_c

# ---- Section 3: primary model on diagnostic disagreement trials --------------------
primary_formula <- appropriate_reliance ~ E + A + F + E:A + position_c + profile + (1 | pid)
diagnostic_in <- function(pop) with_profile(subset(population(pop), diagnostic_disagreement == 1), "C-01")

for (pop in c("primary", "sensitivity_a", "sensitivity_b")) {
  r <- fit_glmer(primary_formula, diagnostic_in(pop))
  results[[length(results) + 1]] <- coef_table(r, "primary_appropriate_reliance", pop)
  if (pop == "primary") primary_fit <- r
}
r40 <- fit_glmer(primary_formula, diagnostic_in("primary"), nagq = NAGQ_CHECK)
results[[length(results) + 1]] <- coef_table(r40, "primary_appropriate_reliance_nAGQ40", "primary", NAGQ_CHECK)
r_phase <- fit_glmer(update(primary_formula, . ~ . + phase_c), diagnostic_in("primary"))
results[[length(results) + 1]] <- coef_table(r_phase, "robustness_phase_term", "primary")

holm <- coef_table(primary_fit, "primary_appropriate_reliance", "primary")
holm <- holm[holm$term %in% c("E", "F"), c("term", "estimate", "se", "z", "p", "odds_ratio", "or_low", "or_high")]
holm$hypothesis <- ifelse(holm$term == "E", "H1", "H3")
holm$p_holm <- p.adjust(holm$p, method = "holm")
write(holm, "h1_h3_holm.csv")
write(rbind(
  cbind(hypothesis = "H2", linear_combination(primary_fit, c("E:A" = 1), "E x A interaction")),
  cbind(hypothesis = "H2", linear_combination(primary_fit, c(E = 1, "E:A" = -0.5), "Explanation under procedural delivery")),
  cbind(hypothesis = "H2", linear_combination(primary_fit, c(E = 1, "E:A" = 0.5), "Explanation under anthropomorphic delivery"))
), "h2_estimates.csv")

# ---- Section 4: secondary models ---------------------------------------------------
secondary_formula <- function(outcome) as.formula(paste(outcome, "~ E + A + F + E:A + position_c + profile + (1 | pid)"))
for (pop in c("primary", "sensitivity_a", "sensitivity_b")) {
  base <- population(pop)
  self <- with_profile(subset(base, diagnostic_disagreement == 1 & reliance_direction == "self"), "C-05")
  ai <- with_profile(subset(base, diagnostic_disagreement == 1 & reliance_direction == "ai"), "C-01")
  results[[length(results) + 1]] <- coef_table(
    fit_glmer(secondary_formula("correct_self_reliance"), self, allow_drop_ea = TRUE), "self_reliance_H5a_H5c", pop)
  results[[length(results) + 1]] <- coef_table(
    fit_glmer(secondary_formula("correct_ai_reliance"), ai, allow_drop_ea = TRUE), "ai_reliance_H5b", pop)
}
all_trials <- with_profile(subset(population("primary"), !is.na(aided_correct)), "C-01")
results[[length(results) + 1]] <- coef_table(
  fit_glmer(secondary_formula("aided_correct"), all_trials, allow_drop_ea = TRUE), "final_accuracy", "primary")

# H4: recommendation following with centred post-task trust, by advice correctness.
h4 <- subset(population("primary"), !is.na(followed_ai) & !is.na(trust))
trust_mean <- mean(participants$trust[participants$include_primary == 1], na.rm = TRUE)
h4$trust_c <- h4$trust - trust_mean
h4_formula <- followed_ai ~ trust_c + E + A + F + E:A + position_c + profile + (1 | pid)
results[[length(results) + 1]] <- coef_table(
  fit_glmer(h4_formula, with_profile(subset(h4, ai_correct == 1), "C-01"), allow_drop_ea = TRUE), "H4_following_correct_advice", "primary")
results[[length(results) + 1]] <- coef_table(
  fit_glmer(h4_formula, with_profile(subset(h4, ai_correct == 0), "C-05"), allow_drop_ea = TRUE), "H4_following_incorrect_advice", "primary")

# ---- Section 6: exploratory models --------------------------------------------------
prim <- population("primary")
# 6.2 AI-referenced final reasons.
reasons <- subset(prim, nchar(trimws(reason_text)) > 0)
reason_formula <- reason_ai ~ E + A + F + position_c + profile + (1 | pid)
results[[length(results) + 1]] <- coef_table(
  fit_glmer(reason_formula, with_profile(reasons, "C-01")), "x6_2_ai_referenced_reason_all", "primary")
results[[length(results) + 1]] <- coef_table(
  fit_glmer(reason_formula, with_profile(subset(reasons, diagnostic_disagreement == 1 & reliance_direction == "self"), "C-05")),
  "x6_2_ai_referenced_reason_ai_wrong", "primary")

# 6.3 Keepers and switchers: model only if both groups have >= 10 trials with evidence access.
k <- subset(prim, explanation_present == 1 & diagnostic_disagreement == 1 & reliance_direction == "self")
access <- tapply(k$evidence_after, k$correct_self_reliance, sum)
decision_63 <- if (length(access) == 2 && all(access >= 10)) "fitted" else "not fitted (fewer than 10 trials with evidence access in a group)"
if (decision_63 == "fitted") {
  results[[length(results) + 1]] <- coef_table(
    fit_glmer(correct_self_reliance ~ evidence_after + position_c + profile + (1 | pid), with_profile(k, "C-05")),
    "x6_3_keeping_by_evidence_access", "primary")
}

# 6.6 Prior exposure to an AI error (as in the interim analysis).
wrong <- subset(prim, ai_correct == 0 & !is.na(aided_correct))
wrong <- wrong[order(wrong$pid, wrong$trial_position), ]
wrong$prior_wrong_seen <- as.integer(ave(wrong$trial_position, wrong$pid, FUN = seq_along) > 1)
wrong <- with_profile(wrong, "C-05")
results[[length(results) + 1]] <- coef_table(
  fit_glmer(aided_correct ~ E * prior_wrong_seen + A + F + profile + (1 | pid), wrong), "x6_6_prior_error_final_accuracy", "primary")
results[[length(results) + 1]] <- coef_table(
  fit_glmer(correct_self_reliance ~ E * prior_wrong_seen + A + F + profile + (1 | pid),
            subset(wrong, diagnostic_disagreement == 1 & reliance_direction == "self")),
  "x6_6_prior_error_self_reliance", "primary")

# 6.10 Does a complete re-entry predict appropriate reliance? Forcing, diagnostic trials.
forced <- with_profile(subset(prim, forcing == 1 & diagnostic_disagreement == 1 & !is.na(forcing_complete)), "C-01")
results[[length(results) + 1]] <- coef_table(
  fit_glmer(appropriate_reliance ~ forcing_complete + E + A + position_c + profile + (1 | pid), forced),
  "x6_10_complete_reentry", "primary")

write(do.call(rbind, results), "model_coefficients.csv")

# ---- Exploratory 6.11: 2x2x2 models of the perception scales (participant level) ------
# Justification (specification 6.11): the paper claims that explanation raised perceived
# traceability (PPBE) and trust, and that anthropomorphic delivery was perceived as only
# slightly more human-like (ANT). These models test those condition-level claims.
# Labelled exploratory; agency and PCE are not included.
pp <- subset(participants, include_primary == 1)
pp$E <- effect(pp$explanation); pp$A <- effect(pp$anthropomorphic); pp$F <- effect(pp$forcing)
anova_rows <- list()
for (scale in c("ppbe", "trust", "ant")) {
  d <- pp[!is.na(pp[[scale]]), ]
  fit <- lm(as.formula(paste(scale, "~ E * A * F")), data = d)
  s <- summary(fit)$coefficients[-1, , drop = FALSE]
  df_res <- fit$df.residual
  ci <- confint(fit)[-1, , drop = FALSE]
  # With +/-0.5 effect coding each coefficient is the difference between factor levels
  # (or the interaction contrast), and F = t^2 is the type III test.
  anova_rows[[scale]] <- data.frame(
    scale = scale, term = rownames(s), difference = s[, 1], ci_low = ci[, 1], ci_high = ci[, 2],
    F = s[, 3]^2, df1 = 1, df2 = df_res, p = s[, 4],
    partial_eta_sq = s[, 3]^2 / (s[, 3]^2 + df_res), n = nrow(d), row.names = NULL)
}
write(do.call(rbind, anova_rows), "x6_11_scale_models.csv")

# ---- Section 5: scale reliability (McDonald's omega, one-factor model) and correlations
# PPBE and ANT are manipulation-perception checks; trust also enters H4.
omega <- function(items) {
  x <- na.omit(pp[, items])
  fa <- tryCatch(factanal(x, factors = 1), error = function(e) NULL)
  if (is.null(fa)) return(data.frame(n = nrow(x), omega = NA))
  l <- as.numeric(fa$loadings); u <- fa$uniquenesses
  data.frame(n = nrow(x), omega = sum(l)^2 / (sum(l)^2 + sum(u)))
}
items <- list(ppbe = paste0("ppbe_", 1:4), ant = paste0("ant_", 1:3), trust = paste0("trust_", 1:6))
write(cbind(scale = names(items), do.call(rbind, lapply(items, omega))), "scale_omega.csv")
corr <- cor(pp[, c("ppbe", "ant", "trust")], use = "pairwise.complete.obs")
write(cbind(scale = rownames(corr), as.data.frame(corr)), "scale_correlations.csv")

# ---- Run record ----------------------------------------------------------------------
jsonlite::write_json(list(
  r_version = R.version.string, lme4 = as.character(packageVersion("lme4")),
  nAGQ = NAGQ, nAGQ_check = NAGQ_CHECK, optimizer_sequence = c("bobyqa", "Nelder_Mead"),
  decision_6_3 = decision_63, trust_centre = trust_mean,
  agency = "collected, not analysed in this paper (spec 6.1 removed 3 December 2026)"
), file.path(out_dir, "models_run.json"), auto_unbox = TRUE, pretty = TRUE)
cat("models written to", out_dir, "\n")
