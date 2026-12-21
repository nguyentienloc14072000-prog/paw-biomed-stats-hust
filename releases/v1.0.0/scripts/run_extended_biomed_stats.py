"""Stage 1A. Study-level inference and internal validation of PAW outcomes."""

from __future__ import annotations

import atexit
import hashlib
import os
import json
import math
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

# Keep the font cache writable even in read-only user profiles.
if "MPLCONFIGDIR" not in os.environ:
    _font_cache = TemporaryDirectory(prefix="paw_mpl_")
    atexit.register(_font_cache.cleanup)
    os.environ["MPLCONFIGDIR"] = _font_cache.name

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
import scipy
from scipy import integrate, optimize, special, stats

if __package__:
    from . import run_statistical_analysis as original
else:
    import run_statistical_analysis as original


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUTPUT = ROOT / "output"
FIGURE = "fig8_calibration_risk_v2.png"
JSON_OUT = "biomed_stats_v2.json"
RANDOM_SEED = 42
B = 10_000
ALPHA = 0.05
TARGET_POWER = 0.80
TARGET = 3.0
Z = stats.norm.ppf(1 - ALPHA / 2)
GROUPS = ("Planktonic_or_Insitu", "Solid_Food_Offsite")
Y = "primary_log_reduction"
LOD = "right_censored"
SOLID = "is_solid_offsite"
PREDICTORS = ["ph", "contact_time_min", SOLID]
STRATA = ["matrix_stratum", "control_type", "is_preprint"]
FOCUS = {
    "P33": "Giữ chênh lệch âm nhỏ so với nước. Cắt về 0 sẽ làm tăng ước lượng.",
    "P02": "Giữ một trung bình đại diện đã kiểm toán, tránh tăng trọng số theo số dòng.",
    "P11": "Giữ đáp ứng thấp ở huyền phù. Giá trị này phản ánh biến thiên nội nhóm.",
    "P04": "Giữ ước lượng xấp xỉ của bản tiền ấn phẩm và kiểm tra khi loại bài.",
    "P21": "Dùng cận dưới cho kiểm tra độ nhạy, dùng hàm sống cho Tobit và nhãn đạt cho phân loại.",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_inputs():
    names = ["paw_master_dataset", "paw_study_level", "papers_catalog"]
    paths = [DATA / f"{name}.csv" for name in names]
    master, study, catalog = [pd.read_csv(path, encoding="utf-8-sig") for path in paths]
    require([master.shape, study.shape, catalog.shape] == [(120, 43), (22, 14), (40, 26)],
            "Unexpected audited data dimensions")
    for frame, key in [(master, "obs_id"), (study, "study_id"), (catalog, "paper_id")]:
        require(frame[key].notna().all() and frame[key].is_unique, f"Invalid key {key}")
    require(set(master.study_id) == set(study.study_id) <= set(catalog.paper_id), "Study mismatch")
    require(set(study.matrix_binary) == set(GROUPS), "Unexpected matrix group")
    for frame, outcome in [(master, "log_reduction"), (study, Y)]:
        require(frame.censor_flag.isin(["approx", "exact", LOD]).all(), "Unexpected censor flag")
        require(np.isfinite(frame[outcome]).all(), "Missing outcome")
        require(frame.loc[frame.censor_flag == LOD, outcome].ge(TARGET).all(),
                "Censored threshold label is ambiguous")
        require(frame.effective_3log.eq(frame[outcome].ge(TARGET)).all(), "Inconsistent labels")
    base_path = OUTPUT / "stats_results.json"
    if not base_path.exists():
        OUTPUT.mkdir(parents=True, exist_ok=True)
        original.main()
    baseline = json.loads(base_path.read_text(encoding="utf-8-sig"))
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [*paths, base_path]}
    return master, study, catalog, baseline, hashes


def missing_table(frame):
    return {key: {"n_missing": int(count), "percent": 100 * count / len(frame)}
            for key, count in frame.isna().sum().items()}


def missing_tests(frame, variable):
    # Condition on the number missing. Midranks preserve ties at reported bounds.
    missing = frame[variable].isna()
    # Select labels explicitly: pandas treats a list of booleans as a mask.
    counts = pd.crosstab(frame.matrix_binary, missing).reindex(index=GROUPS, columns=[True, False])
    odds, fisher = stats.fisher_exact(counts.to_numpy())
    absent, observed = frame.loc[missing, Y], frame.loc[~missing, Y]
    u, p = stats.mannwhitneyu(absent, observed, alternative="two-sided")
    n, k = len(frame), len(absent)
    ranks = stats.rankdata(frame[Y])
    center = k * (n + 1) / 2
    deviation = abs(ranks[missing].sum() - center)
    ranksums = np.fromiter((sum(sample) for sample in combinations(ranks, k)), dtype=float)
    return {
        "n": n, "missing_ids": frame.loc[missing, "study_id"].tolist(),
        "rows": GROUPS, "columns": ["missing", "reported"], "counts": counts.to_numpy(),
        "odds_ratio_missing": odds, "fisher_p": fisher,
        "median_missing": absent.median(), "median_reported": observed.median(),
        "mann_whitney_U_missing": u, "mann_whitney_p_scipy_auto": p,
        "permutations": len(ranksums),
        "mann_whitney_p_exact_permutation": np.mean(np.abs(ranksums - center) >= deviation),
        "interpretation": "Kiểm tra liên hệ với các biến quan sát. MAR và MNAR không định danh được.",
    }


def audit_missing(master, study, uncensored):
    return {
        "master": missing_table(master), "study": missing_table(study),
        "ph_missing_rows_by_study": master.ph.isna().groupby(master.study_id).sum().to_dict(),
        "tests": {
            name: {key: missing_tests(group, key) for key in ("ph", "activation_time_min")}
            for name, group in [("all_lower_bounds", study), ("uncensored", uncensored)]
        },
    }


def fences(frame):
    q1, q3 = frame[Y].quantile([0.25, 0.75])
    margin = 1.5 * (q3 - q1)
    outside = ~frame[Y].between(q1 - margin, q3 + margin)
    return {"n": len(frame), "q1": q1, "q3": q3, "iqr": q3 - q1,
            "lower": q1 - margin, "upper": q3 + margin,
            "flagged": frame.loc[outside, "study_id"].tolist()}


