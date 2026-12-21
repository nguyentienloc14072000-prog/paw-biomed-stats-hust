"""Build verified, clean PAW datasets (condition-level and study-level) strictly from the 14 audited modeling studies."""

from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(r"d:\PPTK")
OUT_DIR = ROOT / "00_sources" / "extracted_tables"
MASTER_CSV = OUT_DIR / "paw_master_dataset.csv"
STUDY_CSV = OUT_DIR / "paw_study_level.csv"

# Unit conversion factors (molar mass g/mol -> mg/L from uM: uM * M / 1000)
MM_H2O2 = 34.0147
MM_NO2 = 46.0055
MM_NO3 = 62.0049

ALLOWED_STUDIES = {
    "P01", "P02", "P04", "P05", "P06", "P08", "P10",
    "P11", "P14", "P15", "P20", "P21", "P24", "P26",
    "P27", "P28", "P29", "P30", "P33", "P35", "P37", "P38",
}


def make_row(**kw: Any) -> dict[str, Any]:
    """Create standardized record with explicit defaults."""
    base = {
        "obs_id": "",
        "study_id": "",
        "source_location": "",
        "source_location_x": "",
        "source_location_y": "",
        "chem_pairing_scope": "",
        "rep_unit_note": "",
        "is_preprint": 0,
        "paw_mode": "",
        "control_type": "",
        "censor_flag": "exact",
        "unit_basis": "",
        "raw_value_text": "",
        "log_reduction": np.nan,
        "log_red_vs_water": np.nan,
        "log_red_vs_unwashed": np.nan,
        "sd": np.nan,
        "n_rep": np.nan,
        "effective_3log": np.nan,
        "activation_time_min": np.nan,
        "contact_time_min": np.nan,
        "storage_hours": np.nan,
        "temp_c": np.nan,
        "thickness_mm": np.nan,
        "water_volume_ml": np.nan,
        "flow_rate_slm": np.nan,
        "jets": np.nan,
        "power_w": np.nan,
        "ph": np.nan,
        "orp_mv": np.nan,
        "ec_us_cm": np.nan,
        "h2o2_mg_l": np.nan,
        "h2o2_status": "not_reported",
        "no2_mg_l": np.nan,
        "no2_status": "not_reported",
        "no3_mg_l": np.nan,
        "o3_mg_l": np.nan,
        "organism_group": "",
        "species": "",
        "matrix_stratum": "",
        "discharge_type": "",
        "include_cross_study": 1,
        "missing_reason": "",
    }
    base.update(kw)
    return base


