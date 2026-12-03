# Sensitivity simulation for the Study 2 correct-self-reliance decomposition.
# This is a post-outcome planning analysis for completing the previously set
# N = 256 target. It does not change the status of the directional analysis.

suppressPackageStartupMessages({
  library(lme4)
  library(parallel)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2 || length(args) > 4) {
  stop("Usage: Rscript study2_power_self_reliance_n256.R EXPORT_DIR OUTPUT_DIR [NSIM] [CORES]")
}

export_dir <- normalizePath(args[[1]], mustWork = TRUE)
output_dir <- args[[2]]
nsim <- if (length(args) >= 3) as.integer(args[[3]]) else 1000L
cores <- if (length(args) >= 4) as.integer(args[[4]]) else 2L
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

to_bool <- function(x) tolower(as.character(x)) %in% c("true", "1")
trials <- read.csv(
  file.path(export_dir, "study2_analysis_data", "trials.csv"),
  stringsAsFactors = FALSE, check.names = FALSE
)
roster <- read.csv(
  file.path(export_dir, "study2_analysis_data", "inclusion_roster.csv"),
  stringsAsFactors = FALSE, check.names = FALSE
)
included <- roster$session_id[to_bool(roster$include_primary)]
trials <- trials[trials$session_id %in% included, , drop = FALSE]

for (name in c(
  "explanation_present", "anthropomorphic", "forcing", "ai_correct",
  "unaided_correct", "diagnostic_disagreement", "appropriate_reliance"
)) {
  trials[[name]] <- to_bool(trials[[name]])
}
trials$E <- ifelse(trials$explanation_present, 0.5, -0.5)
trials$A <- ifelse(trials$anthropomorphic, 0.5, -0.5)
trials$F <- ifelse(trials$forcing, 0.5, -0.5)
trials$position_c <- as.numeric(trials$trial_position) - 3.5
trials$participant_id <- factor(trials$session_id)

wrong_profiles <- trials[trials$reference %in% c("C-05", "C-06"), , drop = FALSE]
opportunity_rates <- aggregate(
  unaided_correct ~ reference, wrong_profiles, mean
)
names(opportunity_rates)[2] <- "observed_self_reliance_opportunity_rate"
p_init <- setNames(
  opportunity_rates$observed_self_reliance_opportunity_rate,
  opportunity_rates$reference
)

self_data <- wrong_profiles[
  wrong_profiles$diagnostic_disagreement & !is.na(wrong_profiles$appropriate_reliance),
  , drop = FALSE
]
self_data$profile <- relevel(factor(self_data$reference), ref = "C-05")
observed_fit <- glmer(
  appropriate_reliance ~ E * A + F + position_c + profile + (1 | participant_id),
  data = self_data, family = binomial(), nAGQ = 20,
  control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 200000))
)

observed_beta <- fixef(observed_fit)
participant_sd <- sqrt(as.numeric(VarCorr(observed_fit)$participant_id[1]))

N <- 256L
cells <- expand.grid(E = c(-0.5, 0.5), A = c(-0.5, 0.5), F = c(-0.5, 0.5))
stopifnot(N %% nrow(cells) == 0)
cell_assignment <- cells[rep(seq_len(nrow(cells)), each = N / nrow(cells)), , drop = FALSE]
target_effects <- c(0.46, 0.55)

