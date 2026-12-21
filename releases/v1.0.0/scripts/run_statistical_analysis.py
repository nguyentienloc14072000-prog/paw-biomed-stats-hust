"""Run comprehensive 2-tier statistical analysis (with censored Tobit/Log-Rank, study-level OLS + LOSO, and 100% Vietnamese decimal-comma 300-DPI figures)."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parent.parent
MASTER_CSV = ROOT / "data" / "processed" / "paw_master_dataset.csv"
STUDY_CSV = ROOT / "data" / "processed" / "paw_study_level.csv"
OUT_DIR = ROOT / "output"
FIG_DIR = OUT_DIR / "figures"
STATS_JSON = OUT_DIR / "stats_results.json"
STATS_MD = OUT_DIR / "stats_summary.md"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
})


def vn(val: float, dec: int = 2) -> str:
    """Format number with Vietnamese decimal comma."""
    return f"{val:.{dec}f}".replace(".", ",")


def vn_tick(x: float, _pos: Any = None) -> str:
    """Axis tick formatter replacing decimal point with comma."""
    if abs(x) < 1e-12:
        return "0"
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


VN_FMT = FuncFormatter(vn_tick)


def desc_stats(arr: np.ndarray) -> dict[str, Any]:
    """Compute descriptive stats and Shapiro-Wilk normality test."""
    x = np.asarray(arr, dtype=float)
    x = x[~np.isnan(x)]
    n = len(x)
    q1, med, q3 = np.percentile(x, [25, 50, 75]) if n > 0 else (np.nan, np.nan, np.nan)
    sw_w, sw_p = stats.shapiro(x) if 3 <= n <= 5000 else (np.nan, np.nan)
    return {
        "n": int(n),
        "mean": float(np.mean(x)),
        "sd": float(np.std(x, ddof=1)) if n > 1 else 0.0,
        "median": float(med),
        "iqr": float(q3 - q1),
        "q1": float(q1),
        "q3": float(q3),
        "min": float(np.min(x)),
        "max": float(np.max(x)),
        "shapiro_W": float(sw_w) if not np.isnan(sw_w) else None,
        "shapiro_p": float(sw_p) if not np.isnan(sw_p) else None,
    }


def two_group_compare(g1: np.ndarray, g2: np.ndarray, label1: str, label2: str) -> dict[str, Any]:
    """Run Welch t-test, Mann-Whitney U, Levene, Cohen's d, and rank-biserial r."""
    x1 = np.asarray(g1, dtype=float)
    x2 = np.asarray(g2, dtype=float)
    t_stat, t_p = stats.ttest_ind(x1, x2, equal_var=False)
    u_stat, u_p = stats.mannwhitneyu(x1, x2, alternative="two-sided")
    lev_f, lev_p = stats.levene(x1, x2)
    n1, n2 = len(x1), len(x2)
    s_pool = math.sqrt(((n1 - 1) * np.var(x1, ddof=1) + (n2 - 1) * np.var(x2, ddof=1)) / (n1 + n2 - 2))
    cohen_d = (np.mean(x1) - np.mean(x2)) / s_pool if s_pool > 0 else 0.0
    u1_dir = (2.0 * u_stat) / (n1 * n2) - 1.0
    return {
        "group1": label1,
        "group2": label2,
        "desc1": desc_stats(x1),
        "desc2": desc_stats(x2),
        "levene_F": float(lev_f),
        "levene_p": float(lev_p),
        "welch_t": float(t_stat),
        "welch_p": float(t_p),
        "cohen_d": float(cohen_d),
        "mann_whitney_U": float(u_stat),
        "mann_whitney_p": float(u_p),
        "rank_biserial_r": float(u1_dir),
    }


def paired_compare(a: np.ndarray, b: np.ndarray, label_a: str, label_b: str) -> dict[str, Any]:
    """Run paired t-test, Wilcoxon signed-rank, and Cohen's dz."""
    diff = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    t_stat, t_p = stats.ttest_rel(a, b)
    w_stat, w_p = stats.wilcoxon(diff, zero_method="wilcox", alternative="two-sided")
    dz = float(np.mean(diff) / np.std(diff, ddof=1)) if np.std(diff, ddof=1) > 0 else 0.0
    sw_w, sw_p = stats.shapiro(diff) if len(diff) >= 3 else (np.nan, np.nan)
    return {
        "pair": f"{label_a} - {label_b}",
        "k_pairs": int(len(diff)),
        "mean_a": float(np.mean(a)),
        "mean_b": float(np.mean(b)),
        "mean_diff": float(np.mean(diff)),
        "sd_diff": float(np.std(diff, ddof=1)),
        "median_diff": float(np.median(diff)),
        "diff_shapiro_p": float(sw_p),
        "paired_t": float(t_stat),
        "paired_p": float(t_p),
        "cohen_dz": float(dz),
        "wilcoxon_W": float(w_stat),
        "wilcoxon_p": float(w_p),
    }


def holm_bonferroni(pvals: list[float]) -> list[float]:
    """Compute Holm-Bonferroni adjusted p-values."""
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pvals[idx] * (m - rank))
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj.tolist()


def summary_anova_welch(means: list[float], sds: list[float], ns: list[int], names: list[str]) -> dict[str, Any]:
    """Compute classical One-Way ANOVA & pairwise Holm-Welch tests using exact upper-tail sf."""
    k = len(means)
    N = sum(ns)
    grand_mean = sum(n * m for n, m in zip(ns, means)) / N
    ss_between = sum(n * (m - grand_mean) ** 2 for n, m in zip(ns, means))
    ss_within = sum((n - 1) * (s ** 2) for n, s in zip(ns, sds))
    df_b = k - 1
    df_w = N - k
    ms_b = ss_between / df_b
    ms_w = ss_within / df_w
    f_stat = ms_b / ms_w
    p_val = float(stats.f.sf(f_stat, df_b, df_w))
    eta_sq = ss_between / (ss_between + ss_within)

    pairs = []
    raw_ps = []
    for i in range(k):
        for j in range(i + 1, k):
            se2 = (sds[i] ** 2) / ns[i] + (sds[j] ** 2) / ns[j]
            t_ij = (means[i] - means[j]) / math.sqrt(se2)
            df_ij = (se2 ** 2) / (
                ((sds[i] ** 2) / ns[i]) ** 2 / (ns[i] - 1) + ((sds[j] ** 2) / ns[j]) ** 2 / (ns[j] - 1)
            )
            p_ij = float(2.0 * stats.t.sf(abs(t_ij), df_ij))
            pairs.append({
                "g1": names[i], "g2": names[j],
                "diff": float(means[i] - means[j]),
                "welch_t": float(t_ij), "df": float(df_ij), "p_raw": p_ij,
            })
            raw_ps.append(p_ij)
    adj_ps = holm_bonferroni(raw_ps)
    for row, ap in zip(pairs, adj_ps):
        row["p_holm"] = float(ap)

    return {
        "k_groups": k, "N_total": N, "df_between": df_b, "df_within": df_w,
        "F": float(f_stat), "p": p_val, "eta_sq": float(eta_sq),
        "pairwise_welch_holm": pairs,
    }


def ols_full(y: np.ndarray, X_df: pd.DataFrame, cluster_ids: np.ndarray | None = None) -> dict[str, Any]:
    """Fit OLS with rank check, VIF, Breusch-Pagan, Shapiro-Wilk residuals, HC3 SE, and optional Clustered SE."""
    n = len(y)
    cols = list(X_df.columns)
    X_raw = X_df.to_numpy(dtype=float)
    X = np.column_stack([np.ones(n), X_raw])
    col_names = ["Intercept"] + cols
    rank = int(np.linalg.matrix_rank(X))
    p = X.shape[1]
    df_resid = n - rank

    if rank < p or df_resid <= 1:
        return {"error": "Rank deficient or insufficient df", "n": n, "p": p, "rank": rank, "df_resid": df_resid}

    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    y_hat = X @ beta
    resid = y - y_hat

    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / df_resid
    rmse = math.sqrt(ss_res / df_resid)
    s2 = ss_res / df_resid

    ss_reg = ss_tot - ss_res
    ms_reg = ss_reg / (rank - 1)
    f_stat = ms_reg / s2 if s2 > 0 else np.nan
    f_p = float(stats.f.sf(f_stat, rank - 1, df_resid)) if not np.isnan(f_stat) else np.nan

    se_ols = np.sqrt(np.diag(s2 * XtX_inv))
    t_ols = beta / se_ols
    p_ols = 2.0 * stats.t.sf(np.abs(t_ols), df_resid)

    h = np.sum((X @ XtX_inv) * X, axis=1)
    w_hc3 = (resid / np.maximum(1.0 - h, 1e-6)) ** 2
    cov_hc3 = XtX_inv @ (X.T @ (X * w_hc3[:, None])) @ XtX_inv
    se_hc3 = np.sqrt(np.diag(cov_hc3))
    t_hc3 = beta / se_hc3
    p_hc3 = 2.0 * stats.t.sf(np.abs(t_hc3), df_resid)

    se_cl = p_cl = n_clusters = None
    if cluster_ids is not None:
        uniq = np.unique(cluster_ids)
        G = len(uniq)
        n_clusters = int(G)
        meat_cl = np.zeros((p, p))
        for g in uniq:
            mask = (cluster_ids == g)
            sg = X[mask].T @ resid[mask]
            meat_cl += np.outer(sg, sg)
        scale = (G / max(G - 1, 1)) * ((n - 1) / df_resid)
        cov_cl = scale * (XtX_inv @ meat_cl @ XtX_inv)
        se_cl = np.sqrt(np.diag(cov_cl))
        t_cl = beta / se_cl
        p_cl = 2.0 * stats.t.sf(np.abs(t_cl), max(G - 1, 1))

    vifs: dict[str, float] = {}
    if len(cols) == 1:
        vifs[cols[0]] = 1.0
    else:
        for idx, c in enumerate(cols):
            yj = X_raw[:, idx]
            Xo = np.column_stack([np.ones(n), np.delete(X_raw, idx, axis=1)])
            bj = np.linalg.lstsq(Xo, yj, rcond=None)[0]
            rj2 = 1.0 - np.sum((yj - Xo @ bj) ** 2) / np.sum((yj - np.mean(yj)) ** 2)
            vifs[c] = float(1.0 / max(1.0 - rj2, 1e-9))

    r2_sq = resid ** 2
    b_bp = np.linalg.lstsq(X, r2_sq, rcond=None)[0]
    r2_bp = 1.0 - np.sum((r2_sq - X @ b_bp) ** 2) / np.sum((r2_sq - np.mean(r2_sq)) ** 2)
    bp_lm = n * r2_bp
    bp_p = float(stats.chi2.sf(bp_lm, rank - 1))

    sw_w, sw_p = stats.shapiro(resid) if n >= 3 else (np.nan, np.nan)
    cooks_d = (resid ** 2 / (p * s2)) * (h / np.maximum((1.0 - h) ** 2, 1e-8))

    coefs = []
    for i, name in enumerate(col_names):
        entry = {
            "term": name,
            "beta": float(beta[i]),
            "se_ols": float(se_ols[i]),
            "t_ols": float(t_ols[i]),
            "p_ols": float(p_ols[i]),
            "se_hc3": float(se_hc3[i]),
            "p_hc3": float(p_hc3[i]),
            "vif": float(vifs[name]) if name in vifs else None,
        }
        if se_cl is not None:
            entry["se_cluster"] = float(se_cl[i])
            entry["p_cluster_df_G_1"] = float(p_cl[i])
        coefs.append(entry)

    return {
        "n": int(n),
        "rank": rank,
        "df_resid": int(df_resid),
        "n_clusters": n_clusters,
        "R2": float(r2),
        "adj_R2": float(adj_r2),
        "RMSE": float(rmse),
        "F": float(f_stat),
        "F_p": float(f_p),
        "bp_LM": float(bp_lm),
        "bp_p": float(bp_p),
        "resid_shapiro_W": float(sw_w),
        "resid_shapiro_p": float(sw_p),
        "max_leverage": float(np.max(h)),
        "max_cooks_d": float(np.max(cooks_d)),
        "coefficients": coefs,
    }


