# Study 2 behavioural results pipeline.
# Run only after the analysis configuration and inclusion roster are frozen.

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 1L) stop("Usage: Rscript run_results_analysis.R CONFIG.json")

required_packages <- c("jsonlite", "lme4", "statmod", "digest", "MASS")
missing_packages <- required_packages[!vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing_packages)) {
  stop("Install required R packages: ", paste(missing_packages, collapse = ", "))
}

config_path <- normalizePath(args[[1]], mustWork = TRUE)
config <- jsonlite::fromJSON(config_path, simplifyVector = FALSE)
required_config <- c("participant_csv", "trial_csv", "inclusion_csv", "output_dir", "expected_versions", "model")
missing_config <- required_config[!required_config %in% names(config)]
if (length(missing_config)) stop("Missing configuration fields: ", paste(missing_config, collapse = ", "))

resolve_path <- function(value) {
  if (grepl("^([A-Za-z]:|/|\\\\)", value)) return(normalizePath(value, mustWork = FALSE))
  normalizePath(file.path(dirname(config_path), value), mustWork = FALSE)
}

read_input <- function(value) {
  path <- resolve_path(value)
  if (!file.exists(path)) stop("Input file not found: ", path)
  read.csv(path, stringsAsFactors = FALSE, check.names = FALSE, na.strings = c("", "NA"))
}

as_flag <- function(x) {
  if (is.logical(x)) return(x)
  value <- tolower(trimws(as.character(x)))
  result <- rep(NA, length(value))
  result[value %in% c("true", "1", "yes")] <- TRUE
  result[value %in% c("false", "0", "no")] <- FALSE
  result
}

require_columns <- function(data, columns, label) {
  absent <- setdiff(columns, names(data))
  if (length(absent)) stop(label, " is missing columns: ", paste(absent, collapse = ", "))
}

participants <- read_input(config$participant_csv)
trials <- read_input(config$trial_csv)
inclusion <- read_input(config$inclusion_csv)
require_columns(participants, c(
  "session_id", "condition_id", "complete", "completed_trial_count",
  "analysis_schema_version", "schema_version", "event_schema_version",
  "application_version", "delivery_spec_version", "case_set_id",
  "material_manifest_sha256", "release_identifier_conflict"
), "participant export")
require_columns(trials, c(
  "session_id", "condition_id", "reference", "trial_position",
  "explanation_present", "anthropomorphic", "forcing",
  "diagnostic_disagreement", "appropriate_reliance", "reliance_direction",
  "aided_correct"
), "trial export")
require_columns(inclusion, c("session_id", "include_primary", "exclusion_reason"), "inclusion roster")

if (anyDuplicated(participants$session_id)) stop("Participant export contains duplicate session IDs")
if (anyDuplicated(inclusion$session_id)) stop("Inclusion roster contains duplicate session IDs")
participants <- merge(participants, inclusion, by = "session_id", all.x = TRUE, sort = FALSE)
if (any(is.na(participants$include_primary))) stop("Every exported session needs an inclusion decision")
participants$include_primary <- as_flag(participants$include_primary)
if (any(is.na(participants$include_primary))) stop("include_primary must be true or false")
included <- participants[participants$include_primary, , drop = FALSE]
if (!nrow(included)) stop("The inclusion roster contains no analysable participants")

# Each expected version may list several releases whose participant task is identical.
version_map <- c(
  analysis_schema_version = "analysis_schema_version",
  state_schema_version = "schema_version",
  event_schema_version = "event_schema_version",
  application_version = "application_version",
  delivery_spec_version = "delivery_spec_version",
  case_set_id = "case_set_id",
  material_manifest_sha256 = "material_manifest_sha256"
)
for (name in names(version_map)) {
  allowed <- as.character(unlist(config$expected_versions[[name]]))
  if (!length(allowed)) stop("Missing expected version: ", name)
  observed <- unique(as.character(included[[version_map[[name]]]]))
  if (!length(observed) || !all(observed %in% allowed)) {
    stop("Included sessions do not match ", name, ": ", paste(observed, collapse = ", "))
  }
}
if (any(as_flag(included$release_identifier_conflict), na.rm = TRUE)) {
  stop("At least one included archive contains conflicting release identifiers")
}
if (any(!as_flag(included$complete)) || any(as.integer(included$completed_trial_count) != 6L)) {
  stop("Included sessions must contain all six completed trials")
}

