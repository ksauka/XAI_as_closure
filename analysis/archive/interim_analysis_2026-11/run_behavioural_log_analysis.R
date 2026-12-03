suppressPackageStartupMessages({
  library(lme4)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Usage: Rscript run_behavioural_log_analysis.R EXPORT_DIR OUTPUT_DIR")
export_dir <- normalizePath(args[[1]], mustWork = TRUE)
output_dir <- args[[2]]
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

read_csv <- function(path) read.csv(path, stringsAsFactors = FALSE, check.names = FALSE)
to_bool <- function(x) tolower(as.character(x)) %in% c("true", "1")
num <- function(x) suppressWarnings(as.numeric(x))

trials <- read_csv(file.path(export_dir, "study2_analysis_data", "trials.csv"))
roster <- read_csv(file.path(export_dir, "study2_analysis_data", "inclusion_roster.csv"))
included <- roster$session_id[to_bool(roster$include_primary)]
trials <- trials[trials$session_id %in% included, , drop = FALSE]

bool_cols <- c(
  "explanation_present", "anthropomorphic", "forcing", "ai_correct", "unaided_correct",
  "aided_correct", "diagnostic_disagreement", "appropriate_reliance", "followed_ai",
  "forcing_correct"
)
for (column in bool_cols) trials[[column]] <- to_bool(trials[[column]])
numeric_cols <- c(
  "trial_position", "unaided_confidence", "aided_confidence", "confidence_change",
  "recommendation_dwell_seconds", "citation_click_count", "forcing_attempt_count",
  "forcing_elapsed_seconds", "before_advice_document_transition_count",
  "after_advice_document_transition_count", "after_advice_cv_document_open_count",
  "after_advice_role_document_open_count", "after_advice_policy_document_open_count",
  "after_advice_cv_document_dwell_seconds", "after_advice_role_document_dwell_seconds",
  "after_advice_policy_document_dwell_seconds", "before_advice_cv_document_open_count",
  "before_advice_role_document_open_count", "before_advice_policy_document_open_count"
)
for (column in numeric_cols) trials[[column]] <- num(trials[[column]])

trials$E <- ifelse(trials$explanation_present, 0.5, -0.5)
trials$A <- ifelse(trials$anthropomorphic, 0.5, -0.5)
trials$F <- ifelse(trials$forcing, 0.5, -0.5)
trials$position_c <- trials$trial_position - 3.5
trials$participant_id <- factor(trials$session_id)
trials$profile <- relevel(factor(trials$reference), ref = "C-01")
trials$pre_doc_open <- rowSums(trials[c(
  "before_advice_cv_document_open_count", "before_advice_role_document_open_count",
  "before_advice_policy_document_open_count"
)], na.rm = TRUE) > 0
trials$post_doc_open <- rowSums(trials[c(
  "after_advice_cv_document_open_count", "after_advice_role_document_open_count",
  "after_advice_policy_document_open_count"
)], na.rm = TRUE) > 0
trials$post_doc_dwell <- rowSums(trials[c(
  "after_advice_cv_document_dwell_seconds", "after_advice_role_document_dwell_seconds",
  "after_advice_policy_document_dwell_seconds"
)], na.rm = TRUE)
trials$citation_open <- trials$citation_click_count > 0
trials$evidence_access_after <- trials$post_doc_open | trials$citation_open
trials$post_transition <- trials$after_advice_document_transition_count > 0
trials$log_advice_dwell <- log1p(trials$recommendation_dwell_seconds)
trials$initial_conf_10c <- (trials$unaided_confidence - mean(trials$unaided_confidence, na.rm = TRUE)) / 10

fit_glmer <- function(formula, data) {
  glmer(
    formula, data = data, family = binomial,
    control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 200000)), nAGQ = 10
  )
}

fit_lmer <- function(formula, data) {
  lmer(formula, data = data, REML = FALSE, control = lmerControl(optimizer = "bobyqa"))
}