def group_values(frame, field=Y):
    return [frame.loc[frame.matrix_binary.eq(key), field].to_numpy(float) for key in GROUPS]


def audit_extremes(study, uncensored):
    result = {}
    for name, frame in [("uncensored", uncensored), ("all_lower_bounds", study)]:
        groups = {key: fences(sub) for key, sub in frame.groupby("matrix_binary")}
        overall = fences(frame)
        checks = {}
        for sid, reason in FOCUS.items():
            record = study.loc[study.study_id.eq(sid)].iloc[0]
            included = sid in frame.study_id.values
            checks[sid] = {
                "reported": record[Y], "censor_flag": record.censor_flag, "included": included,
                "overall_flag": sid in overall["flagged"] if included else None,
                "group_flag": sid in groups[record.matrix_binary]["flagged"] if included else None,
                "decision": reason,
            }
            if included:
                a, b = group_values(frame[frame.study_id != sid])
                checks[sid].update(difference_if_omitted=a.mean() - b.mean(),
                                   welch_p_if_omitted=stats.ttest_ind(a, b, equal_var=False).pvalue)
        result[name] = {"overall": overall, "by_matrix": groups, "focus": checks}
    return result


def percentile(values):
    return np.quantile(values, [ALPHA / 2, 1 - ALPHA / 2])


def interval(value, se, critical=Z):
    return [value - critical * se, value + critical * se]


def standardized_ci(d, n1, n2):
    """Invert the pooled noncentral t distribution for the population d."""
    scale = math.sqrt(1 / n1 + 1 / n2)
    df = n1 + n2 - 2
    return [scale * optimize.brentq(lambda nc: stats.nct.cdf(d / scale, df, nc) - prob, -50, 50)
            for prob in (1 - ALPHA / 2, ALPHA / 2)]


