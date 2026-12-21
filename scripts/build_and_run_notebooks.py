"""Build and deterministically execute the 3 project Jupyter notebooks (RANDOM_SEED=42)."""

from __future__ import annotations

from pathlib import Path
import nbformat
from nbformat.v4 import new_markdown_cell, new_code_cell, new_notebook
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
NB_DIR = ROOT / "notebooks"


def make_nb(cells_spec: list[tuple[str, str]], out_path: Path) -> None:
    nb = new_notebook(cells=[])
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3 (.venv)",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {"name": "python", "version": "3.12"}
    for kind, src in cells_spec:
        nb.cells.append(new_markdown_cell(src) if kind == "md" else new_code_cell(src))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, str(out_path))

    client = NotebookClient(nb, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(NB_DIR)}})
    client.execute()
    nbformat.write(nb, str(out_path))
    print(f"Executed & saved: {out_path} ({len(nb.cells)} cells)")


def main() -> None:
    # ── Notebook 01: Data Audit, FAIR Check, Missingness (MCAR/MAR/MNAR), Outliers ──
    nb1 = [
        ("md", "# Notebook 01 — Kiểm toán Dữ liệu, Chuẩn FAIR, Dữ liệu Khuyết và Ngoại lai\n\n"
               "- **Học phần:** Phương pháp thống kê và dữ liệu y sinh\n"
               "- **Nguồn chân lý:** `data/processed/paw_master_dataset.csv`, `data/processed/paw_study_level.csv`, `data/processed/papers_catalog.csv`\n"
               "- **Hạt giống cố định:** `RANDOM_SEED = 42`"),
        ("code", "from pathlib import Path\n"
                 "import sys, json\n"
                 "import numpy as np\n"
                 "import pandas as pd\n"
                 "from scipy import stats\n\n"
                 "RANDOM_SEED = 42\n"
                 "np.random.seed(RANDOM_SEED)\n"
                 "ROOT = Path.cwd().parent if (Path.cwd().parent / 'data').exists() else Path.cwd()\n"
                 "sys.path.insert(0, str(ROOT / 'scripts'))\n"
                 "import run_extended_biomed_stats as ext\n\n"
                 "master, study, catalog, baseline, hashes = ext.read_inputs()\n"
                 "print(f'paw_master_dataset: {master.shape}')\n"
                 "print(f'paw_study_level:    {study.shape}')\n"
                 "print(f'papers_catalog:     {catalog.shape}')\n"
                 "print('SHA-256 paw_study_level.csv:', hashes['paw_study_level.csv'])"),
        ("md", "## 1. Đối chiếu quy trình sàng lọc 40 PDF -> 22 nghiên cứu độc lập sạch"),
        ("code", "audit_counts = catalog['codex_audit_status'].value_counts()\n"
                 "display_df = pd.DataFrame({'Trạng thái kiểm toán PDF': audit_counts.index, 'Số bài': audit_counts.values})\n"
                 "print(display_df.to_string(index=False))\n"
                 "assert set(study['study_id']) == set(master['study_id']), 'Study ID mismatch'\n"
                 "print('Cân bằng 2 nhóm cấp bài:', study['matrix_binary'].value_counts().to_dict())\n"
                 "print('Cân bằng trạng thái kiểm duyệt LOD:', study['censor_flag'].value_counts().to_dict())"),
        ("md", "## 2. Kiểm toán Dữ liệu Khuyết (Missingness) và Cơ chế MAR / MNAR"),
        ("code", "miss_master = ext.missing_table(master)\n"
                 "miss_study = ext.missing_table(study)\n"
                 "m_df = pd.DataFrame([{'variable': k, **v} for k, v in miss_master.items() if v['n_missing'] > 0]).sort_values('n_missing', ascending=False)\n"
                 "s_df = pd.DataFrame([{'variable': k, **v} for k, v in miss_study.items() if v['n_missing'] > 0]).sort_values('n_missing', ascending=False)\n"
                 "print('=== Biến khuyết ở cấp bài (paw_study_level.csv) ===')\n"
                 "print(s_df.to_string(index=False))\n"
                 "print('\\n=== Top 12 biến khuyết ở cấp điều kiện (paw_master_dataset.csv) ===')\n"
                 "print(m_df.head(12).to_string(index=False))\n\n"
                 "uncensored = study[study['censor_flag'] != 'right_censored']\n"
                 "for label, grp in [('N=22 (all_lower_bounds)', study), ('N=20 (uncensored)', uncensored)]:\n"
                 "    for var in ['ph', 'activation_time_min']:\n"
                 "        t = ext.missing_tests(grp, var)\n"
                 "        print(f\"{label} | {var}: missing={t['missing_ids']} | Fisher p={t['fisher_p']:.4f} | MW perm p={t['mann_whitney_p_exact_permutation']:.4f}\")\n\n"
                 "print('\\nKhuyết pH theo từng tầng nền mẫu (matrix_stratum):')\n"
                 "print(pd.crosstab(study['matrix_stratum'], study['ph'].isna(), margins=True))"),
        ("md", "## 3. Phát hiện Ngoại lai (1,5 × IQR) và Đánh giá Nhạy từng điểm Cực trị"),
        ("code", "ext_res = ext.audit_extremes(study, uncensored)\n"
                 "for scope in ['uncensored', 'all_lower_bounds']:\n"
                 "    ov = ext_res[scope]['overall']\n"
                 "    print(f\"{scope} overall fences: [{ov['lower']:.3f}, {ov['upper']:.3f}], flagged={ov['flagged']}\")\n"
                 "    for gname, ginfo in ext_res[scope]['by_matrix'].items():\n"
                 "        print(f\"  {gname}: [{ginfo['lower']:.3f}, {ginfo['upper']:.3f}], flagged={ginfo['flagged']}\")\n\n"
                 "focus_rows = []\n"
                 "for sid, info in ext_res['uncensored']['focus'].items():\n"
                 "    focus_rows.append({'study_id': sid, 'reported': info['reported'], 'flag': info['censor_flag'],\n"
                 "                       'diff_if_omitted': info.get('difference_if_omitted'), 'welch_p_if_omitted': info.get('welch_p_if_omitted')})\n"
                 "print('\\nKiểm tra ảnh hưởng loại từng điểm cực trị (tập N=20):')\n"
                 "print(pd.DataFrame(focus_rows).to_string(index=False))"),
    ]

    # ── Notebook 02: EDA, Descriptive, Two-group, Fisher 3-log & Power Analysis ──
    nb2 = [
        ("md", "# Notebook 02 — Phân tích Khám phá (EDA), Kiểm định Hai nhóm (MT1) và Lực kiểm định (Power)\n\n"
               "- **Mục tiêu:** Giải quyết **MT1** (so sánh Huyền phù/Tại chỗ vs Thực phẩm rắn tạo sẵn), kiểm tra giả định chuẩn/phương sai và tính toán Lực kiểm định (`1 - beta`) + MDES + Khoảng tin cậy Bootstrap 95% (`B = 10.000, seed = 42`)."),
        ("code", "from pathlib import Path\n"
                 "import sys\n"
                 "import numpy as np\n"
                 "import pandas as pd\n"
                 "from scipy import stats\n\n"
                 "RANDOM_SEED = 42\n"
                 "np.random.seed(RANDOM_SEED)\n"
                 "ROOT = Path.cwd().parent if (Path.cwd().parent / 'data').exists() else Path.cwd()\n"
                 "sys.path.insert(0, str(ROOT / 'scripts'))\n"
                 "import run_extended_biomed_stats as ext\n"
                 "import run_statistical_analysis as base\n\n"
                 "master, study, catalog, baseline, _ = ext.read_inputs()\n"
                 "uncensored = study[study['censor_flag'] != 'right_censored']\n"
                 "print('Thống kê mô tả theo phân tầng (N=22):')\n"
                 "print(study.groupby('matrix_stratum')['primary_log_reduction'].agg(['count', 'mean', 'std', 'median', 'min', 'max']).round(3))"),
        ("md", "## 1. Kiểm định Giả định & Chênh lệch Liên tục (N = 20) kèm 95% CI"),
        ("code", "a, b = ext.group_values(uncensored)\n"
                 "print('Shapiro-Wilk toàn kho N=20:', stats.shapiro(uncensored['primary_log_reduction']))\n"
                 "print('Levene 2 nhóm N=20:', stats.levene(a, b))\n"
                 "cont = ext.continuous(uncensored)\n"
                 "for k in ['mean_group1', 'mean_group2', 'mean_difference', 'median_difference', 'cohen_d', 'rank_biserial_r']:\n"
                 "    print(f'{k}:', cont[k])\n"
                 "print(f\"Welch t = {cont['comparison']['welch_t']:.4f}, p = {cont['comparison']['welch_p']:.4f} | MW U = {cont['comparison']['mann_whitney_U']}, p = {cont['comparison']['mann_whitney_p']:.4f}\")"),
        ("md", "## 2. Tỷ lệ Đạt Ngưỡng >= 3,0 log10 CFU, Phân tích Sống còn LOD (N = 22) và Độ nhạy P14"),
        ("code", "bina = ext.dichotomous(study)\n"
                 "for idx, gname in enumerate(ext.GROUPS):\n"
                 "    g = bina['groups'][idx]\n"
                 "    print(f\"{gname}: {g['hits']}/{g['n']} ({g['estimate']*100:.1f}%), Wilson 95% CI={[round(x,4) for x in g['wilson_ci95']]}\")\n"
                 "print('Risk difference:', bina['risk_difference'])\n"
                 "print('Fisher exact p:', round(bina['fisher_p'], 6))\n"
                 "print('P14 boundary sensitivity (N=22):', bina['p14_boundary_sensitivity_n22'])\n\n"
                 "delta = study['censor_flag'].ne('right_censored').astype(int).to_numpy()\n"
                 "g1 = study['matrix_binary'].eq('Planktonic_or_Insitu').astype(int).to_numpy()\n"
                 "surv = base.censored_logrank_peto(study['primary_log_reduction'].to_numpy(), delta, g1)\n"
                 "print('Log-Rank & Peto-Prentice (N=22 LOD):', {k: round(surv[k], 6) for k in ('logrank_chi2', 'logrank_p', 'peto_prentice_chi2', 'peto_prentice_p')})"),
        ("md", "## 3. Lực Kiểm định (Achieved Power), MDES và Monte Carlo Power cho Fisher"),
        ("code", "pwr = ext.power_analysis(cont, bina)\n"
                 "print('Welch Approx Power:', pwr['welch_approx'])\n"
                 "print('Pooled t Power:', pwr['pooled'])\n"
                 "print('Fisher Exact MC Power (B=10,000, seed=42):', pwr['fisher'])"),
    ]

    # ── Notebook 03: Multivariate Tobit vs OLS, LOOCV, Calibration, Biosafety Risk & Subgroups ──
    nb3 = [
        ("md", "# Notebook 03 — Hồi quy Đa biến Tobit MLE (MT2), Đánh giá LOOCV, Hiệu chuẩn & Rủi ro An toàn Sinh học\n\n"
               "- **Mục tiêu:** Giải quyết **MT2** (kiểm soát đồng thời pH và thời gian), đánh giá dự báo ngoài mẫu (Strict LOOCV), kiểm tra đường hiệu chuẩn, định lượng rủi ro Dương tính giả (FP) vs Âm tính giả (FN) và kiểm toán thiên kiến phân nhóm."),
        ("code", "from pathlib import Path\n"
                 "import sys\n"
                 "import numpy as np\n"
                 "import pandas as pd\n\n"
                 "RANDOM_SEED = 42\n"
                 "np.random.seed(RANDOM_SEED)\n"
                 "ROOT = Path.cwd().parent if (Path.cwd().parent / 'data').exists() else Path.cwd()\n"
                 "sys.path.insert(0, str(ROOT / 'scripts'))\n"
                 "import run_extended_biomed_stats as ext\n\n"
                 "master, study, catalog, baseline, _ = ext.read_inputs()\n"
                 "complete = study.dropna(subset=['ph', 'contact_time_min']).copy()\n"
                 "complete[ext.SOLID] = complete['matrix_binary'].eq(ext.GROUPS[1]).astype(float)\n"
                 "exact_response = complete[complete['censor_flag'] != 'right_censored']\n"
                 "print(f'Tập hoàn chỉnh Tobit: N={len(complete)} (bị chặn LOD={complete.censor_flag.eq(ext.LOD).sum()}) | OLS bỏ LOD: N={len(exact_response)}')"),
        ("md", "## 1. Khớp Tobit MLE (N=16) vs OLS (N=14) và Kiểm định LOOCV Không Rò rỉ"),
        ("code", "ols_res = ext.model(exact_response, 'ols')\n"
                 "tobit_res = ext.model(complete, 'tobit')\n"
                 "print('Tobit beta_solid:', tobit_res['coefficients'][ext.SOLID])\n"
                 "print('OLS beta_solid:  ', ols_res['coefficients'][ext.SOLID])\n"
                 "print('OLS   In-sample vs LOOCV:', ols_res['in_sample'], '|', ols_res['loocv'])\n"
                 "print('Tobit In-sample vs LOOCV:', tobit_res['in_sample'], '|', tobit_res['loocv'])\n\n"
                 "prec = ext.model_precision(tobit_res)\n"
                 "print('Tobit local Wald power & MDES:', prec['local_wald'])"),
        ("md", "## 2. Đánh giá Phân loại Ngưỡng >= 3 log10, Hiệu chuẩn và Rủi ro An toàn Sinh học (FP vs FN)"),
        ("code", "cls = ext.classify(tobit_res)\n"
                 "print(f\"AUROC = {cls['auroc']:.4f} (Bootstrap 95% CI={[round(x,4) for x in cls['auroc_bootstrap_ci95']]})\")\n"
                 "print(f\"AUPRC = {cls['auprc_trapezoid']:.4f} | AP = {cls['average_precision']:.4f}\")\n"
                 "print(f\"Brier Tobit = {cls['brier']:.4f} vs LOO Prevalence = {cls['brier_loo_prevalence']:.4f} vs LOO Matrix-Only = {cls['brier_loo_matrix_only']:.4f}\")\n"
                 "cal = cls['calibration']\n"
                 "print(f\"Calibration: mean_pred={cal['mean_predicted']:.4f}, obs_rate={cal['observed_rate']:.4f}, intercept={cal['intercept']:.3f} (SE={cal['intercept_se']:.3f}), slope={cal['slope']:.3f} (SE={cal['slope_se']:.3f})\")\n"
                 "for cutoff in ['0.50', '0.70']:\n"
                 "    t = cls['thresholds'][cutoff]\n"
                 "    print(f\"Cutoff {cutoff}: TP={t['tp']}, FP={t['fp']} {t['fp_ids']}, TN={t['tn']}, FN={t['fn']} {t['fn_ids']}, Sens={t['sensitivity']:.3f}, Spec={t['specificity']:.3f}, PPV={t['ppv']:.3f}, F1={t['f1']:.3f}\")\n"
                 "print('P14 boundary sensitivity on N=16:', cls['p14_boundary_sensitivity'])"),
        ("md", "## 3. Kiểm toán Phân nhóm Vi sinh vật, Đối chứng & Thiên kiến Xuất bản (Bias Audit)"),
        ("code", "org = ext.subgroups(master, 'log_reduction', ['organism_group'])['organism_group']\n"
                 "org_df = pd.DataFrame([{'organism_group': k, 'rows': v['n'], 'studies': v['n_studies'], 'mean_row': round(v['mean'],3), 'median': round(v['median'],3), 'equal_study_mean': round(v['equal_study_mean'],3)} for k, v in org.items()])\n"
                 "print('Hiệu lực theo nhóm vi sinh vật (120 dòng):')\n"
                 "print(org_df.to_string(index=False))\n\n"
                 "bias = ext.bias_audit(master, study, catalog)\n"
                 "print('\\nKiểm định xu hướng xuất bản / hiệu ứng nghiên cứu nhỏ (Spearman):')\n"
                 "print(bias['spearman_abs_log_reduction'])"),
    ]

    make_nb(nb1, NB_DIR / "01_data_audit_and_cleaning.ipynb")
    make_nb(nb2, NB_DIR / "02_eda_and_power.ipynb")
    make_nb(nb3, NB_DIR / "03_inference_tobit_and_model_eval.ipynb")


if __name__ == "__main__":
    main()
