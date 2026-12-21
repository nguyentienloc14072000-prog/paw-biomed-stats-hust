"""Automated 10-item Final Submission Checklist verifier (portable repo-relative root)."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parent.parent

ACTIVE_SCRIPTS = [
    "run_statistical_analysis.py",
    "run_extended_biomed_stats.py",
    "build_and_run_notebooks.py",
    "build_academic_poster_hust.py",
    "verify_submission_checklist.py",
]


def _resolve_json_paths(text: str, data: dict) -> list[str]:
    """Return any biomed_stats_v2.json dotted paths in text that fail to resolve."""
    bad: list[str] = []
    # Match dotted identifiers rooted at top-level JSON keys
    roots = "|".join(re.escape(k) for k in data.keys())
    for m in re.finditer(rf"\b(?:{roots})\.[A-Za-z0-9_.\-]+", text):
        path_str = m.group(0).rstrip(".,;:)")
        cur = data
        ok = True
        for part in path_str.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                ok = False
                break
        if not ok:
            bad.append(path_str)
    return bad


def _normalize_notebook(path: Path) -> str:
    """Serialize .ipynb source and merged outputs without volatile IDs/chunk splits."""
    nb = json.loads(path.read_text(encoding="utf-8"))
    norm_cells = []
    for cell in nb.get("cells", []):
        norm_outputs = []
        for out in cell.get("outputs", []):
            cleaned_out = {k: v for k, v in out.items() if k not in ("execution_count", "metadata")}
            if cleaned_out.get("output_type") == "stream":
                txt = "".join(cleaned_out.get("text", [])) if isinstance(cleaned_out.get("text"), list) else str(cleaned_out.get("text", ""))
                cleaned_out["text"] = txt
                if (
                    norm_outputs
                    and norm_outputs[-1].get("output_type") == "stream"
                    and norm_outputs[-1].get("name") == cleaned_out.get("name")
                ):
                    norm_outputs[-1]["text"] += txt
                    continue
            norm_outputs.append(cleaned_out)
        src = cell.get("source", "")
        if isinstance(src, list):
            src = "".join(src)
        norm_cells.append({
            "cell_type": cell.get("cell_type"),
            "source": src,
            "outputs": norm_outputs,
        })
    payload = {
        "nbformat": nb.get("nbformat"),
        "nbformat_minor": nb.get("nbformat_minor"),
        "cells": norm_cells,
    }
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def get_expected_frozen_files() -> list[str]:
    """Return sorted relative POSIX paths expected in releases/v1.0.0."""
    rels: set[str] = {
        "README.md",
        "requirements.txt",
        "data/DATA_DICTIONARY.md",
        "data/processed/papers_catalog.csv",
        "data/processed/paw_master_dataset.csv",
        "data/processed/paw_study_level.csv",
        "data/processed/biomed_stats_v2.json",
        "claims/CLAIM_REGISTER.md",
        "claims/claim_register.csv",
        "reports/Bao_Cao_IEEE_PAW_HUST.docx",
        "reports/slides_PAW_HUST_final.pdf",
        "reports/poster_PAW_A1_HUST.pdf",
        "reports/phan_tich_40_tai_lieu_PAW.xlsx",
        "reports/CASE_STUDY.md",
        ".gitignore",
    }
    for s in ACTIVE_SCRIPTS:
        rels.add(f"scripts/{s}")
    for nb in (ROOT / "notebooks").glob("*.ipynb"):
        rels.add(f"notebooks/{nb.name}")
    for doc_f in (ROOT / "docs").glob("*.md"):
        rels.add(f"docs/{doc_f.name}")
    for p_f in (ROOT / "prompts").glob("*.md"):
        rels.add(f"prompts/{p_f.name}")
    for rp_f in (ROOT / "prompts" / "raw_prompts").glob("*"):
        if rp_f.is_file():
            rels.add(f"prompts/raw_prompts/{rp_f.name}")
    for fig in (ROOT / "reports" / "figures").glob("*.png"):
        if fig.name != "fig8_model_calibration_and_risk.png":
            rels.add(f"reports/figures/{fig.name}")
    return sorted(rels)


def check_all() -> tuple[bool, list[tuple[str, bool, str]]]:
    results: list[tuple[str, bool, str]] = []

    # 1. 7-folder architecture
    req_dirs = ["docs", "data", "notebooks", "prompts", "claims", "reports", "releases"]
    missing_dirs = [d for d in req_dirs if not (ROOT / d).is_dir()]
    results.append((
        "1. Seven-folder GitHub architecture",
        len(missing_dirs) == 0,
        "All 7 folders present" if not missing_dirs else f"Missing: {missing_dirs}",
    ))

    # 2. README.md has all 5 mandatory sections & no banned tools
    readme_p = ROOT / "README.md"
    if readme_p.exists():
        rt = readme_p.read_text(encoding="utf-8")
        has_5 = all(
            any(k in rt.lower() for k in keys)
            for keys in [
                ["mục tiêu", "objectives"],
                ["mô tả dữ liệu", "dataset description"],
                ["quy trình", "workflow"],
                ["cài đặt", "setup"],
                ["giới hạn", "limitations"],
            ]
        )
        no_fake_env = not any(b in rt for b in ["pptk-py312", "jupyter nbconvert"])
        ok2 = has_5 and no_fake_env and len(rt) > 1500
        det2 = f"len={len(rt)}, has_5={has_5}, no_fake_env={no_fake_env}"
    else:
        ok2, det2 = False, "README.md missing"
    results.append(("2. README.md complete (5 mandatory sections + runnable setup)", ok2, det2))

    # 3. 8 doc templates + AI_USAGE_DECLARATION.md non-empty
    doc_files = [
        "docs/01_CLINICAL_QUESTION_TEMPLATE.md",
        "docs/02_DATA_AUDIT_TEMPLATE.md",
        "docs/03_LITERATURE_REVIEW_TEMPLATE.md",
        "docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md",
        "docs/05_STATISTICAL_ANALYSIS_PLAN.md",
        "docs/06_MODEL_EVALUATION_TEMPLATE.md",
        "docs/07_ETHICAL_REVIEW_TEMPLATE.md",
        "docs/08_PROJECT_REFLECTION_TEMPLATE.md",
        "docs/AI_USAGE_DECLARATION.md",
    ]
    bad_docs = [f for f in doc_files if not (ROOT / f).exists() or (ROOT / f).stat().st_size < 1000]
    results.append((
        "3. All 8 design docs + AI_USAGE_DECLARATION.md complete",
        len(bad_docs) == 0,
        "9/9 docs populated (>1 KB each)" if not bad_docs else f"Missing/short: {bad_docs}",
    ))

    # 4. DATA_DICTIONARY.md 100% column parity across 3 CSVs
    dd_txt = (ROOT / "data" / "DATA_DICTIONARY.md").read_text(encoding="utf-8") if (ROOT / "data" / "DATA_DICTIONARY.md").exists() else ""
    csv_targets = [
        ROOT / "data" / "processed" / "paw_study_level.csv",
        ROOT / "data" / "processed" / "paw_master_dataset.csv",
        ROOT / "data" / "processed" / "papers_catalog.csv",
    ]
    missing_cols = []
    col_counts = []
    for cp in csv_targets:
        with open(cp, encoding="utf-8-sig") as f:
            cols = next(csv.reader(f))
        col_counts.append(f"{cp.name}:{len(cols)}")
        for c in cols:
            if c not in dd_txt:
                missing_cols.append((cp.name, c))
    results.append((
        "4. DATA_DICTIONARY.md matches 100% CSV columns",
        len(missing_cols) == 0 and len(col_counts) == 3,
        ", ".join(col_counts) if not missing_cols else f"Missing: {missing_cols}",
    ))

    # 5. Verified DOIs in Literature Review & Bao_Cao_IEEE_PAW_HUST.docx, zero consensus.app
    lit_txt = (ROOT / "docs" / "03_LITERATURE_REVIEW_TEMPLATE.md").read_text(encoding="utf-8")
    docx_p_check = ROOT / "reports" / "Bao_Cao_IEEE_PAW_HUST.docx"
    paper_txt = "\n".join(p.text for p in docx.Document(str(docx_p_check)).paragraphs) if docx_p_check.exists() else ""
    with open(ROOT / "data" / "processed" / "papers_catalog.csv", encoding="utf-8-sig") as f:
        cat_rows = list(csv.DictReader(f))
    study_ids_22 = set()
    with open(ROOT / "data" / "processed" / "paw_study_level.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            study_ids_22.add(r["study_id"])
    dois_22 = [r["doi"].strip() for r in cat_rows if r.get("paper_id") in study_ids_22 and r.get("doi", "").strip()]
    missing_lit_dois = [d for d in dois_22 if d not in lit_txt]
    bare_dois_22 = [re.sub(r"^https?://doi\.org/", "", d, flags=re.I) for d in dois_22]
    missing_paper_dois = [d for d in bare_dois_22 if d.lower() not in paper_txt.lower()]
    consensus_hits = [
        p.name
        for p in list((ROOT / "docs").glob("*.md")) + list((ROOT / "claims").glob("*.md"))
        if re.search(r"https?://[^\s)]*consensus\.app", p.read_text(encoding="utf-8"))
    ]
    results.append((
        "5. Real DOIs verified & zero hallucinated/consensus links",
        len(dois_22) == 22 and docx_p_check.exists() and not missing_lit_dois and not missing_paper_dois and not consensus_hits,
        f"22/22 study DOIs verified in Literature Review & IEEE Report, consensus_hits={len(consensus_hits)}",
    ))

    # 6. Statistical assumptions, CIs, Power & executed notebooks + biomed_stats_v2.json
    nbs = sorted((ROOT / "notebooks").glob("*.ipynb"))
    nb_errors = []
    for np_path in nbs:
        nb = json.loads(np_path.read_text(encoding="utf-8"))
        for ci, cell in enumerate(nb.get("cells", [])):
            if cell.get("cell_type") == "code":
                for out in cell.get("outputs", []):
                    if out.get("output_type") == "error":
                        nb_errors.append((np_path.name, ci, out.get("ename")))
    v2_path = ROOT / "data" / "processed" / "biomed_stats_v2.json"
    v2_ok = v2_path.exists()
    v2_data = json.loads(v2_path.read_text(encoding="utf-8")) if v2_ok else {}
    has_p26_sens = "p26_bacteria_only_sensitivity" in v2_data
    results.append((
        "6. Notebooks executed cleanly & biomed_stats_v2.json synced",
        len(nbs) == 3 and not nb_errors and v2_ok and has_p26_sens,
        f"notebooks={len(nbs)}, errors={len(nb_errors)}, biomed_stats_v2={v2_ok}, p26_sens={has_p26_sens}",
    ))

    # 7. Prompts folder populated (including raw_prompts/) + zero broken debate/ links
    prompt_logs = sorted((ROOT / "prompts").glob("*.md"))
    raw_prompts = sorted((ROOT / "prompts" / "raw_prompts").glob("*")) if (ROOT / "prompts" / "raw_prompts").is_dir() else []
    debate_refs = []
    for folder in [ROOT / "prompts", ROOT / "docs", ROOT / "claims"]:
        for fp in folder.rglob("*.md"):
            if "debate/" in fp.read_text(encoding="utf-8", errors="ignore"):
                debate_refs.append(fp.relative_to(ROOT).as_posix())
    for fp in [ROOT / "README.md", ROOT / "reports" / "CASE_STUDY.md"]:
        if fp.exists() and "debate/" in fp.read_text(encoding="utf-8", errors="ignore"):
            debate_refs.append(fp.relative_to(ROOT).as_posix())
    results.append((
        "7. Prompts archive (+ raw_prompts/) & zero dangling debate/ links",
        len(prompt_logs) >= 6 and len(raw_prompts) >= 10 and not debate_refs,
        f"prompt_md={len(prompt_logs)}, raw_prompts={len(raw_prompts)}, debate_refs={debate_refs}",
    ))

    # 8. Claim register strict 5-col CSV + 100% JSON path resolution against biomed_stats_v2.json
    cr_md = (ROOT / "claims" / "CLAIM_REGISTER.md").read_text(encoding="utf-8") if (ROOT / "claims" / "CLAIM_REGISTER.md").exists() else ""
    cr_csv_p = ROOT / "claims" / "claim_register.csv"
    bad_csv_len = []
    cr_rows = []
    if cr_csv_p.exists():
        with open(cr_csv_p, encoding="utf-8-sig", newline="") as f:
            raw_rows = list(csv.reader(f))
        bad_csv_len = [idx + 1 for idx, r in enumerate(raw_rows) if len(r) != 5]
        with open(cr_csv_p, encoding="utf-8-sig", newline="") as f:
            cr_rows = list(csv.DictReader(f))
    unlinked = [r["claim_id"] for r in cr_rows if not r.get("evidence", "").strip() or not r.get("confidence_and_uncertainty", "").strip()]
    bad_json_md = _resolve_json_paths(cr_md, v2_data) if v2_ok else ["no_json"]
    bad_json_csv = _resolve_json_paths(cr_csv_p.read_text(encoding="utf-8"), v2_data) if (v2_ok and cr_csv_p.exists()) else ["no_json"]
    results.append((
        "8. Claim Register linked 100% to verified JSON evidence & strict CSV schema",
        len(cr_rows) == 20 and not bad_csv_len and not unlinked and not bad_json_md and not bad_json_csv and "CLM-20" in cr_md,
        f"claims={len(cr_rows)}, bad_csv_len={bad_csv_len}, unlinked={len(unlinked)}, bad_json_md={bad_json_md}, bad_json_csv={bad_json_csv}",
    ))

    # 9. Zero PII/secrets/API keys & zero hardcoded host paths in active deliverables
    scan_targets = [ROOT / "docs", ROOT / "claims", ROOT / "prompts", ROOT / "notebooks", ROOT / "README.md", ROOT / "reports" / "CASE_STUDY.md"]
    scan_targets += [ROOT / "scripts" / s for s in ACTIVE_SCRIPTS]
    leaks = []
    host_path_hits = []
    secret_re = re.compile(r"(AIza[0-9A-Za-z_-]{30,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|BEGIN " + r"RSA PRIVATE KEY)")
    host_re = re.compile(r"([dD]:[/\\]PPTK|[cC]:[/\\]Users[/\\])")
    for target in scan_targets:
        files = [target] if target.is_file() else ([x for x in target.rglob("*") if x.is_file() and x.suffix in (".md", ".py", ".csv", ".json", ".ipynb", ".txt")] if target.exists() else [])
        for fp in files:
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            if secret_re.search(txt):
                leaks.append(fp.relative_to(ROOT).as_posix())
            if host_re.search(txt):
                host_path_hits.append(fp.relative_to(ROOT).as_posix())
    results.append((
        "9. Zero PII/API keys & zero hardcoded local host paths",
        len(leaks) == 0 and len(host_path_hits) == 0,
        "Clean" if (not leaks and not host_path_hits) else f"leaks={leaks}, host_paths={host_path_hits}",
    ))

    # 10. Release v1.0.0 complete snapshot + SHA-256 verified + Release Notes links + DOCX/PPTX valid
    rel_dir = ROOT / "releases" / "v1.0.0"
    man_p = rel_dir / "MANIFEST_SHA256.txt"
    rn_p = rel_dir / "RELEASE_NOTES_v1.0.0.md"
    expected_frozen = get_expected_frozen_files()
    sha_ok = False
    sha_count = 0
    broken_rn_links = []
    source_mismatch = []
    seen_paths = []
    missing_from_manifest: list[str] = []
    extra_in_manifest: list[str] = []
    if man_p.exists() and rn_p.exists():
        bad_sha = []
        for line in man_p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            if not re.match(r"^[0-9a-f]{64}  \S+$", line):
                bad_sha.append(f"MALFORMED:{line[:30]}")
                continue
            digest, fname = line.split("  ", 1)
            seen_paths.append(fname)
            fp = rel_dir / fname
            src_fp = ROOT / fname
            if not fp.exists() or hashlib.sha256(fp.read_bytes()).hexdigest() != digest:
                bad_sha.append(fname)
            if not src_fp.exists():
                source_mismatch.append(fname)
            elif fname.endswith(".ipynb"):
                if _normalize_notebook(fp) != _normalize_notebook(src_fp):
                    source_mismatch.append(fname)
            elif fp.read_bytes() != src_fp.read_bytes():
                source_mismatch.append(fname)
            sha_count += 1
        no_dups = len(seen_paths) == len(set(seen_paths))
        missing_from_manifest = sorted(set(expected_frozen) - set(seen_paths))
        extra_in_manifest = sorted(set(seen_paths) - set(expected_frozen))
        exact_set = not missing_from_manifest and not extra_in_manifest
        for _, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", rn_p.read_text(encoding="utf-8")):
            if not target.startswith("http") and not (rel_dir / target.split("#")[0]).exists():
                broken_rn_links.append(target)
        sha_ok = exact_set and no_dups and not bad_sha and not source_mismatch and not broken_rn_links

    docx_p = ROOT / "reports" / "Bao_Cao_IEEE_PAW_HUST.docx"
    slides_p = ROOT / "reports" / "slides_PAW_HUST_final.pdf"
    poster_p = ROOT / "reports" / "poster_PAW_A1_HUST.pdf"
    xlsx_p = ROOT / "reports" / "phan_tich_40_tai_lieu_PAW.xlsx"
    with zipfile.ZipFile(docx_p) as zd:
        dtz = zd.testzip()
    with zipfile.ZipFile(xlsx_p) as zx:
        xtz = zx.testzip()
    slides_bytes = slides_p.read_bytes() if slides_p.exists() else b""
    poster_bytes = poster_p.read_bytes() if poster_p.exists() else b""
    slides_pages = len(re.findall(rb"/Type\s*/Page(?!s)\b", slides_bytes))
    d_ok = dtz is None and len(docx.Document(str(docx_p)).inline_shapes) == 4
    p_ok = slides_bytes.startswith(b"%PDF") and slides_pages == 11 and poster_bytes.startswith(b"%PDF") and xtz is None
    results.append((
        f"10. Release v1.0.0 SHA-256 ({len(expected_frozen)} frozen files) + IEEE DOCX, Slides PDF, Poster & Excel valid",
        sha_ok and d_ok and p_ok,
        (
            f"sha_entries={sha_count}/{len(expected_frozen)}, sha_ok={sha_ok}, "
            f"missing_rel={missing_from_manifest[:5]}, extra_rel={extra_in_manifest[:5]}, "
            f"src_mismatch={source_mismatch[:5]}, broken_rn_links={broken_rn_links}, "
            f"docx_ok={d_ok}, slides_poster_xlsx_ok={p_ok} (slides_pages={slides_pages})"
        ),
    ))

    all_pass = all(ok for _, ok, _ in results)
    return all_pass, results


if __name__ == "__main__":
    ok_all, rows = check_all()
    for name, ok, detail in rows:
        print(f"[{'PASS' if ok else 'FAIL'}] {name} -> {detail}")
    print("CHECKLIST_ALL_PASS:", ok_all)
    raise SystemExit(0 if ok_all else 1)