def build_condition_rows() -> list[dict[str, Any]]:
    """Construct verified records directly from PDF tables and text."""
    rows: list[dict[str, Any]] = []

    # --- P01: Shen et al., 2016 (Scientific Reports) ---
    # Fresh PAW: 20 min activation, 20 min contact, S. aureus, ~5 log (p.3), pH 2.3, ORP 540 mV (p.4), H2O2 24.4 uM, NO2- 1.2 uM (p.6)
    rows.append(make_row(
        obs_id="P01_FRESH", study_id="P01", source_location="Text p.3-6",
        source_location_x="Text p.4,6", source_location_y="Text p.3",
        chem_pairing_scope="same_condition_fresh", rep_unit_note="triplicate_runs",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="approximately 5 log",
        log_reduction=5.0, log_red_vs_unwashed=5.0, n_rep=3, effective_3log=1,
        activation_time_min=20.0, contact_time_min=20.0, storage_hours=0.0, temp_c=25.0, water_volume_ml=10.0,
        ph=2.30, orp_mv=540.0,
        h2o2_mg_l=round(24.4 * MM_H2O2 / 1000.0, 4), h2o2_status="measured",
        no2_mg_l=round(1.2 * MM_NO2 / 1000.0, 4), no2_status="measured",
        organism_group="Gram_positive", species="Staphylococcus aureus",
        matrix_stratum="Planktonic_suspension", discharge_type="Plasma_jet",
        missing_reason="NO3_day0_only_in_Fig7A",
    ))
    rows.append(make_row(
        obs_id="P01_D1_M80", study_id="P01", source_location="Text p.3, Fig.2",
        source_location_x="N/A (not_tabulated_day1; excluded_from_N117)",
        source_location_y="Text p.3, Fig.2", chem_pairing_scope="not_tabulated_day1", rep_unit_note="triplicate_runs",
        paw_mode="off_site_stored", control_type="vs_untreated", censor_flag="exact",
        unit_basis="log_CFU_mL", raw_value_text="3.7 log (Day 1, -80 C)",
        log_reduction=3.7, log_red_vs_unwashed=3.7, n_rep=3, effective_3log=1,
        activation_time_min=20.0, contact_time_min=20.0, storage_hours=24.0, temp_c=-80.0, water_volume_ml=10.0,
        organism_group="Gram_positive", species="Staphylococcus aureus",
        matrix_stratum="Planktonic_suspension", discharge_type="Plasma_jet",
        include_cross_study=0, missing_reason="Day1_chemistry_not_tabulated_Table2_is_Day30",
    ))
    rows.append(make_row(
        obs_id="P01_D1_25C", study_id="P01", source_location="Text p.3, Fig.2",
        source_location_x="N/A (not_tabulated_day1; excluded_from_N117)",
        source_location_y="Text p.3, Fig.2", chem_pairing_scope="not_tabulated_day1", rep_unit_note="triplicate_runs",
        paw_mode="off_site_stored", control_type="vs_untreated", censor_flag="exact",
        unit_basis="log_CFU_mL", raw_value_text="1.8 log (Day 1, 25 C)",
        log_reduction=1.8, log_red_vs_unwashed=1.8, n_rep=3, effective_3log=0,
        activation_time_min=20.0, contact_time_min=20.0, storage_hours=24.0, temp_c=25.0, water_volume_ml=10.0,
        organism_group="Gram_positive", species="Staphylococcus aureus",
        matrix_stratum="Planktonic_suspension", discharge_type="Plasma_jet",
        include_cross_study=0, missing_reason="Day1_chemistry_not_tabulated_Table2_is_Day30",
    ))

    # --- P02: Royintarat et al., 2020 (Scientific Reports), Table 5 p.12 ---
    # 9 L9 combos x 2 matrices (Muscle, Rough skin) x 2 species (E. coli, S. aureus) = 36 clean PAW-only cells.
    # Smooth skin (8 cells) excluded due to publisher column duplication error.
    p02_l9 = [
        # temp, time, thick, mus_ec, mus_ec_sd, mus_sa, mus_sa_sd, rsk_ec, rsk_ec_sd, rsk_sa, rsk_sa_sd
        (4, 30, 2, 0.08, 0.01, 0.02, 0.00, 0.20, 0.03, 0.11, 0.02),
        (4, 45, 3, 0.15, 0.03, 0.10, 0.00, 0.34, 0.03, 0.30, 0.02),
        (4, 60, 4, 0.18, 0.06, 0.16, 0.02, 0.43, 0.00, 0.35, 0.02),
        (25, 30, 3, 0.10, 0.02, 0.08, 0.01, 0.35, 0.07, 0.29, 0.01),
        (25, 45, 4, 0.20, 0.02, 0.16, 0.03, 0.52, 0.00, 0.39, 0.03),
        (25, 60, 2, 0.11, 0.01, 0.07, 0.06, 0.32, 0.02, 0.24, 0.01),
        (40, 30, 4, 0.33, 0.03, 0.21, 0.02, 0.51, 0.00, 0.38, 0.01),
        (40, 45, 2, 0.16, 0.01, 0.15, 0.02, 0.27, 0.02, 0.19, 0.02),
        (40, 60, 3, 0.30, 0.02, 0.22, 0.05, 0.49, 0.03, 0.35, 0.06),
    ]
    vol_map = {2: 0.580, 3: 0.846, 4: 1.160}
    for idx, (temp, t_min, thick, mec, mecsd, msa, msasd, rec, recsd, rsa, rsasd) in enumerate(p02_l9, start=1):
        for mat_key, mat_label, sp_list in [
            ("MUS", "Food_animal_protein", [
                ("EC", "Gram_negative", "Escherichia coli K12", mec, mecsd),
                ("SA", "Gram_positive", "Staphylococcus aureus ATCC12600", msa, msasd),
            ]),
            ("RSK", "Food_animal_protein", [
                ("EC", "Gram_negative", "Escherichia coli K12", rec, recsd),
                ("SA", "Gram_positive", "Staphylococcus aureus ATCC12600", rsa, rsasd),
            ]),
        ]:
            for sp_code, og, sp_name, val, sd_val in sp_list:
                rows.append(make_row(
                    obs_id=f"P02_{mat_key}_{sp_code}_{idx:02d}",
                    study_id="P02", source_location=f"Table 5, p.12 ({mat_key} row {idx})",
                    source_location_x="Fig.2 (plotted_only)", source_location_y=f"Table 5, p.12 ({mat_key} row {idx})",
                    chem_pairing_scope="not_tabulated_in_Table5", rep_unit_note="n3_triplicate_samples_L9",
                    paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
                    unit_basis="log_CFU_mL", raw_value_text=f"{val:.2f} +/- {sd_val:.2f}",
                    log_reduction=val, log_red_vs_water=val, sd=sd_val, n_rep=3, effective_3log=0,
                    activation_time_min=6.5, contact_time_min=float(t_min), storage_hours=0.0,
                    temp_c=float(temp), thickness_mm=float(thick), water_volume_ml=vol_map[thick],
                    flow_rate_slm=3.0, ec_us_cm=8.0,
                    organism_group=og, species=sp_name,
                    matrix_stratum=mat_label, discharge_type="Underwater_plasma_jet",
                    missing_reason="pH_ORP_H2O2_plotted_in_Fig2_only",
                ))

    # --- P04: Wang et al., 2024 (Water Research, arXiv:2407.01035 preprint) ---
    # Only "This work" row in Table 1 p.20 and p.19
    rows.append(make_row(
        obs_id="P04_EC", study_id="P04", source_location="Table 1 p.20, p.19 (This work)",
        source_location_x="Fig.4 (plotted_only)", source_location_y="Table 1 p.20, p.19",
        chem_pairing_scope="not_tabulated_exact_values", rep_unit_note="not_specified_in_Table1",
        is_preprint=1, paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="~6 logs reduction (E. coli, 3 min)",
        log_reduction=6.0, log_red_vs_unwashed=6.0, effective_3log=1,
        activation_time_min=3.0, contact_time_min=3.0, storage_hours=0.0,
        water_volume_ml=50.0, power_w=60.0,
        organism_group="Gram_negative", species="Escherichia coli",
        matrix_stratum="Planktonic_suspension", discharge_type="Hybrid_DBD_GAD",
        missing_reason="arXiv_preprint_exact_pH_RONS_in_Fig4_only",
    ))
    rows.append(make_row(
        obs_id="P04_MRSA", study_id="P04", source_location="Table 1 p.20, p.19 (This work)",
        source_location_x="Fig.4 (plotted_only)", source_location_y="Table 1 p.20, p.19",
        chem_pairing_scope="not_tabulated_exact_values", rep_unit_note="not_specified_in_Table1",
        is_preprint=1, paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="~6 logs reduction (MRSA, 4 min)",
        log_reduction=6.0, log_red_vs_unwashed=6.0, effective_3log=1,
        activation_time_min=3.0, contact_time_min=4.0, storage_hours=0.0,
        water_volume_ml=50.0, power_w=60.0,
        organism_group="Gram_positive", species="MRSA (S. aureus)",
        matrix_stratum="Planktonic_suspension", discharge_type="Hybrid_DBD_GAD",
        missing_reason="arXiv_preprint_exact_pH_RONS_in_Fig4_only",
    ))

    # --- P05: Lin et al., 2019 (Foods), Table 1 p.5 & Table 2 p.6 ---
    # Table 1: S. Enteritidis suspension, Day 0 control = 5.98 +/- 0.35; Day 1 control = 5.77 +/- 0.63
    p05_t1 = [
        ("D0_40W30M", 0.0, 40.0, 30.0, 5.98, 5.27, 0.23, 517.1, 3.05, "off_site_fresh"),
        ("D0_50W20M", 0.0, 50.0, 20.0, 5.98, 4.90, 0.21, 556.7, 3.19, "off_site_fresh"),
        ("D0_60W10M", 0.0, 60.0, 10.0, 5.98, 3.88, 0.13, 569.6, 3.35, "off_site_fresh"),
        ("D0_60W20M", 0.0, 60.0, 20.0, 5.98, 2.18, 0.10, 567.5, 3.13, "off_site_fresh"),
        ("D1_40W30M", 24.0, 40.0, 30.0, 5.77, 5.41, 0.32, 449.6, 2.80, "off_site_stored"),
        ("D1_50W20M", 24.0, 50.0, 20.0, 5.77, 4.82, 0.25, 504.4, 2.92, "off_site_stored"),
        ("D1_60W10M", 24.0, 60.0, 10.0, 5.77, 4.62, 0.14, 516.8, 3.07, "off_site_stored"),
        ("D1_60W20M", 24.0, 60.0, 20.0, 5.77, 3.63, 0.33, 532.5, 2.89, "off_site_stored"),
    ]
    for code, sh, pw, act_m, ctrl, trt, sd_v, orp_v, ph_v, mode in p05_t1:
        red = round(ctrl - trt, 2)
        rows.append(make_row(
            obs_id=f"P05_T1_{code}", study_id="P05", source_location="Table 1, p.5",
            source_location_x="Table 1, p.5", source_location_y="Table 1, p.5",
            chem_pairing_scope="same_config_day_matched", rep_unit_note="n6_subsamples_across_runs",
            paw_mode=mode, control_type="vs_water_control", censor_flag="exact",
            unit_basis="log_CFU_mL", raw_value_text=f"{ctrl:.2f} - {trt:.2f} = {red:.2f}",
            log_reduction=red, log_red_vs_water=red, sd=sd_v, n_rep=6,
            effective_3log=1 if red >= 3.0 else 0,
            activation_time_min=act_m, storage_hours=sh, power_w=pw,
            ph=ph_v, orp_mv=orp_v,
            organism_group="Gram_negative", species="Salmonella Enteritidis ATCC 13076",
            matrix_stratum="Planktonic_suspension", discharge_type="Plasma_jet",
            missing_reason="RONS_not_measured_in_Table1_contact_time_unstated_in_Table1",
        ))

    # Table 2: Shell eggs on-site washing (60 W, 20 min pre-activated; Unwashed=7.68 +/- 0.13; Sterile water 60s=6.91 +/- 0.18)
    p05_t2 = [
        (30, 5.30, 0.16, 2.38, np.nan),
        (60, 3.28, 0.31, 4.40, 3.63),
        (90, 3.69, 0.12, 3.99, np.nan),
        (120, 2.17, 0.17, 5.51, np.nan),
    ]
    for sec, surv, sd_v, red_unw, red_wat in p05_t2:
        rows.append(make_row(
            obs_id=f"P05_T2_{sec}s", study_id="P05", source_location="Table 2, p.6",
            source_location_x="Table 1, p.5 (60W 20min baseline)", source_location_y="Table 2, p.6",
            chem_pairing_scope="transferred_from_Table1_60W_20min", rep_unit_note="n6_triplicate_eggs_x2_runs",
            paw_mode="in_situ_washing", control_type="vs_untreated", censor_flag="exact",
            unit_basis="log_CFU_egg", raw_value_text=f"surv={surv:.2f}, red_unwashed={red_unw:.2f}",
            log_reduction=red_unw, log_red_vs_unwashed=red_unw, log_red_vs_water=red_wat,
            sd=sd_v, n_rep=6, effective_3log=1 if red_unw >= 3.0 else 0,
            activation_time_min=20.0, contact_time_min=round(sec / 60.0, 4), storage_hours=0.0, power_w=60.0,
            ph=3.13, orp_mv=567.5,
            organism_group="Gram_negative", species="Salmonella Enteritidis ATCC 13076",
            matrix_stratum="Food_eggshell_insitu", discharge_type="Plasma_jet",
            missing_reason="Sterile_water_control_only_at_60s",
        ))

    # --- P06: Vaka et al., 2019 (Foods) ---
    rows.append(make_row(
        obs_id="P06_SPINACH", study_id="P06", source_location="Text p.1,4,8,11",
        source_location_x="Text p.8 (day1/stored)", source_location_y="Text p.11",
        chem_pairing_scope="same_study_stored_PAW", rep_unit_note="not_specified_for_spinach_log",
        paw_mode="off_site_stored", control_type="vs_untreated", censor_flag="approx",
        unit_basis="log_CFU_g", raw_value_text="about 1 log reduction (11 kV, 20 min, 2x2 min rinse)",
        log_reduction=1.0, log_red_vs_unwashed=1.0, effective_3log=0,
        activation_time_min=20.0, contact_time_min=4.0, water_volume_ml=100.0, power_w=36.0,
        ph=2.4, orp_mv=292.0, h2o2_mg_l=np.nan, h2o2_status="ND",
        no2_mg_l=7.2, no2_status="measured", no3_mg_l=320.0,
        organism_group="Mixed_aerobic", species="Total aerobic bacteria",
        matrix_stratum="Food_produce_plant", discharge_type="DBD",
        missing_reason="PAW_stored_up_to_3_days_H2O2_ND",
    ))

    # --- P08: Rotondo et al., 2025 (Scientific Reports) ---
    # ONLY the 5 exact bacterial PAW points on p.8 matched with Table 2 p.11 (1 slm air; p.16 specifies 20 min exposure)
    p08_pts = [
        ("BA_10s", "Gram_positive", "Bacillus amyloliquefaciens", 10.0, 0.8, 4.1, 463.0, 0.8, 1.3, 12.7),
        ("BA_60s", "Gram_positive", "Bacillus amyloliquefaciens", 60.0, 4.5, 3.3, 616.8, 3.0, 6.4, 59.4),
        ("XC_10s", "Gram_negative", "Xanthomonas campestris", 10.0, 1.3, 4.1, 463.0, 0.8, 1.3, 12.7),
        ("XC_60s", "Gram_negative", "Xanthomonas campestris", 60.0, 5.1, 3.3, 616.8, 3.0, 6.4, 59.4),
        ("XC_120s", "Gram_negative", "Xanthomonas campestris", 120.0, 5.3, 2.9, 637.5, 2.7, 7.7, 104.3),
    ]
    for code, og, sp, sec, red, ph_v, orp_v, h2_v, no2_v, no3_v in p08_pts:
        rows.append(make_row(
            obs_id=f"P08_{code}", study_id="P08", source_location="Text p.8, Table 2 p.11, Methods p.16",
            source_location_x="Table 2, p.11; Methods p.16 (20 min exposure)", source_location_y="Text p.8",
            chem_pairing_scope="same_time_chemistry_table", rep_unit_note="replicate_runs",
            paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
            unit_basis="log_CFU_mL", raw_value_text=f"{red:.1f} log (20 min contact, p.16)",
            log_reduction=red, log_red_vs_water=red, effective_3log=1 if red >= 3.0 else 0,
            activation_time_min=round(sec / 60.0, 4), contact_time_min=20.0, storage_hours=0.0, flow_rate_slm=1.0,
            ph=ph_v, orp_mv=orp_v, h2o2_mg_l=h2_v, h2o2_status="measured",
            no2_mg_l=no2_v, no2_status="measured", no3_mg_l=no3_v,
            organism_group=og, species=sp,
            matrix_stratum="Planktonic_suspension", discharge_type="DBD",
            missing_reason="Contact_20min_Methods_p16_mock_solutions_excluded",
        ))

    # --- P10: Lin et al., 2020 (Foods), Tables 2-7 pp.6-8 ---
    # 27 distinct microbial configs: 24 from Table 2 (6 slm) + 3 new 10 slm configs from Table 3 (1000 mL).
    # Table 2 controls by volume (250, 500, 750, 1000 mL):
    unw_t2 = {250: 7.22, 500: 7.37, 750: 8.06, 1000: 7.92}
    wat_t2 = {
        (250, 30): 6.85, (500, 30): 6.69, (750, 30): 7.12, (1000, 30): 7.06,
        (250, 60): 6.66, (500, 60): 6.60, (750, 60): 6.63, (1000, 60): 6.54,
        (250, 90): 6.24, (500, 90): 6.49, (750, 90): 6.43, (1000, 90): 6.36,
    }
    paw_t2_1j = {
        (250, 30): (3.78, 0.64), (500, 30): (4.77, 0.92), (750, 30): (6.49, 0.13), (1000, 30): (6.98, 0.12),
        (250, 60): (4.27, 0.63), (500, 60): (4.26, 0.67), (750, 60): (6.10, 0.11), (1000, 60): (6.59, 0.27),
        (250, 90): (3.42, 0.37), (500, 90): (3.60, 0.65), (750, 90): (5.51, 0.27), (1000, 90): (6.28, 0.19),
    }
    paw_t2_2j = {
        (250, 30): (4.55, 0.60), (500, 30): (4.33, 0.15), (750, 30): (4.36, 0.41), (1000, 30): (4.67, 0.32),
        (250, 60): (3.48, 0.66), (500, 60): (3.87, 0.39), (750, 60): (3.73, 0.48), (1000, 60): (2.84, 1.34),
        (250, 90): (3.16, 0.10), (500, 90): (3.38, 0.32), (750, 90): (2.69, 0.37), (1000, 90): (2.78, 0.56),
    }
    # Table 4 (6 slm pH, ORP) for 1-jet & 2-jet
    t4_1j = {
        (250, 30): (3.36, 492.5), (500, 30): (3.43, 499.8), (750, 30): (3.53, 476.2), (1000, 30): (3.95, 467.8),
        (250, 60): (3.29, 503.2), (500, 60): (3.46, 513.9), (750, 60): (4.01, 505.5), (1000, 60): (3.87, 491.1),
        (250, 90): (3.41, 531.6), (500, 90): (3.55, 536.7), (750, 90): (3.71, 496.8), (1000, 90): (3.81, 509.6),
    }
    t4_2j = {
        (250, 30): (3.20, 540.5), (500, 30): (3.12, 543.20), (750, 30): (3.24, 530.8), (1000, 30): (3.29, 505.95),
        (250, 60): (3.10, 510.2), (500, 60): (3.17, 534.0), (750, 60): (3.16, 523.6), (1000, 60): (3.20, 515.7),
        (250, 90): (3.06, 529.5), (500, 90): (3.08, 533.7), (750, 90): (3.12, 520.7), (1000, 90): (3.25, 527.1),
    }
    # Tables 6 & 7 (2-jet only): O3, H2O2, NO3-, NO2- (mg/L)
    rons_2j_6 = {
        (250, 30): (1.03, 11.78, 5.20, 40.5), (500, 30): (0.92, 17.84, 4.56, 43.5), (750, 30): (0.84, 21.16, 4.60, 49.5), (1000, 30): (0.90, 18.03, 5.01, 55.5),
        (250, 60): (1.13, 14.95, 4.96, 42.5), (500, 60): (1.18, 17.52, 4.53, 44.5), (750, 60): (0.93, 20.83, 4.46, 50.5), (1000, 60): (0.96, 18.27, 4.71, 53.0),
        (250, 90): (1.12, 11.42, 7.26, 40.0), (500, 90): (1.22, 16.73, 6.70, 43.5), (750, 90): (0.96, 20.22, 6.06, 46.5), (1000, 90): (1.16, 17.49, 4.70, 54.5),
    }
    for jets_n, paw_dict, ph_dict in [(1, paw_t2_1j, t4_1j), (2, paw_t2_2j, t4_2j)]:
        for vol in [250, 500, 750, 1000]:
            for sec in [30, 60, 90]:
                surv, sd_v = paw_dict[(vol, sec)]
                red_wat = round(wat_t2[(vol, sec)] - surv, 2)
                red_unw = round(unw_t2[vol] - surv, 2)
                ph_v, orp_v = ph_dict[(vol, sec)]
                o3_v, h2_v, no3_v, no2_v = rons_2j_6[(vol, sec)] if jets_n == 2 else (np.nan, np.nan, np.nan, np.nan)
                rows.append(make_row(
                    obs_id=f"P10_J{jets_n}_6SLM_{vol}_{sec}s",
                    study_id="P10", source_location="Tables 2,4,6,7 pp.6-8",
                    source_location_x="Tables 4,6,7 pp.7-8", source_location_y="Table 2, p.6 (water_ctrl_6.36_at_1000mL_90s)",
                    chem_pairing_scope="same_config_same_design" if jets_n == 2 else "pH_ORP_only_Table4",
                    rep_unit_note="n6_triplicate_eggs_x2_runs",
                    paw_mode="in_situ_washing", control_type="vs_water_control", censor_flag="exact",
                    unit_basis="log_CFU_egg",
                    raw_value_text=f"surv={surv:.2f}+/-{sd_v:.2f}, water={wat_t2[(vol,sec)]:.2f}, unw={unw_t2[vol]:.2f}",
                    log_reduction=red_wat, log_red_vs_water=red_wat, log_red_vs_unwashed=red_unw,
                    sd=sd_v, n_rep=6, effective_3log=1 if red_wat >= 3.0 else 0,
                    activation_time_min=20.0, contact_time_min=round(sec / 60.0, 4), storage_hours=0.0,
                    water_volume_ml=float(vol), flow_rate_slm=6.0, jets=float(jets_n), power_w=60.0 * jets_n,
                    ph=ph_v, orp_mv=orp_v, o3_mg_l=o3_v,
                    h2o2_mg_l=h2_v, h2o2_status="measured" if jets_n == 2 else "not_reported",
                    no3_mg_l=no3_v, no2_mg_l=no2_v, no2_status="measured" if jets_n == 2 else "not_reported",
                    organism_group="Gram_negative", species="Salmonella Enteritidis ATCC 13076",
                    matrix_stratum="Food_eggshell_insitu", discharge_type="Plasma_jet",
                    missing_reason="" if jets_n == 2 else "RONS_Tables6_7_only_measured_for_2jets",
                ))
    # Table 3 (10 slm, 1000 mL, 2-jet) - 3 distinct configs (avoid duplicating 6 slm rows)
    p10_t3_10slm = [
        (30, 7.71, 6.69, 5.20, 0.16, 3.31, 465.2, 0.75, 1.88, 4.70, 34.1),
        (60, 7.71, 6.46, 4.53, 0.17, 3.40, 488.8, 0.60, 1.91, 5.56, 46.5), # Wait let's verify Table 7 10slm 1000mL NO2-/NO3- values!
        (90, 7.71, 6.34, 3.83, 0.07, 3.32, 501.2, 0.71, 1.65, 5.93, 48.0),
    ]
    # Note: In Table 7 p.8 for 10 slm, 1000 mL:
    # NO3-: 30s=4.70, 60s=5.56, 90s=5.93; NO2-: 30s=47.5, 60s=46.5, 90s=48.0!
    p10_t3_10slm[0] = (30, 7.71, 6.69, 5.20, 0.16, 3.31, 465.2, 0.75, 1.88, 4.70, 47.5)
    for sec, unw_v, wat_v, surv, sd_v, ph_v, orp_v, o3_v, h2_v, no3_v, no2_v in p10_t3_10slm:
        red_wat = round(wat_v - surv, 2)
        red_unw = round(unw_v - surv, 2)
        rows.append(make_row(
            obs_id=f"P10_J2_10SLM_1000_{sec}s",
            study_id="P10", source_location="Tables 3,5,6,7 pp.6-8",
            source_location_x="Tables 5,6,7 pp.7-8", source_location_y="Table 3, p.6",
            chem_pairing_scope="same_config_same_design", rep_unit_note="n6_triplicate_eggs_x2_runs",
            paw_mode="in_situ_washing", control_type="vs_water_control", censor_flag="exact",
            unit_basis="log_CFU_egg",
            raw_value_text=f"surv={surv:.2f}+/-{sd_v:.2f}, water={wat_v:.2f}, unw={unw_v:.2f}",
            log_reduction=red_wat, log_red_vs_water=red_wat, log_red_vs_unwashed=red_unw,
            sd=sd_v, n_rep=6, effective_3log=1 if red_wat >= 3.0 else 0,
            activation_time_min=20.0, contact_time_min=round(sec / 60.0, 4), storage_hours=0.0,
            water_volume_ml=1000.0, flow_rate_slm=10.0, jets=2.0, power_w=120.0,
            ph=ph_v, orp_mv=orp_v, o3_mg_l=o3_v,
            h2o2_mg_l=h2_v, h2o2_status="measured",
            no3_mg_l=no3_v, no2_mg_l=no2_v, no2_status="measured",
            organism_group="Gram_negative", species="Salmonella Enteritidis ATCC 13076",
            matrix_stratum="Food_eggshell_insitu", discharge_type="Plasma_jet",
            missing_reason="",
        ))

    # --- P11: Mentheour & Machala, 2022 (Frontiers in Physics) ---
    # Pure PAW only (no PEF, no exogenous H2O2)
    rows.append(make_row(
        obs_id="P11_TS_ES", study_id="P11", source_location="Text p.6-7, 10",
        source_location_x="Text p.6-7", source_location_y="Text p.10",
        chem_pairing_scope="same_regime_TS_ES", rep_unit_note="n6_triplicate_x2_runs",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
        unit_basis="log_CFU_mL", raw_value_text="0.8 log (TS-ES PAW only, 10 min)",
        log_reduction=0.8, log_red_vs_water=0.8, n_rep=6, effective_3log=0,
        contact_time_min=10.0, storage_hours=0.0, ph=3.5, ec_us_cm=474.0,
        h2o2_mg_l=round(430.0 * MM_H2O2 / 1000.0, 4), h2o2_status="measured",
        no2_mg_l=round(290.0 * MM_NO2 / 1000.0, 4), no2_status="measured",
        organism_group="Gram_negative", species="Escherichia coli ATCC 25922",
        matrix_stratum="Planktonic_suspension", discharge_type="Spark_glow",
        missing_reason="Electrospray_continuous_1ml_per_min",
    ))
    rows.append(make_row(
        obs_id="P11_TS_B", study_id="P11", source_location="Text p.7, 10",
        source_location_x="Text p.7", source_location_y="Text p.10",
        chem_pairing_scope="same_regime_TS_B", rep_unit_note="n8_replicates",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="about 1 log (TS-B PAW only, 10 min)",
        log_reduction=1.0, log_red_vs_water=1.0, n_rep=8, effective_3log=0,
        activation_time_min=5.0, contact_time_min=10.0, storage_hours=0.0, water_volume_ml=5.0,
        ec_us_cm=700.0,
        h2o2_mg_l=round(100.0 * MM_H2O2 / 1000.0, 4), h2o2_status="measured",
        no2_mg_l=round(840.0 * MM_NO2 / 1000.0, 4), no2_status="measured",
        organism_group="Gram_negative", species="Escherichia coli ATCC 25922",
        matrix_stratum="Planktonic_suspension", discharge_type="Spark_glow",
        missing_reason="TS_B_pH_not_explicitly_stated_at_5min",
    ))

    # --- P14: Lee et al., 2022 (Scientific Reports) ---
    rows.append(make_row(
        obs_id="P14_UNDIL", study_id="P14", source_location="Text p.2, 4",
        source_location_x="Text p.4", source_location_y="Text p.2, 4",
        chem_pairing_scope="same_study_PAW_batch", rep_unit_note="summary_across_5_strains",
        paw_mode="off_site_fresh", control_type="vs_pbs_control", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="3 log CFU reduction (99.9%, 5 strains, 5 min)",
        log_reduction=3.0, log_red_vs_water=3.0, effective_3log=1,
        activation_time_min=180.0, contact_time_min=5.0, storage_hours=0.0,
        ph=2.45, ec_us_cm=2909.0,
        h2o2_mg_l=np.nan, h2o2_status="ND",
        no2_mg_l=np.nan, no2_status="ND",
        no3_mg_l=1119.3,
        organism_group="Mixed_bacteria", species="5 strains (S. aureus, E. coli, S. Typhimurium, P. aeruginosa, B. cereus)",
        matrix_stratum="Planktonic_suspension", discharge_type="Microwave_plasma",
        missing_reason="Single_summary_value_across_5_strains_H2O2_NO2_ND",
    ))

    # --- P15: Miranda et al., 2023 (Water) ---
    # 5 L/min, 10 min activation, 25 mL, pH 2.05 (Table 2-3 & p.15)
    rows.append(make_row(
        obs_id="P15_EC", study_id="P15", source_location="Tables 1-3 p.9-12, Text p.15",
        source_location_x="Tables 2-3 p.10-12", source_location_y="Text p.15",
        chem_pairing_scope="same_10min_PAW_regime", rep_unit_note="replicate_runs",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="right_censored",
        unit_basis="log_CFU_mL", raw_value_text="99.99% / no viable cells recovered (10 & 30 min)",
        log_reduction=4.0, log_red_vs_unwashed=4.0, effective_3log=1,
        activation_time_min=10.0, contact_time_min=10.0, storage_hours=0.0,
        water_volume_ml=25.0, flow_rate_slm=5.0,
        ph=2.05, orp_mv=275.0, ec_us_cm=3000.0,
        h2o2_mg_l=3.00, h2o2_status="measured", no2_mg_l=5.00, no2_status="measured", no3_mg_l=500.00,
        organism_group="Gram_negative", species="Escherichia coli ATCC 10799",
        matrix_stratum="Planktonic_suspension", discharge_type="DBD",
        missing_reason="Right_censored_total_inhibition_no_viable_cells",
    ))
    rows.append(make_row(
        obs_id="P15_SA", study_id="P15", source_location="Tables 1-3 p.9-12, Text p.15",
        source_location_x="Tables 2-3 p.10-12", source_location_y="Text p.15",
        chem_pairing_scope="same_10min_PAW_regime", rep_unit_note="replicate_runs",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="right_censored",
        unit_basis="log_CFU_mL", raw_value_text="99.99% / no viable cells recovered (10 & 30 min)",
        log_reduction=4.0, log_red_vs_unwashed=4.0, effective_3log=1,
        activation_time_min=10.0, contact_time_min=10.0, storage_hours=0.0,
        water_volume_ml=25.0, flow_rate_slm=5.0,
        ph=2.05, orp_mv=275.0, ec_us_cm=3000.0,
        h2o2_mg_l=3.00, h2o2_status="measured", no2_mg_l=5.00, no2_status="measured", no3_mg_l=500.00,
        organism_group="Gram_positive", species="Staphylococcus aureus ATCC 6538",
        matrix_stratum="Planktonic_suspension", discharge_type="DBD",
        missing_reason="Right_censored_total_inhibition_no_viable_cells",
    ))
    ca_red = round(-math.log10(1.0 - 0.3750), 3)
    rows.append(make_row(
        obs_id="P15_CA", study_id="P15", source_location="Text p.15-16",
        source_location_x="Tables 2-3 p.10-12", source_location_y="Text p.15-16",
        chem_pairing_scope="same_10min_PAW_regime", rep_unit_note="replicate_runs",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="exact",
        unit_basis="log_CFU_mL", raw_value_text="37.50% reduction (30 min)",
        log_reduction=ca_red, log_red_vs_unwashed=ca_red, effective_3log=0,
        activation_time_min=10.0, contact_time_min=30.0, storage_hours=0.0,
        water_volume_ml=25.0, flow_rate_slm=5.0,
        ph=2.05, orp_mv=275.0, ec_us_cm=3000.0,
        h2o2_mg_l=3.00, h2o2_status="measured", no2_mg_l=5.00, no2_status="measured", no3_mg_l=500.00,
        organism_group="Fungi_yeast", species="Candida albicans",
        matrix_stratum="Planktonic_suspension", discharge_type="DBD",
        missing_reason="",
    ))

    # --- P20: Tsoukou et al., 2021 (Applied Sciences) ---
    rows.append(make_row(
        obs_id="P20_GD15_EC_15M", study_id="P20", source_location="Text p.6, 8",
        source_location_x="Text p.6 (TiOSO4 assay)", source_location_y="Text p.8",
        chem_pairing_scope="same_GD15_protocol", rep_unit_note="triplicate_runs",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="approx 4 log (GD15, 15 min contact, E. coli)",
        log_reduction=4.0, log_red_vs_water=4.0, n_rep=3, effective_3log=1,
        activation_time_min=15.0, contact_time_min=15.0, storage_hours=0.0, water_volume_ml=10.0,
        h2o2_mg_l=np.nan, h2o2_status="ND_TiOSO4",
        no2_mg_l=round(254.0 * MM_NO2 / 1000.0, 4), no2_status="measured",
        no3_mg_l=round(6.7 * MM_NO3, 4),
        organism_group="Gram_negative", species="Escherichia coli",
        matrix_stratum="Planktonic_suspension", discharge_type="Spark_glow",
        missing_reason="pH_EC_in_Fig2A_B_only_H2O2_ND_by_TiOSO4",
    ))
    rows.append(make_row(
        obs_id="P20_GD15_SA_60M", study_id="P20", source_location="Text p.8",
        source_location_x="Text p.6 (TiOSO4 assay)", source_location_y="Text p.8",
        chem_pairing_scope="same_GD15_protocol", rep_unit_note="triplicate_runs",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="right_censored",
        unit_basis="log_CFU_mL", raw_value_text="6 log / below LOD 2 log CFU/mL (GD15, 60 min)",
        log_reduction=6.0, log_red_vs_water=6.0, n_rep=3, effective_3log=1,
        activation_time_min=15.0, contact_time_min=60.0, storage_hours=0.0, water_volume_ml=10.0,
        h2o2_mg_l=np.nan, h2o2_status="ND_TiOSO4",
        no2_mg_l=round(254.0 * MM_NO2 / 1000.0, 4), no2_status="measured",
        no3_mg_l=round(6.7 * MM_NO3, 4),
        organism_group="Gram_positive", species="Staphylococcus aureus",
        matrix_stratum="Planktonic_suspension", discharge_type="Spark_glow",
        missing_reason="Right_censored_LOD_2log_CFUmL",
    ))

    # --- P21: Simon et al., 2021 (Plasma Chem. Plasma Process.) ---
    # Methods p.6: "alongside an un-activated filtered water sample as a control"
    rows.append(make_row(
        obs_id="P21_UK_20M", study_id="P21", source_location="Abstract p.1, Text p.6, 14",
        source_location_x="Abstract p.1, Fig.2", source_location_y="Abstract p.1, p.14",
        chem_pairing_scope="summary_level_abstract_p1", rep_unit_note="not_specified_per_species",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="right_censored",
        unit_basis="log_CFU_mL", raw_value_text=">6 log reduction / reached LOD vs filtered water (UK water, 20 min)",
        log_reduction=6.0, log_red_vs_water=6.0, effective_3log=1,
        activation_time_min=20.0, contact_time_min=60.0, storage_hours=0.0,
        ph=2.8,
        organism_group="Mixed_bacteria", species="E. coli BW25113 & S. aureus",
        matrix_stratum="Planktonic_suspension", discharge_type="DBD",
        missing_reason="Right_censored_LOD_chemistry_table_at_25min_pH_below3",
    ))
    rows.append(make_row(
        obs_id="P21_PAL_20M", study_id="P21", source_location="Abstract p.1, Text p.6, 9, 14",
        source_location_x="Abstract p.1, Table 2", source_location_y="Abstract p.1 (general summary)",
        chem_pairing_scope="summary_level_abstract_p1", rep_unit_note="summary_across_tested_species",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="approx",
        unit_basis="log_CFU_mL", raw_value_text="summary-level 0.4 log reduction vs filtered water (Palestine water; Fig.6 only)",
        log_reduction=0.4, log_red_vs_water=0.4, effective_3log=0,
        activation_time_min=20.0, contact_time_min=60.0, storage_hours=0.0,
        ph=8.0,
        organism_group="Mixed_bacteria", species="E. coli BW25113 & S. aureus",
        matrix_stratum="Planktonic_suspension", discharge_type="DBD",
        missing_reason="Exact_per_species_log_in_Fig6_only_buffered_pH_approx8",
    ))

    # --- P24: Zhai et al., 2019 (Applied Sciences) ---
    # Only PAW90-30m clearly described in Methods + Results (0.29 log PAW15 excluded per Counter-Audit)
    rows.append(make_row(
        obs_id="P24_PAW90_BAC", study_id="P24", source_location="Text p.4-5",
        source_location_x="not_quantified", source_location_y="Text p.4-5",
        chem_pairing_scope="chemistry_not_quantified", rep_unit_note="n3_triplicate_runs",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="approx",
        unit_basis="log_CFU_g", raw_value_text="approximately 1.26 log10 CFU/g (PAW90, 30 min)",
        log_reduction=1.26, log_red_vs_unwashed=1.26, n_rep=3, effective_3log=0,
        activation_time_min=1.5, contact_time_min=30.0, storage_hours=0.0,
        organism_group="Mixed_aerobic", species="Total aerobic bacteria (bean curd)",
        matrix_stratum="Food_produce_plant", discharge_type="Plasma_jet",
        missing_reason="pH_ORP_RONS_not_quantified_in_P24",
    ))
    rows.append(make_row(
        obs_id="P24_PAW90_YM", study_id="P24", source_location="Text p.4-5",
        source_location_x="not_quantified", source_location_y="Text p.4-5",
        chem_pairing_scope="chemistry_not_quantified", rep_unit_note="n3_triplicate_runs",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="approx",
        unit_basis="log_CFU_g", raw_value_text="0.91 log10 CFU/g (PAW90, 30 min, yeast & mold)",
        log_reduction=0.91, log_red_vs_unwashed=0.91, n_rep=3, effective_3log=0,
        activation_time_min=1.5, contact_time_min=30.0, storage_hours=0.0,
        organism_group="Fungi_yeast", species="Total yeasts and molds (bean curd)",
        matrix_stratum="Food_produce_plant", discharge_type="Plasma_jet",
        missing_reason="pH_ORP_RONS_not_quantified_in_P24",
    ))

    # --- P26: Yao et al., 2023 (Foods) ---
    rows.append(make_row(
        obs_id="P26_FRESH", study_id="P26", source_location="Text p.1, 5-6",
        source_location_x="Text p.5-6", source_location_y="Text p.6",
        chem_pairing_scope="same_condition_fresh", rep_unit_note="triplicate_runs",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
        unit_basis="log_CFU_mL", raw_value_text="3.22 log reduction (2 min act, 60 min contact)",
        log_reduction=3.22, log_red_vs_water=3.22, effective_3log=1,
        activation_time_min=2.0, contact_time_min=60.0, storage_hours=0.0,
        ph=2.8, orp_mv=560.0, ec_us_cm=400.0,
        organism_group="Fungi_yeast", species="Aspergillus flavus spores",
        matrix_stratum="Planktonic_suspension", discharge_type="Plasma_jet",
        missing_reason="NO3_only_in_Fig3e",
    ))
    rows.append(make_row(
        obs_id="P26_STORED_1H", study_id="P26", source_location="Text p.6-7",
        source_location_x="not_isolated_at_1h", source_location_y="Text p.6-7",
        chem_pairing_scope="not_measured_at_1h", rep_unit_note="triplicate_runs",
        paw_mode="off_site_stored", control_type="vs_water_control", censor_flag="exact",
        unit_basis="log_CFU_mL", raw_value_text="0.7 log reduction (PAW stored 1 h)",
        log_reduction=0.7, log_red_vs_water=0.7, effective_3log=0,
        activation_time_min=2.0, contact_time_min=60.0, storage_hours=1.0,
        orp_mv=np.nan,
        organism_group="Fungi_yeast", species="Aspergillus flavus spores",
        matrix_stratum="Planktonic_suspension", discharge_type="Plasma_jet",
        include_cross_study=0, missing_reason="1h_EC_pH_ORP_not_precisely_isolated",
    ))

    # --- P27: Joe & Min, 2026 (Food Engineering Progress) ---
    # Radish sprouts 5.0 g in 500 mL PAW, 10 min contact; PAW=1.7±0.4 vs untreated, DW=0.5±0.2 -> net 1.20 vs DW
    rows.append(make_row(
        obs_id="P27_RADISH_PAW", study_id="P27", source_location="Text p.2, 4",
        source_location_x="Text p.4 (PAW vs DW)", source_location_y="Text p.4 (Fig. 2)",
        chem_pairing_scope="same_60min_PAW_batch", rep_unit_note="n6_3samples_x2_runs",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
        unit_basis="log_CFU_g", raw_value_text="PAW 1.7+/-0.4 vs untreated; DW 0.5+/-0.2 -> net 1.20 log10 CFU/g",
        log_reduction=1.20, log_red_vs_water=1.20, log_red_vs_unwashed=1.70, sd=0.4, n_rep=6, effective_3log=0,
        activation_time_min=60.0, contact_time_min=10.0, storage_hours=0.0, water_volume_ml=500.0, power_w=51.7,
        ph=2.15, orp_mv=578.4, ec_us_cm=2653.3,
        organism_group="Mixed_aerobic", species="Indigenous mesophilic aerobic bacteria (radish sprouts)",
        matrix_stratum="Food_produce_plant", discharge_type="DBD",
        missing_reason="RONS_not_quantified_in_P27",
    ))

    # --- P28: Bakla & Bagci, 2025 (Int. J. Innov. Approaches Agric. Res.) ---
    # Strawberries immersed in PAW1 (pH 2.50 fresh; Table 2 Day 1: pH 2.32, ORP 609.3, EC 1580, H2O2 0.5, NO2 15.2, NO3 417)
    for sp_code, og, sp_name, t_m, red_v, src_l in [
        ("EC_5M", "Gram_negative", "Escherichia coli ATCC 25922 (strawberry)", 5.0, 0.73, "Text p.11"),
        ("EC_15M", "Gram_negative", "Escherichia coli ATCC 25922 (strawberry)", 15.0, 3.13, "Abstract p.1, Text p.11"),
        ("EC_30M", "Gram_negative", "Escherichia coli ATCC 25922 (strawberry)", 30.0, 3.60, "Text p.11"),
        ("BC_5M", "Fungi_yeast", "Botrytis cinerea (strawberry)", 5.0, 0.49, "Text p.12"),
        ("BC_15M", "Fungi_yeast", "Botrytis cinerea (strawberry)", 15.0, 1.99, "Abstract p.1, Text p.12"),
        ("BC_30M", "Fungi_yeast", "Botrytis cinerea (strawberry)", 30.0, 2.56, "Text p.12"),
    ]:
        rows.append(make_row(
            obs_id=f"P28_{sp_code}", study_id="P28", source_location=f"{src_l}, Methods p.5",
            source_location_x="Table 2 p.9 (PAW1 Day 1, batch-matched)", source_location_y=src_l,
            chem_pairing_scope="same_PAW1_batch", rep_unit_note="replicate_runs",
            paw_mode="off_site_fresh", control_type="vs_water_control_unreported_baseline", censor_flag="exact",
            unit_basis="log_CFU_g", raw_value_text=f"{red_v:.2f} log CFU/g vs sterile water ({int(t_m)} min; p.5, p.12)",
            log_reduction=red_v, log_red_vs_water=red_v, effective_3log=1 if red_v >= 3.0 else 0,
            contact_time_min=t_m, storage_hours=0.0,
            ph=2.32, orp_mv=609.3, ec_us_cm=1580.0, h2o2_mg_l=0.5, h2o2_status="measured",
            no2_mg_l=15.2, no2_status="measured", no3_mg_l=417.0,
            organism_group=og, species=sp_name, matrix_stratum="Food_produce_plant", discharge_type="Gliding_arc",
            missing_reason="Inoculated_strawberry_immersed_vs_sterile_water_p5_optimal_15min_p12",
        ))
    # Table 3 p.14 Day 0 indigenous microflora (15 min optimal PAW1 vs untreated)
    for code, og, sp_name, unw_v, trt_v in [
        ("APC_D0", "Mixed_aerobic", "Indigenous psychrophilic bacteria (strawberry)", 4.61, 2.43),
        ("MY_D0", "Fungi_yeast", "Total mold and yeast (strawberry)", 4.40, 2.15),
    ]:
        red_v = round(unw_v - trt_v, 2)
        rows.append(make_row(
            obs_id=f"P28_{code}", study_id="P28", source_location="Table 3 p.14",
            source_location_x="Table 2 p.9 (PAW1 Day 1)", source_location_y="Table 3 p.14 (Day 0)",
            chem_pairing_scope="same_PAW1_batch", rep_unit_note="replicate_runs",
            paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="exact",
            unit_basis="log_CFU_g", raw_value_text=f"{unw_v:.2f} -> {trt_v:.2f} = {red_v:.2f} log CFU/g (15 min)",
            log_reduction=red_v, log_red_vs_unwashed=red_v, effective_3log=1 if red_v >= 3.0 else 0,
            contact_time_min=15.0, storage_hours=0.0,
            ph=2.32, orp_mv=609.3, ec_us_cm=1580.0, h2o2_mg_l=0.5, h2o2_status="measured",
            no2_mg_l=15.2, no2_status="measured", no3_mg_l=417.0,
            organism_group=og, species=sp_name, matrix_stratum="Food_produce_plant", discharge_type="Gliding_arc",
            missing_reason="Indigenous_strawberry_Day0",
        ))

    # --- P29: Yoon, Kwon & Min, 2026 (Food Engineering Progress) ---
    # Mung bean sprouts 10 g in 100 mL pilot PAW (30 min activation: pH 2.6, ORP 503.6 mV, EC 1443.2 uS/cm)
    for t_m, red_v, sd_v in [(1.0, 0.1, 0.1), (6.0, 0.2, 0.1), (10.0, 1.0, 0.2), (30.0, 1.6, 0.2)]:
        rows.append(make_row(
            obs_id=f"P29_{int(t_m)}M", study_id="P29", source_location="Table 1 p.5, Text p.6",
            source_location_x="Table 1 p.5 (30 min act)", source_location_y="Text p.6 (Fig. 2)",
            chem_pairing_scope="same_30min_pilot_PAW", rep_unit_note="n5_samples_per_run",
            paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="exact",
            unit_basis="log_CFU_g", raw_value_text=f"{red_v:.1f}+/-{sd_v:.1f} log CFU/g ({int(t_m)} min)",
            log_reduction=red_v, log_red_vs_unwashed=red_v, sd=sd_v, n_rep=5, effective_3log=0,
            activation_time_min=30.0, contact_time_min=t_m, storage_hours=0.0, water_volume_ml=100.0,
            ph=2.6, orp_mv=503.6, ec_us_cm=1443.2,
            organism_group="Mixed_aerobic", species="Indigenous aerobic bacteria (mung bean sprouts)",
            matrix_stratum="Food_produce_plant", discharge_type="DBD",
            missing_reason="RONS_not_quantified_in_P29",
        ))

    # --- P30: Evran et al., 2024 (Food and Bioprocess Technology) ---
    # Lettuce leaves 1 g in 50 mL PAW (10 min contact, pH 2.8; SDW self-control showed 0 reduction on p.5)
    for code, load_txt, unw_v, trt_v, red_v in [
        ("LOW", "10^5 CFU/g load", 5.71, 2.25, 3.46),
        ("HIGH", "10^7 CFU/g load", 7.18, 4.28, 2.90),
    ]:
        rows.append(make_row(
            obs_id=f"P30_{code}", study_id="P30", source_location="Text p.3, 5",
            source_location_x="Text p.3 (pH 2.8)", source_location_y="Text p.5 (Fig. 2)",
            chem_pairing_scope="same_PAW_batch", rep_unit_note="n3_independent_experiments",
            paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
            unit_basis="log_CFU_g", raw_value_text=f"{unw_v:.2f} -> {trt_v:.2f} = {red_v:.2f} log CFU/g ({load_txt}; SDW 0 red)",
            log_reduction=red_v, log_red_vs_water=red_v, log_red_vs_unwashed=red_v, n_rep=3,
            effective_3log=1 if red_v >= 3.0 else 0,
            contact_time_min=10.0, storage_hours=0.0, water_volume_ml=50.0, ph=2.8,
            organism_group="Gram_negative", species="Salmonella Typhimurium ATCC BAA-190 (lettuce)",
            matrix_stratum="Food_produce_plant", discharge_type="Plasma_jet",
            missing_reason="ORP_RONS_not_quantified_in_P30",
        ))

    # --- P33: Du et al., 2024 (Coatings) ---
    # Carp fillets immersed 8 min in PAW120 vs SDW: Day 0 TVC 3.04 (SDW) vs 3.05 (PAW) -> -0.01 log10 CFU/g
    rows.append(make_row(
        obs_id="P33_CARP_D0", study_id="P33", source_location="Text p.3-5",
        source_location_x="not_measured_for_PAW", source_location_y="Text p.4-5 (Day 0 TVC)",
        chem_pairing_scope="PAW_chemistry_not_measured", rep_unit_note="n3_replicate_samples",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
        unit_basis="log_CFU_g", raw_value_text="SDW 3.04 vs PAW 3.05 log10 CFU/g -> -0.01 (Day 0)",
        log_reduction=-0.01, log_red_vs_water=-0.01, n_rep=3, effective_3log=0,
        activation_time_min=2.0, contact_time_min=8.0, storage_hours=0.0,
        organism_group="Mixed_aerobic", species="Total viable count (carp fillets)",
        matrix_stratum="Food_animal_protein", discharge_type="Plasma_jet",
        missing_reason="PAW_pH_ORP_RONS_not_measured_only_fillet_pH_6.41",
    ))

    # --- P35: Phanumong et al., 2022/2023 (J. KMUTNB) ---
    # Whiteleg shrimp 10 g in 90 mL PAW, 10 min contact vs untreated control baseline (p.2, p.8): 5.98 -> 3.49 = 2.49 log CFU/g
    rows.append(make_row(
        obs_id="P35_SHRIMP", study_id="P35", source_location="Abstract p.1-2, Text p.8",
        source_location_x="Text p.2 (H2O2 12.43 mg/L)", source_location_y="Text p.2, 8",
        chem_pairing_scope="same_optimal_PAW", rep_unit_note="factorial_optimization_replicates",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="exact",
        unit_basis="log_CFU_g", raw_value_text="5.98 -> 3.49 = 2.49 log CFU/g (10 min vs initial control load, p.2 & p.8)",
        log_reduction=2.49, log_red_vs_unwashed=2.49, effective_3log=0,
        activation_time_min=120.0, contact_time_min=10.0, storage_hours=0.0, water_volume_ml=90.0, flow_rate_slm=25.0,
        h2o2_mg_l=12.43, h2o2_status="measured",
        organism_group="Mixed_aerobic", species="Total microorganisms (Litopenaeus vannamei shrimp)",
        matrix_stratum="Food_animal_protein", discharge_type="Plasma_jet",
        missing_reason="No_separate_10min_DI_wash_count_tabulated_pH_ORP_NO2_NO3_absent",
    ))

    # --- P37: Dhungana et al., 2025 (Amrit Research Journal) ---
    # Strawberries 5 g washed 2 min in AC-GAD PAW (10.1 kV, pH 4.06, ORP 420 mV, EC 71.33 uS/cm): 1100 -> 34 CFU/mL = 1.510 log10
    p37_red = round(math.log10(1100.0 / 34.0), 3)
    rows.append(make_row(
        obs_id="P37_STRAWBERRY", study_id="P37", source_location="Abstract p.1, Text p.4-7",
        source_location_x="Text p.5-6 (10.1 kV)", source_location_y="Text p.4, 6-7",
        chem_pairing_scope="same_10.1kV_PAW", rep_unit_note="n3_plate_replicates",
        paw_mode="off_site_fresh", control_type="vs_water_control", censor_flag="exact",
        unit_basis="log_CFU_mL_homogenate", raw_value_text=f"1100 vs 34 CFU/mL washout = {p37_red:.3f} log10 (2 min)",
        log_reduction=p37_red, log_red_vs_water=p37_red, n_rep=3, effective_3log=0,
        activation_time_min=10.0, contact_time_min=2.0, storage_hours=0.0, flow_rate_slm=10.0,
        ph=4.06, orp_mv=420.0, ec_us_cm=71.33,
        organism_group="Mixed_aerobic", species="Total bacteria on strawberries",
        matrix_stratum="Food_produce_plant", discharge_type="Gliding_arc",
        missing_reason="RONS_OES_only_not_quantified_in_mg_L",
    ))

    # --- P38: Aihaiti et al., 2023 (Foods) ---
    # Fresh-cut potato cubes, 2 min contact, 10 min DBD activation (Table 1 p.5 & §3.5 p.8)
    rows.append(make_row(
        obs_id="P38_200HZ", study_id="P38", source_location="Table 1 p.5, Text p.3, 8",
        source_location_x="Table 1 p.5 (200 Hz)", source_location_y="Text p.8 (Day 0 AMC)",
        chem_pairing_scope="same_200Hz_PAW_batch", rep_unit_note="n3_replicate_samples",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="exact",
        unit_basis="log_CFU_g", raw_value_text="0.84 log CFU/g (200 Hz-PAW Day 0 AMC, 2 min)",
        log_reduction=0.84, log_red_vs_unwashed=0.84, n_rep=3, effective_3log=0,
        activation_time_min=10.0, contact_time_min=2.0, storage_hours=0.0, temp_c=31.30, power_w=13.21,
        ph=2.64, orp_mv=547.33, ec_us_cm=883.33, o3_mg_l=6.05,
        h2o2_mg_l=round(658.33 * MM_H2O2 / 1000.0, 4), h2o2_status="measured",
        no2_mg_l=0.46, no2_status="measured", no3_mg_l=32.45,
        organism_group="Mixed_aerobic", species="Aerobic mesophilic counts (fresh-cut potato)",
        matrix_stratum="Food_produce_plant", discharge_type="DBD",
        missing_reason="",
    ))
    rows.append(make_row(
        obs_id="P38_10KHZ", study_id="P38", source_location="Table 1 p.5, Text p.3, 8",
        source_location_x="Table 1 p.5 (10 kHz)", source_location_y="Text p.8 (Day 0 AMC)",
        chem_pairing_scope="same_10kHz_PAW_batch", rep_unit_note="n3_replicate_samples",
        paw_mode="off_site_fresh", control_type="vs_untreated", censor_flag="exact",
        unit_basis="log_CFU_g", raw_value_text="0.51 log CFU/g (10 kHz-PAW Day 0 AMC, 2 min)",
        log_reduction=0.51, log_red_vs_unwashed=0.51, n_rep=3, effective_3log=0,
        activation_time_min=10.0, contact_time_min=2.0, storage_hours=0.0, temp_c=23.80, power_w=28.30,
        ph=3.42, orp_mv=461.67, ec_us_cm=182.67, o3_mg_l=1.21,
        h2o2_mg_l=round(181.67 * MM_H2O2 / 1000.0, 4), h2o2_status="measured",
        no2_mg_l=0.31, no2_status="measured", no3_mg_l=4.03,
        organism_group="Mixed_aerobic", species="Aerobic mesophilic counts (fresh-cut potato)",
        matrix_stratum="Food_produce_plant", discharge_type="DBD",
        missing_reason="",
    ))

    return rows


