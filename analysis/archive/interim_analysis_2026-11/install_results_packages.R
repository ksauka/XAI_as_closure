packages <- c("jsonlite", "lme4", "statmod", "digest")
missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing)) {
  install.packages(missing, repos = "https://cloud.r-project.org", dependencies = c("Depends", "Imports", "LinkingTo"))
}
cat("Study 2 R packages ready.\n")