sim_one <- function(seed, target_or) {
  set.seed(seed)
  pid <- seq_len(N)
  profile <- rep(c("C-05", "C-06"), times = N)
  profile_c06 <- as.integer(profile == "C-06")
  participant_cell <- cell_assignment[sample(seq_len(N)), , drop = FALSE]
  cell <- participant_cell[rep(seq_len(N), each = 2), , drop = FALSE]
  positions <- t(replicate(N, sample(1:6)))
  position_c <- as.vector(t(positions[, c(5, 6), drop = FALSE])) - 3.5
  random_intercept <- rep(rnorm(N, 0, participant_sd), each = 2)
  initial_correct <- rbinom(2 * N, 1, p_init[profile]) == 1

  eta <- observed_beta[["(Intercept)"]] +
    log(target_or) * cell$E +
    observed_beta[["A"]] * cell$A +
    observed_beta[["F"]] * cell$F +
    observed_beta[["position_c"]] * position_c +
    observed_beta[["profileC-06"]] * profile_c06 +
    observed_beta[["E:A"]] * cell$E * cell$A +
    random_intercept
  outcome <- rbinom(2 * N, 1, plogis(eta))

  data <- data.frame(
    outcome = outcome,
    E = cell$E, A = cell$A, F = cell$F,
    position_c = position_c,
    profile = factor(profile, levels = c("C-05", "C-06")),
    participant_id = factor(rep(pid, each = 2)),
    diagnostic = initial_correct
  )
  data <- data[data$diagnostic, , drop = FALSE]
  data$participant_id <- droplevels(data$participant_id)

  fit <- tryCatch(
    suppressWarnings(lme4::glmer(
      outcome ~ E * A + F + position_c + profile + (1 | participant_id),
      data = data, family = binomial(), nAGQ = 1,
      control = lme4::glmerControl(
        optimizer = "bobyqa", calc.derivs = FALSE,
        optCtrl = list(maxfun = 100000)
      )
    )),
    error = function(e) NULL
  )
  if (is.null(fit) || !"E" %in% rownames(coef(summary(fit)))) {
    return(c(estimate = NA, std_error = NA, p_value = NA,
             diagnostic_trials = nrow(data), participants = length(unique(data$participant_id))))
  }
  coefficient <- coef(summary(fit))["E", ]
  c(
    estimate = coefficient[["Estimate"]],
    std_error = coefficient[["Std. Error"]],
    p_value = coefficient[["Pr(>|z|)"]],
    diagnostic_trials = nrow(data),
    participants = length(unique(data$participant_id))
  )
}

run_target <- function(target_or, target_index) {
  seeds <- 2026110900L + target_index * 100000L + seq_len(nsim)
  if (cores > 1L) {
    cluster <- makeCluster(cores)
    on.exit(stopCluster(cluster), add = TRUE)
    clusterExport(
      cluster,
      c("sim_one", "N", "cells", "cell_assignment", "p_init", "participant_sd", "observed_beta"),
      envir = environment()
    )
    output <- parLapply(cluster, seeds, sim_one, target_or = target_or)
  } else {
    output <- lapply(seeds, sim_one, target_or = target_or)
  }
  output <- do.call(rbind, output)
  ok <- complete.cases(output[, c("estimate", "std_error", "p_value")])
  fitted <- output[ok, , drop = FALSE]
  data.frame(
    N = N,
    target_OR = target_or,
    simulations = nsim,
    successful_fits = nrow(fitted),
    mean_diagnostic_trials = mean(fitted[, "diagnostic_trials"]),
    mean_contributing_participants = mean(fitted[, "participants"]),
    two_sided_power_05 = mean(fitted[, "p_value"] < 0.05 & fitted[, "estimate"] < 0),
    directional_one_sided_power_05 = mean(
      pnorm(fitted[, "estimate"] / fitted[, "std_error"]) < 0.05
    ),
    median_estimated_OR = median(exp(fitted[, "estimate"])),
    median_CI_lower = median(exp(fitted[, "estimate"] - 1.96 * fitted[, "std_error"])),
    median_CI_upper = median(exp(fitted[, "estimate"] + 1.96 * fitted[, "std_error"]))
  )
}

results <- do.call(rbind, Map(run_target, target_effects, seq_along(target_effects)))
write.csv(results, file.path(output_dir, "self_reliance_power_n256.csv"), row.names = FALSE)
write.csv(opportunity_rates, file.path(output_dir, "observed_opportunity_rates.csv"), row.names = FALSE)
write.csv(
  data.frame(
    term = names(observed_beta), estimate = unname(observed_beta),
    odds_ratio = exp(unname(observed_beta))
  ),
  file.path(output_dir, "observed_self_reliance_coefficients.csv"), row.names = FALSE
)
writeLines(
  c(
    paste0("Primary population: ", length(included)),
    paste0("Observed self-reliance diagnostic trials: ", nrow(self_data)),
    paste0("Observed participant random-intercept SD: ", participant_sd),
    paste0("Simulations per target effect: ", nsim),
    paste0("Parallel workers: ", cores)
  ),
  file.path(output_dir, "simulation_notes.txt")
)
capture.output(sessionInfo(), file = file.path(output_dir, "R_session_info.txt"))
print(results)