trial <- trials[trials$session_id %in% included$session_id, , drop = FALSE]
per_session <- table(trial$session_id)
if (length(per_session) != nrow(included) || any(per_session != 6L)) {
  stop("Each included participant must contribute exactly six trial rows")
}
if (any(duplicated(trial[c("session_id", "reference")]))) stop("Duplicate participant-profile rows")

trial$E <- ifelse(as_flag(trial$explanation_present), 0.5, -0.5)
trial$A <- ifelse(as_flag(trial$anthropomorphic), 0.5, -0.5)
trial$F <- ifelse(as_flag(trial$forcing), 0.5, -0.5)
trial$position_c <- as.numeric(trial$trial_position) - 3.5
trial$participant_id <- factor(trial$session_id)
trial$profile <- factor(trial$reference, levels = sprintf("C-%02d", 1:6))
trial$diagnostic_disagreement <- as_flag(trial$diagnostic_disagreement)
trial$appropriate_reliance <- as_flag(trial$appropriate_reliance)
trial$aided_correct <- as_flag(trial$aided_correct)

output_dir <- resolve_path(config$output_dir)
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

write.csv(
  as.data.frame(table(included$condition_id), stringsAsFactors = FALSE),
  file.path(output_dir, "sample_by_condition.csv"), row.names = FALSE
)
exclusion_table <- as.data.frame(table(
  ifelse(participants$include_primary, "included", participants$exclusion_reason),
  useNA = "ifany"
), stringsAsFactors = FALSE)
names(exclusion_table) <- c("reason", "n")
write.csv(exclusion_table, file.path(output_dir, "sample_flow.csv"), row.names = FALSE)

diagnostic <- trial[trial$diagnostic_disagreement %in% TRUE & !is.na(trial$appropriate_reliance), , drop = FALSE]
if (!nrow(diagnostic)) stop("No diagnostic trials are available for the primary model")
opportunities <- aggregate(
  list(diagnostic_trials = diagnostic$appropriate_reliance),
  by = diagnostic[c("condition_id", "reference", "reliance_direction")],
  FUN = length
)
write.csv(opportunities, file.path(output_dir, "diagnostic_opportunities.csv"), row.names = FALSE)
zero_opportunity <- setdiff(included$session_id, unique(diagnostic$session_id))
write.csv(data.frame(session_id = zero_opportunity), file.path(output_dir, "participants_without_opportunities.csv"), row.names = FALSE)

prepare_profile <- function(data) {
  observed <- sort(unique(as.character(data$profile)))
  observed <- observed[!is.na(observed)]
  if (length(observed) < 2L) stop("Fewer than two profiles occur in a model dataset")
  reference <- if ("C-01" %in% observed) "C-01" else observed[[1]]
  data$profile <- relevel(factor(as.character(data$profile), levels = observed), ref = reference)
  attr(data, "profile_reference") <- reference
  attr(data, "absent_profiles") <- setdiff(sprintf("C-%02d", 1:6), observed)
  data
}

model_control <- lme4::glmerControl(
  optimizer = config$model$optimizer,
  optCtrl = list(maxfun = as.integer(config$model$maxfun)),
  check.rankX = "message+drop.cols"
)
model_formula <- appropriate_reliance ~ E * A + F + position_c + profile + (1 | participant_id)
fit_model <- function(data, outcome = "appropriate_reliance", nAGQ = config$model$nAGQ) {
  data <- prepare_profile(data)
  formula <- update(model_formula, paste(outcome, "~ ."))
  fit <- lme4::glmer(
    formula, data = data, family = binomial(), nAGQ = as.integer(nAGQ),
    control = model_control
  )
  list(
    fit = fit,
    profile_reference = attr(data, "profile_reference"),
    absent_profiles = attr(data, "absent_profiles"),
    n = nrow(data),
    participants = length(unique(data$session_id))
  )
}

primary <- fit_model(diagnostic)
saveRDS(primary, file.path(output_dir, "primary_model.rds"))

