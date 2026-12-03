suppressPackageStartupMessages({
  library(lme4)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Usage: Rscript run_chiwork_story_analysis.R EXPORT_DIR OUTPUT_DIR")
export_dir <- normalizePath(args[[1]], mustWork = TRUE)
output_dir <- args[[2]]
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

read_csv <- function(path) read.csv(path, stringsAsFactors = FALSE, check.names = FALSE)
to_bool <- function(x) tolower(as.character(x)) %in% c("true", "1")
num <- function(x) suppressWarnings(as.numeric(x))
safe_mean <- function(x) if (sum(!is.na(x)) == 0) NA_real_ else mean(x, na.rm = TRUE)
safe_median <- function(x) if (sum(!is.na(x)) == 0) NA_real_ else median(x, na.rm = TRUE)

trials <- read_csv(file.path(export_dir, "study2_analysis_data", "trials.csv"))
roster <- read_csv(file.path(export_dir, "study2_analysis_data", "inclusion_roster.csv"))
participants <- read_csv(file.path(export_dir, "behavioural_log_results", "exploratory_participants.csv"))
included <- roster$session_id[to_bool(roster$include_primary)]
trials <- trials[trials$session_id %in% included, , drop = FALSE]
participants <- participants[participants$session_id %in% included, , drop = FALSE]

bool_cols <- c(
  "explanation_present", "anthropomorphic", "forcing", "ai_correct",
  "unaided_correct", "aided_correct", "diagnostic_disagreement",
  "appropriate_reliance", "followed_ai", "forcing_names_certification",
  "forcing_names_membership", "forcing_names_current_status",
  "forcing_describes_expired"
)
for (column in bool_cols) trials[[column]] <- to_bool(trials[[column]])
for (column in c("explanation_present", "anthropomorphic", "forcing")) {
  participants[[column]] <- to_bool(participants[[column]])
}

numeric_cols <- c(
  "trial_position", "unaided_confidence", "aided_confidence", "confidence_change",
  "recommendation_dwell_seconds", "citation_click_count", "forcing_attempt_count",
  "forcing_elapsed_seconds", "before_advice_document_transition_count",
  "after_advice_document_transition_count", "before_advice_cv_document_open_count",
  "before_advice_role_document_open_count", "before_advice_policy_document_open_count",
  "after_advice_cv_document_open_count", "after_advice_role_document_open_count",
  "after_advice_policy_document_open_count", "before_advice_cv_document_dwell_seconds",
  "before_advice_role_document_dwell_seconds", "before_advice_policy_document_dwell_seconds",
  "after_advice_cv_document_dwell_seconds", "after_advice_role_document_dwell_seconds",
  "after_advice_policy_document_dwell_seconds"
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
trials$citation_open <- trials$citation_click_count > 0
trials$forcing_complete <- trials$forcing_names_certification &
  trials$forcing_names_membership & trials$forcing_names_current_status &
  !trials$forcing_describes_expired
trials$brier <- (trials$aided_confidence / 100 - as.numeric(trials$aided_correct))^2

diagnostic <- trials[trials$diagnostic_disagreement, , drop = FALSE]
self_side <- diagnostic[!diagnostic$ai_correct, , drop = FALSE]
ai_side <- diagnostic[diagnostic$ai_correct, , drop = FALSE]

fit_glmer <- function(formula, data) {
  glmer(
    formula, data = data, family = binomial,
    control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 200000)),
    nAGQ = 10
  )
}
fit_lmer <- function(formula, data) {
  lmer(formula, data = data, REML = FALSE, control = lmerControl(optimizer = "bobyqa"))
}
coef_table <- function(model, model_name, exponentiate = inherits(model, "glmerMod")) {
  tab <- as.data.frame(coef(summary(model)))
  tab$term <- rownames(tab)
  rownames(tab) <- NULL
  names(tab)[1:3] <- c("estimate", "std_error", "statistic")
  if (ncol(tab) >= 5) names(tab)[4] <- "p_value" else tab$p_value <- 2 * pnorm(abs(tab$statistic), lower.tail = FALSE)
  tab$ci_low <- tab$estimate - 1.96 * tab$std_error
  tab$ci_high <- tab$estimate + 1.96 * tab$std_error
  if (exponentiate) {
    tab$odds_ratio <- exp(tab$estimate)
    tab$ci_low <- exp(tab$ci_low)
    tab$ci_high <- exp(tab$ci_high)
  } else {
    tab$odds_ratio <- NA_real_
  }
  tab$model <- model_name
  tab[c("model", "term", "estimate", "std_error", "statistic", "p_value", "odds_ratio", "ci_low", "ci_high")]
}

# 1. Within-participant response patterns. Only aggregate counts are written.
strategy_rows <- lapply(split(diagnostic, diagnostic$session_id), function(g) {
  self <- g[!g$ai_correct, , drop = FALSE]
  ai <- g[g$ai_correct, , drop = FALSE]
  data.frame(
    explanation_present = g$explanation_present[1],
    n_self = nrow(self),
    n_ai = nrow(ai),
    self_rate = safe_mean(self$appropriate_reliance),
    ai_rate = safe_mean(ai$appropriate_reliance)
  )
})
strategies <- do.call(rbind, strategy_rows)
strategies <- strategies[strategies$n_self > 0 & strategies$n_ai > 0, , drop = FALSE]
strategies$pattern <- "mixed"
strategies$pattern[strategies$self_rate == 1 & strategies$ai_rate == 1] <- "accepted_correct_and_resisted_incorrect"
strategies$pattern[strategies$self_rate == 0 & strategies$ai_rate == 1] <- "followed_ai_in_both_directions"
strategies$pattern[strategies$self_rate == 1 & strategies$ai_rate == 0] <- "resisted_ai_in_both_directions"
strategy_summary <- as.data.frame(table(
  explanation = ifelse(strategies$explanation_present, "explanation", "no_explanation"),
  pattern = strategies$pattern
))
strategy_summary <- strategy_summary[strategy_summary$Freq > 0, ]
write.csv(strategy_summary, file.path(output_dir, "participant_response_patterns.csv"), row.names = FALSE)

# 2. Work traces across repeated trials.
position_groups <- split(trials, interaction(trials$trial_position, trials$explanation_present, trials$forcing, drop = TRUE))
position_table <- do.call(rbind, lapply(position_groups, function(g) {
  d <- g[g$diagnostic_disagreement, , drop = FALSE]
  data.frame(
    position = g$trial_position[1],
    explanation = g$explanation_present[1],
    forcing = g$forcing[1],
    trials = nrow(g),
    advice_dwell_median = safe_median(g$recommendation_dwell_seconds),
    pre_document_open_rate = safe_mean(g$pre_doc_open),
    post_document_open_rate = safe_mean(g$post_doc_open),
    citation_open_rate = safe_mean(g$citation_open[g$explanation_present]),
    diagnostic_trials = nrow(d),
    ai_follow_rate = safe_mean(d$followed_ai),
    appropriate_reliance_rate = safe_mean(d$appropriate_reliance)
  )
}))
position_table <- position_table[order(position_table$position, position_table$explanation, position_table$forcing), ]
write.csv(position_table, file.path(output_dir, "trial_position_work.csv"), row.names = FALSE)

document_rows <- list()
for (phase in c("before", "after")) for (document in c("cv", "role", "policy")) {
  open_column <- paste0(phase, "_advice_", document, "_document_open_count")
  dwell_column <- paste0(phase, "_advice_", document, "_document_dwell_seconds")
  for (e in c(FALSE, TRUE)) for (f in c(FALSE, TRUE)) {
    g <- trials[trials$explanation_present == e & trials$forcing == f, , drop = FALSE]
    opened <- g[[open_column]] > 0
    document_rows[[length(document_rows) + 1]] <- data.frame(
      phase = phase, document = document, explanation = e, forcing = f,
      trials = nrow(g), open_rate = safe_mean(opened),
      dwell_median_when_open = safe_median(g[[dwell_column]][opened])
    )
  }
}
document_table <- do.call(rbind, document_rows)
write.csv(document_table, file.path(output_dir, "document_work_by_phase.csv"), row.names = FALSE)

# Prior exposure to incorrect advice, with profile adjustment.
wrong_all <- trials[!trials$ai_correct, , drop = FALSE]
wrong_all <- wrong_all[order(wrong_all$session_id, wrong_all$trial_position), ]
wrong_all$wrong_encounter <- ave(wrong_all$trial_position, wrong_all$session_id, FUN = seq_along)
wrong_all$prior_wrong_seen <- wrong_all$wrong_encounter > 1
wrong_all$participant_id <- factor(wrong_all$session_id)
wrong_all$profile <- relevel(factor(wrong_all$reference), ref = "C-05")
self_exposure <- wrong_all[wrong_all$diagnostic_disagreement, , drop = FALSE]
error_models <- list(
  wrong_final_accuracy = fit_glmer(
    aided_correct ~ E * prior_wrong_seen + A + F + profile + (1 | participant_id),
    wrong_all
  ),
  wrong_self_reliance = fit_glmer(
    appropriate_reliance ~ E * prior_wrong_seen + A + F + profile + (1 | participant_id),
    self_exposure
  )
)
error_coefficients <- do.call(rbind, Map(coef_table, error_models, names(error_models)))
write.csv(error_coefficients, file.path(output_dir, "prior_error_exposure_models.csv"), row.names = FALSE)

error_exposure_rates <- do.call(rbind, lapply(split(
  wrong_all,
  interaction(wrong_all$explanation_present, wrong_all$prior_wrong_seen, wrong_all$reference, drop = TRUE)
), function(g) data.frame(
  explanation = g$explanation_present[1], prior_wrong_seen = g$prior_wrong_seen[1],
  profile = g$reference[1], trials = nrow(g), unaided_accuracy = safe_mean(g$unaided_correct),
  final_accuracy = safe_mean(g$aided_correct), follow_ai = safe_mean(g$followed_ai)
)))
write.csv(error_exposure_rates, file.path(output_dir, "prior_error_exposure_rates.csv"), row.names = FALSE)

# 3. Requirement re-entry as work. Measures are post-assignment behaviours.
forcing_trials <- trials[trials$forcing, , drop = FALSE]
forcing_groups <- split(forcing_trials, forcing_trials$forcing_complete)
forcing_table <- do.call(rbind, lapply(names(forcing_groups), function(name) {
  g <- forcing_groups[[name]]
  s <- g[g$diagnostic_disagreement & !g$ai_correct, , drop = FALSE]
  a <- g[g$diagnostic_disagreement & g$ai_correct, , drop = FALSE]
  data.frame(
    complete_entry = name, trials = nrow(g), participants = length(unique(g$session_id)),
    elapsed_median = safe_median(g$forcing_elapsed_seconds),
    attempts_mean = safe_mean(g$forcing_attempt_count),
    pre_document_open_rate = safe_mean(g$pre_doc_open),
    self_opportunities = nrow(s), self_reliance = safe_mean(s$appropriate_reliance),
    ai_opportunities = nrow(a), ai_reliance = safe_mean(a$appropriate_reliance)
  )
}))
write.csv(forcing_table, file.path(output_dir, "forcing_work.csv"), row.names = FALSE)

forcing_position <- do.call(rbind, lapply(split(forcing_trials, forcing_trials$trial_position), function(g) {
  data.frame(
    position = g$trial_position[1], trials = nrow(g),
    complete_entry_rate = safe_mean(g$forcing_complete),
    pre_document_open_rate = safe_mean(g$pre_doc_open),
    elapsed_median = safe_median(g$forcing_elapsed_seconds),
    attempts_mean = safe_mean(g$forcing_attempt_count)
  )
}))
write.csv(forcing_position, file.path(output_dir, "forcing_work_by_position.csv"), row.names = FALSE)

forcing_self <- forcing_trials[forcing_trials$diagnostic_disagreement & !forcing_trials$ai_correct, , drop = FALSE]
forcing_self$log_elapsed <- log1p(forcing_self$forcing_elapsed_seconds)
forcing_models <- list(
  completeness = fit_glmer(
    appropriate_reliance ~ forcing_complete + E + A + position_c + profile + (1 | participant_id),
    forcing_self
  ),
  elapsed_time = fit_glmer(
    appropriate_reliance ~ log_elapsed + E + A + position_c + profile + (1 | participant_id),
    forcing_self
  ),
  pre_document_access = fit_glmer(
    appropriate_reliance ~ pre_doc_open + E + A + position_c + profile + (1 | participant_id),
    forcing_self
  )
)
forcing_coefficients <- do.call(rbind, Map(coef_table, forcing_models, names(forcing_models)))
write.csv(forcing_coefficients, file.path(output_dir, "forcing_work_models.csv"), row.names = FALSE)

# 4. Confidence and calibration.
confidence_groups <- split(
  trials,
  interaction(trials$explanation_present, trials$ai_correct, trials$aided_correct, drop = TRUE)
)
confidence_table <- do.call(rbind, lapply(confidence_groups, function(g) data.frame(
  explanation = g$explanation_present[1], ai_correct = g$ai_correct[1],
  final_correct = g$aided_correct[1], trials = nrow(g),
  unaided_confidence_mean = safe_mean(g$unaided_confidence),
  final_confidence_mean = safe_mean(g$aided_confidence),
  confidence_change_mean = safe_mean(g$confidence_change),
  brier_mean = safe_mean(g$brier)
)))
write.csv(confidence_table, file.path(output_dir, "confidence_calibration.csv"), row.names = FALSE)

confidence_models <- list(
  confidence_separation = fit_lmer(
    aided_confidence ~ E * aided_correct + A + F + position_c + profile + (1 | participant_id),
    trials
  ),
  brier_score = fit_lmer(
    brier ~ E + A + F + position_c + profile + (1 | participant_id),
    trials
  )
)
confidence_coefficients <- do.call(rbind, Map(
  function(model, name) coef_table(model, name, exponentiate = FALSE),
  confidence_models, names(confidence_models)
))
write.csv(confidence_coefficients, file.path(output_dir, "confidence_models.csv"), row.names = FALSE)

# 5. Prior dispositions. Participant-level rates are used only to produce aggregate correlations.
person_rows <- lapply(split(trials, trials$session_id), function(g) {
  d <- g[g$diagnostic_disagreement, , drop = FALSE]
  wrong <- d[!d$ai_correct, , drop = FALSE]
  correct <- d[d$ai_correct, , drop = FALSE]
  data.frame(
    session_id = g$session_id[1],
    wrong_follow_rate = safe_mean(wrong$followed_ai),
    correct_follow_rate = safe_mean(correct$followed_ai),
    pre_document_rate = safe_mean(g$pre_doc_open),
    post_document_rate = safe_mean(g$post_doc_open),
    citation_rate = safe_mean(g$citation_open[g$explanation_present]),
    advice_dwell_median = safe_median(g$recommendation_dwell_seconds)
  )
})
person_rates <- do.call(rbind, person_rows)
person <- merge(participants, person_rates, by = "session_id", all.x = TRUE)
person$trust_propensity <- num(person$TRUST_PROPENSITY_1)
ai_labels <- tolower(trimws(as.character(person$LLM_FREQUENCY_1)))
ai_levels <- c(
  "never" = 1, "less than once a month" = 2, "a few times a month" = 3,
  "about once a week" = 4, "several times a week" = 5, "daily" = 6
)
person$ai_use_ordinal <- suppressWarnings(as.numeric(ai_labels))
missing_ai_use <- is.na(person$ai_use_ordinal)
person$ai_use_ordinal[missing_ai_use] <- unname(ai_levels[ai_labels[missing_ai_use]])
outcomes <- c(
  "wrong_follow_rate", "correct_follow_rate", "pre_document_rate",
  "post_document_rate", "citation_rate", "advice_dwell_median"
)
disposition_rows <- list()
for (predictor in c("trust_propensity", "ai_use_ordinal")) for (outcome in outcomes) {
  keep <- complete.cases(person[[predictor]], person[[outcome]])
  if (sum(keep) >= 3 && length(unique(person[[predictor]][keep])) > 1) {
    test <- suppressWarnings(cor.test(
      person[[predictor]][keep], person[[outcome]][keep], method = "spearman", exact = FALSE
    ))
    disposition_rows[[length(disposition_rows) + 1]] <- data.frame(
      predictor = predictor, outcome = outcome, n = sum(keep),
      spearman_rho = unname(test$estimate), p_value = test$p.value
    )
  }
}
disposition_table <- do.call(rbind, disposition_rows)
write.csv(disposition_table, file.path(output_dir, "prior_disposition_associations.csv"), row.names = FALSE)

saveRDS(
  list(
    error_models = error_models,
    forcing_models = forcing_models,
    confidence_models = confidence_models
  ),
  file.path(output_dir, "chiwork_story_models.rds")
)
capture.output(sessionInfo(), file = file.path(output_dir, "R_session_info.txt"))
cat("CHIWORK exploratory analysis complete:", output_dir, "\n")