coef_table <- function(model, model_name) {
  tab <- as.data.frame(coef(summary(model)))
  tab$term <- rownames(tab)
  rownames(tab) <- NULL
  names(tab)[1:3] <- c("estimate", "std_error", "statistic")
  if (ncol(tab) >= 5) {
    names(tab)[4] <- "p_value"
  } else {
    tab$p_value <- 2 * pnorm(abs(tab$statistic), lower.tail = FALSE)
  }
  if (inherits(model, "glmerMod")) {
    tab$odds_ratio <- exp(tab$estimate)
    tab$ci_low <- exp(tab$estimate - 1.96 * tab$std_error)
    tab$ci_high <- exp(tab$estimate + 1.96 * tab$std_error)
  } else {
    tab$odds_ratio <- NA_real_
    tab$ci_low <- tab$estimate - 1.96 * tab$std_error
    tab$ci_high <- tab$estimate + 1.96 * tab$std_error
  }
  tab$model <- model_name
  tab[c("model", "term", "estimate", "std_error", "statistic", "p_value", "odds_ratio", "ci_low", "ci_high")]
}

linear_contrast <- function(model, weights, label, scale = "odds_ratio") {
  beta <- fixef(model)
  vc <- as.matrix(vcov(model))
  w <- setNames(rep(0, length(beta)), names(beta))
  w[names(weights)] <- weights
  estimate <- sum(w * beta)
  se <- sqrt(as.numeric(t(w) %*% vc %*% w))
  z <- estimate / se
  out <- data.frame(
    contrast = label, estimate = estimate, std_error = se, z = z,
    p_value = 2 * pnorm(abs(z), lower.tail = FALSE), stringsAsFactors = FALSE
  )
  if (scale == "odds_ratio") {
    out$odds_ratio <- exp(estimate)
    out$ci_low <- exp(estimate - 1.96 * se)
    out$ci_high <- exp(estimate + 1.96 * se)
  }
  out
}

base_binary <- "E * A + F + position_c + profile + (1 | participant_id)"
diagnostic <- trials[trials$diagnostic_disagreement, , drop = FALSE]
self_side <- diagnostic[!diagnostic$ai_correct, , drop = FALSE]
ai_side <- diagnostic[diagnostic$ai_correct, , drop = FALSE]

models <- list(
  follow_ai = fit_glmer(as.formula(paste("followed_ai ~", base_binary)), diagnostic),
  self_reliance = fit_glmer(as.formula(paste("appropriate_reliance ~", base_binary)), self_side),
  ai_reliance = fit_glmer(as.formula(paste("appropriate_reliance ~", base_binary)), ai_side),
  pre_advice_document_open = fit_glmer(as.formula(paste("pre_doc_open ~", base_binary)), trials),
  post_advice_document_open = fit_glmer(as.formula(paste("post_doc_open ~", base_binary)), trials),
  evidence_access_after = fit_glmer(as.formula(paste("evidence_access_after ~", base_binary)), trials),
  post_advice_transition = fit_glmer(as.formula(paste("post_transition ~", base_binary)), trials),
  advice_dwell = fit_lmer(log_advice_dwell ~ E * A + F + position_c + profile + (1 | participant_id), trials),
  self_confidence_moderation = fit_glmer(
    appropriate_reliance ~ E * initial_conf_10c + A + F + position_c + profile + (1 | participant_id),
    self_side
  ),
  ai_confidence_moderation = fit_glmer(
    appropriate_reliance ~ E * initial_conf_10c + A + F + position_c + profile + (1 | participant_id),
    ai_side
  ),
  follow_ai_explanation_forcing = fit_glmer(
    followed_ai ~ E * F + A + position_c + profile + (1 | participant_id),
    diagnostic
  ),
  self_explanation_forcing = fit_glmer(
    appropriate_reliance ~ E * F + A + position_c + profile + (1 | participant_id),
    self_side
  ),
  ai_explanation_forcing = fit_glmer(
    appropriate_reliance ~ E * F + A + position_c + profile + (1 | participant_id),
    ai_side
  )
)

model_coefficients <- do.call(rbind, Map(coef_table, models, names(models)))
write.csv(model_coefficients, file.path(output_dir, "model_coefficients.csv"), row.names = FALSE)