coefficient_table <- function(fit) {
  table <- as.data.frame(summary(fit)$coefficients)
  table$term <- rownames(table)
  rownames(table) <- NULL
  names(table)[1:4] <- c("estimate", "std_error", "z", "p_value")
  table$odds_ratio <- exp(table$estimate)
  table$ci_low <- exp(table$estimate - 1.96 * table$std_error)
  table$ci_high <- exp(table$estimate + 1.96 * table$std_error)
  table
}
coefficients <- coefficient_table(primary$fit)
coefficients$holm_adjusted_p <- NA_real_
confirmatory_rows <- match(c("E", "F"), coefficients$term)
if (anyNA(confirmatory_rows)) stop("H1 or H3 coefficient is not estimable")
coefficients$holm_adjusted_p[confirmatory_rows] <- p.adjust(
  coefficients$p_value[confirmatory_rows], method = "holm"
)
coefficients$reporting_role <- ifelse(
  coefficients$term == "E", "H1_confirmatory",
  ifelse(coefficients$term == "E:A", "H2_directional_estimate",
         ifelse(coefficients$term == "F", "H3_confirmatory", "covariate"))
)
write.csv(coefficients, file.path(output_dir, "primary_coefficients.csv"), row.names = FALSE)

linear_contrast <- function(fit, weights, label) {
  beta <- lme4::fixef(fit)
  variance <- as.matrix(stats::vcov(fit))
  vector <- setNames(rep(0, length(beta)), names(beta))
  vector[names(weights)] <- weights
  estimate <- sum(vector * beta)
  se <- sqrt(drop(t(vector) %*% variance %*% vector))
  data.frame(
    contrast = label, estimate = estimate, std_error = se,
    odds_ratio = exp(estimate), ci_low = exp(estimate - 1.96 * se),
    ci_high = exp(estimate + 1.96 * se)
  )
}
simple_contrasts <- rbind(
  linear_contrast(primary$fit, c(E = 1, `E:A` = -0.5), "explanation_with_procedural_delivery"),
  linear_contrast(primary$fit, c(E = 1, `E:A` = 0.5), "explanation_with_anthropomorphic_delivery")
)
write.csv(simple_contrasts, file.path(output_dir, "h2_simple_contrasts.csv"), row.names = FALSE)

quadrature <- statmod::gauss.quad.prob(as.integer(config$model$prediction_nodes), dist = "normal")
set.seed(as.integer(config$model$seed))
beta_draws <- MASS::mvrnorm(
  as.integer(config$model$prediction_draws),
  mu = lme4::fixef(primary$fit), Sigma = as.matrix(stats::vcov(primary$fit))
)
if (is.vector(beta_draws)) beta_draws <- matrix(beta_draws, nrow = 1L)
random_sd <- sqrt(as.numeric(lme4::VarCorr(primary$fit)$participant_id[1]))
fixed_formula <- stats::formula(primary$fit, fixed.only = TRUE)

prediction_draws <- function(newdata) {
  terms_object <- delete.response(terms(fixed_formula))
  X <- model.matrix(terms_object, newdata,
                    contrasts.arg = attr(lme4::getME(primary$fit, "X"), "contrasts"))
  X <- X[, names(lme4::fixef(primary$fit)), drop = FALSE]
  eta <- X %*% t(beta_draws)
  probability <- matrix(0, nrow = nrow(eta), ncol = ncol(eta))
  for (index in seq_along(quadrature$nodes)) {
    probability <- probability + quadrature$weights[[index]] *
      plogis(eta + random_sd * quadrature$nodes[[index]])
  }
  colMeans(probability)
}

settings <- list(
  P0_A0 = c(E = -0.5, A = -0.5), P1_A0 = c(E = 0.5, A = -0.5),
  P0_A1 = c(E = -0.5, A = 0.5), P1_A1 = c(E = 0.5, A = 0.5),
  F0 = c(F = -0.5), F1 = c(F = 0.5)
)
prediction_rows <- lapply(names(settings), function(label) {
  newdata <- diagnostic
  for (name in names(settings[[label]])) newdata[[name]] <- settings[[label]][[name]]
  draws <- prediction_draws(newdata)
  data.frame(
    setting = label, probability = mean(draws),
    ci_low = unname(quantile(draws, 0.025)),
    ci_high = unname(quantile(draws, 0.975))
  )
})
predictions <- do.call(rbind, prediction_rows)
write.csv(predictions, file.path(output_dir, "standardised_probabilities.csv"), row.names = FALSE)