def censored_logrank_peto(values: np.ndarray, delta: np.ndarray, group_is_1: np.ndarray) -> dict[str, Any]:
    """Compute Kaplan-Meier exceedance curves, Log-Rank test, and Peto-Prentice Wilcoxon test for right-censored data."""
    y = np.asarray(values, dtype=float)
    d = np.asarray(delta, dtype=int)  # 1 = exact/uncensored, 0 = right-censored
    g = np.asarray(group_is_1, dtype=int)  # 1 = Planktonic_or_Insitu, 0 = Solid_Food_Offsite

    event_times = np.sort(np.unique(y[d == 1]))
    o_minus_e = 0.0
    var_lr = 0.0
    for tj in event_times:
        at_risk = y >= tj
        events = (y == tj) & (d == 1)
        y1 = float(np.sum(at_risk & (g == 1)))
        y0 = float(np.sum(at_risk & (g == 0)))
        yt = y1 + y0
        d1 = float(np.sum(events & (g == 1)))
        dt = float(np.sum(events))
        if yt <= 1.0:
            continue
        e1 = dt * (y1 / yt)
        vj = (y1 * y0 * dt * (yt - dt)) / ((yt ** 2) * (yt - 1.0))
        o_minus_e += (d1 - e1)
        var_lr += vj

    lr_chi2 = (o_minus_e ** 2) / var_lr if var_lr > 0 else 0.0
    lr_p = float(stats.chi2.sf(lr_chi2, 1))

    # Peto-Prentice generalized Wilcoxon test via modified survival S_tilde(t)
    # Build Prentice S_tilde at each distinct event time
    s_at_event: dict[float, float] = {}
    s_curr = 1.0
    for tj in event_times:
        yt = float(np.sum(y >= tj))
        dt = float(np.sum((y == tj) & (d == 1)))
        s_curr = s_curr * (yt / (yt + dt))
        s_at_event[float(tj)] = s_curr

    scores = np.zeros(len(y), dtype=float)
    for idx, (yi, di) in enumerate(zip(y, d)):
        if di == 1:
            si = s_at_event[float(yi)]
            scores[idx] = 2.0 * si - 1.0
        else:
            # Latest event time <= yi
            le_times = [t for t in event_times if t <= yi]
            si = s_at_event[float(le_times[-1])] if le_times else 1.0
            scores[idx] = si - 1.0
    scores = scores - np.mean(scores)
    n_tot = len(y)
    n1 = int(np.sum(g == 1))
    n0 = n_tot - n1
    stat_pp = float(np.sum(scores[g == 1]))
    var_pp = (n1 * n0 / (n_tot * (n_tot - 1))) * float(np.sum(scores ** 2))
    pp_chi2 = (stat_pp ** 2) / var_pp if var_pp > 0 else 0.0
    pp_p = float(stats.chi2.sf(pp_chi2, 1))

    def km_curve(mask: np.ndarray) -> dict[str, list[float]]:
        ys, ds = y[mask], d[mask]
        ev_ts = np.sort(np.unique(ys[ds == 1]))
        x0 = min(0.0, float(np.min(y)) - 0.15)
        tx = [x0]
        sx = [1.0]
        s_val = 1.0
        for t in ev_ts:
            nr = float(np.sum(ys >= t))
            nd = float(np.sum((ys == t) & (ds == 1)))
            tx.append(float(t))
            sx.append(float(s_val))
            s_val *= (1.0 - nd / nr)
            tx.append(float(t))
            sx.append(float(s_val))
        cens_x = [float(v) for v in ys[ds == 0]]
        cens_s = []
        for cv in cens_x:
            passed = [sx[i] for i in range(len(tx)) if tx[i] <= cv]
            cens_s.append(passed[-1] if passed else 1.0)
        return {"t": tx, "S": sx, "cens_t": cens_x, "cens_S": cens_s}

    return {
        "n_total": int(n_tot),
        "n_censored": int(np.sum(d == 0)),
        "logrank_chi2": float(lr_chi2),
        "logrank_p": lr_p,
        "peto_prentice_chi2": float(pp_chi2),
        "peto_prentice_p": pp_p,
        "km_group1": km_curve(g == 1),
        "km_group0": km_curve(g == 0),
    }


def tobit_right_censored(y: np.ndarray, X_df: pd.DataFrame, delta: np.ndarray) -> dict[str, Any]:
    """Fit exact Gaussian Right-Censored Tobit MLE with numeric Hessian SE and LR test."""
    yv = np.asarray(y, dtype=float)
    dv = np.asarray(delta, dtype=int)
    cols = list(X_df.columns)
    X = np.column_stack([np.ones(len(yv)), X_df.to_numpy(dtype=float)])
    col_names = ["Intercept"] + cols
    n, k = X.shape
    rank = int(np.linalg.matrix_rank(X))
    if rank < k:
        return {"error": "Rank deficient Tobit design", "n": n, "k": k, "rank": rank}

    def fit_sub(X_mat: np.ndarray) -> tuple[np.ndarray, float, np.ndarray]:
        b0 = np.linalg.lstsq(X_mat, yv, rcond=None)[0]
        s0 = max(float(np.std(yv - X_mat @ b0, ddof=X_mat.shape[1])), 0.2)
        theta0 = np.append(b0, math.log(s0))

        def nll(theta: np.ndarray) -> float:
            b = theta[:-1]
            log_sig = float(np.clip(theta[-1], -6.0, 6.0))
            sig = math.exp(log_sig)
            z = (yv - X_mat @ b) / sig
            ll = 0.0
            if np.any(dv == 1):
                ll += float(np.sum(stats.norm.logpdf(z[dv == 1]) - log_sig))
            if np.any(dv == 0):
                ll += float(np.sum(stats.norm.logsf(z[dv == 0])))
            return -ll

        res_opt = optimize.minimize(nll, theta0, method="BFGS", options={"gtol": 1e-7, "maxiter": 2000})
        if not res_opt.success:
            res_p = optimize.minimize(nll, theta0, method="Powell", options={"maxiter": 5000})
            res_opt = optimize.minimize(nll, res_p.x, method="BFGS", options={"gtol": 1e-7, "maxiter": 2000})
        return res_opt.x, -float(res_opt.fun), res_opt.hess_inv

    theta_hat, ll_full, _ = fit_sub(X)
    _, ll_null, _ = fit_sub(np.ones((n, 1)))
    lr_chi2 = max(0.0, 2.0 * (ll_full - ll_null))
    lr_p = float(stats.chi2.sf(lr_chi2, k - 1))

    # Central finite-difference Hessian of NLL at theta_hat
    def nll_full(theta: np.ndarray) -> float:
        b = theta[:-1]
        log_sig = float(np.clip(theta[-1], -6.0, 6.0))
        sig = math.exp(log_sig)
        z = (yv - X @ b) / sig
        ll = 0.0
        if np.any(dv == 1):
            ll += float(np.sum(stats.norm.logpdf(z[dv == 1]) - log_sig))
        if np.any(dv == 0):
            ll += float(np.sum(stats.norm.logsf(z[dv == 0])))
        return -ll

    m = len(theta_hat)
    hess = np.zeros((m, m))
    eps = 1e-4
    f0 = nll_full(theta_hat)
    for i in range(m):
        for j in range(i, m):
            ei = np.zeros(m); ei[i] = eps
            ej = np.zeros(m); ej[j] = eps
            if i == j:
                val = (nll_full(theta_hat + ei) - 2.0 * f0 + nll_full(theta_hat - ei)) / (eps ** 2)
            else:
                val = (
                    nll_full(theta_hat + ei + ej)
                    - nll_full(theta_hat + ei - ej)
                    - nll_full(theta_hat - ei + ej)
                    + nll_full(theta_hat - ei - ej)
                ) / (4.0 * eps ** 2)
            hess[i, j] = hess[j, i] = val

    eigs = np.linalg.eigvalsh(hess)
    cov = np.linalg.inv(hess) if np.min(eigs) > 1e-8 else np.linalg.pinv(hess)
    ses = np.sqrt(np.maximum(np.diag(cov), 1e-12))

    beta_hat = theta_hat[:-1]
    sigma_hat = math.exp(float(theta_hat[-1]))
    coefs = []
    for idx, nm in enumerate(col_names):
        b_i = float(beta_hat[idx])
        se_i = float(ses[idx])
        z_i = b_i / se_i
        p_i = float(2.0 * stats.norm.sf(abs(z_i)))
        coefs.append({"term": nm, "beta": b_i, "se": se_i, "wald_z": z_i, "p": p_i})

    return {
        "n": int(n),
        "n_censored": int(np.sum(dv == 0)),
        "sigma": float(sigma_hat),
        "loglik_full": float(ll_full),
        "loglik_null": float(ll_null),
        "lr_chi2": float(lr_chi2),
        "lr_df": int(k - 1),
        "lr_p": lr_p,
        "hessian_min_eig": float(np.min(eigs)),
        "coefficients": coefs,
    }