directional_contrasts <- do.call(rbind, lapply(c("self_reliance", "ai_reliance", "follow_ai"), function(name) {
  model <- models[[name]]
  rbind(
    cbind(model = name, linear_contrast(model, c(E = 1, `E:A` = -0.5), "explanation_under_procedural")),
    cbind(model = name, linear_contrast(model, c(E = 1, `E:A` = 0.5), "explanation_under_anthropomorphic")),
    cbind(model = name, linear_contrast(model, c(`E:A` = 1), "difference_between_explanation_effects"))
  )
}))
write.csv(directional_contrasts, file.path(output_dir, "directional_delivery_contrasts.csv"), row.names = FALSE)

forcing_contrasts <- do.call(rbind, lapply(c(
  "self_explanation_forcing", "ai_explanation_forcing", "follow_ai_explanation_forcing"
), function(name) {
  model <- models[[name]]
  rbind(
    cbind(model = name, linear_contrast(model, c(F = 1, `E:F` = -0.5), "forcing_without_explanation")),
    cbind(model = name, linear_contrast(model, c(F = 1, `E:F` = 0.5), "forcing_with_explanation")),
    cbind(model = name, linear_contrast(model, c(E = 1, `E:F` = -0.5), "explanation_without_forcing")),
    cbind(model = name, linear_contrast(model, c(E = 1, `E:F` = 0.5), "explanation_with_forcing")),
    cbind(model = name, linear_contrast(model, c(`E:F` = 1), "difference_between_forcing_effects"))
  )
}))
write.csv(forcing_contrasts, file.path(output_dir, "posthoc_explanation_forcing_contrasts.csv"), row.names = FALSE)

rate_row <- function(data, group_name) {
  data.frame(
    group = group_name,
    n = nrow(data),
    participants = length(unique(data$session_id)),
    followed_ai = if (nrow(data)) mean(data$followed_ai, na.rm = TRUE) else NA_real_,
    appropriate_reliance = if (nrow(data)) mean(data$appropriate_reliance, na.rm = TRUE) else NA_real_,
    citation_open = if (nrow(data)) mean(data$citation_open, na.rm = TRUE) else NA_real_,
    post_document_open = if (nrow(data)) mean(data$post_doc_open, na.rm = TRUE) else NA_real_,
    evidence_access_after = if (nrow(data)) mean(data$evidence_access_after, na.rm = TRUE) else NA_real_,
    post_transition = if (nrow(data)) mean(data$post_transition, na.rm = TRUE) else NA_real_,
    advice_dwell_median = if (nrow(data)) median(data$recommendation_dwell_seconds, na.rm = TRUE) else NA_real_,
    post_document_dwell_median = if (nrow(data)) median(data$post_doc_dwell[data$post_doc_dwell > 0], na.rm = TRUE) else NA_real_,
    final_confidence_mean = if (nrow(data)) mean(data$aided_confidence, na.rm = TRUE) else NA_real_,
    confidence_change_mean = if (nrow(data)) mean(data$confidence_change, na.rm = TRUE) else NA_real_
  )
}

groups <- list()
for (direction in c("ai_correct", "ai_wrong")) {
  d0 <- if (direction == "ai_correct") diagnostic[diagnostic$ai_correct, ] else diagnostic[!diagnostic$ai_correct, ]
  for (p in c(FALSE, TRUE)) for (a in c(FALSE, TRUE)) {
    label <- paste(direction, ifelse(p, "explanation", "no_explanation"), ifelse(a, "anthropomorphic", "procedural"), sep = "__")
    groups[[label]] <- d0[d0$explanation_present == p & d0$anthropomorphic == a, ]
  }
}
rates <- do.call(rbind, Map(rate_row, groups, names(groups)))
write.csv(rates, file.path(output_dir, "directional_process_rates.csv"), row.names = FALSE)

wrong_outcomes <- list()
for (p in c(FALSE, TRUE)) for (kept in c(FALSE, TRUE)) {
  d0 <- self_side[self_side$explanation_present == p & self_side$appropriate_reliance == kept, ]
  label <- paste(ifelse(p, "explanation", "no_explanation"), ifelse(kept, "kept_correct", "abandoned_correct"), sep = "__")
  wrong_outcomes[[label]] <- d0
}
wrong_process <- do.call(rbind, Map(rate_row, wrong_outcomes, names(wrong_outcomes)))
write.csv(wrong_process, file.path(output_dir, "wrong_advice_outcome_process.csv"), row.names = FALSE)