def build_study_level(df: pd.DataFrame) -> pd.DataFrame:
    """Select 1 pre-specified primary fresh/optimal PAW outcome per independent study (N=22)."""
    primary_specs = [
        # (study_id, obs_id_or_agg_rule, matrix_binary, note)
        ("P01", "P01_FRESH", "Planktonic_or_Insitu", "Fresh PAW (20 min act, 20 min contact), S. aureus"),
        ("P02", "AGG_MUSCLE_EC_MAX_OR_MEAN", "Solid_Food_Offsite", "Mean of 9 clean L9 muscle E. coli PAW cells (chicken meat)"),
        ("P04", "P04_EC", "Planktonic_or_Insitu", "Off-site fresh PAW (3 min act, 3 min contact), E. coli [arXiv preprint]"),
        ("P05", "P05_T2_60s", "Planktonic_or_Insitu", "On-site eggshell PAW washing 60s (vs sterile water 60s = 3.63 log)"),
        ("P06", "P06_SPINACH", "Solid_Food_Offsite", "Off-site PAW rinse on baby spinach (~1.0 log)"),
        ("P08", "XC_60s_P08", "Planktonic_or_Insitu", "Surface DBD PAW 1 min act / 20 min contact (p.16), X. campestris (5.1 log vs water)"),
        ("P10", "P10_J2_6SLM_1000_60s", "Planktonic_or_Insitu", "2-jet on-site eggshell PAW 60s 1000 mL 6 slm (vs sterile water = 3.70 log)"),
        ("P11", "P11_TS_ES", "Planktonic_or_Insitu", "Open-air TS-ES pure PAW 10 min contact, E. coli (0.8 log vs water)"),
        ("P14", "P14_UNDIL", "Planktonic_or_Insitu", "Microwave PAW 5 min contact across 5 bacterial strains (3.0 log vs PBS)"),
        ("P15", "P15_EC", "Planktonic_or_Insitu", "Coaxial DBD optimal PAW 10 min, E. coli (99.99% right-censored >=4.0 log)"),
        ("P20", "P20_GD15_EC_15M", "Planktonic_or_Insitu", "Glow discharge PAW 15 min act / 15 min contact, E. coli (~4.0 log vs water)"),
        ("P21", "P21_UK_20M", "Planktonic_or_Insitu", "Surface DBD UK potable water 20 min, E. coli & S. aureus (>6.0 log right-censored vs filtered water)"),
        ("P24", "P24_PAW90_BAC", "Solid_Food_Offsite", "Off-site PAW90 30 min on thin bean curd sheets (1.26 log CFU/g vs untreated)"),
        ("P26", "P26_FRESH", "Planktonic_or_Insitu", "Fresh CAP jet PAW 2 min act / 60 min contact, A. flavus spores (3.22 log vs water)"),
        ("P27", "P27_RADISH_PAW", "Solid_Food_Offsite", "Off-site DBD PAW 10 min on radish sprouts (1.20 log net vs DW)"),
        ("P28", "P28_EC_15M", "Solid_Food_Offsite", "Authors' p.12 optimal 15 min GAD PAW1 on E. coli strawberries vs matched sterile water p.5 (3.13 log)"),
        ("P29", "P29_30M", "Solid_Food_Offsite", "Off-site pilot DBD PAW 30 min on mung bean sprouts (1.60 log CFU/g)"),
        ("P30", "P30_LOW", "Solid_Food_Offsite", "Off-site plasma-jet PAW 10 min on lettuce, S. Typhimurium (3.46 log; p.5 SDW 0-reduction self-control)"),
        ("P33", "P33_CARP_D0", "Solid_Food_Offsite", "Off-site PAW120 8 min on carp fillets, Day 0 TVC (-0.01 log CFU/g vs SDW)"),
        ("P35", "P35_SHRIMP", "Solid_Food_Offsite", "Off-site Ar/O2 jet PAW 10 min on whiteleg shrimp (2.49 log CFU/g vs initial untreated control p.2/p.8)"),
        ("P37", "P37_STRAWBERRY", "Solid_Food_Offsite", "Off-site AC-GAD PAW 2 min on strawberries (1.510 log10 vs DW)"),
        ("P38", "P38_200HZ", "Solid_Food_Offsite", "Off-site 200 Hz DBD PAW 2 min on fresh-cut potato (0.84 log CFU/g)"),
    ]

    study_rows = []
    for sid, key, mbin, note in primary_specs:
        if key == "AGG_MUSCLE_EC_MAX_OR_MEAN":
            sub = df[(df["study_id"] == "P02") & (df["obs_id"].str.startswith("P02_MUS_EC_"))]
            val = float(round(sub["log_reduction"].mean(), 4))
            all_sub = df[df["study_id"] == "P02"]
            study_rows.append({
                "study_id": "P02",
                "is_preprint": 0,
                "matrix_stratum": "Food_animal_protein",
                "matrix_binary": mbin,
                "paw_mode": "off_site_fresh",
                "control_type": "vs_water_control",
                "censor_flag": "exact",
                "primary_log_reduction": val,
                "p02_all36_mean": float(round(all_sub["log_reduction"].mean(), 4)),
                "effective_3log": 0,
                "ph": np.nan,
                "activation_time_min": 6.5,
                "contact_time_min": 45.0,
                "selection_note": note,
            })
            continue
        obs_lookup = "P08_XC_60s" if key == "XC_60s_P08" else key
        r = df[df["obs_id"] == obs_lookup].iloc[0]
        use_p05_wat = sid == "P05" and not pd.isna(r["log_red_vs_water"])
        prim_val = float(r["log_red_vs_water"]) if use_p05_wat else float(r["log_reduction"])
        study_ctrl = "vs_water_control" if use_p05_wat else r["control_type"]
        study_rows.append({
            "study_id": sid,
            "is_preprint": int(r["is_preprint"]),
            "matrix_stratum": r["matrix_stratum"],
            "matrix_binary": mbin,
            "paw_mode": r["paw_mode"],
            "control_type": study_ctrl,
            "censor_flag": r["censor_flag"],
            "primary_log_reduction": prim_val,
            "p02_all36_mean": np.nan,
            "effective_3log": 1 if prim_val >= 3.0 else 0,
            "ph": r["ph"],
            "activation_time_min": r["activation_time_min"],
            "contact_time_min": r["contact_time_min"],
            "selection_note": note,
        })
    return pd.DataFrame(study_rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = build_condition_rows()
    df = pd.DataFrame(rows)

    # Strict integrity assertions
    assert set(df["study_id"].unique()) == ALLOWED_STUDIES, "Study set mismatch!"
    assert len(df[df["study_id"] == "P02"]) == 36, "P02 must have exactly 36 clean Muscle+RoughSkin cells"
    assert len(df[df["study_id"] == "P10"]) == 27, "P10 must have exactly 27 distinct microbial configs"
    assert len(df[(df["study_id"] == "P10") & (df["jets"] == 2)]) == 15, "P10 2-jet must have 15 complete-chemistry configs"
    assert len(df[df["study_id"] == "P05"]) == 12, "P05 must have 8 Table1 + 4 Table2 rows"
    assert len(df[df["study_id"] == "P08"]) == 5, "P08 must have 5 PAW bacterial rows"

    df.to_csv(MASTER_CSV, index=False, encoding="utf-8-sig")

    sdf = build_study_level(df)
    assert len(sdf) == 22, "Study-level dataset must have 22 independent studies"
    sdf.to_csv(STUDY_CSV, index=False, encoding="utf-8-sig")

    print(f"Saved {MASTER_CSV}: {len(df)} condition rows across {df['study_id'].nunique()} studies.")
    print(f"Saved {STUDY_CSV}: {len(sdf)} independent study rows.")
    print(df.groupby("study_id")["obs_id"].count().to_string())


if __name__ == "__main__":
    main()