def table_2x2_stats(table: np.ndarray, row_labels: list[str], col_labels: list[str]) -> dict[str, Any]:
    """Run Fisher's Exact Test, Pearson Chi-square, expected counts, Cramér's V, and Odds Ratio."""
    chi2, p_chi, _, exp = stats.chi2_contingency(table, correction=False)
    odds_r, p_fisher = stats.fisher_exact(table)
    n_tot = int(np.sum(table))
    cramers_v = math.sqrt(chi2 / n_tot) if n_tot > 0 else 0.0
    min_exp = float(np.min(exp))
    pct_exp_ge5 = float(np.mean(exp >= 5.0) * 100.0)
    return {
        "row_labels": row_labels,
        "col_labels": col_labels,
        "observed": table.tolist(),
        "expected": np.round(exp, 2).tolist(),
        "n_total": n_tot,
        "min_expected": min_exp,
        "pct_cells_exp_ge5": pct_exp_ge5,
        "chi2_uncorrected": float(chi2),
        "chi2_p": float(p_chi),
        "fisher_p": float(p_fisher),
        "odds_ratio": float(odds_r) if not np.isinf(odds_r) else "Inf",
        "cramers_v": float(cramers_v),
        "recommended_test": "Fisher_Exact" if (n_tot < 20 or min_exp < 5.0) else "Pearson_Chi2",
    }


def fmt_p_vn(pval: float) -> str:
    """Format p-value with Vietnamese comma cleanly."""
    if pval < 0.0001:
        return "< 0,0001"
    return vn(pval, 4)


