#!/usr/bin/env Rscript
suppressPackageStartupMessages({
  library(jsonlite)
})

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) {
  stop("Usage: Rscript run_price_transdiagnostic.R <workdir_outside_git> <out_dir>")
}
workdir <- normalizePath(args[1], mustWork = TRUE)
out_dir <- args[2]
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

git_check <- suppressWarnings(system2("git", c("-C", workdir, "rev-parse", "--show-toplevel"), stdout = FALSE, stderr = FALSE))
if (git_check == 0) {
  stop("Workdir with individual-level CSVs must stay outside every Git checkout.")
}

subscales <- c("Brightness", "Pattern", "Strobing", "IVE")
all_groups <- c(
  "ADHD", "Autism", "Distress", "Dyslexia", "Dyspraxia",
  "Eating_Pathology", "Fear", "Fibromyalgia", "Migraine", "PPPD", "Synaesthesia"
)
powered_groups <- c("ADHD", "Autism", "Distress", "Fear", "Migraine")

phi_coef <- function(x, y) {
  if (length(unique(x)) < 2 || length(unique(y)) < 2) return(NA_real_)
  cor(as.numeric(x), as.numeric(y))
}

cohens_d_ind <- function(x1, x0) {
  n1 <- length(x1); n0 <- length(x0)
  if (n1 < 2 || n0 < 2) return(NA_real_)
  s_pool <- sqrt(((n1 - 1) * var(x1) + (n0 - 1) * var(x0)) / (n1 + n0 - 2))
  if (s_pool == 0) return(NA_real_)
  (mean(x1) - mean(x0)) / s_pool
}

# HC3 robust variance-covariance matrix in base R (no extra package dependency)
vcov_hc3 <- function(fit) {
  X <- model.matrix(fit)
  e <- residuals(fit)
  h <- hatvalues(fit)
  # Guard against leverage == 1
  h <- pmin(h, 0.9999)
  w <- (e / (1 - h))^2
  bread <- solve(crossprod(X))
  meat <- crossprod(X, X * w)
  bread %*% meat %*% bread
}

# Breusch-Pagan test (Koenker studentized version) in base R
bp_test <- function(fit) {
  X <- model.matrix(fit)
  e2 <- residuals(fit)^2
  s2 <- mean(e2)
  g <- e2 / s2 - 1
  # Regress e^2/mean(e^2) on X
  aux <- lm.fit(X, e2 / mean(e2))
  r2_aux <- 1 - sum(aux$residuals^2) / sum((e2 / mean(e2) - 1)^2)
  stat <- length(e2) * r2_aux
  df <- ncol(X) - 1
  pval <- pchisq(stat, df = df, lower.tail = FALSE)
  list(stat = unname(stat), df = df, p = unname(pval))
}

# VIF in base R
compute_vif <- function(fit) {
  X <- model.matrix(fit)[, -1, drop = FALSE]
  vifs <- numeric(ncol(X))
  names(vifs) <- colnames(X)
  for (j in seq_len(ncol(X))) {
    y_j <- X[, j]
    X_other <- cbind(1, X[, -j, drop = FALSE])
    aux <- lm.fit(X_other, y_j)
    r2 <- 1 - sum(aux$residuals^2) / sum((y_j - mean(y_j))^2)
    vifs[j] <- if (r2 >= 1) Inf else 1 / (1 - r2)
  }
  vifs
}