def median_ci(sample):
    # Individual coverage >= 97.5% for a simultaneous Bonferroni contrast.
    n = len(sample)
    cut = max(k for k in range(n // 2) if 2 * stats.binom.cdf(k, n, 0.5) <= ALPHA / 2)
    return np.sort(sample)[[cut, -cut - 1]]


def continuous(uncensored):
    a, b = group_values(uncensored)
    n1, n2 = len(a), len(b)
    test = original.two_group_compare(a, b, *GROUPS)
    welch = stats.ttest_ind(a, b, equal_var=False)
    se = math.sqrt(a.var(ddof=1) / n1 + b.var(ddof=1) / n2)
    pooled = math.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
    diff = a.mean() - b.mean()
    rng = np.random.default_rng(RANDOM_SEED)
    left = rng.choice(a, (B, n1))
    right = rng.choice(b, (B, n2))
    boot_diff = left.mean(1) - right.mean(1)
    boot_pool = np.sqrt(((n1 - 1) * left.var(1, ddof=1) + (n2 - 1) * right.var(1, ddof=1))
                        / (n1 + n2 - 2))
    require((boot_pool > 0).all(), "Degenerate pooled bootstrap variance")
    boot_r = np.sign(left[:, :, None] - right[:, None, :]).mean(axis=(1, 2))
    placements = np.sign(a[:, None] - b)
    rank_se = math.sqrt(placements.mean(1).var(ddof=1) / n1 + placements.mean(0).var(ddof=1) / n2)
    d, rank = test["cohen_d"], test["rank_biserial_r"]
    ma, mb = median_ci(a), median_ci(b)

    def mean_ci(sample, boot):
        return {"estimate": sample.mean(),
                "t_ci95": interval(sample.mean(), stats.sem(sample), stats.t.ppf(.975, len(sample)-1)),
                "bootstrap_ci95": percentile(boot.mean(1))}

    return {
        "comparison": test, "pooled_sd": pooled, "welch_df": welch.df, "welch_se": se,
        "mean_group1": mean_ci(a, left), "mean_group2": mean_ci(b, right),
        "mean_difference": {"estimate": diff, "welch_ci95": welch.confidence_interval(),
                            "bootstrap_ci95": percentile(boot_diff)},
        "median_difference": {"estimate": np.median(a) - np.median(b),
                              "gaussian_asymptotic_ci95": interval(np.median(a) - np.median(b),
                                                                     math.sqrt(np.pi / 2) * se),
                              "order_stat_bonferroni_ci95": [ma[0] - mb[1], ma[1] - mb[0]],
                              "bootstrap_ci95": percentile(np.median(left, 1) - np.median(right, 1))},
        "cohen_d": {"estimate": d, "pooled_nct_ci95": standardized_ci(d, n1, n2),
                    "bootstrap_ci95": percentile(boot_diff / boot_pool)},
        "rank_biserial_r": {"estimate": rank, "placement_normal_ci95": np.clip(interval(rank, rank_se), -1, 1),
                            "bootstrap_ci95": percentile(boot_r)},
    }


def wilson(hits, n):
    return stats.binomtest(int(hits), int(n)).proportion_ci(method="wilson")


def dichotomous(study):
    rng = np.random.default_rng(RANDOM_SEED)
    a, b = group_values(study, "effective_3log")
    rates, bootstrap = [], []
    for sample in (a, b):
        simulated = rng.choice(sample, (B, len(sample))).mean(1)
        bootstrap.append(simulated)
        rates.append({"n": len(sample), "hits": int(sample.sum()), "estimate": sample.mean(),
                      "wilson_ci95": wilson(sample.sum(), len(sample)),
                      "bootstrap_ci95": percentile(simulated)})
    p, q = a.mean(), b.mean()
    low1, high1 = rates[0]["wilson_ci95"]
    low2, high2 = rates[1]["wilson_ci95"]
    lower = p - q - math.hypot(p - low1, high2 - q)
    upper = p - q + math.hypot(high1 - p, q - low2)
    table = np.array([[s.sum(), len(s) - s.sum()] for s in (a, b)], dtype=int)
    odds, fisher = stats.fisher_exact(table)
    exact = stats.contingency.odds_ratio(table, kind="conditional")
    log_se = math.sqrt((1 / table).sum())
    # Continuity correction only for a separate bootstrap sensitivity estimate.
    def corrected_odds(proportion, n):
        return (proportion * n + .5) / ((1 - proportion) * n + .5)

    ra, rb = bootstrap
    # Include N=22 Fisher sensitivity when P14 ("approx 3.0") fails (< 3.0)
    study_p14_fail = study.copy()
    study_p14_fail.loc[study_p14_fail.study_id.eq("P14"), "effective_3log"] = 0
    tab_p14 = np.array(
        [[s.sum(), len(s) - s.sum()] for s in group_values(study_p14_fail, "effective_3log")],
        dtype=int,
    )
    _, fisher_p14_fail = stats.fisher_exact(tab_p14)

    return {
        "groups": rates, "rows": GROUPS, "columns": ["ge_3log", "lt_3log"],
        "observed": table, "fisher_p": fisher,
        "p14_boundary_sensitivity_n22": {
            "observed_p14_fail": tab_p14,
            "fisher_p": fisher_p14_fail,
        },
        "risk_difference": {"estimate": p - q, "newcombe_ci95": [lower, upper],
                            "bootstrap_ci95": percentile(ra - rb)},
        "odds_ratio_pass": {"estimate": odds, "log_wald_ci95": np.exp(interval(np.log(odds), log_se)),
                            "conditional_mle": exact.statistic, "conditional_exact_ci95": exact.confidence_interval(),
                            "corrected_estimate": corrected_odds(p, len(a)) / corrected_odds(q, len(b)),
                            "bootstrap_corrected_ci95": percentile(corrected_odds(ra, len(a)) / corrected_odds(rb, len(b))),
                            "bootstrap_zero_cell_fraction": np.mean((ra == 1) | (ra == 0) | (rb == 0) | (rb == 1))},
        "odds_ratio_fail_baseline": {"estimate": 1 / odds,
                                     "log_wald_ci95": np.exp(interval(-np.log(odds), log_se))},
    }


def power_analysis(contrast, binary):
    test = contrast["comparison"]
    n1, n2 = test["desc1"]["n"], test["desc2"]["n"]
    observed_d = test["cohen_d"]

    def scenario(df, scale):
        critical = stats.t.ppf(1 - ALPHA / 2, df)

        def power(d):
            nc = d / scale
            # Condition on the chi-square denominator of a noncentral t.
            # This avoids an unstable far-tail nct.cdf on some SciPy builds.
            def conditional(v):
                boundary = critical * math.sqrt(v / df)
                tails = special.ndtr(nc - boundary) + special.ndtr(-nc - boundary)
                return tails * stats.chi2.pdf(v, df)

            return integrate.quad(conditional, 0, np.inf, epsabs=1e-11)[0]

        mdes = optimize.brentq(lambda d: power(d) - TARGET_POWER, 0, 4)
        return {"df": df, "noncentrality": observed_d / scale, "achieved_power": power(observed_d),
                "power_at_rounded_d": power(round(observed_d, 2)),
                "mdes_d": mdes, "mdes_log10": mdes * contrast["pooled_sd"]}

    first, second = binary["groups"]
    na, nb = first["n"], second["n"]
    p, q = first["estimate"], second["estimate"]
    reject = np.zeros((na + 1, nb + 1), dtype=bool)
    for i, j in np.ndindex(reject.shape):
        reject[i, j] = stats.fisher_exact([[i, na - i], [j, nb - j]]).pvalue <= ALPHA
    rng = np.random.default_rng(RANDOM_SEED)
    hits = reject[rng.binomial(na, p, B), rng.binomial(nb, q, B)]
    exact = stats.binom.pmf(np.arange(na + 1), na, p) @ reject @ stats.binom.pmf(np.arange(nb + 1), nb, q)
    return {
        "alpha_two_sided": ALPHA, "target_power": TARGET_POWER, "n1": n1, "n2": n2,
        "observed_d": observed_d, "rounded_d": round(observed_d, 2),
        "pooled": scenario(n1 + n2 - 2, math.sqrt(1 / n1 + 1 / n2)),
        "welch_approx": scenario(contrast["welch_df"], contrast["welch_se"] / contrast["pooled_sd"]),
        "fisher": {"rejections": hits.sum(), "mc_power": hits.mean(), "mc_se": hits.std(ddof=1) / math.sqrt(B),
                   "mc_wilson_ci95": wilson(hits.sum(), B), "enumerated_power": exact},
    }


def fit_latent(x, y, censored):
    """Gaussian MLE with individual lower bounds, also used in reduced samples.

    In (beta/sigma, 1/sigma) coordinates the negative log likelihood is convex.
    Its uncensored quadratic term and the log precision ensure a unique finite
    minimum when the uncensored design has full rank and positive residual SS.
    """
    observed = ~censored
    xu, yu = x[observed], y[observed]
    beta, _, rank, _ = np.linalg.lstsq(xu, yu, rcond=None)
    if rank < x.shape[1]:
        raise ValueError("rank_deficient_uncensored")
    sigma = np.sqrt(np.mean((yu - xu @ beta) ** 2))
    if sigma < 1e-9:
        raise ValueError("zero_residual_variance")
    if not censored.any():
        return beta, sigma

    n = len(yu)
    normal = np.column_stack([xu, -yu])
    tail = np.column_stack([x[censored], -y[censored]])
    gram = normal.T @ normal

    def loss(theta):
        residual = normal @ theta
        return residual @ residual / 2 - n * np.log(theta[-1]) - special.log_ndtr(tail @ theta).sum()

    theta = np.append(beta, 1.) / sigma
    for _ in range(80):
        z = tail @ theta
        mills = np.exp(-0.5 * z**2 - 0.5 * np.log(2 * np.pi) - special.log_ndtr(z))
        grad = normal.T @ (normal @ theta) - tail.T @ mills
        grad[-1] -= n / theta[-1]
        curvature = mills * (mills + z)
        hess = gram + (tail.T * curvature) @ tail
        hess[-1, -1] += n / theta[-1]**2
        step = np.linalg.solve(hess, grad)
        decrement = grad @ step
        if 0 <= decrement < 1e-15:
            return theta[:-1] / theta[-1], 1 / theta[-1]
        rate = 1.
        current = loss(theta)
        while rate > 1e-10:
            candidate = theta - rate * step
            if candidate[-1] > 0 and loss(candidate) <= current - 1e-4 * rate * decrement + 1e-13:
                theta = candidate
                break
            rate /= 2
        else:
            raise RuntimeError("Newton step failed")
    raise RuntimeError("Tobit did not converge")


def bootstrap_solid(x, y, censored):
    """Unstratified pairs bootstrap. Report and redraw non-identifiable samples."""
    rng = np.random.default_rng(RANDOM_SEED)
    estimates, rejected = [], Counter()
    while len(estimates) < B:
        idx = rng.integers(0, len(y), len(y))
        try:
            beta, _ = fit_latent(x[idx], y[idx], censored[idx])
        except ValueError as exc:
            rejected[str(exc)] += 1
            require(rejected.total() < B, "Too many singular study resamples")
            continue
        estimates.append(beta[-1])
    return {"bootstrap_ci95": percentile(estimates), "valid": len(estimates),
            "attempted": len(estimates) + rejected.total(), "rejected": dict(rejected)}


def errors(actual, predicted):
    residual = actual - predicted
    return {"n": len(actual), "rmse": np.sqrt(np.mean(residual**2)), "mae": np.mean(abs(residual)),
            "r2": 1 - residual @ residual / np.sum((actual - actual.mean())**2)}


def errors_with_ci(actual, predicted):
    """Compute LOOCV error metrics plus paired bootstrap 95% CIs on out-of-fold predictions."""
    res = errors(actual, predicted)
    rng = np.random.default_rng(RANDOM_SEED)
    n = len(actual)
    rmses, maes, r2s = [], [], []
    rejected = 0
    while len(r2s) < B:
        idx = rng.integers(0, n, n)
        ya, yp = actual[idx], predicted[idx]
        denom = float(np.sum((ya - ya.mean()) ** 2))
        if denom <= 1e-12:
            rejected += 1
            require(rejected < B, "Degenerate LOOCV bootstrap target")
            continue
        r = ya - yp
        rmses.append(float(np.sqrt(np.mean(r**2))))
        maes.append(float(np.mean(np.abs(r))))
        r2s.append(float(1.0 - (r @ r) / denom))
    res.update({
        "rmse_ci95": percentile(rmses),
        "mae_ci95": percentile(maes),
        "r2_ci95": percentile(r2s),
        "bootstrap_method": "Paired resampling of fixed out-of-fold predictions, conditional on fits",
        "bootstrap_rejected": int(rejected),
    })
    return res


def model(frame, kind):
    features = frame[PREDICTORS]
    x = np.column_stack([np.ones(len(frame)), features.to_numpy(float)])
    y = frame[Y].to_numpy(float)
    censored = frame.censor_flag.eq(LOD).to_numpy()
    observed = ~censored
    is_tobit = kind == "tobit"
    if is_tobit:
        fit = original.tobit_right_censored(y, features, observed.astype(int))
        critical, se_field, ci_field = Z, "se", "wald_ci95"
    else:
        require(observed.all(), "OLS requires uncensored responses")
        fit = original.ols_full(y, features)
        critical = stats.t.ppf(1 - ALPHA / 2, fit["df_resid"])
        se_field, ci_field = "se_hc3", "hc3_ci95"
    coefficients = {c["term"]: c for c in fit["coefficients"]}
    beta = np.array([c["beta"] for c in coefficients.values()])
    for coef in coefficients.values():
        coef[ci_field] = interval(coef["beta"], coef[se_field], critical)
    fast_beta, fast_sigma = fit_latent(x, y, censored)
    np.testing.assert_allclose(fast_beta, beta, atol=1e-5, rtol=0)
    if is_tobit:
        np.testing.assert_allclose(fast_sigma, fit["sigma"], atol=1e-5)
    coefficients[SOLID].update(bootstrap_solid(x, y, censored))
    fitted = x @ beta
    rows = []
    # One row per study. Both initialization and variance use only the training set.
    ids = frame.study_id.to_numpy()
    for i, sid in enumerate(ids):
        train = ids != sid
        fold_beta, fold_sigma = fit_latent(x[train], y[train], censored[train])
        mu = x[i] @ fold_beta
        row = {
            "study_id": sid, "matrix_binary": frame.matrix_binary.iloc[i],
            "train_n": int(train.sum()), "train_censored": int(censored[train].sum()),
            "censor_flag": frame.censor_flag.iloc[i], "observed_or_bound": y[i],
            "fitted": fitted[i], "mu": mu, "beta_solid": fold_beta[-1],
        }
        if is_tobit:
            row.update(sigma=fold_sigma, probability=special.ndtr((mu - TARGET) / fold_sigma),
                       y_true=int(y[i] >= TARGET))
        rows.append(row)
    predicted = np.array([r["mu"] for r in rows])
    result = {
        "n": len(frame), "n_censored": int(censored.sum()), "coefficients": coefficients,
        "in_sample": errors(y[observed], fitted[observed]),
        "loocv": errors_with_ci(y[observed], predicted[observed]), "folds": rows,
    }
    uncensored_rows = [r for r in rows if r["censor_flag"] != LOD]
    total_sse = float(sum((r["observed_or_bound"] - r["mu"]) ** 2 for r in uncensored_rows))
    row_by_id = {r["study_id"]: r for r in uncensored_rows}
    study_contribs = {}
    for target_id in ("P11", "P26"):
        if target_id in row_by_id:
            r = row_by_id[target_id]
            resid = float(r["observed_or_bound"] - r["mu"])
            sq_err = float(resid ** 2)
            study_contribs[target_id] = {
                "obs": float(r["observed_or_bound"]),
                "pred": float(r["mu"]),
                "residual": resid,
                "sq_err": sq_err,
                "sse_share_pct": float(100.0 * sq_err / total_sse) if total_sse > 0 else None,
            }
    if "P11" in study_contribs and "P26" in study_contribs:
        comb_sq = float(study_contribs["P11"]["sq_err"] + study_contribs["P26"]["sq_err"])
        study_contribs["P11_plus_P26"] = {
            "sq_err": comb_sq,
            "sse_share_pct": float(100.0 * comb_sq / total_sse) if total_sse > 0 else None,
        }
    result["loocv_error_contributions"] = {
        "n_uncensored": len(uncensored_rows),
        "total_sse": total_sse,
        **study_contribs,
    }
    if is_tobit:
        result.update(sigma=fit["sigma"], loglik=fit["loglik_full"], lr_p=fit["lr_p"])
    else:
        result.update(df_resid=fit["df_resid"], residual_standard_error=fit["RMSE"], global_p=fit["F_p"])
    return result


def model_precision(tobit):
    n, k = tobit["n"], len(PREDICTORS)
    hits = sum(row["y_true"] for row in tobit["folds"])
    # Local fixed-information approximation only, not a prospective design.
    def normal_power(z):
        return stats.norm.sf(Z - z) + stats.norm.cdf(-Z - z)

    detectable = optimize.brentq(lambda z: normal_power(z) - TARGET_POWER, 0, 10)
    return {
        "n": n, "slopes": k, "parameters_including_sigma": k + 2, "studies_per_slope": n / k,
        "linear_design_df": n - k - 1, "n_minus_all_parameters": n - k - 2,
        "binary_context_only": {"events": hits, "non_events": n - hits, "epv": hits / k,
                                "non_events_per_slope": (n - hits) / k},
        "local_wald": {
            key: {"power_at_observed_beta": normal_power(abs(coef["wald_z"])),
                  "mdes_abs_beta": detectable * coef["se"]}
            for key, coef in tobit["coefficients"].items() if key in PREDICTORS
        },
    }


def confusion(frame, cutoff):
    truth = frame.y_true.to_numpy(bool)
    positive = frame.probability.to_numpy() >= cutoff
    tp, fp = int(sum(positive & truth)), int(sum(positive & ~truth))
    tn, fn = int(sum(~positive & ~truth)), int(sum(~positive & truth))

    def ratio(num, den):
        return num / den if den else None

    return {"cutoff": cutoff, "n": len(frame), "tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "sensitivity": ratio(tp, tp + fn),
            "sensitivity_ci95": wilson(tp, tp + fn) if (tp + fn) else None,
            "specificity": ratio(tn, tn + fp),
            "specificity_ci95": wilson(tn, tn + fp) if (tn + fp) else None,
            "ppv": ratio(tp, tp + fp),
            "ppv_ci95": wilson(tp, tp + fp) if (tp + fp) else None,
            "npv": ratio(tn, tn + fn),
            "npv_ci95": wilson(tn, tn + fn) if (tn + fn) else None,
            "f1": ratio(2 * tp, 2 * tp + fp + fn),
            "fp_ids": frame.loc[positive & ~truth, "study_id"].tolist(),
            "fn_ids": frame.loc[~positive & truth, "study_id"].tolist()}


def classify(tobit):
    frame = pd.DataFrame(tobit["folds"])
    y, p = frame.y_true.to_numpy(), frame.probability.to_numpy()
    a, b = p[y == 1], p[y == 0]

    def auc(pos, neg):
        pairs = pos[..., :, None] - neg[..., None, :]
        return ((pairs > 0) + .5 * (pairs == 0)).mean(axis=(-1, -2))

    rng = np.random.default_rng(RANDOM_SEED)
    distribution = auc(rng.choice(a, (B, len(a))), rng.choice(b, (B, len(b))))
    order = np.argsort(-p)
    ends = np.r_[np.diff(p[order]) != 0, True]
    tp = y[order].cumsum()[ends]
    recall = np.r_[0., tp / len(a)]
    precision = np.r_[1., tp / np.arange(1, len(p) + 1)[ends]]
    bins = []
    edges = np.linspace(0, 1, 5)
    membership = np.digitize(p, edges[1:-1])
    for j, (low, high) in enumerate(zip(edges[:-1], edges[1:])):
        selected = membership == j
        n, hits = int(selected.sum()), int(y[selected].sum())
        bins.append({"low": low, "high": high, "n": n, "hits": hits,
                     "predicted": p[selected].mean() if n else None,
                     "observed": hits / n if n else None,
                     "wilson_ci95": wilson(hits, n) if n else None})
    logits = special.logit(p)
    calibration_x = np.column_stack([np.ones(len(y)), logits])

    def score(coef):
        return calibration_x.T @ (special.expit(calibration_x @ coef) - y)

    calibration = optimize.root(score, [0., 1.])
    require(calibration.success and np.linalg.norm(calibration.fun) < 1e-7, "Calibration fit failed")
    eta = calibration_x @ calibration.x
    p_hat = special.expit(eta)
    weights = p_hat * (1.0 - p_hat)
    cal_cov = np.linalg.inv((calibration_x.T * weights) @ calibration_x)
    cal_se = np.sqrt(np.diag(cal_cov))

    # Boundary sensitivity if P14 (approx 3.0 log10, vs PBS) is treated as failing (< 3.0)
    y_p14_fail = y.copy()
    y_p14_fail[frame.study_id.eq("P14").to_numpy()] = 0
    a_alt, b_alt = p[y_p14_fail == 1], p[y_p14_fail == 0]
    p14_alt_auroc = auc(a_alt, b_alt)
    p14_alt_brier = np.mean((p - y_p14_fail) ** 2)

    baseline = (sum(y) - y) / (len(y) - 1)
    by_matrix = frame.groupby("matrix_binary").y_true
    matrix_only = (by_matrix.transform("sum") - y) / (by_matrix.transform("size") - 1)

    def brier_ci(truth, prob):
        b_rng = np.random.default_rng(RANDOM_SEED)
        idx = b_rng.integers(0, len(truth), (B, len(truth)))
        scores = np.mean((prob[idx] - truth[idx]) ** 2, axis=1)
        return percentile(scores)

    brier_probs_matrix = matrix_only.to_numpy()
    # Fresh RNG stream so AUROC and Brier bootstrap sequences remain bit-for-bit unchanged.
    rng_pr = np.random.default_rng(RANDOM_SEED)
    pr_auprc_samples, pr_ap_samples = [], []
    f1_samples = {0.50: [], 0.70: []}
    y_boot_template = np.concatenate([np.ones(len(a), dtype=int), np.zeros(len(b), dtype=int)])
    for _ in range(B):
        p_pos_s = rng_pr.choice(a, len(a))
        p_neg_s = rng_pr.choice(b, len(b))
        p_boot = np.concatenate([p_pos_s, p_neg_s])
        ord_b = np.argsort(-p_boot)
        ends_b = np.r_[np.diff(p_boot[ord_b]) != 0, True]
        tp_b = y_boot_template[ord_b].cumsum()[ends_b]
        rec_b = np.r_[0.0, tp_b / len(a)]
        prec_b = np.r_[1.0, tp_b / np.arange(1, len(p_boot) + 1)[ends_b]]
        pr_auprc_samples.append(float(np.trapezoid(prec_b, rec_b)))
        pr_ap_samples.append(float(np.diff(rec_b) @ prec_b[1:]))
        for cutoff in (0.50, 0.70):
            pred_b = p_boot >= cutoff
            tp_c = int(np.sum(pred_b & (y_boot_template == 1)))
            fp_c = int(np.sum(pred_b & (y_boot_template == 0)))
            fn_c = int(np.sum((~pred_b) & (y_boot_template == 1)))
            denom_c = 2 * tp_c + fp_c + fn_c
            f1_samples[cutoff].append((2.0 * tp_c / denom_c) if denom_c > 0 else 0.0)

    thresholds = {}
    for cutoff in (0.50, 0.70):
        c_dict = confusion(frame, cutoff)
        c_dict["f1_ci95"] = percentile(f1_samples[cutoff])
        thresholds[f"{cutoff:.2f}"] = {
            **c_dict,
            "by_matrix": {key: confusion(group, cutoff) for key, group in frame.groupby("matrix_binary")},
        }
    return {
        "n": len(frame), "hits": y.sum(), "auroc": auc(a, b),
        "auroc_bootstrap_ci95": percentile(distribution),
        "auroc_bootstrap_method": "Stratified resampling of fixed out-of-fold predictions, conditional on fits",
        "auprc_trapezoid": np.trapezoid(precision, recall),
        "auprc_trapezoid_ci95": percentile(pr_auprc_samples),
        "average_precision": np.diff(recall) @ precision[1:],
        "average_precision_ci95": percentile(pr_ap_samples),
        "pr_f1_bootstrap_method": "Stratified percentile bootstrap (B=10000, seed=42) on fixed out-of-fold LOOCV probabilities, conditional on fitted models",
        "brier": np.mean((p - y)**2),
        "brier_ci95": brier_ci(y, p),
        "brier_loo_prevalence": np.mean((baseline - y)**2),
        "brier_loo_prevalence_ci95": brier_ci(y, baseline),
        "brier_loo_matrix_only": np.mean((matrix_only - y)**2),
        "brier_loo_matrix_only_ci95": brier_ci(y, brier_probs_matrix),
        "brier_bootstrap_method": "Paired resampling of fixed out-of-fold probabilities, conditional on fits",
        "matches_matrix_only_at_half": np.array_equal(matrix_only >= .5, p >= .5),
        "calibration": {
            "mean_predicted": p.mean(),
            "observed_rate": y.mean(),
            "gap": p.mean() - y.mean(),
            "intercept": calibration.x[0],
            "intercept_se": cal_se[0],
            "intercept_ci95": interval(calibration.x[0], cal_se[0]),
            "slope": calibration.x[1],
            "slope_se": cal_se[1],
            "slope_ci95": interval(calibration.x[1], cal_se[1]),
            "bins": bins,
        },
        "p14_boundary_sensitivity": {
            "note": "Recoding P14 (approx 3.0, PBS control) from pass (1) to fail (0) in N=16 LOOCV",
            "auroc": p14_alt_auroc,
            "brier": p14_alt_brier,
            "pass_hits": int(y_p14_fail.sum()),
        },
        "thresholds": thresholds,
    }


def subgroups(frame, outcome, fields):
    """Keep recorded controls distinct. Each study gets one vote in the weighted sensitivity."""
    summary = {}
    for field in fields:
        strata = {}
        for key, part in frame.groupby(field, dropna=False):
            values = part[outcome]
            q1, median, q3 = values.quantile([.25, .5, .75])
            by_study = part.groupby("study_id")[[outcome, "effective_3log"]].mean()
            strata[str(key)] = {
                "n": len(part), "n_studies": len(by_study), "study_ids": by_study.index.tolist(),
                "n_lod": part.censor_flag.eq(LOD).sum(), "mean": values.mean(),
                "sd": values.std() if len(part) > 1 else None,
                "q1": q1, "median": median, "q3": q3, "min": values.min(), "max": values.max(),
                "hits": part.effective_3log.sum(), "rate": part.effective_3log.mean(),
                "equal_study_mean": by_study[outcome].mean(),
                "equal_study_rate": by_study.effective_3log.mean(),
            }
        summary[field] = strata
    return summary


def bias_audit(master, study, catalog):
    enriched = study[["study_id", Y, "censor_flag"]].copy()
    enriched["year"] = enriched.study_id.map(catalog.set_index("paper_id").year)
    enriched["n_conditions"] = enriched.study_id.map(master.study_id.value_counts())
    require(enriched.notna().all().all(), "Incomplete publication metadata")
    uncensored = enriched.censor_flag.ne(LOD)
    estimates = {}
    for name, frame in [("all_lower_bounds", enriched), ("uncensored", enriched[uncensored])]:
        estimates[name] = {}
        for variable in ("year", "n_conditions"):
            rho, p = stats.spearmanr(frame[Y].abs(), frame[variable])
            # Shuffle study labels rather than individual conditions. Preserve ties.
            rng = np.random.default_rng(RANDOM_SEED)
            x = stats.rankdata(frame[Y].abs())
            z = stats.rankdata(frame[variable])
            x -= x.mean()
            z -= z.mean()
            shuffled = rng.permuted(np.broadcast_to(x, (B, len(x))), axis=1)
            extreme = (np.abs(shuffled @ z) >= abs(x @ z)).sum()
            estimates[name][variable] = {
                "n": len(x), "rho": rho, "asymptotic_p": p, "permutation_p": (1 + extreme) / (B + 1),
            }
    return {"study_data": enriched.to_dict(orient="records"), "spearman_abs_log_reduction": estimates}


def cross_check(result, baseline, eligible):
    """Validate shared estimates before publishing any files. Never source predictions from JSON."""
    reference = baseline["two_group"]["study_level_primary_uncensored_20"]
    actual = result["continuous"]["comparison"]
    for key in ["desc1", "desc2"]:
        for stat in ("n", "mean", "sd", "median", "q1", "q3"):
            np.testing.assert_allclose(actual[key][stat], reference[key][stat], atol=1e-12, rtol=0)
    for key in ("cohen_d", "rank_biserial_r", "welch_t", "welch_p", "mann_whitney_U", "mann_whitney_p"):
        np.testing.assert_allclose(actual[key], reference[key], atol=1e-12, rtol=0)
    binary = result["binary"]
    original_tab = baseline["categorical"]["study_level_matrix_vs_3log_22"]
    np.testing.assert_array_equal(binary["observed"][:, ::-1], original_tab["observed"])
    np.testing.assert_allclose(binary["fisher_p"], original_tab["fisher_p"])
    np.testing.assert_allclose(binary["odds_ratio_fail_baseline"]["estimate"], original_tab["odds_ratio"])
    solid = eligible.matrix_stratum.isin(["Food_produce_plant", "Food_animal_protein"])
    condition_tab = pd.crosstab(solid, eligible.effective_3log).to_numpy()
    np.testing.assert_array_equal(condition_tab, baseline["categorical"]["condition_matrix_vs_3log"]["observed"])
    regression = baseline["regression"]
    audit = {"condition_fail_pass": condition_tab, "shared_statistics_agree": True}
    for name, fit_key, fold_key in [
        ("ols", "study_level_ols_14", "study_level_ols_loso_all14"),
        ("tobit", "study_level_tobit_multivar_16", "study_level_tobit_loso_all16"),
    ]:
        current = result["models"][name]
        fit = regression[fit_key]
        require(sorted(row["study_id"] for row in current["folds"]) == fit["studies_included"],
                "Study inclusion diverges from the audited analysis")
        if name == "ols":
            fit = fit["model"]
            np.testing.assert_allclose(current["residual_standard_error"], fit["RMSE"])
            np.testing.assert_allclose(current["in_sample"]["r2"], fit["R2"])
        else:
            np.testing.assert_allclose(current["sigma"], fit["sigma"], atol=1e-5)
            np.testing.assert_allclose(current["loglik"], fit["loglik_full"], atol=1e-8)
        for row in fit["coefficients"]:
            coef = current["coefficients"][row["term"]]
            fields = ("beta", "se", "p") if name == "tobit" else ("beta", "se_hc3", "p_hc3")
            for field in fields:
                np.testing.assert_allclose(coef[field], row[field], rtol=0, atol=1e-5 if name == "tobit" else 1e-10)
        loo_ref = {r["omitted_study"]: r["beta_solid"] for r in regression[fold_key]["omitted_cases"]}
        gap = max(abs(r["beta_solid"] - loo_ref[r["study_id"]]) for r in current["folds"])
        require(gap < 1e-4, f"{name} omitted-study coefficients differ from baseline")
        audit[name] = {"beta_solid": current["coefficients"][SOLID]["beta"],
                       "reference_beta_solid": fit["coefficients"][-1]["beta"],
                       "max_abs_difference_loo_beta_solid": gap}
    return audit


def analyze():
    master, study, catalog, baseline, hashes = read_inputs()
    eligible = master[master.include_cross_study.eq(1)]
    uncensored = study[study.censor_flag.ne(LOD)]
    complete = study.dropna(subset=["ph", "contact_time_min"]).copy()
    complete[SOLID] = complete.matrix_binary.eq(GROUPS[1]).astype(float)
    exact_response = complete[complete.censor_flag.ne(LOD)]
    contrast = continuous(uncensored)
    binary = dichotomous(study)
    ols = model(exact_response, "ols")
    tobit = model(complete, "tobit")
    classification = classify(tobit)
    power = power_analysis(contrast, binary)
    power["multivariable"] = model_precision(tobit)
    fields = ["organism_group", *STRATA]
    result = {
        "metadata": {
            "seed": RANDOM_SEED, "B": B, "ci_level": 1 - ALPHA, "threshold_log10": TARGET,
            "dimensions": {"master": master.shape, "study": study.shape, "catalog": catalog.shape},
            "censor_counts": study.censor_flag.value_counts().to_dict(),
            "eligible_conditions": len(eligible),
            "excluded_from_cross_study": master.loc[master.include_cross_study.ne(1), "obs_id"].tolist(),
            "group_order": GROUPS, "predictors": PREDICTORS,
            "software": {"numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
                         "matplotlib": matplotlib.__version__},
            "input_sha256": hashes,
            "bootstrap": "Study percentile intervals. Stratify group contrasts by matrix, AUROC by outcome. "
                         "Refit regressions on complete study rows. RNG restarted at seed per analysis.",
        },
        "missingness": audit_missing(master, study, uncensored),
        "outliers": audit_extremes(study, uncensored),
        "continuous": contrast, "binary": binary, "power": power,
        "models": {"ols": ols, "tobit": tobit}, "classification": classification,
        "subgroups": {
            "all_conditions": subgroups(master, "log_reduction", fields),
            "eligible_conditions": subgroups(eligible, "log_reduction", fields),
            "study_lower_bounds": subgroups(study, Y, STRATA),
            "study_uncensored": subgroups(uncensored, Y, STRATA),
            "complete_cases": subgroups(complete, Y, STRATA),
        },
        "bias": bias_audit(master, study, catalog),
    }
    result["baseline_checks"] = cross_check(result, baseline, eligible)
    # Bacteria-targeted / non-fungal sensitivity excluding P26 (Aspergillus flavus spores)
    no_p26 = study[study.study_id.ne("P26")].copy()
    no_p26_unc = no_p26[no_p26.censor_flag.ne(LOD)].copy()
    a_np26, b_np26 = group_values(no_p26_unc)
    welch_np26 = stats.ttest_ind(a_np26, b_np26, equal_var=False)
    tab_np26 = np.array([[s.sum(), len(s) - s.sum()] for s in group_values(no_p26, "effective_3log")], dtype=int)
    _, fisher_np26 = stats.fisher_exact(tab_np26)
    comp_np26 = no_p26.dropna(subset=["ph", "contact_time_min"]).copy()
    comp_np26[SOLID] = comp_np26.matrix_binary.eq(GROUPS[1]).astype(float)
    x_np26 = np.column_stack([np.ones(len(comp_np26)), comp_np26[PREDICTORS].to_numpy(float)])
    tobit_np26 = original.tobit_right_censored(
        comp_np26[Y].to_numpy(float), comp_np26[PREDICTORS], comp_np26.censor_flag.ne(LOD).astype(int).to_numpy()
    )
    solid_np26 = [c for c in tobit_np26["coefficients"] if c["term"] == SOLID][0]
    result["p26_bacteria_only_sensitivity"] = {
        "note": "Sensitivity analysis excluding P26 (Aspergillus flavus fungal spores) to align scope with bacterial/indicator endpoints",
        "n_uncensored": int(len(no_p26_unc)),
        "welch_mean_diff": float(a_np26.mean() - b_np26.mean()),
        "welch_p": float(welch_np26.pvalue),
        "n_binary": int(len(no_p26)),
        "fisher_observed_pass_fail": tab_np26,
        "fisher_p": float(fisher_np26),
        "n_tobit": int(len(comp_np26)),
        "tobit_beta_solid": float(solid_np26["beta"]),
        "tobit_se_solid": float(solid_np26["se"]),
        "tobit_p_solid": float(solid_np26["p"]),
    }
    return result


def figure(result, destination):
    blue, red, ink, grey = "#1f4e78", "#c0504d", "#20364a", "#617484"
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.8, 6.5))
    fig.subplots_adjust(left=.075, right=.969, bottom=.245, top=.89, wspace=.27)
    for ax in (a, b):
        ax.set_box_aspect(1)
        ax.grid(True, color="#e3e9ed", linewidth=.7)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=5, colors=ink)
        for side in ("bottom", "left"):
            ax.spines[side].set_color("#a1b1be")
        ax.xaxis.set_major_formatter(FuncFormatter(original.vn_tick))
        ax.yaxis.set_major_formatter(FuncFormatter(original.vn_tick))

    frame = pd.DataFrame(result["models"]["tobit"]["folds"])
    a.set_title("A.  Dự báo ngoài mẫu của Tobit", loc="left", color=ink, pad=12, fontsize=12)
    a.plot([-.5, 7.5], [-.5, 7.5], "--", lw=1.3, color=grey)
    for group, marker, color, label in [
        (GROUPS[0], "o", blue, "Huyền phù / rửa tại chỗ"),
        (GROUPS[1], "s", red, "Thực phẩm rắn"),
    ]:
        part = frame[(frame.matrix_binary == group) & (frame.censor_flag != LOD)]
        a.scatter(part.mu, part.observed_or_bound, s=50, marker=marker, color=color,
                  edgecolor="white", linewidth=.8, label=label, zorder=4)
    for case in frame.itertuples():
        x, y = case.mu, case.observed_or_bound
        if case.censor_flag == LOD:
            a.scatter(x, y, s=59, marker="^", color="white", edgecolor=blue, zorder=4, linewidth=1.5)
            a.annotate("", xy=(x, y + .85), xytext=(x, y + .06),
                       arrowprops={"arrowstyle": "->", "color": blue, "lw": 1.5})
            offset = (-32, 10) if case.study_id == "P15" else (8, 3)
            a.annotate(case.study_id, (x, y), xytext=offset, textcoords="offset points", color=blue, fontsize=9)
        elif case.study_id in ("P11", "P26", "P28", "P30"):
            offset = (-29, 5) if case.study_id in ("P26", "P30") else (6, -11)
            a.annotate(case.study_id, (x, y), xytext=offset, textcoords="offset points", color=ink, fontsize=8.5)
    a.set(xlim=(-.5, 7.5), ylim=(-.5, 7.5), xticks=range(8), yticks=range(8),
          xlabel="Mức giảm dự báo LOOCV (log₁₀ CFU)", ylabel="Mức giảm quan sát hoặc cận dưới (log₁₀ CFU)")
    a.legend(loc="upper left", frameon=False, handletextpad=.4, labelspacing=.8)

    metrics = result["classification"]
    cal = metrics["calibration"]
    b.set_title("B.  Hiệu chuẩn xác suất đạt ≥ 3 log₁₀", loc="left", color=ink, pad=12, fontsize=12)
    b.plot([0, 1], [0, 1], "--", color=grey, lw=1.3)
    bins = [item for item in cal["bins"] if item["n"]]
    x = np.array([item["predicted"] for item in bins])
    y = np.array([item["observed"] for item in bins])
    ci = np.array([item["wilson_ci95"] for item in bins]).T
    b.errorbar(x, y, yerr=np.abs(ci - y), fmt="o-", color=blue, lw=1.8, markersize=7,
               capsize=5, ecolor="#7295b0", elinewidth=1.4, markeredgecolor="white", zorder=3)
    for item in bins:
        b.annotate(f'{item["hits"]}/{item["n"]}', (item["predicted"], item["observed"]),
                   xytext=(9, -3), textcoords="offset points", fontsize=9, color=ink, weight="bold")
    ticks = np.linspace(0, 1, 6)
    b.set(xlim=(-.04, 1.04), ylim=(-.04, 1.04), xticks=ticks, yticks=ticks,
          xlabel="Xác suất dự báo trung bình trong nhóm", ylabel="Tỷ lệ bài đạt ngưỡng")
    vn = original.vn
    first, second = metrics["thresholds"].values()
    footer = [
        (a, "Mũi tên chỉ cận dưới tại giới hạn phát hiện (LOD).",
         "Đường đứt nét biểu thị dự báo trùng với quan sát."),
        (b, f'AUROC = {vn(metrics["auroc"], 3)}     Brier = {vn(metrics["brier"], 3)}     KTC Wilson 95% theo nhóm',
         "     ".join(f'Ngưỡng {vn(r["cutoff"])}  ·  {r["fp"]} FP, {r["fn"]} FN' for r in (first, second))),
    ]
    for axis, top, bottom in footer:
        axis.text(0, -.245, top, transform=axis.transAxes, fontsize=9, color=ink)
        axis.text(0, -.309, bottom, transform=axis.transAxes, fontsize=9, color=ink)
    fig.savefig(destination, dpi=300, facecolor="white")
    plt.close(fig)


def native(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def main():
    import shutil
    result = analyze()
    payload = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False, default=native)
    figures = OUTPUT / "figures"
    reports = ROOT / "reports" / "figures"
    for folder in (figures, reports, DATA):
        folder.mkdir(parents=True, exist_ok=True)
    figure(result, figures / FIGURE)
    (OUTPUT / JSON_OUT).write_text(payload + "\n", encoding="utf-8")
    (DATA / JSON_OUT).write_text(payload + "\n", encoding="utf-8")
    copied = 0
    for png in sorted(figures.glob("*.png")):
        if png.name == "fig8_model_calibration_and_risk.png":
            continue
        shutil.copy2(png, reports / png.name)
        copied += 1
    print(f"OK: {JSON_OUT}, {FIGURE}, {copied} accessible PNG synchronized.")


if __name__ == "__main__":
    main()