# Explanation-present trials show whether the stronger register changed source access.
explained <- trials[trials$explanation_present, , drop = FALSE]
explained_rates <- do.call(rbind, lapply(c(FALSE, TRUE), function(a) {
  g <- explained[explained$anthropomorphic == a, ]
  rate_row(g, ifelse(a, "anthropomorphic", "procedural"))
}))
write.csv(explained_rates, file.path(output_dir, "explanation_present_delivery_process.csv"), row.names = FALSE)

# C-05 fixed term-list code used in the manuscript's descriptive analysis.
c05 <- trials[trials$reference == "C-05", , drop = FALSE]
reason <- tolower(ifelse(is.na(c05$evidence_recall), "", c05$evidence_recall))
c05$expiry_named <- grepl("expir|31 may|no longer|lapse|not current|outdated|ended|out of date", reason)
c05_groups <- split(c05, interaction(c05$explanation_present, c05$aided_correct, drop = TRUE))
c05_reason <- do.call(rbind, lapply(names(c05_groups), function(name) {
  g <- c05_groups[[name]]
  data.frame(
    group = name, n = nrow(g), participants = length(unique(g$session_id)),
    expiry_named = mean(g$expiry_named), advice_dwell_median = median(g$recommendation_dwell_seconds),
    post_document_open = mean(g$post_doc_open), citation_open = mean(g$citation_open)
  )
}))
write.csv(c05_reason, file.path(output_dir, "c05_decisive_evidence.csv"), row.names = FALSE)

# Participant-level perception scores and associations.
participant_path <- file.path(output_dir, "exploratory_participants.csv")
if (file.exists(participant_path)) {
  participants <- read_csv(participant_path)
  for (column in c("explanation_present", "anthropomorphic", "forcing")) participants[[column]] <- to_bool(participants[[column]])
  participants$E <- ifelse(participants$explanation_present, 0.5, -0.5)
  participants$A <- ifelse(participants$anthropomorphic, 0.5, -0.5)
  participants$F <- ifelse(participants$forcing, 0.5, -0.5)
  for (score in c("PPBE", "ANT", "TRUST")) participants[[score]] <- num(participants[[score]])
  perception_models <- list(
    PPBE = lm(PPBE ~ E * A + F, participants),
    ANT = lm(ANT ~ E * A + F, participants),
    TRUST = lm(TRUST ~ E * A + F, participants)
  )
  perception_coefficients <- do.call(rbind, Map(coef_table, perception_models, names(perception_models)))
  write.csv(perception_coefficients, file.path(output_dir, "perception_model_coefficients.csv"), row.names = FALSE)

  person_wrong <- aggregate(followed_ai ~ session_id, self_side, mean)
  names(person_wrong)[2] <- "wrong_advice_follow_rate"
  person_correct <- aggregate(followed_ai ~ session_id, ai_side, mean)
  names(person_correct)[2] <- "correct_advice_follow_rate"
  assoc <- merge(participants, person_wrong, by = "session_id", all.x = TRUE)
  assoc <- merge(assoc, person_correct, by = "session_id", all.x = TRUE)
  correlations <- data.frame(
    measure = c("PPBE", "ANT", "TRUST"),
    r_wrong_advice = sapply(c("PPBE", "ANT", "TRUST"), function(x) cor(assoc[[x]], assoc$wrong_advice_follow_rate, use = "pairwise.complete.obs")),
    r_correct_advice = sapply(c("PPBE", "ANT", "TRUST"), function(x) cor(assoc[[x]], assoc$correct_advice_follow_rate, use = "pairwise.complete.obs"))
  )
  write.csv(correlations, file.path(output_dir, "perception_reliance_correlations.csv"), row.names = FALSE)
}

saveRDS(models, file.path(output_dir, "behavioural_models.rds"))
capture.output(sessionInfo(), file = file.path(output_dir, "R_session_info.txt"))
cat("Behavioural-log analysis complete:", output_dir, "\n")