run_transdiagnostic_for_sample <- function(df, label) {
  # Exclude participants who declined to answer diagnosis (QS10 = "Prefiro nao responder")
  df_diag <- df[df$declined_diag == 0, , drop = FALSE]
  ctrl <- df_diag[df_diag$control_nenhum_only == 1, , drop = FALSE]

  # Control stats
  ctrl_stats <- list()
  for (sc in c(subscales, "CHYPS_Total")) {
    v <- ctrl[[sc]]
    ctrl_stats[[sc]] <- list(
      n = nrow(ctrl),
      mean = round(mean(v), 4),
      sd = round(sd(v), 4),
      median = round(median(v), 4),
      q25 = round(unname(quantile(v, 0.25)), 4),
      q75 = round(unname(quantile(v, 0.75)), 4)
    )
  }

  # Stage 1: Z-scores standardized against controls (Price Fig. 1)
  z_rows <- list()
  for (grp in all_groups) {
    sub <- df_diag[df_diag[[grp]] == 1, , drop = FALSE]
    n_g <- nrow(sub)
    if (n_g == 0) next
    for (sc in c(subscales, "CHYPS_Total")) {
      m_c <- mean(ctrl[[sc]])
      sd_c <- sd(ctrl[[sc]])
      z_vals <- (sub[[sc]] - m_c) / sd_c
      z_mean <- mean(z_vals)
      z_sd <- sd(z_vals)
      z_se <- if (n_g > 1) z_sd / sqrt(n_g) else NA_real_
      t_crit <- if (n_g > 1) qt(0.975, df = n_g - 1) else NA_real_
      wt <- if (n_g >= 2) tryCatch(t.test(sub[[sc]], ctrl[[sc]], var.equal = FALSE), error = function(e) NULL) else NULL
      mw <- if (n_g >= 2) tryCatch(wilcox.test(sub[[sc]], ctrl[[sc]]), error = function(e) NULL) else NULL
      d_val <- cohens_d_ind(sub[[sc]], ctrl[[sc]])
      z_rows[[length(z_rows) + 1]] <- data.frame(
        group = grp,
        n = n_g,
        powered_n23 = (n_g >= 23),
        subscale = sc,
        raw_mean = round(mean(sub[[sc]]), 4),
        raw_sd = round(sd(sub[[sc]]), 4),
        raw_median = round(median(sub[[sc]]), 4),
        z_mean = round(z_mean, 4),
        z_sd = round(z_sd, 4),
        z_se = round(z_se, 4),
        z_ci95_low = round(z_mean - t_crit * z_se, 4),
        z_ci95_high = round(z_mean + t_crit * z_se, 4),
        cohens_d_vs_ctrl = round(d_val, 4),
        welch_t = if (!is.null(wt)) round(unname(wt$statistic), 4) else NA_real_,
        welch_df = if (!is.null(wt)) round(unname(wt$parameter), 2) else NA_real_,
        welch_p = if (!is.null(wt)) unname(wt$p.value) else NA_real_,
        mann_whitney_p = if (!is.null(mw)) unname(mw$p.value) else NA_real_,
        stringsAsFactors = FALSE
      )
    }
  }
  z_df <- do.call(rbind, z_rows)
  # Holm correction across powered group x 4 subscale tests
  idx_pow <- which(z_df$powered_n23 & z_df$subscale %in% subscales)
  z_df$welch_p_holm_powered <- NA_real_
  z_df$welch_p_holm_powered[idx_pow] <- p.adjust(z_df$welch_p[idx_pow], method = "holm")

  # Comorbidity Phi Matrix (Price Fig. 2)
  obs_groups <- all_groups[sapply(all_groups, function(g) sum(df_diag[[g]]) >= 3)]
  phi_mat <- matrix(NA_real_, nrow = length(obs_groups), ncol = length(obs_groups),
                    dimnames = list(obs_groups, obs_groups))
  phi_p <- phi_mat
  for (i in seq_along(obs_groups)) {
    for (j in seq_along(obs_groups)) {
      g1 <- obs_groups[i]; g2 <- obs_groups[j]
      if (i == j) {
        phi_mat[i, j] <- 1
        phi_p[i, j] <- 0
      } else {
        ct <- cor.test(df_diag[[g1]], df_diag[[g2]])
        phi_mat[i, j] <- round(unname(ct$estimate), 4)
        phi_p[i, j] <- ct$p.value
      }
    }
  }

  # Raw diagnoses Phi Matrix before HiTOP collapsing (Price Fig. S1)
  raw_cols <- grep("^raw_", names(df_diag), value = TRUE)
  raw_obs <- raw_cols[sapply(raw_cols, function(rc) sum(df_diag[[rc]]) >= 3)]
  raw_phi <- matrix(NA_real_, nrow = length(raw_obs), ncol = length(raw_obs),
                    dimnames = list(sub("^raw_", "", raw_obs), sub("^raw_", "", raw_obs)))
  for (i in seq_along(raw_obs)) {
    for (j in seq_along(raw_obs)) {
      raw_phi[i, j] <- if (i == j) 1 else round(phi_coef(df_diag[[raw_obs[i]]], df_diag[[raw_obs[j]]]), 4)
    }
  }

  # Stage 2: Multiple regressions controlling for comorbidities and Age (Price Table 1)
  run_reg_suite <- function(preds, model_name) {
    fml_str <- paste(preds, collapse = " + ")
    reg_tables <- list()
    model_stats <- list()
    for (sc in subscales) {
      fml <- as.formula(paste(sc, "~", fml_str))
      fit <- lm(fml, data = df_diag)
      sm <- summary(fit)
      fstat <- sm$fstatistic
      overall_p <- pf(fstat[1], fstat[2], fstat[3], lower.tail = FALSE)
      bp <- bp_test(fit)
      sw <- if (length(residuals(fit)) <= 5000) shapiro.test(residuals(fit)) else list(statistic = NA, p.value = NA)
      vifs <- compute_vif(fit)

      # HC3 robust SEs
      V_hc3 <- vcov_hc3(fit)
      se_hc3 <- sqrt(diag(V_hc3))
      coefs <- coef(sm)
      t_hc3 <- coefs[, "Estimate"] / se_hc3
      p_hc3 <- 2 * pt(abs(t_hc3), df = fit$df.residual, lower.tail = FALSE)

      # Standardized betas (for continuous/binary predictors on standardized Y)
      sd_y <- sd(df_diag[[sc]])
      beta_std <- sapply(rownames(coefs), function(nm) {
        if (nm == "(Intercept)") return(NA_real_)
        coefs[nm, "Estimate"] * sd(df_diag[[nm]]) / sd_y
      })

      tbl <- data.frame(
        model = model_name,
        subscale = sc,
        term = rownames(coefs),
        estimate = round(coefs[, "Estimate"], 4),
        se = round(coefs[, "Std. Error"], 4),
        t_value = round(coefs[, "t value"], 4),
        p_value = coefs[, "Pr(>|t|)"],
        se_hc3 = round(se_hc3, 4),
        t_hc3 = round(unname(t_hc3), 4),
        p_hc3 = unname(p_hc3),
        std_beta = round(unname(beta_std), 4),
        vif = round(c(NA_real_, vifs[rownames(coefs)[-1]]), 3),
        stringsAsFactors = FALSE
      )
      reg_tables[[sc]] <- tbl
      model_stats[[sc]] <- list(
        n = nrow(df_diag),
        f_stat = round(unname(fstat[1]), 3),
        df1 = unname(fstat[2]),
        df2 = unname(fstat[3]),
        p_value = unname(overall_p),
        r2 = round(sm$r.squared, 4),
        adj_r2 = round(sm$adj.r.squared, 4),
        shapiro_w = round(unname(sw$statistic), 4),
        shapiro_p = unname(sw$p.value),
        bp_stat = round(bp$stat, 4),
        bp_df = bp$df,
        bp_p = bp$p,
        max_vif = round(max(vifs), 3)
      )
    }
    list(table = do.call(rbind, reg_tables), model_stats = model_stats)
  }

  # Primary regression: 5 powered Price groups + age_exact
  reg_powered <- run_reg_suite(c(powered_groups, "age_exact"), "powered_5groups_plus_age")

  # Full observed Price groups (n >= 3) + age_exact
  obs_preds <- all_groups[sapply(all_groups, function(g) sum(df_diag[[g]]) >= 3)]
  reg_all_obs <- run_reg_suite(c(obs_preds, "age_exact"), "all_observed_ge3_plus_age")

  # Sensitivity: powered 5 groups + age_exact + sex_female (complete sex cases)
  df_sex <- df_diag[!is.na(df_diag$sex_female), , drop = FALSE]
  reg_sex <- {
    preds <- c(powered_groups, "age_exact", "sex_female")
    fml_str <- paste(preds, collapse = " + ")
    tabs <- list()
    mstats <- list()
    for (sc in subscales) {
      fit <- lm(as.formula(paste(sc, "~", fml_str)), data = df_sex)
      sm <- summary(fit)
      coefs <- coef(sm)
      V_hc3 <- vcov_hc3(fit)
      se_hc3 <- sqrt(diag(V_hc3))
      t_hc3 <- coefs[, "Estimate"] / se_hc3
      p_hc3 <- 2 * pt(abs(t_hc3), df = fit$df.residual, lower.tail = FALSE)
      tabs[[sc]] <- data.frame(
        model = "powered_5groups_plus_age_sex",
        subscale = sc,
        term = rownames(coefs),
        estimate = round(coefs[, "Estimate"], 4),
        se = round(coefs[, "Std. Error"], 4),
        p_value = coefs[, "Pr(>|t|)"],
        se_hc3 = round(se_hc3, 4),
        p_hc3 = unname(p_hc3),
        stringsAsFactors = FALSE
      )
      fstat <- sm$fstatistic
      mstats[[sc]] <- list(
        n = nrow(df_sex),
        f_stat = round(unname(fstat[1]), 3),
        df1 = unname(fstat[2]),
        df2 = unname(fstat[3]),
        r2 = round(sm$r.squared, 4),
        adj_r2 = round(sm$adj.r.squared, 4),
        p_value = pf(fstat[1], fstat[2], fstat[3], lower.tail = FALSE)
      )
    }
    list(table = do.call(rbind, tabs), model_stats = mstats)
  }

  write.csv(z_df, file.path(out_dir, paste0("zscores_", label, ".csv")), row.names = FALSE)
  write.csv(as.data.frame(phi_mat), file.path(out_dir, paste0("comorbidity_phi_hitop_", label, ".csv")))
  write.csv(as.data.frame(raw_phi), file.path(out_dir, paste0("comorbidity_phi_raw_", label, ".csv")))
  write.csv(reg_powered$table, file.path(out_dir, paste0("regression_powered_", label, ".csv")), row.names = FALSE)
  write.csv(reg_all_obs$table, file.path(out_dir, paste0("regression_all_obs_", label, ".csv")), row.names = FALSE)
  write.csv(reg_sex$table, file.path(out_dir, paste0("regression_with_sex_", label, ".csv")), row.names = FALSE)

  list(
    n_total = nrow(df),
    n_declined_diag = sum(df$declined_diag == 1),
    n_diag_complete = nrow(df_diag),
    n_controls_nenhum_only = nrow(ctrl),
    control_stats = ctrl_stats,
    group_counts = as.list(sapply(all_groups, function(g) sum(df_diag[[g]]))),
    regression_powered_stats = reg_powered$model_stats,
    regression_all_obs_stats = reg_all_obs$model_stats,
    regression_with_sex_stats = reg_sex$model_stats
  )
}

df_primary <- read.csv(file.path(workdir, "sample_primary.csv"), stringsAsFactors = FALSE)
df_adults <- read.csv(file.path(workdir, "sample_adults_only.csv"), stringsAsFactors = FALSE)

res_primary <- run_transdiagnostic_for_sample(df_primary, "primary")
res_adults <- run_transdiagnostic_for_sample(df_adults, "adults_only")

summary_trans <- list(
  primary = res_primary,
  adults_only = res_adults
)
write_json(summary_trans, file.path(out_dir, "transdiagnostic_summary.json"), auto_unbox = TRUE, pretty = TRUE, na = "null")
cat("Saved Price transdiagnostic replication results to:", out_dir, "\n")
