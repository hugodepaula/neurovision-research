#!/usr/bin/env Rscript
suppressPackageStartupMessages({
  library(lavaan)
  library(haven)
  library(psych)
  library(jsonlite)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 3) {
  stop("Usage: Rscript run_chyps_cfa.R <workdir_outside_git> <cohort5_sav_path> <out_dir>")
}
workdir <- normalizePath(args[1], mustWork = TRUE)
cohort5_path <- normalizePath(args[2], mustWork = TRUE)
out_dir <- args[3]
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

# Guard: ensure workdir is outside any git checkout
git_check <- suppressWarnings(system2("git", c("-C", workdir, "rev-parse", "--show-toplevel"), stdout = FALSE, stderr = FALSE))
if (git_check == 0) {
  stop("Workdir with individual-level CSVs must stay outside every Git checkout.")
}

q_names <- paste0("Q", 1:20)
subscales <- list(
  Brightness = c("Q3", "Q7", "Q9", "Q14", "Q19"),
  Pattern = c("Q1", "Q5", "Q12", "Q15", "Q20"),
  Strobing = c("Q2", "Q6", "Q10", "Q16", "Q18"),
  IVE = c("Q4", "Q8", "Q11", "Q13", "Q17")
)

# Model specifications
model_bifactor <- "
  g =~ Q1 + Q2 + Q3 + Q4 + Q5 + Q6 + Q7 + Q8 + Q9 + Q10 +
       Q11 + Q12 + Q13 + Q14 + Q15 + Q16 + Q17 + Q18 + Q19 + Q20
  Brightness =~ Q3 + Q7 + Q9 + Q14 + Q19
  Pattern    =~ Q1 + Q5 + Q12 + Q15 + Q20
  Strobing   =~ Q2 + Q6 + Q10 + Q16 + Q18
  IVE        =~ Q4 + Q8 + Q11 + Q13 + Q17
"

model_4corr <- "
  Brightness =~ Q3 + Q7 + Q9 + Q14 + Q19
  Pattern    =~ Q1 + Q5 + Q12 + Q15 + Q20
  Strobing   =~ Q2 + Q6 + Q10 + Q16 + Q18
  IVE        =~ Q4 + Q8 + Q11 + Q13 + Q17
"

model_1factor <- "
  g =~ Q1 + Q2 + Q3 + Q4 + Q5 + Q6 + Q7 + Q8 + Q9 + Q10 +
       Q11 + Q12 + Q13 + Q14 + Q15 + Q16 + Q17 + Q18 + Q19 + Q20
"

model_second_order <- "
  Brightness =~ Q3 + Q7 + Q9 + Q14 + Q19
  Pattern    =~ Q1 + Q5 + Q12 + Q15 + Q20
  Strobing   =~ Q2 + Q6 + Q10 + Q16 + Q18
  IVE        =~ Q4 + Q8 + Q11 + Q13 + Q17
  g =~ Brightness + Pattern + Strobing + IVE
"

# Helper to safely fit lavaan CFA and extract diagnostics
fit_cfa_safe <- function(model_syntax, df_ord, orthogonal = FALSE) {
  warn_msgs <- character(0)
  fit <- withCallingHandlers(
    tryCatch(
      cfa(
        model_syntax,
        data = df_ord,
        ordered = q_names,
        estimator = "WLSMV",
        orthogonal = orthogonal,
        std.lv = TRUE
      ),
      error = function(e) e
    ),
    warning = function(w) {
      warn_msgs <<- c(warn_msgs, conditionMessage(w))
      invokeRestart("muffleWarning")
    }
  )

  if (inherits(fit, "error")) {
    return(list(
      converged = FALSE,
      heywood = NA,
      proper_solution = FALSE,
      error = conditionMessage(fit),
      warnings = warn_msgs
    ))
  }

  conv <- tryCatch(lavInspect(fit, "converged"), error = function(e) FALSE)
  pe_std <- tryCatch(standardizedSolution(fit), error = function(e) NULL)
  pe_raw <- tryCatch(parameterEstimates(fit), error = function(e) NULL)

  heywood <- FALSE
  heywood_details <- character(0)
  if (!is.null(pe_raw)) {
    neg_var <- pe_raw[pe_raw$op == "~~" & pe_raw$lhs == pe_raw$rhs & !is.na(pe_raw$est) & pe_raw$est < 0, ]
    if (nrow(neg_var) > 0) {
      heywood <- TRUE
      heywood_details <- c(heywood_details, paste0("neg_var:", paste(neg_var$lhs, round(neg_var$est, 4), collapse = ";")))
    }
  }
  if (!is.null(pe_std)) {
    bad_load <- pe_std[pe_std$op == "=~" & !is.na(pe_std$est.std) & abs(pe_std$est.std) > 1.0, ]
    if (nrow(bad_load) > 0) {
      heywood <- TRUE
      heywood_details <- c(heywood_details, paste0("loading>1:", paste(bad_load$lhs, bad_load$rhs, round(bad_load$est.std, 4), collapse = ";")))
    }
  }

  has_bad_warn <- any(grepl("not positive definite|could not invert|gradient|not converge|negative variances", warn_msgs, ignore.case = TRUE))
  proper <- isTRUE(conv) && !heywood && !has_bad_warn

  fm <- tryCatch(
    fitMeasures(
      fit,
      c(
        "chisq", "df", "pvalue",
        "chisq.scaled", "df.scaled", "pvalue.scaled",
        "cfi", "tli", "rmsea", "rmsea.ci.lower", "rmsea.ci.upper",
        "cfi.scaled", "tli.scaled", "rmsea.scaled", "rmsea.ci.lower.scaled", "rmsea.ci.upper.scaled",
        "cfi.robust", "tli.robust", "rmsea.robust", "rmsea.ci.lower.robust", "rmsea.ci.upper.robust",
        "srmr"
      )
    ),
    error = function(e) NULL
  )

  r2_vals <- tryCatch(lavInspect(fit, "r2"), error = function(e) NULL)
  mean_r2 <- if (!is.null(r2_vals)) mean(as.numeric(r2_vals), na.rm = TRUE) else NA_real_
  srmr_val <- if (!is.null(fm) && "srmr" %in% names(fm)) as.numeric(fm["srmr"]) else NA_real_
  srmr_r2 <- if (!is.na(srmr_val) && !is.na(mean_r2) && mean_r2 > 0) srmr_val / mean_r2 else NA_real_

  fm_list <- if (!is.null(fm)) as.list(round(as.numeric(fm), 5)) else list()
  if (!is.null(fm)) names(fm_list) <- names(fm)
  if (!is.null(fm)) {
    fm_list$chisq_df <- round(as.numeric(fm["chisq"]) / as.numeric(fm["df"]), 4)
    fm_list$chisq_df_scaled <- round(as.numeric(fm["chisq.scaled"]) / as.numeric(fm["df.scaled"]), 4)
    fm_list$mean_r2 <- round(mean_r2, 5)
    fm_list$srmr_over_r2 <- round(srmr_r2, 5)
  }

  list(
    converged = isTRUE(conv),
    heywood = heywood,
    heywood_details = heywood_details,
    proper_solution = proper,
    warnings = unique(warn_msgs),
    fit_measures = fm_list,
    pe_std = pe_std,
    fit_obj = fit
  )
}

to_ordered_df <- function(df) {
  out <- as.data.frame(df[, q_names, drop = FALSE])
  for (col in q_names) {
    out[[col]] <- ordered(as.integer(out[[col]]), levels = 0:3)
  }
  out
}

# 1. Validate against Price Cohort 5 (.sav)
cat("=== Validating CFA on Price Cohort 5 ===\n")
c5 <- read_sav(cohort5_path)
price_col_map <- c(
  Q1 = "RPStripes_2", Q2 = "MediaMotion_5", Q3 = "CeilingLights_20", Q4 = "QuickMotion_31",
  Q5 = "RPDistorts_7", Q6 = "StrobingTV_9", Q7 = "DrivingShade_19", Q8 = "Colours_H_26",
  Q9 = "DarktoLight_35", Q10 = "VideoGames_24", Q11 = "Clutter_27", Q12 = "ComplexPattern_34",
  Q13 = "CrowdsMoving_36", Q14 = "Glare_25", Q15 = "ComplexRooms_39", Q16 = "FlickerScreen_18",
  Q17 = "Supermarkets_38", Q18 = "StrobingVenues_28", Q19 = "LightinDark_30", Q20 = "PatternClothing_40"
)
c5_q <- as.data.frame(lapply(price_col_map, function(cname) as.integer(c5[[cname]])))
names(c5_q) <- q_names
# Verify 0-3 coding in Cohort 5
if (!all(unlist(c5_q) %in% 0:3)) {
  stop("Unexpected coding in Price Cohort 5 items.")
}
c5_ord <- to_ordered_df(c5_q)

c5_bifactor <- fit_cfa_safe(model_bifactor, c5_ord, orthogonal = TRUE)
c5_4corr <- fit_cfa_safe(model_4corr, c5_ord, orthogonal = FALSE)

# Price Table S9 loadings for correlation check
price_s9 <- data.frame(
  item = q_names,
  s9_g = c(0.76, 0.80, 0.74, 0.83, 0.73, 0.69, 0.61, 0.88, 0.71, 0.82,
           0.77, 0.85, 0.85, 0.68, 0.84, 0.81, 0.83, 0.70, 0.71, 0.78),
  s9_spec = c(0.40, 0.25, 0.27, 0.24, 0.37, 0.61, 0.47, 0.01, 0.35, 0.21,
              0.31, 0.39, 0.42, 0.43, 0.42, 0.30, 0.27, 0.47, 0.34, 0.50)
)
c5_loads <- c5_bifactor$pe_std[c5_bifactor$pe_std$op == "=~", c("lhs", "rhs", "est.std")]
c5_g <- c5_loads[c5_loads$lhs == "g", c("rhs", "est.std")]
c5_s <- c5_loads[c5_loads$lhs != "g", c("lhs", "rhs", "est.std")]
c5_comp <- merge(price_s9, c5_g, by.x = "item", by.y = "rhs")
names(c5_comp)[names(c5_comp) == "est.std"] <- "c5_g"
c5_comp <- merge(c5_comp, c5_s, by.x = "item", by.y = "rhs")
names(c5_comp)[names(c5_comp) == "lhs"] <- "subscale"
names(c5_comp)[names(c5_comp) == "est.std"] <- "c5_spec"

cor_g_s9 <- cor(c5_comp$s9_g, c5_comp$c5_g)
cor_s_s9 <- cor(c5_comp$s9_spec, c5_comp$c5_spec)
cat(sprintf("Cohort 5 (n=%d) bifactor df=%s CFI.robust=%s TLI.robust=%s RMSEA.robust=%s SRMR=%s | corr vs S9: g=%.3f spec=%.3f\n",
            nrow(c5_ord), c5_bifactor$fit_measures$df, c5_bifactor$fit_measures$cfi.robust,
            c5_bifactor$fit_measures$tli.robust, c5_bifactor$fit_measures$rmsea.robust,
            c5_bifactor$fit_measures$srmr, cor_g_s9, cor_s_s9))

# 30 subsamples of n=423 from Price Cohort 5 (benchmark for our N=423)
set.seed(2026)
bench_rows <- list()
for (i in 1:30) {
  idx <- sample.int(nrow(c5_ord), 423, replace = FALSE)
  sub_df <- c5_ord[idx, , drop = FALSE]
  res_b <- fit_cfa_safe(model_bifactor, sub_df, orthogonal = TRUE)
  bench_rows[[i]] <- list(
    rep = i,
    proper = res_b$proper_solution,
    converged = res_b$converged,
    heywood = res_b$heywood,
    cfi_robust = res_b$fit_measures$cfi.robust,
    tli_robust = res_b$fit_measures$tli.robust,
    rmsea_robust = res_b$fit_measures$rmsea.robust,
    cfi_scaled = res_b$fit_measures$cfi.scaled,
    tli_scaled = res_b$fit_measures$tli.scaled,
    rmsea_scaled = res_b$fit_measures$rmsea.scaled,
    srmr = res_b$fit_measures$srmr
  )
}
bench_df <- do.call(rbind, lapply(bench_rows, as.data.frame))
cat(sprintf("Price Cohort 5 subsamples (n=423, 30 reps): proper=%d/30, median CFI.robust=%.3f, median RMSEA.robust=%.3f\n",
            sum(bench_df$proper), median(bench_df$cfi_robust, na.rm = TRUE), median(bench_df$rmsea_robust, na.rm = TRUE)))

# 2. Run CFA across all our scenarios
scenarios <- c("primary", "adults_only", "with_duplicates", "no_identical_20", "without_tr1_filter")
scenario_results <- list()

for (sc in scenarios) {
  csv_path <- file.path(workdir, paste0("sample_", sc, ".csv"))
  raw_df <- read.csv(csv_path, stringsAsFactors = FALSE)
  ord_df <- to_ordered_df(raw_df)
  cat(sprintf("\n=== Scenario: %s (N=%d) ===\n", sc, nrow(ord_df)))

  res_bi <- fit_cfa_safe(model_bifactor, ord_df, orthogonal = TRUE)
  res_4c <- fit_cfa_safe(model_4corr, ord_df, orthogonal = FALSE)
  res_1f <- fit_cfa_safe(model_1factor, ord_df, orthogonal = FALSE)
  res_2o <- fit_cfa_safe(model_second_order, ord_df, orthogonal = FALSE)

  cat(sprintf("  Bifactor: proper=%s conv=%s heywood=%s df=%s CFI.rob=%s TLI.rob=%s RMSEA.rob=%s SRMR=%s\n",
              res_bi$proper_solution, res_bi$converged, res_bi$heywood,
              res_bi$fit_measures$df, res_bi$fit_measures$cfi.robust, res_bi$fit_measures$tli.robust,
              res_bi$fit_measures$rmsea.robust, res_bi$fit_measures$srmr))
  cat(sprintf("  4-Corr:   proper=%s conv=%s heywood=%s df=%s CFI.rob=%s TLI.rob=%s RMSEA.rob=%s SRMR=%s\n",
              res_4c$proper_solution, res_4c$converged, res_4c$heywood,
              res_4c$fit_measures$df, res_4c$fit_measures$cfi.robust, res_4c$fit_measures$tli.robust,
              res_4c$fit_measures$rmsea.robust, res_4c$fit_measures$srmr))
  cat(sprintf("  1-Factor: proper=%s conv=%s heywood=%s df=%s CFI.rob=%s TLI.rob=%s RMSEA.rob=%s SRMR=%s\n",
              res_1f$proper_solution, res_1f$converged, res_1f$heywood,
              res_1f$fit_measures$df, res_1f$fit_measures$cfi.robust, res_1f$fit_measures$tli.robust,
              res_1f$fit_measures$rmsea.robust, res_1f$fit_measures$srmr))

  scenario_results[[sc]] <- list(
    n = nrow(ord_df),
    bifactor = res_bi[setdiff(names(res_bi), c("pe_std", "fit_obj"))],
    four_factor_correlated = res_4c[setdiff(names(res_4c), c("pe_std", "fit_obj"))],
    one_factor = res_1f[setdiff(names(res_1f), c("pe_std", "fit_obj"))],
    second_order = res_2o[setdiff(names(res_2o), c("pe_std", "fit_obj"))]
  )

  # Save detailed parameter tables for primary and adults_only
  if (sc %in% c("primary", "adults_only")) {
    # KMO and Bartlett on polychoric correlation matrix
    num_df <- as.data.frame(lapply(raw_df[, q_names], as.numeric))
    poly_res <- polychoric(num_df)
    kmo_res <- KMO(poly_res$rho)
    bart_res <- cortest.bartlett(poly_res$rho, n = nrow(num_df))

    # Bifactor loadings + IECV + ECV + omega_h
    pe_bi <- res_bi$pe_std
    bi_load <- pe_bi[pe_bi$op == "=~", c("lhs", "rhs", "est.std", "se", "z", "pvalue")]
    g_rows <- bi_load[bi_load$lhs == "g", ]
    s_rows <- bi_load[bi_load$lhs != "g", ]
    merged_bi <- merge(
      g_rows[, c("rhs", "est.std", "se", "pvalue")],
      s_rows[, c("lhs", "rhs", "est.std", "se", "pvalue")],
      by = "rhs",
      suffixes = c("_g", "_spec")
    )
    names(merged_bi)[names(merged_bi) == "rhs"] <- "item"
    names(merged_bi)[names(merged_bi) == "lhs"] <- "subscale"
    merged_bi$item_num <- as.integer(sub("^Q", "", merged_bi$item))
    merged_bi <- merged_bi[order(merged_bi$item_num), ]
    merged_bi$communality <- merged_bi$est.std_g^2 + merged_bi$est.std_spec^2
    merged_bi$iecv <- merged_bi$est.std_g^2 / merged_bi$communality
    merged_bi <- merge(merged_bi, price_s9, by = "item")
    merged_bi <- merged_bi[order(merged_bi$item_num), ]
    write.csv(merged_bi, file.path(out_dir, paste0("cfa_bifactor_loadings_", sc, ".csv")), row.names = FALSE)

    sum_g2 <- sum(merged_bi$est.std_g^2)
    sum_s2 <- sum(merged_bi$est.std_spec^2)
    ecv <- sum_g2 / (sum_g2 + sum_s2)
    sum_g_all <- sum(merged_bi$est.std_g)^2
    sum_spec_sq_by_f <- sum(tapply(merged_bi$est.std_spec, merged_bi$subscale, function(x) sum(x)^2))
    sum_u <- sum(1 - merged_bi$communality)
    omega_h <- sum_g_all / (sum_g_all + sum_spec_sq_by_f + sum_u)
    omega_t_bi <- (sum_g_all + sum_spec_sq_by_f) / (sum_g_all + sum_spec_sq_by_f + sum_u)

    # 4-factor correlated loadings & factor correlations
    pe_4c <- res_4c$pe_std
    f4_load <- pe_4c[pe_4c$op == "=~", c("lhs", "rhs", "est.std", "se", "z", "pvalue")]
    f4_load$item_num <- as.integer(sub("^Q", "", f4_load$rhs))
    f4_load <- f4_load[order(f4_load$item_num), ]
    write.csv(f4_load, file.path(out_dir, paste0("cfa_4factor_loadings_", sc, ".csv")), row.names = FALSE)

    f4_cov <- pe_4c[pe_4c$op == "~~" & pe_4c$lhs != pe_4c$rhs & pe_4c$lhs %in% names(subscales), c("lhs", "rhs", "est.std", "se", "pvalue")]
    write.csv(f4_cov, file.path(out_dir, paste0("cfa_4factor_correlations_", sc, ".csv")), row.names = FALSE)

    # Cronbach alpha with bootstrap 95% CI + ordinal alpha + CFA omega
    cronbach_alpha <- function(mat) {
      k <- ncol(mat)
      vars <- apply(mat, 2, var)
      tot_var <- var(rowSums(mat))
      (k / (k - 1)) * (1 - sum(vars) / tot_var)
    }

    set.seed(2026)
    B <- 2000
    rel_list <- list()
    scale_defs <- c(list(Total = q_names), subscales)
    for (sname in names(scale_defs)) {
      cols <- scale_defs[[sname]]
      mat <- as.matrix(num_df[, cols])
      a_obs <- cronbach_alpha(mat)
      n_obs <- nrow(mat)
      boots <- replicate(B, {
        idx <- sample.int(n_obs, n_obs, replace = TRUE)
        cronbach_alpha(mat[idx, , drop = FALSE])
      })
      ci <- quantile(boots, c(0.025, 0.975), names = FALSE)

      # Ordinal alpha from polychoric matrix
      p_sub <- poly_res$rho[cols, cols]
      k <- length(cols)
      ord_alpha <- (k / (k - 1)) * (1 - sum(diag(p_sub)) / sum(p_sub))

      # McDonald's omega from 4-factor model (for subscales) or bifactor total
      if (sname == "Total") {
        om_cfa <- omega_t_bi
      } else {
        lam <- f4_load$est.std[f4_load$lhs == sname]
        om_cfa <- sum(lam)^2 / (sum(lam)^2 + sum(1 - lam^2))
      }

      # Subscale scores descriptives
      sc_scores <- rowSums(mat)
      qs <- quantile(sc_scores, c(0.25, 0.50, 0.75), names = FALSE)
      rel_list[[sname]] <- list(
        n_items = k,
        mean = round(mean(sc_scores), 3),
        sd = round(sd(sc_scores), 3),
        median = round(qs[2], 3),
        q25 = round(qs[1], 3),
        q75 = round(qs[3], 3),
        min = min(sc_scores),
        max = max(sc_scores),
        floor_pct = round(100 * mean(sc_scores == 0), 2),
        mean_per_item = round(mean(sc_scores) / k, 3),
        cronbach_alpha = round(a_obs, 4),
        alpha_ci95_low = round(ci[1], 4),
        alpha_ci95_high = round(ci[2], 4),
        ordinal_alpha = round(ord_alpha, 4),
        mcdonald_omega_cfa = round(om_cfa, 4)
      )
    }

    # Item-level diagnostics
    item_diag <- list()
    for (sname in names(subscales)) {
      cols <- subscales[[sname]]
      for (q in cols) {
        vals <- num_df[[q]]
        rest <- rowSums(num_df[, setdiff(cols, q), drop = FALSE])
        r_rest <- cor(vals, rest)
        a_drop <- cronbach_alpha(as.matrix(num_df[, setdiff(cols, q)]))
        item_diag[[q]] <- list(
          item = q,
          subscale = sname,
          mean = round(mean(vals), 3),
          sd = round(sd(vals), 3),
          n_0 = sum(vals == 0),
          n_1 = sum(vals == 1),
          n_2 = sum(vals == 2),
          n_3 = sum(vals == 3),
          pct_floor = round(100 * mean(vals == 0), 2),
          item_rest_r = round(r_rest, 3),
          alpha_if_dropped = round(a_drop, 4)
        )
      }
    }
    item_diag_df <- do.call(rbind, lapply(item_diag, as.data.frame))
    item_diag_df$item_num <- as.integer(sub("^Q", "", item_diag_df$item))
    item_diag_df <- item_diag_df[order(item_diag_df$item_num), ]
    write.csv(item_diag_df, file.path(out_dir, paste0("item_diagnostics_", sc, ".csv")), row.names = FALSE)

    # Subscale correlation matrix (Pearson & Spearman)
    sub_mat <- sapply(subscales, function(cols) rowSums(num_df[, cols]))
    sub_cor_pearson <- round(cor(sub_mat, method = "pearson"), 4)
    sub_cor_spearman <- round(cor(sub_mat, method = "spearman"), 4)

    scenario_results[[sc]]$adequacy <- list(
      kmo_overall = round(kmo_res$MSA, 4),
      kmo_per_item = as.list(round(kmo_res$MSAi, 4)),
      bartlett_chisq = round(bart_res$chisq, 2),
      bartlett_df = bart_res$df,
      bartlett_p = bart_res$p.value
    )
    scenario_results[[sc]]$bifactor_indices <- list(
      ecv = round(ecv, 4),
      puc = round(1 - (4 * choose(5, 2)) / choose(20, 2), 4),
      omega_h = round(omega_h, 4),
      omega_t = round(omega_t_bi, 4),
      corr_g_vs_price_s9 = round(cor(merged_bi$est.std_g, merged_bi$s9_g), 4),
      corr_spec_vs_price_s9 = round(cor(merged_bi$est.std_spec, merged_bi$s9_spec), 4)
    )
    scenario_results[[sc]]$reliability_and_scales <- rel_list
    scenario_results[[sc]]$subscale_cor_pearson <- as.data.frame(sub_cor_pearson)
    scenario_results[[sc]]$subscale_cor_spearman <- as.data.frame(sub_cor_spearman)
  }
}

write.csv(c5_comp, file.path(out_dir, "price_cohort5_validation_loadings.csv"), row.names = FALSE)

summary_out <- list(
  lavaan_version = as.character(packageVersion("lavaan")),
  psych_version = as.character(packageVersion("psych")),
  r_version = R.version.string,
  price_cohort5_validation = list(
    n = nrow(c5_ord),
    bifactor = c5_bifactor[setdiff(names(c5_bifactor), c("pe_std", "fit_obj"))],
    four_factor_correlated = c5_4corr[setdiff(names(c5_4corr), c("pe_std", "fit_obj"))],
    corr_g_vs_s9 = round(cor_g_s9, 4),
    corr_spec_vs_s9 = round(cor_s_s9, 4),
    subsamples_n423_30reps = list(
      proper_count = sum(bench_df$proper),
      total_reps = nrow(bench_df),
      cfi_robust_median = round(median(bench_df$cfi_robust, na.rm = TRUE), 4),
      cfi_robust_min = round(min(bench_df$cfi_robust, na.rm = TRUE), 4),
      cfi_robust_max = round(max(bench_df$cfi_robust, na.rm = TRUE), 4),
      tli_robust_median = round(median(bench_df$tli_robust, na.rm = TRUE), 4),
      rmsea_robust_median = round(median(bench_df$rmsea_robust, na.rm = TRUE), 4),
      srmr_median = round(median(bench_df$srmr, na.rm = TRUE), 4)
    )
  ),
  scenarios = scenario_results
)

write_json(summary_out, file.path(out_dir, "cfa_summary.json"), auto_unbox = TRUE, pretty = TRUE, na = "null")
cat("\nSaved CFA summary and tables to:", out_dir, "\n")