direction_results <- list()
for (direction in c("self", "ai")) {
  data <- diagnostic[diagnostic$reliance_direction == direction, , drop = FALSE]
  result <- tryCatch(fit_model(data), error = function(error) error)
  direction_results[[direction]] <- result
  if (!inherits(result, "error")) {
    write.csv(
      coefficient_table(result$fit),
      file.path(output_dir, paste0("direction_", direction, "_coefficients.csv")),
      row.names = FALSE
    )
    saveRDS(result, file.path(output_dir, paste0("direction_", direction, "_model.rds")))
  } else {
    writeLines(conditionMessage(result), file.path(output_dir, paste0("direction_", direction, "_model_error.txt")))
  }
}

accuracy_data <- trial[!is.na(trial$aided_correct), , drop = FALSE]
accuracy_result <- tryCatch(fit_model(accuracy_data, "aided_correct"), error = function(error) error)
if (!inherits(accuracy_result, "error")) {
  write.csv(coefficient_table(accuracy_result$fit), file.path(output_dir, "final_accuracy_coefficients.csv"), row.names = FALSE)
  saveRDS(accuracy_result, file.path(output_dir, "final_accuracy_model.rds"))
} else {
  writeLines(conditionMessage(accuracy_result), file.path(output_dir, "final_accuracy_model_error.txt"))
}

sensitivity <- tryCatch(
  fit_model(diagnostic, nAGQ = config$model$sensitivity_nAGQ),
  error = function(error) error
)
if (!inherits(sensitivity, "error")) {
  write.csv(coefficient_table(sensitivity$fit), file.path(output_dir, "quadrature_sensitivity_coefficients.csv"), row.names = FALSE)
  saveRDS(sensitivity, file.path(output_dir, "quadrature_sensitivity_model.rds"))
} else {
  writeLines(conditionMessage(sensitivity), file.path(output_dir, "quadrature_sensitivity_error.txt"))
}

png(file.path(output_dir, "appropriate_reliance_predictions.png"), width = 1800, height = 1200, res = 200)
delivery_predictions <- predictions[predictions$setting %in% c("P0_A0", "P1_A0", "P0_A1", "P1_A1"), ]
x <- c(0.9, 1.1, 1.9, 2.1)
plot(x, delivery_predictions$probability, ylim = c(0, 1), xlim = c(0.5, 2.5),
     xaxt = "n", xlab = "Delivery", ylab = "Standardised probability of appropriate reliance",
     pch = c(1, 16, 1, 16))
arrows(x, delivery_predictions$ci_low, x, delivery_predictions$ci_high, angle = 90, code = 3, length = 0.05)
axis(1, at = c(1, 2), labels = c("Procedural", "Anthropomorphic"))
legend("bottomleft", legend = c("No explanation", "Explanation"), pch = c(1, 16), bty = "n")
dev.off()

input_paths <- c(
  participant_csv = resolve_path(config$participant_csv),
  trial_csv = resolve_path(config$trial_csv),
  inclusion_csv = resolve_path(config$inclusion_csv)
)
manifest <- list(
  status = "complete",
  config = config_path,
  input_sha256 = as.list(vapply(input_paths, digest::digest, character(1), file = TRUE, algo = "sha256")),
  included_participants = nrow(included),
  included_trials = nrow(trial),
  diagnostic_trials = nrow(diagnostic),
  participants_without_diagnostic_opportunities = length(zero_opportunity),
  primary_formula = paste(deparse(model_formula), collapse = " "),
  primary_profile_reference = primary$profile_reference,
  absent_primary_profiles = primary$absent_profiles,
  h1_h3_holm_family = c("E", "F"),
  h2_role = "directional_estimation_target_outside_holm",
  forcing_interactions_role = "not_fitted_in_primary_model_exploratory_only",
  model = config$model,
  generated_at = format(Sys.time(), tz = "UTC", usetz = TRUE)
)
jsonlite::write_json(manifest, file.path(output_dir, "analysis_manifest.json"), pretty = TRUE, auto_unbox = TRUE)
capture.output(sessionInfo(), file = file.path(output_dir, "R_session_info.txt"))
cat("Study 2 analysis complete. Outputs:", output_dir, "\n")