def make_figures(df: pd.DataFrame, sdf: pd.DataFrame, res: dict[str, Any]) -> None:
    """Generate 7 crisp 300-DPI figures using 100% Vietnamese decimal commas."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # --- Fig 1: Study-level Overview (N=22) ---
    fig, ax = plt.subplots(figsize=(8.6, 6.2))
    s_plot = sdf.sort_values("primary_log_reduction", ascending=True).reset_index(drop=True)
    colors = [
        "#1f4e78" if m == "Planktonic_suspension" else ("#2e7d32" if m == "Food_eggshell_insitu" else "#c0504d")
        for m in s_plot["matrix_stratum"]
    ]
    y_pos = np.arange(len(s_plot))
    ax.barh(y_pos, s_plot["primary_log_reduction"], color=colors, edgecolor="#222222", linewidth=0.5, height=0.68)
    ax.axvline(3.0, color="#333333", linestyle="--", linewidth=1.1, label="Ngưỡng ≥ 3,0 log10 (99,9%)")
    labels = [
        f"{r['study_id']}{'*' if r['is_preprint'] else ''} ({('≥' if r['study_id'] == 'P15' else '>') if r['censor_flag']=='right_censored' else ('≈' if r['censor_flag']=='approx' else '')}{vn(r['primary_log_reduction'], 2)})"
        for _, r in s_plot.iterrows()
    ]
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.xaxis.set_major_formatter(VN_FMT)
    ax.set_xlabel("Mức giảm mật độ vi sinh chính (log10 CFU)")
    ax.set_title("Hiệu quả khử nhiễm PAW đơn thuần ở 22 nghiên cứu độc lập (mở rộng thực phẩm rắn)")
    legend_handles = [
        Patch(facecolor="#1f4e78", edgecolor="#222222", label="Huyền phù lỏng (Off-site, n=9)"),
        Patch(facecolor="#2e7d32", edgecolor="#222222", label="Vỏ trứng tại chỗ (On-site, n=2)"),
        Patch(facecolor="#c0504d", edgecolor="#222222", label="Thực phẩm rắn (Off-site, n=11)"),
    ]
    ax.legend(handles=legend_handles, loc="lower right", frameon=True)
    ax.set_xlim(-0.35, 6.8)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig1_study_overview.png", dpi=300)
    plt.close()

    # --- Fig 2: Two-Group Comparisons (Primary Uncensored N=20 & P02 Paired) ---
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.3))
    sdf_prim = sdf[sdf["censor_flag"] != "right_censored"]
    g_pi = sdf_prim[sdf_prim["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_sf = sdf_prim[sdf_prim["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()
    bp = axes[0].boxplot([g_pi, g_sf], tick_labels=["Huyền phù /\nTại chỗ (n=9)", "Thực phẩm rắn\noff-site (n=11)"],
                         widths=0.45, patch_artist=True)
    for patch, c in zip(bp["boxes"], ["#d9e2ec", "#f4cccc"]):
        patch.set_facecolor(c)
    for m_x, vals in [(1, g_pi), (2, g_sf)]:
        jitter = np.linspace(-0.10, 0.10, len(vals))
        axes[0].scatter(np.full_like(vals, m_x) + jitter, vals, color="#111111", s=24, zorder=4)
    mw_p = res["two_group"]["study_level_primary_uncensored_20"]["mann_whitney_p"]
    wt_p = res["two_group"]["study_level_primary_uncensored_20"]["welch_p"]
    axes[0].yaxis.set_major_formatter(VN_FMT)
    axes[0].set_ylabel("Mức giảm (log10 CFU)")
    axes[0].set_title(f"A. Cấp nghiên cứu không bị chặn (N=20)\nWelch p = {vn(wt_p, 4)} | MW p = {vn(mw_p, 4)}")

    p02 = df[df["study_id"] == "P02"].copy()
    p02["block_id"] = p02["obs_id"].str.replace("_EC_", "_").str.replace("_SA_", "_")
    piv = p02.pivot(index="block_id", columns="organism_group", values="log_reduction")
    ec = piv["Gram_negative"].to_numpy()
    sa = piv["Gram_positive"].to_numpy()
    for e_v, s_v in zip(ec, sa):
        axes[1].plot([1, 2], [e_v, s_v], color="#888888", linewidth=0.9, alpha=0.7)
    axes[1].scatter(np.ones(len(ec)), ec, color="#1f4e78", s=28)
    axes[1].scatter(np.full(len(sa), 2), sa, color="#c0504d", s=28)
    axes[1].set_xticks([1, 2])
    axes[1].set_xticklabels(["E. coli\n(Gram âm, k=18)", "S. aureus\n(Gram dương, k=18)"])
    axes[1].yaxis.set_major_formatter(VN_FMT)
    axes[1].set_ylabel("Mức giảm (log10 CFU/mL)")
    wp_p02 = res["two_group"]["p02_paired_gram"]["wilcoxon_p"]
    axes[1].set_title(f"B. P02 ghép cặp theo khối L9 (k=18)\nWilcoxon p = {vn(wp_p02, 5)}")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig2_two_group_comparisons.png", dpi=300)
    plt.close()

    # --- Fig 3: Multi-Group ANOVA & Interaction (P05 & P10) ---
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.3))
    p05_t2 = df[df["obs_id"].str.startswith("P05_T2_")].copy()
    secs = ["30 s", "60 s", "90 s", "120 s"]
    vals_p05 = p05_t2["log_red_vs_unwashed"].to_numpy()
    sds_p05 = p05_t2["sd"].to_numpy()
    axes[0].bar(secs, vals_p05, yerr=sds_p05, capsize=4, color="#4a7ebb", edgecolor="#222222", width=0.55)
    axes[0].axhline(3.0, color="#333333", linestyle="--", linewidth=0.9)
    axes[0].yaxis.set_major_formatter(VN_FMT)
    axes[0].set_ylabel("Mức giảm vs chưa rửa (log10 CFU/trứng)")
    axes[0].set_xlabel("Thời gian xử lý tại chỗ (P05 Bảng 2)")
    f_p05 = res["multi_group"]["p05_table2_anova_n6"]["F"]
    axes[0].set_title(f"A. P05 Rửa trứng tại chỗ\nANOVA F = {vn(f_p05, 1)}, p < 0,0001")

    p10_t2 = df[(df["study_id"] == "P10") & (df["flow_rate_slm"] == 6.0)]
    vols = [250, 500, 750, 1000]
    m1 = [p10_t2[(p10_t2["jets"] == 1) & (p10_t2["water_volume_ml"] == v)]["log_red_vs_water"].mean() for v in vols]
    s1 = [p10_t2[(p10_t2["jets"] == 1) & (p10_t2["water_volume_ml"] == v)]["log_red_vs_water"].std(ddof=1) for v in vols]
    m2 = [p10_t2[(p10_t2["jets"] == 2) & (p10_t2["water_volume_ml"] == v)]["log_red_vs_water"].mean() for v in vols]
    s2 = [p10_t2[(p10_t2["jets"] == 2) & (p10_t2["water_volume_ml"] == v)]["log_red_vs_water"].std(ddof=1) for v in vols]
    x_v = np.arange(len(vols))
    axes[1].errorbar(x_v - 0.04, m1, yerr=s1, marker="o", capsize=4, color="#c0504d", linewidth=1.8, label="1 đầu phun (k=12)")
    axes[1].errorbar(x_v + 0.04, m2, yerr=s2, marker="s", capsize=4, color="#1f4e78", linewidth=1.8, label="2 đầu phun (k=12)")
    axes[1].set_xticks(x_v)
    axes[1].set_xticklabels([f"{v} mL" for v in vols])
    axes[1].yaxis.set_major_formatter(VN_FMT)
    axes[1].set_ylabel("Mức giảm vs rửa nước (log10 CFU/trứng)")
    axes[1].set_xlabel("Thể tích nước xử lý (P10 Bảng 2)")
    f_inter = res["multi_group"]["p10_t2_blocked_two_way"]["interaction_jets_x_volume"]["F"]
    axes[1].set_title(f"B. P10 Tương tác thể tích × đầu phun\n(Tương tác F(3, 14) = {vn(f_inter, 1)}, p < 0,0001)")
    axes[1].legend(frameon=True)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig3_multigroup_anova.png", dpi=300)
    plt.close()

    # --- Fig 4: P02 Taguchi L9 Regression & Residuals ---
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.1))
    p02_clean = df[df["study_id"] == "P02"].copy()
    p02_clean["is_ecoli"] = (p02_clean["organism_group"] == "Gram_negative").astype(float)
    p02_clean["is_rough"] = p02_clean["obs_id"].str.contains("_RSK_").astype(float)
    X_p02 = p02_clean[["temp_c", "contact_time_min", "thickness_mm", "is_ecoli", "is_rough"]]
    y_p02 = p02_clean["log_reduction"].to_numpy()
    X_mat = np.column_stack([np.ones(len(y_p02)), X_p02.to_numpy()])
    betas = np.linalg.lstsq(X_mat, y_p02, rcond=None)[0]
    y_pred = X_mat @ betas
    resid = y_p02 - y_pred
    for is_r, lbl, col, mk in [(0, "Cơ gà (n=18)", "#1f4e78", "o"), (1, "Da thô (n=18)", "#2e7d32", "^")]:
        m = p02_clean["is_rough"].to_numpy() == is_r
        axes[0].scatter(y_pred[m], y_p02[m], c=col, marker=mk, s=36, label=lbl, alpha=0.88)
    lims = [-0.06, 0.56]
    axes[0].plot(lims, lims, "k--", linewidth=1.0)
    axes[0].set_xlim(lims)
    axes[0].set_ylim([-0.02, 0.56])
    axes[0].xaxis.set_major_formatter(VN_FMT)
    axes[0].yaxis.set_major_formatter(VN_FMT)
    axes[0].set_xlabel("Giá trị dự báo OLS (log10 CFU/mL)")
    axes[0].set_ylabel("Giá trị thực nghiệm (log10 CFU/mL)")
    r2_p02 = res["regression"]["p02_pooled36"]["R2"]
    axes[0].set_title(f"A. P02 OLS 36 ô sạch (R² = {vn(r2_p02, 3)})")
    axes[0].legend(frameon=True)

    axes[1].scatter(y_pred, resid, c="#444444", s=32, alpha=0.85)
    axes[1].axhline(0, color="#c0504d", linestyle="--", linewidth=1.0)
    axes[1].xaxis.set_major_formatter(VN_FMT)
    axes[1].yaxis.set_major_formatter(VN_FMT)
    axes[1].set_xlabel("Giá trị dự báo OLS (log10 CFU/mL)")
    axes[1].set_ylabel("Phần dư (Residual)")
    sw_p = res["regression"]["p02_pooled36"]["resid_shapiro_p"]
    bp_p = res["regression"]["p02_pooled36"]["bp_p"]
    axes[1].set_title(f"B. Chẩn đoán phần dư\nShapiro p = {vn(sw_p, 3)} | Breusch–Pagan p = {vn(bp_p, 3)}")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig4_p02_regression_diagnostics.png", dpi=300)
    plt.close()

    # --- Fig 5: Chemistry Correlations & Storage ORP Decay (P10 & P05) ---
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.2))
    p10_corrs = res["regression"]["p10_2jet_correlations"]
    vars_disp = [
        ("orp_mv", "ORP (mV)"),
        ("h2o2_mg_l", "H₂O₂ (mg/L)"),
        ("o3_mg_l", "O₃ (mg/L)"),
        ("no2_mg_l", "NO₂⁻ (mg/L)"),
        ("no3_mg_l", "NO₃⁻ (mg/L)"),
        ("ph", "pH"),
        ("contact_time_min", "Thời gian (s)"),
    ]
    lbls_c = [v[1] for v in vars_disp]
    rs_c = [p10_corrs[v[0]]["pearson_r"] for v in vars_disp]
    c_bars = ["#1f4e78" if val >= 0 else "#c0504d" for val in rs_c]
    y_c = np.arange(len(lbls_c))
    axes[0].barh(y_c, rs_c, color=c_bars, edgecolor="#222222", height=0.6)
    axes[0].axvline(0, color="#222222", linewidth=0.8)
    axes[0].set_yticks(y_c)
    axes[0].set_yticklabels(lbls_c)
    axes[0].set_xlim(-0.85, 0.95)
    axes[0].xaxis.set_major_formatter(VN_FMT)
    axes[0].set_xlabel("Hệ số tương quan Pearson (r)")
    axes[0].set_title("A. P10 (k=15 nhánh 2 đầu phun)\nTương quan lý hóa & khử khuẩn")

    p05_t1 = df[df["obs_id"].str.startswith("P05_T1_")].copy()
    d0 = p05_t1[p05_t1["storage_hours"] == 0.0]
    d1 = p05_t1[p05_t1["storage_hours"] == 24.0]
    axes[1].scatter(d0["orp_mv"], d0["log_red_vs_water"], c="#1f4e78", marker="o", s=50, label="Ngày 0 (PAW tươi, n=4)")
    axes[1].scatter(d1["orp_mv"], d1["log_red_vs_water"], c="#c0504d", marker="s", s=50, label="Ngày 1 (Lưu 24h, n=4)")
    z = np.polyfit(p05_t1["orp_mv"], p05_t1["log_red_vs_water"], 1)
    xs = np.linspace(p05_t1["orp_mv"].min() - 5, p05_t1["orp_mv"].max() + 5, 50)
    axes[1].plot(xs, np.polyval(z, xs), "k--", linewidth=1.0)
    axes[1].xaxis.set_major_formatter(VN_FMT)
    axes[1].yaxis.set_major_formatter(VN_FMT)
    axes[1].set_xlabel("Thế oxy hóa–khử ORP (mV)")
    axes[1].set_ylabel("Mức giảm S. Enteritidis (log10 CFU/mL)")
    r_p05 = res["regression"]["p05_t1_orp_r"]
    p_p05_r = res["regression"]["p05_t1_orp_p"]
    axes[1].set_title(f"B. P05 Huyền phù (k=8)\nORP giảm theo lưu trữ (r = {vn(r_p05, 2)}, p = {vn(p_p05_r, 3)})")
    axes[1].legend(frameon=True)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig5_chemistry_correlations.png", dpi=300)
    plt.close()

    # --- Fig 6: >= 3 log10 Attainment Rates (Study-level N=22 & Condition-level) ---
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.1))
    ct_s = res["categorical"]["study_level_matrix_vs_3log_22"]
    obs_s = np.array(ct_s["observed"])
    rates_s = obs_s[:, 1] / obs_s.sum(axis=1) * 100.0
    axes[0].bar([f"Huyền phù / Tại chỗ\n({obs_s[0,1]}/{obs_s[0].sum()} bài)",
                 f"Thực phẩm rắn off-site\n({obs_s[1,1]}/{obs_s[1].sum()} bài)"], rates_s,
                color=["#1f4e78", "#c0504d"], edgecolor="#222222", width=0.52)
    axes[0].set_ylim(0, 108)
    axes[0].yaxis.set_major_formatter(VN_FMT)
    axes[0].set_ylabel("Tỷ lệ đạt ngưỡng ≥ 3,0 log10 (%)")
    axes[0].set_title(f"A. Cấp nghiên cứu (N={ct_s['n_total']})\nFisher's Exact p = {vn(ct_s['fisher_p'], 4)}")
    for i, r_val in enumerate(rates_s):
        axes[0].text(i, r_val + 3, f"{vn(r_val, 1)}%", ha="center", fontweight="bold")

    ct_c = res["categorical"]["condition_matrix_vs_3log"]
    obs_c = np.array(ct_c["observed"])
    rates_c = obs_c[:, 1] / obs_c.sum(axis=1) * 100.0
    axes[1].bar([f"Huyền phù / Tại chỗ\n({obs_c[0,1]}/{obs_c[0].sum()} ĐK)",
                 f"Thực phẩm rắn off-site\n({obs_c[1,1]}/{obs_c[1].sum()} ĐK)"],
                rates_c, color=["#1f4e78", "#c0504d"], edgecolor="#222222", width=0.52)
    axes[1].set_ylim(0, 108)
    axes[1].yaxis.set_major_formatter(VN_FMT)
    axes[1].set_ylabel("Tỷ lệ đạt ngưỡng ≥ 3,0 log10 (%)")
    axes[1].set_title(f"B. Cấp điều kiện thăm dò (N={ct_c['n_total']})\nχ² = {vn(ct_c['chi2_uncorrected'], 1)}, p < 0,0001")
    for i, r_val in enumerate(rates_c):
        axes[1].text(i, r_val + 3, f"{vn(r_val, 1)}%", ha="center", fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig6_threshold_3log_rates.png", dpi=300)
    plt.close()

    # --- Fig 7: Right-Censored KM Exceedance (N=22) & Study-Level Multivariable Fit (N=15 / N=13) ---
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.3))
    cens = res["censored"]
    km1 = cens["km_group1"]
    km0 = cens["km_group0"]
    axes[0].step(km1["t"], km1["S"], where="post", color="#1f4e78", linewidth=2.0, label="Huyền phù / Tại chỗ (n=11)")
    axes[0].step(km0["t"], km0["S"], where="post", color="#c0504d", linewidth=2.0, label="Thực phẩm rắn off-site (n=11)")
    if km1["cens_t"]:
        axes[0].scatter(km1["cens_t"], km1["cens_S"], marker="+", s=85, linewidths=2.0, color="#1f4e78", zorder=5, label="Bị chặn phải LOD (P15, P21)")
    axes[0].axvline(3.0, color="#444444", linestyle="--", linewidth=0.9)
    axes[0].xaxis.set_major_formatter(VN_FMT)
    axes[0].yaxis.set_major_formatter(VN_FMT)
    axes[0].set_ylim(-0.04, 1.08)
    axes[0].set_xlim(-0.22, 6.5)
    axes[0].set_xlabel("Ngưỡng mức giảm x (log10 CFU)")
    axes[0].set_ylabel("Xác suất vượt ngưỡng P(Giảm > x)")
    axes[0].set_title(
        f"A. Đường cong vượt ngưỡng bị chặn phải (N=22)\nLog-Rank p = {vn(cens['logrank_p'], 4)} | Peto–Prentice p = {vn(cens['peto_prentice_p'], 4)}"
    )
    axes[0].legend(loc="lower left", frameon=True, fontsize=8)

    # Panel B: Study-level pH vs log_reduction with Tobit MLE lines (at median contact time)
    cs_sub = sdf[sdf["ph"].notna() & sdf["contact_time_min"].notna()].copy()
    is_sf = (cs_sub["matrix_binary"] == "Solid_Food_Offsite").to_numpy()
    exact_m = (cs_sub["censor_flag"] != "right_censored").to_numpy()
    n_pi_unc = int(np.sum(~is_sf & exact_m))
    n_sf_tot = int(np.sum(is_sf))
    axes[1].scatter(cs_sub.loc[~is_sf & exact_m, "ph"], cs_sub.loc[~is_sf & exact_m, "primary_log_reduction"],
                    c="#1f4e78", marker="o", s=45, label=f"Huyền phù/Tại chỗ (n={n_pi_unc} không bị chặn)")
    axes[1].scatter(cs_sub.loc[~is_sf & ~exact_m, "ph"], cs_sub.loc[~is_sf & ~exact_m, "primary_log_reduction"],
                    c="#1f4e78", marker="^", s=58, label="Bị chặn phải LOD (P15 ≥4; P21 >6)")
    axes[1].scatter(cs_sub.loc[is_sf, "ph"], cs_sub.loc[is_sf, "primary_log_reduction"],
                    c="#c0504d", marker="s", s=45, label=f"Thực phẩm rắn off-site (n={n_sf_tot})")
    tob = res["regression"]["study_level_tobit_multivar_16"]
    b_map = {c["term"]: c["beta"] for c in tob["coefficients"]}
    ph_grid = np.linspace(1.9, 4.3, 40)
    t_med = float(cs_sub["contact_time_min"].median())
    y_pi_line = b_map["Intercept"] + b_map["ph"] * ph_grid + b_map["contact_time_min"] * t_med
    y_sf_line = y_pi_line + b_map["is_solid_offsite"]
    axes[1].plot(ph_grid, y_pi_line, color="#1f4e78", linestyle="--", linewidth=1.4)
    axes[1].plot(ph_grid, y_sf_line, color="#c0504d", linestyle="--", linewidth=1.4)
    axes[1].xaxis.set_major_formatter(VN_FMT)
    axes[1].yaxis.set_major_formatter(VN_FMT)
    axes[1].set_ylim(0.4, 7.45)
    axes[1].set_xlabel("Độ axit PAW (pH)")
    axes[1].set_ylabel("Mức giảm chính cấp nghiên cứu (log10)")
    p_sol = [c["p"] for c in tob["coefficients"] if c["term"] == "is_solid_offsite"][0]
    axes[1].set_title(
        f"B. Hồi quy Tobit đa biến cấp bài (N={tob['n']}, {n_sf_tot} rắn)\nβ nền rắn = {vn(b_map['is_solid_offsite'], 2)} (p = {vn(p_sol, 4)}, t = {vn(t_med, 0)} phút)"
    )
    axes[1].legend(loc="upper right", frameon=True, fontsize=7.8)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig7_censored_tobit_and_multivar.png", dpi=300)
    plt.close()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(MASTER_CSV, encoding="utf-8-sig")
    sdf = pd.read_csv(STUDY_CSV, encoding="utf-8-sig")

    results: dict[str, Any] = {}

    # 1. DESCRIPTIVE & NORMALITY DIAGNOSTICS
    sdf_exact = sdf[sdf["censor_flag"] != "right_censored"].copy()  # N=20 uncensored primary
    sdf_exact_no_p04 = sdf_exact[sdf_exact["is_preprint"] == 0].copy()  # N=19
    sdf_no_p04 = sdf[sdf["is_preprint"] == 0].copy()  # N=21
    sdf_wat = sdf_exact[sdf_exact["control_type"].isin(["vs_water_control", "vs_pbs_control", "vs_water_control_unreported_baseline"])].copy()
    sdf_wat_strict = sdf_exact[sdf_exact["control_type"].isin(["vs_water_control", "vs_pbs_control"])].copy()

    p02 = df[df["study_id"] == "P02"]
    p10 = df[df["study_id"] == "P10"]
    p05_t1 = df[df["obs_id"].str.startswith("P05_T1_")]
    p08 = df[df["study_id"] == "P08"]

    results["descriptive"] = {
        "study_level_primary_uncensored_20": desc_stats(sdf_exact["primary_log_reduction"]),
        "study_level_uncensored_excl_p04_19": desc_stats(sdf_exact_no_p04["primary_log_reduction"]),
        "study_level_sens_lod_bound_22": desc_stats(sdf["primary_log_reduction"]),
        "study_level_sens_excl_p04_21": desc_stats(sdf_no_p04["primary_log_reduction"]),
        "study_level_uncensored_planktonic_7": desc_stats(
            sdf_exact[sdf_exact["matrix_stratum"] == "Planktonic_suspension"]["primary_log_reduction"]
        ),
        "study_level_planktonic_9": desc_stats(sdf[sdf["matrix_stratum"] == "Planktonic_suspension"]["primary_log_reduction"]),
        "study_level_eggshell_insitu_2": desc_stats(sdf[sdf["matrix_stratum"] == "Food_eggshell_insitu"]["primary_log_reduction"]),
        "study_level_solid_offsite_11": desc_stats(sdf[sdf["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"]),
        "p02_clean36": desc_stats(p02["log_reduction"]),
        "p02_muscle18": desc_stats(p02[p02["obs_id"].str.contains("_MUS_")]["log_reduction"]),
        "p02_roughskin18": desc_stats(p02[p02["obs_id"].str.contains("_RSK_")]["log_reduction"]),
        "p10_all27_vs_water": desc_stats(p10["log_red_vs_water"]),
        "p10_all27_vs_unwashed": desc_stats(p10["log_red_vs_unwashed"]),
        "p05_t1_susp8": desc_stats(p05_t1["log_red_vs_water"]),
        "p08_bact5": desc_stats(p08["log_reduction"]),
    }

    # 2. TWO-GROUP COMPARISONS
    g_pi_20 = sdf_exact[sdf_exact["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_sf_20 = sdf_exact[sdf_exact["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()
    g_pi_19 = sdf_exact_no_p04[sdf_exact_no_p04["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_pi_22 = sdf[sdf["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_pi_21 = sdf_no_p04[sdf_no_p04["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()

    # Alternative-representative sensitivity A (P02->36-cell mean, P10->27-config water mean, P28->APC 2.18, P30->mean 3.18)
    sdf_alt = sdf_exact.copy()
    sdf_alt.loc[sdf_alt["study_id"] == "P02", "primary_log_reduction"] = float(p02["log_reduction"].mean())
    sdf_alt.loc[sdf_alt["study_id"] == "P10", "primary_log_reduction"] = float(p10["log_red_vs_water"].mean())
    sdf_alt.loc[sdf_alt["study_id"] == "P28", "primary_log_reduction"] = float(
        df[df["obs_id"] == "P28_APC_D0"]["log_reduction"].iloc[0]
    )
    sdf_alt.loc[sdf_alt["study_id"] == "P30", "primary_log_reduction"] = float(
        df[df["study_id"] == "P30"]["log_reduction"].mean()
    )
    g_pi_alt = sdf_alt[sdf_alt["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_sf_alt = sdf_alt[sdf_alt["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()

    # Alternative-representative sensitivity B (6-study swap: P02 mean36, P08->5.30, P10 mean27, P28->3.60 max, P30 mean, P38 mean)
    sdf_alt6 = sdf_exact.copy()
    sdf_alt6.loc[sdf_alt6["study_id"] == "P02", "primary_log_reduction"] = float(p02["log_reduction"].mean())
    sdf_alt6.loc[sdf_alt6["study_id"] == "P08", "primary_log_reduction"] = float(p08["log_reduction"].max())
    sdf_alt6.loc[sdf_alt6["study_id"] == "P10", "primary_log_reduction"] = float(p10["log_red_vs_water"].mean())
    sdf_alt6.loc[sdf_alt6["study_id"] == "P28", "primary_log_reduction"] = float(
        df[df["obs_id"] == "P28_EC_30M"]["log_reduction"].iloc[0]
    )
    sdf_alt6.loc[sdf_alt6["study_id"] == "P30", "primary_log_reduction"] = float(df[df["study_id"] == "P30"]["log_reduction"].mean())
    sdf_alt6.loc[sdf_alt6["study_id"] == "P38", "primary_log_reduction"] = float(df[df["study_id"] == "P38"]["log_reduction"].mean())
    g_pi_alt6 = sdf_alt6[sdf_alt6["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_sf_alt6 = sdf_alt6[sdf_alt6["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()

    # Water/PBS control-only subsets on uncensored studies (7v6 incl P28 vs strict 7v5 excl P28)
    g_pi_wat = sdf_wat[sdf_wat["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_sf_wat = sdf_wat[sdf_wat["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()
    g_pi_w5 = sdf_wat_strict[sdf_wat_strict["matrix_binary"] == "Planktonic_or_Insitu"]["primary_log_reduction"].to_numpy()
    g_sf_w5 = sdf_wat_strict[sdf_wat_strict["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()

    # P02 & P10 paired
    p02_c = p02.copy()
    p02_c["block_id"] = p02_c["obs_id"].str.replace("_EC_", "_").str.replace("_SA_", "_")
    piv_gram = p02_c.pivot(index="block_id", columns="organism_group", values="log_reduction")
    p02_c["sp_block"] = p02_c["obs_id"].str.replace("_MUS_", "_").str.replace("_RSK_", "_")
    piv_mat = p02_c.assign(mat=np.where(p02_c["obs_id"].str.contains("_MUS_"), "Muscle", "Rough_skin")).pivot(
        index="sp_block", columns="mat", values="log_reduction"
    )
    p10_t2 = p10[p10["flow_rate_slm"] == 6.0].copy()
    p10_t2["vt_key"] = p10_t2["water_volume_ml"].astype(int).astype(str) + "_" + (p10_t2["contact_time_min"] * 60).round().astype(int).astype(str)
    piv_jets = p10_t2.pivot(index="vt_key", columns="jets", values="log_red_vs_water")

    se_1000_60_n6 = math.sqrt(0.27 ** 2 / 6 + 1.34 ** 2 / 6)
    t_1000_60_n6 = (6.59 - 2.84) / se_1000_60_n6
    df_1000_60_n6 = (se_1000_60_n6 ** 4) / ((0.27 ** 2 / 6) ** 2 / 5 + (1.34 ** 2 / 6) ** 2 / 5)
    p_1000_60_n6 = float(2.0 * stats.t.sf(abs(t_1000_60_n6), df_1000_60_n6))

    results["two_group"] = {
        "study_level_primary_uncensored_20": two_group_compare(g_pi_20, g_sf_20, "Planktonic_or_Insitu_exact (n=9)", "Solid_Food_Offsite (n=11)"),
        "study_level_uncensored_excl_p04_19": two_group_compare(g_pi_19, g_sf_20, "Planktonic_or_Insitu_noP04 (n=8)", "Solid_Food_Offsite (n=11)"),
        "study_level_sens_lod_bound_22": two_group_compare(g_pi_22, g_sf_20, "Planktonic_or_Insitu_LOD22 (n=11)", "Solid_Food_Offsite (n=11)"),
        "study_level_sens_excl_p04_21": two_group_compare(g_pi_21, g_sf_20, "Planktonic_or_Insitu_LOD21 (n=10)", "Solid_Food_Offsite (n=11)"),
        "study_level_sens_alt_rep_20": two_group_compare(g_pi_alt, g_sf_alt, "Planktonic_or_Insitu_altRep (n=9)", "Solid_Food_Offsite_altRep (n=11)"),
        "study_level_sens_alt_rep_6studies_20": two_group_compare(g_pi_alt6, g_sf_alt6, "Planktonic_or_Insitu_alt6 (n=9)", "Solid_Food_Offsite_alt6 (n=11)"),
        "study_level_sens_water_ctrl_only": two_group_compare(g_pi_wat, g_sf_wat, f"WaterCtrl_PI (n={len(g_pi_wat)})", f"WaterCtrl_SF (n={len(g_sf_wat)})"),
        "study_level_sens_water_ctrl_strict_7v5": two_group_compare(g_pi_w5, g_sf_w5, f"WaterCtrl_strict_PI (n={len(g_pi_w5)})", f"WaterCtrl_strict_SF (n={len(g_sf_w5)})"),
        "p02_paired_gram": paired_compare(piv_gram["Gram_negative"].to_numpy(), piv_gram["Gram_positive"].to_numpy(), "E_coli", "S_aureus"),
        "p02_paired_matrix": paired_compare(piv_mat["Rough_skin"].to_numpy(), piv_mat["Muscle"].to_numpy(), "Rough_skin", "Muscle"),
        "p10_paired_jets_k12": paired_compare(piv_jets[2.0].to_numpy(), piv_jets[1.0].to_numpy(), "2_jets", "1_jet"),
        "p10_1000mL_60s_summary_welch_n6": {"mean_diff": 3.75, "welch_t": float(t_1000_60_n6), "df": float(df_1000_60_n6), "p": p_1000_60_n6},
    }

    # 3. RIGHT-CENSORED SURVIVAL & TOBIT MODELS (N=22)
    delta_all = (sdf["censor_flag"] != "right_censored").astype(int).to_numpy()
    is_pi_all = (sdf["matrix_binary"] == "Planktonic_or_Insitu").astype(int).to_numpy()
    cens_res = censored_logrank_peto(sdf["primary_log_reduction"].to_numpy(), delta_all, is_pi_all)
    tobit_2grp = tobit_right_censored(
        sdf["primary_log_reduction"].to_numpy(),
        pd.DataFrame({"is_solid_offsite": (sdf["matrix_binary"] == "Solid_Food_Offsite").astype(float)}),
        delta_all,
    )
    results["censored"] = cens_res
    results["censored"]["tobit_two_group_22"] = tobit_2grp

    # 4. MULTI-GROUP COMPARISONS
    def run_3strata_kw(sub_sdf: pd.DataFrame) -> dict[str, Any]:
        spl = sub_sdf[sub_sdf["matrix_stratum"] == "Planktonic_suspension"]["primary_log_reduction"].to_numpy()
        seg = sub_sdf[sub_sdf["matrix_stratum"] == "Food_eggshell_insitu"]["primary_log_reduction"].to_numpy()
        sso = sub_sdf[sub_sdf["matrix_binary"] == "Solid_Food_Offsite"]["primary_log_reduction"].to_numpy()
        kwh, kwp = stats.kruskal(spl, seg, sso)
        ep2 = (kwh - 3 + 1) / (len(sub_sdf) - 3)
        pairs_out, raw_p = [], []
        for n1, a1, n2, a2 in [("Planktonic", spl, "Eggshell_insitu", seg), ("Planktonic", spl, "Solid_offsite", sso), ("Eggshell_insitu", seg, "Solid_offsite", sso)]:
            us, ps = stats.mannwhitneyu(a1, a2, alternative="two-sided")
            pairs_out.append({"g1": n1, "g2": n2, "U": float(us), "p_raw": float(ps)})
            raw_p.append(float(ps))
        for r_item, ap in zip(pairs_out, holm_bonferroni(raw_p)):
            r_item["p_holm"] = float(ap)
        return {"N": int(len(sub_sdf)), "H": float(kwh), "p": float(kwp), "epsilon_sq": float(ep2), "pairwise_mw_holm": pairs_out}

    p05_t2_df = df[df["obs_id"].str.startswith("P05_T2_")].copy()
    p05_means = p05_t2_df["log_red_vs_unwashed"].tolist()
    p05_sds = p05_t2_df["sd"].tolist()
    p05_names = ["30s", "60s", "90s", "120s"]

    p10_vol_res = {}
    for jn in [1.0, 2.0]:
        sub_j = p10_t2[p10_t2["jets"] == jn]
        grps = [sub_j[sub_j["water_volume_ml"] == v]["log_red_vs_water"].to_numpy() for v in [250, 500, 750, 1000]]
        f_v, fp_v = stats.f_oneway(*grps)
        h_v, hp_v = stats.kruskal(*grps)
        p10_vol_res[f"jets_{int(jn)}"] = {
            "group_means": [float(np.mean(g)) for g in grps],
            "group_sds": [float(np.std(g, ddof=1)) for g in grps],
            "anova_F": float(f_v), "anova_p": float(fp_v),
            "kruskal_H": float(h_v), "kruskal_p": float(hp_v),
        }

    y24 = p10_t2["log_red_vs_water"].to_numpy()
    grand24 = np.mean(y24)
    ss_tot24 = float(np.sum((y24 - grand24) ** 2))
    ss_jets = float(sum(len(g) * (g["log_red_vs_water"].mean() - grand24) ** 2 for _, g in p10_t2.groupby("jets")))
    ss_vol = float(sum(len(g) * (g["log_red_vs_water"].mean() - grand24) ** 2 for _, g in p10_t2.groupby("water_volume_ml")))
    ss_time = float(sum(len(g) * (g["log_red_vs_water"].mean() - grand24) ** 2 for _, g in p10_t2.groupby("contact_time_min")))
    ss_jv_cells = float(sum(len(g) * (g["log_red_vs_water"].mean() - grand24) ** 2 for _, g in p10_t2.groupby(["jets", "water_volume_ml"])))
    ss_inter = ss_jv_cells - ss_jets - ss_vol
    ss_resid24 = ss_tot24 - ss_jets - ss_vol - ss_time - ss_inter
    df_res24 = 14
    ms_res24 = ss_resid24 / df_res24

    def anova_term(ss: float, df_t: int) -> dict[str, float]:
        ms = ss / df_t
        f_val = ms / ms_res24
        return {"SS": float(ss), "df": int(df_t), "F": float(f_val), "p": float(stats.f.sf(f_val, df_t, df_res24)), "partial_eta_sq": float(ss / (ss + ss_resid24))}

    results["multi_group"] = {
        "study_level_3strata_kw_uncensored_20": run_3strata_kw(sdf_exact),
        "study_level_3strata_kw_lod22": run_3strata_kw(sdf),
        "p05_table2_anova_n6": summary_anova_welch(p05_means, p05_sds, [6, 6, 6, 6], p05_names),
        "p05_table2_anova_n3_sens": summary_anova_welch(p05_means, p05_sds, [3, 3, 3, 3], p05_names),
        "p10_volume_by_jets": p10_vol_res,
        "p10_t2_blocked_two_way": {
            "n_cells": 24, "df_resid": df_res24,
            "jets": anova_term(ss_jets, 1),
            "water_volume_ml": anova_term(ss_vol, 3),
            "interaction_jets_x_volume": anova_term(ss_inter, 3),
            "contact_time_block": anova_term(ss_time, 2),
        },
    }

    # 5. REGRESSION: WITHIN-STUDY + UNLOCKED STUDY-LEVEL MULTIVARIABLE OLS & TOBIT + LOSO
    p02_sub_models = {}
    for mat_key in ["MUS", "RSK"]:
        for sp_key in ["EC", "SA"]:
            sub = p02[p02["obs_id"].str.contains(f"_{mat_key}_{sp_key}_")].copy()
            p02_sub_models[f"{mat_key}_{sp_key}"] = ols_full(sub["log_reduction"].to_numpy(), sub[["temp_c", "contact_time_min", "thickness_mm"]])
    p02_pool_df = p02.copy()
    p02_pool_df["is_ecoli"] = (p02_pool_df["organism_group"] == "Gram_negative").astype(float)
    p02_pool_df["is_rough"] = p02_pool_df["obs_id"].str.contains("_RSK_").astype(float)
    p02_pool_df["block_id"] = p02_pool_df["obs_id"].str.replace("_EC_", "_").str.replace("_SA_", "_")
    p02_pooled = ols_full(p02_pool_df["log_reduction"].to_numpy(), p02_pool_df[["temp_c", "contact_time_min", "thickness_mm", "is_ecoli", "is_rough"]], cluster_ids=p02_pool_df["block_id"].to_numpy())

    p10_2j = p10[p10["jets"] == 2.0].copy()
    p10_corr = {}
    for col in ["ph", "orp_mv", "o3_mg_l", "h2o2_mg_l", "no2_mg_l", "no3_mg_l", "water_volume_ml", "contact_time_min", "flow_rate_slm"]:
        pr, pp = stats.pearsonr(p10_2j[col], p10_2j["log_red_vs_water"])
        sr, sp = stats.spearmanr(p10_2j[col], p10_2j["log_red_vs_water"])
        p10_corr[col] = {"pearson_r": float(pr), "pearson_p": float(pp), "spearman_rho": float(sr), "spearman_p": float(sp)}
    p10_ols_chem = ols_full(p10_2j["log_red_vs_water"].to_numpy(), p10_2j[["orp_mv", "h2o2_mg_l", "contact_time_min"]])
    p10_ols_process = ols_full(p10_2j["log_red_vs_water"].to_numpy(), p10_2j[["contact_time_min", "flow_rate_slm", "water_volume_ml"]])

    r_p05_orp, p_p05_orp = stats.pearsonr(p05_t1["orp_mv"], p05_t1["log_red_vs_water"])
    p05_ols = ols_full(p05_t1["log_red_vs_water"].to_numpy(), p05_t1[["orp_mv", "ph", "power_w"]])
    p08_r_ph, p08_p_ph = stats.spearmanr(p08["ph"], p08["log_reduction"])
    p08_r_no2, p08_p_no2 = stats.spearmanr(p08["no2_mg_l"], p08["log_reduction"])

    # Study-level complete-case multivariable OLS (N=14 uncensored, ZERO pseudoreplication!) & Tobit (N=16 incl P08, P15, P21)
    sl_16 = sdf[sdf["ph"].notna() & sdf["contact_time_min"].notna()].copy()
    sl_16["is_solid_offsite"] = (sl_16["matrix_binary"] == "Solid_Food_Offsite").astype(float)
    sl_14 = sl_16[sl_16["censor_flag"] != "right_censored"].copy()

    sl_ols_14 = ols_full(sl_14["primary_log_reduction"].to_numpy(), sl_14[["ph", "contact_time_min", "is_solid_offsite"]])
    sl_tobit_16 = tobit_right_censored(
        sl_16["primary_log_reduction"].to_numpy(),
        sl_16[["ph", "contact_time_min", "is_solid_offsite"]],
        (sl_16["censor_flag"] != "right_censored").astype(int).to_numpy(),
    )
    # Excluding P05 (where Table 2 pH was transferred from Table 1)
    sl_15_dir = sl_16[sl_16["study_id"] != "P05"].copy()
    sl_tobit_15_dir = tobit_right_censored(
        sl_15_dir["primary_log_reduction"].to_numpy(),
        sl_15_dir[["ph", "contact_time_min", "is_solid_offsite"]],
        (sl_15_dir["censor_flag"] != "right_censored").astype(int).to_numpy(),
    )

    def run_ols_loso(sub_df: pd.DataFrame, target_sids: list[str]) -> dict[str, Any]:
        """Leave-one-study-out sensitivity for multivariable OLS."""
        cases = []
        for omit_sid in target_sids:
            sub_l = sub_df[sub_df["study_id"] != omit_sid]
            m_l = ols_full(sub_l["primary_log_reduction"].to_numpy(), sub_l[["ph", "contact_time_min", "is_solid_offsite"]])
            c_sol = [c for c in m_l["coefficients"] if c["term"] == "is_solid_offsite"][0]
            cases.append({
                "omitted_study": omit_sid,
                "n": m_l["n"],
                "rank": m_l["rank"],
                "beta_solid": c_sol["beta"],
                "p_ols": c_sol["p_ols"],
                "p_hc3": c_sol["p_hc3"],
                "R2": m_l["R2"],
            })
        return {
            "omitted_cases": cases,
            "min_rank": int(min(r["rank"] for r in cases)),
            "beta_solid_min": float(min(r["beta_solid"] for r in cases)),
            "beta_solid_max": float(max(r["beta_solid"] for r in cases)),
            "max_p_ols": float(max(r["p_ols"] for r in cases)),
            "max_p_hc3": float(max(r["p_hc3"] for r in cases)),
        }

    def run_tobit_loso(sub_df: pd.DataFrame, target_sids: list[str]) -> dict[str, Any]:
        """Leave-one-study-out sensitivity for multivariable right-censored Tobit MLE."""
        cases = []
        for omit_sid in target_sids:
            sub_l = sub_df[sub_df["study_id"] != omit_sid]
            m_l = tobit_right_censored(
                sub_l["primary_log_reduction"].to_numpy(),
                sub_l[["ph", "contact_time_min", "is_solid_offsite"]],
                (sub_l["censor_flag"] != "right_censored").astype(int).to_numpy(),
            )
            c_sol = [c for c in m_l["coefficients"] if c["term"] == "is_solid_offsite"][0]
            cases.append({
                "omitted_study": omit_sid,
                "n": m_l["n"],
                "n_censored": m_l["n_censored"],
                "hessian_min_eig": m_l["hessian_min_eig"],
                "beta_solid": c_sol["beta"],
                "se": c_sol["se"],
                "p_wald": c_sol["p"],
                "lr_p": m_l["lr_p"],
            })
        return {
            "omitted_cases": cases,
            "min_hessian_eig": float(min(r["hessian_min_eig"] for r in cases)),
            "beta_solid_min": float(min(r["beta_solid"] for r in cases)),
            "beta_solid_max": float(max(r["beta_solid"] for r in cases)),
            "max_p_wald": float(max(r["p_wald"] for r in cases)),
            "max_lr_p": float(max(r["lr_p"] for r in cases)),
        }

    solid_sids = sorted(sl_14[sl_14["is_solid_offsite"] == 1]["study_id"].tolist())
    all14_sids = sorted(sl_14["study_id"].tolist())
    all16_sids = sorted(sl_16["study_id"].tolist())
    ols_loso_solid7 = run_ols_loso(sl_14, solid_sids)
    ols_loso_all14 = run_ols_loso(sl_14, all14_sids)
    tobit_loso_solid7 = run_tobit_loso(sl_16, solid_sids)
    tobit_loso_all16 = run_tobit_loso(sl_16, all16_sids)

    results["regression"] = {
        "p02_l9_submodels": p02_sub_models,
        "p02_pooled36": p02_pooled,
        "p10_2jet_correlations": p10_corr,
        "p10_2jet_ols_chem": p10_ols_chem,
        "p10_2jet_ols_process": p10_ols_process,
        "p05_t1_orp_r": float(r_p05_orp),
        "p05_t1_orp_p": float(p_p05_orp),
        "p05_t1_ols": p05_ols,
        "p08_spearman_ph": {"rho": float(p08_r_ph), "p": float(p08_p_ph)},
        "p08_spearman_no2": {"rho": float(p08_r_no2), "p": float(p08_p_no2)},
        "study_level_ols_14": {
            "studies_included": all14_sids,
            "solid_studies": solid_sids,
            "model": sl_ols_14,
        },
        "study_level_tobit_multivar_16": {
            "studies_included": all16_sids,
            "solid_studies": solid_sids,
            **sl_tobit_16,
        },
        "study_level_tobit_direct_ph_15": sl_tobit_15_dir,
        "study_level_ols_loso_solid7": ols_loso_solid7,
        "study_level_ols_loso_all14": ols_loso_all14,
        "study_level_tobit_loso_solid7": tobit_loso_solid7,
        "study_level_tobit_loso_all16": tobit_loso_all16,
    }

    # 6. CATEGORICAL ASSOCIATION
    def build_2x2(sub_df: pd.DataFrame, row_col: str, row_vals: list[Any], col_col: str) -> np.ndarray:
        mat = np.zeros((2, 2), dtype=int)
        for i, rv in enumerate(row_vals):
            for j, cv in enumerate([0, 1]):
                mat[i, j] = int(((sub_df[row_col] == rv) & (sub_df[col_col] == cv)).sum())
        return mat

    t_study_22 = build_2x2(sdf, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")
    t_study_21 = build_2x2(sdf_no_p04, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")
    t_study_20 = build_2x2(sdf_exact, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")
    t_study_19 = build_2x2(sdf_exact_no_p04, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")
    sdf_alt["effective_3log_alt"] = (sdf_alt["primary_log_reduction"] >= 3.0).astype(int)
    t_study_alt20 = build_2x2(sdf_alt, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log_alt")
    sdf_alt6["effective_3log_alt6"] = (sdf_alt6["primary_log_reduction"] >= 3.0).astype(int)
    t_study_alt6_20 = build_2x2(sdf_alt6, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log_alt6")
    t_study_wat = build_2x2(sdf_wat, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")
    t_study_w5 = build_2x2(sdf_wat_strict, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")

    cond_df = df[(df["include_cross_study"] == 1) & df["effective_3log"].notna()].copy()
    cond_df["matrix_binary"] = np.where(
        cond_df["matrix_stratum"].isin(["Food_animal_protein", "Food_produce_plant"]),
        "Solid_Food_Offsite",
        "Planktonic_or_Insitu",
    )
    t_cond_mat = build_2x2(cond_df, "matrix_binary", ["Planktonic_or_Insitu", "Solid_Food_Offsite"], "effective_3log")
    cond_ph_df = cond_df[cond_df["ph"].notna()].copy()
    cond_ph_df["ph_lt_35"] = np.where(cond_ph_df["ph"] < 3.5, "pH_lt_3.5", "pH_ge_3.5")
    t_cond_ph = build_2x2(cond_ph_df, "ph_lt_35", ["pH_lt_3.5", "pH_ge_3.5"], "effective_3log")
    cond_ph_dir = cond_ph_df[cond_ph_df["chem_pairing_scope"] != "transferred_from_Table1_60W_20min"].copy()
    t_cond_ph_dir = build_2x2(cond_ph_dir, "ph_lt_35", ["pH_lt_3.5", "pH_ge_3.5"], "effective_3log")

    results["categorical"] = {
        "study_level_matrix_vs_3log_22": table_2x2_stats(t_study_22, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_excl_p04_21": table_2x2_stats(t_study_21, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_uncensored_20": table_2x2_stats(t_study_20, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_uncensored_excl_p04_19": table_2x2_stats(t_study_19, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_alt_rep_20": table_2x2_stats(t_study_alt20, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_alt_rep_6studies_20": table_2x2_stats(t_study_alt6_20, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_water_ctrl_only": table_2x2_stats(t_study_wat, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "study_level_water_ctrl_strict_7v5": table_2x2_stats(t_study_w5, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "condition_matrix_vs_3log": table_2x2_stats(t_cond_mat, ["Planktonic_or_Insitu", "Solid_Food_Offsite"], ["lt_3log", "ge_3log"]),
        "condition_ph35_vs_3log": table_2x2_stats(t_cond_ph, ["pH_lt_3.5", "pH_ge_3.5"], ["lt_3log", "ge_3log"]),
        "condition_ph35_direct_only": table_2x2_stats(t_cond_ph_dir, ["pH_lt_3.5", "pH_ge_3.5"], ["lt_3log", "ge_3log"]),
    }

    STATS_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    make_figures(df, sdf, results)

    def fp(pval: float) -> str:
        return f"{pval:.2e}" if pval < 0.001 else f"{pval:.4f}"

    d20 = results["descriptive"]["study_level_primary_uncensored_20"]
    d22 = results["descriptive"]["study_level_sens_lod_bound_22"]
    tg20 = results["two_group"]["study_level_primary_uncensored_20"]
    tg22 = results["two_group"]["study_level_sens_lod_bound_22"]
    tgal = results["two_group"]["study_level_sens_alt_rep_20"]
    tgal6 = results["two_group"]["study_level_sens_alt_rep_6studies_20"]
    tgwt = results["two_group"]["study_level_sens_water_ctrl_only"]
    tgw5 = results["two_group"]["study_level_sens_water_ctrl_strict_7v5"]
    p10_2w = results["multi_group"]["p10_t2_blocked_two_way"]

    md_lines = [
        "# Tóm tắt Kết quả Thống kê Mở rộng (22 nghiên cứu, 120 điều kiện sạch)",
        "",
        f"- **Kho mô hình hóa:** 22 nghiên cứu độc lập (`{len(df)}` dòng điều kiện sạch), gồm `N = 20` nghiên cứu liên tục không bị chặn LOD (`9` Huyền phù/Tại chỗ vs `11` Thực phẩm rắn off-site) và `2` nghiên cứu bị chặn phải LOD (`P15`, `P21`); 7 biểu đồ 300 DPI chuẩn dấu phẩy thập phân tại `output/figures/`.",
        "",
        "## 1. Thống kê mô tả",
        f"- **Chính không bị chặn (N=20):** Mean = {d20['mean']:.3f}, SD = {d20['sd']:.3f}, Median = {d20['median']:.3f} (IQR = {d20['iqr']:.3f}), Min–Max = {d20['min']:.3f}–{d20['max']:.3f}, Shapiro p = {fp(d20['shapiro_p'])}",
        f"- **Loại preprint P04 (N=19):** Mean = {results['descriptive']['study_level_uncensored_excl_p04_19']['mean']:.3f}, SD = {results['descriptive']['study_level_uncensored_excl_p04_19']['sd']:.3f}, Median = {results['descriptive']['study_level_uncensored_excl_p04_19']['median']:.3f}, IQR = {results['descriptive']['study_level_uncensored_excl_p04_19']['iqr']:.3f}, Shapiro p = {fp(results['descriptive']['study_level_uncensored_excl_p04_19']['shapiro_p'])}",
        f"- **Gộp cận dưới LOD (N=22):** Mean = {d22['mean']:.3f}, SD = {d22['sd']:.3f}, Median = {d22['median']:.3f} (IQR = {d22['iqr']:.3f}), Shapiro p = {fp(d22['shapiro_p'])}",
        f"- **Thực phẩm rắn off-site (n=11):** Mean = {results['descriptive']['study_level_solid_offsite_11']['mean']:.3f}, SD = {results['descriptive']['study_level_solid_offsite_11']['sd']:.3f}, Median = {results['descriptive']['study_level_solid_offsite_11']['median']:.3f} (IQR = {results['descriptive']['study_level_solid_offsite_11']['iqr']:.3f})",
        "",
        "## 2. Kiểm định 2 nhóm & Phân tích sống còn bị chặn phải (Log-Rank, Peto–Prentice, Tobit)",
        f"- **Chính không bị chặn (N=20: n=9 vs n=11):** {tg20['desc1']['mean']:.3f} ± {tg20['desc1']['sd']:.3f} vs {tg20['desc2']['mean']:.3f} ± {tg20['desc2']['sd']:.3f}; Welch t = {tg20['welch_t']:.3f} (p = {fp(tg20['welch_p'])}), MW U = {tg20['mann_whitney_U']:.1f} (p = {fp(tg20['mann_whitney_p'])}), d = {tg20['cohen_d']:.2f}, r = {tg20['rank_biserial_r']:.2f}.",
        f"- **Độ nhạy loại P04 (N=19):** Welch p = {fp(results['two_group']['study_level_uncensored_excl_p04_19']['welch_p'])}, MW p = {fp(results['two_group']['study_level_uncensored_excl_p04_19']['mann_whitney_p'])}.",
        f"- **Độ nhạy đổi đại diện 4 bài (N=20):** {tgal['desc1']['mean']:.3f} vs {tgal['desc2']['mean']:.3f}; Welch p = {fp(tgal['welch_p'])}, MW p = {fp(tgal['mann_whitney_p'])}.",
        f"- **Độ nhạy đổi đại diện 6 bài (P02/P08/P10/P28/P30/P38, N=20):** {tgal6['desc1']['mean']:.3f} vs {tgal6['desc2']['mean']:.3f}; Welch p = {fp(tgal6['welch_p'])}, MW p = {fp(tgal6['mann_whitney_p'])}.",
        f"- **Độ nhạy chỉ xét đối chứng nước/PBS (7 vs 6 gồm P28):** Welch p = {fp(tgwt['welch_p'])}, MW p = {fp(tgwt['mann_whitney_p'])}, Fisher p = {fp(results['categorical']['study_level_water_ctrl_only']['fisher_p'])}.",
        f"- **Độ nhạy đối chứng nước/PBS tách số đếm nghiêm ngặt (7 vs 5 loại P28):** {tgw5['desc1']['mean']:.3f} vs {tgw5['desc2']['mean']:.3f}; Welch p = {fp(tgw5['welch_p'])}, MW p = {fp(tgw5['mann_whitney_p'])}, Fisher p = {fp(results['categorical']['study_level_water_ctrl_strict_7v5']['fisher_p'])}.",
        f"- **Độ nhạy cận dưới LOD (N=22):** Welch p = {fp(tg22['welch_p'])}, MW p = {fp(tg22['mann_whitney_p'])}.",
        f"- **Kiểm định dữ liệu bị chặn (N=22):** Log-Rank χ² = {cens_res['logrank_chi2']:.2f} (p = {fp(cens_res['logrank_p'])}), Peto–Prentice χ² = {cens_res['peto_prentice_chi2']:.2f} (p = {fp(cens_res['peto_prentice_p'])}), Tobit 2-nhóm LR χ² = {tobit_2grp['lr_chi2']:.2f} (p = {fp(tobit_2grp['lr_p'])}).",
        f"- **Nội bài ghép cặp:** P02 Gram Wilcoxon p = {fp(results['two_group']['p02_paired_gram']['wilcoxon_p'])}; P02 Matrix Wilcoxon p = {fp(results['two_group']['p02_paired_matrix']['wilcoxon_p'])}; P10 Jets Wilcoxon p = {fp(results['two_group']['p10_paired_jets_k12']['wilcoxon_p'])}.",
        "",
        "## 3. Kiểm định >= 3 nhóm",
        f"- **Cấp nghiên cứu 3 tầng (N=20: 7 vs 2 vs 11):** Kruskal–Wallis H = {results['multi_group']['study_level_3strata_kw_uncensored_20']['H']:.3f}, p = {fp(results['multi_group']['study_level_3strata_kw_uncensored_20']['p'])}, ε² = {results['multi_group']['study_level_3strata_kw_uncensored_20']['epsilon_sq']:.3f} (N=22: H = {results['multi_group']['study_level_3strata_kw_lod22']['H']:.3f}, p = {fp(results['multi_group']['study_level_3strata_kw_lod22']['p'])}).",
        f"- **P05 Bảng 2 ANOVA:** F(3, 20) = {results['multi_group']['p05_table2_anova_n6']['F']:.2f}, p = {fp(results['multi_group']['p05_table2_anova_n6']['p'])} (n=3: F(3, 8) = {results['multi_group']['p05_table2_anova_n3_sens']['F']:.2f}, p = {fp(results['multi_group']['p05_table2_anova_n3_sens']['p'])}).",
        f"- **P10 Balanced 2-Way Blocked ANOVA:** jets × volume F(3, 14) = {p10_2w['interaction_jets_x_volume']['F']:.2f}, p = {fp(p10_2w['interaction_jets_x_volume']['p'])}.",
        "",
        "## 4. Hồi quy Đa biến Cấp Nghiên cứu (Mở khóa) & Nội bài",
        f"- **OLS cấp nghiên cứu độc lập (N=14, 7 cụm rắn, df=10):** R² = {sl_ols_14['R2']:.3f}, adj_R² = {sl_ols_14['adj_R2']:.3f}, F = {sl_ols_14['F']:.2f} (p = {fp(sl_ols_14['F_p'])}), max_leverage = {sl_ols_14['max_leverage']:.3f}, Shapiro p = {fp(sl_ols_14['resid_shapiro_p'])}, BP p = {fp(sl_ols_14['bp_p'])}.",
        f"- **LOSO cho OLS (7 rắn & 14 toàn kho):** β_solid 7-rắn [{ols_loso_solid7['beta_solid_min']:.3f}, {ols_loso_solid7['beta_solid_max']:.3f}]; 14 toàn kho [{ols_loso_all14['beta_solid_min']:.3f}, {ols_loso_all14['beta_solid_max']:.3f}], min rank = {ols_loso_all14['min_rank']}.",
        f"- **Tobit MLE đa biến cấp nghiên cứu (N=16, gồm P08, P15, P21):** LR χ² = {sl_tobit_16['lr_chi2']:.2f} (p = {fp(sl_tobit_16['lr_p'])}), σ = {sl_tobit_16['sigma']:.3f}.",
        f"- **LOSO cho Tobit MLE (7 rắn & 16 toàn kho):** β_solid 7-rắn [{tobit_loso_solid7['beta_solid_min']:.3f}, {tobit_loso_solid7['beta_solid_max']:.3f}] (max Wald p = {fp(tobit_loso_solid7['max_p_wald'])}); 16 toàn kho [{tobit_loso_all16['beta_solid_min']:.3f}, {tobit_loso_all16['beta_solid_max']:.3f}] (max Wald p = {fp(tobit_loso_all16['max_p_wald'])}, min Hessian eig = {tobit_loso_all16['min_hessian_eig']:.3f}).",
        "",
        "## 5. Bảng chéo (Fisher's Exact & Chi-square)",
        f"- **Cấp nghiên cứu (N=22):** {results['categorical']['study_level_matrix_vs_3log_22']['observed']}, Fisher p = {fp(results['categorical']['study_level_matrix_vs_3log_22']['fisher_p'])}, V = {results['categorical']['study_level_matrix_vs_3log_22']['cramers_v']:.3f} (N=20: Fisher p = {fp(results['categorical']['study_level_uncensored_20']['fisher_p'])}; alt 4 bài: {fp(results['categorical']['study_level_alt_rep_20']['fisher_p'])}; alt 6 bài: {fp(results['categorical']['study_level_alt_rep_6studies_20']['fisher_p'])}; nước/PBS 7v6: {fp(results['categorical']['study_level_water_ctrl_only']['fisher_p'])}; nước/PBS 7v5: {fp(results['categorical']['study_level_water_ctrl_strict_7v5']['fisher_p'])}).",
        f"- **Cấp điều kiện thăm dò (N={results['categorical']['condition_matrix_vs_3log']['n_total']}):** {results['categorical']['condition_matrix_vs_3log']['observed']}, χ² = {results['categorical']['condition_matrix_vs_3log']['chi2_uncorrected']:.2f} (p = {fp(results['categorical']['condition_matrix_vs_3log']['chi2_p'])}), Fisher p = {fp(results['categorical']['condition_matrix_vs_3log']['fisher_p'])}.",
    ]
    STATS_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Saved {STATS_JSON}, {STATS_MD}, and 7 figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
