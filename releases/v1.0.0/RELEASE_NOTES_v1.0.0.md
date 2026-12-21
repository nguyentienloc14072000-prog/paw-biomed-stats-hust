# Ghi chú Phát hành Phiên bản v1.0.0

**Đề tài:** Hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW) trên thực phẩm rắn và môi trường lỏng: Phân tích thống kê thứ cấp 22 nghiên cứu thực nghiệm  
**Sinh viên thực hiện:** Phạm Trường Giang (`202414495`), Nguyễn Tiến Lộc (`202414537`)  
**Giảng viên hướng dẫn:** TS. Trần Anh Vũ, TS. Hoàng Quang Huy  
**Học phần:** Phương pháp thống kê và dữ liệu y sinh — Đại học Bách khoa Hà Nội (2026)  
**Phiên bản:** `v1.0.0` (Đóng băng toàn phần phục vụ nộp bài và kiểm chứng tái lập trên máy sạch)

Phiên bản `v1.0.0` đóng gói **đầy đủ 65 tệp** gồm toàn bộ sản phẩm nghiên cứu bản chốt (Báo cáo IEEE Word, Slide 11 trang PDF, Poster A1, Bảng phân tích 40 tài liệu Excel, Case Study), 3 bảng dữ liệu CSV chuẩn hóa, kết quả JSON, từ điển 83 biến, 5 kịch bản mã nguồn Python thực thi, 3 Jupyter Notebook đã chạy sạch, 9 hồ sơ học thuật trong `docs/`, toàn bộ nhật ký và prompt nguyên văn (`prompts/`), sổ đăng ký 20 tuyên bố khoa học (`claims/`) và 9 biểu đồ PNG. Cấu trúc bên trong `releases/v1.0.0/` giữ nguyên đúng phân cấp tương đối của kho lưu trữ gốc.

---

## 1. Danh mục Thành phần Đóng băng (65 tệp đối chiếu trong `MANIFEST_SHA256.txt`)

### 1.1. Sản phẩm chính, Dữ liệu & Mã nguồn
- [README.md](README.md), [requirements.txt](requirements.txt) & [.gitignore](.gitignore)
- [reports/Bao_Cao_IEEE_PAW_HUST.docx](reports/Bao_Cao_IEEE_PAW_HUST.docx) (Báo cáo khoa học IEEE 2 cột, 5 trang — bản chốt)
- [reports/slides_PAW_HUST_final.pdf](reports/slides_PAW_HUST_final.pdf) (Slide thuyết trình 11 trang mẫu HUST — bản chốt; [Canva](https://canva.link/fbjc4ya9am2c2dt))
- [reports/poster_PAW_A1_HUST.pdf](reports/poster_PAW_A1_HUST.pdf) (Poster học thuật khổ A1)
- [reports/phan_tich_40_tai_lieu_PAW.xlsx](reports/phan_tich_40_tai_lieu_PAW.xlsx) (Bảng phân tích đầy đủ 40 tài liệu sàng lọc)
- [reports/CASE_STUDY.md](reports/CASE_STUDY.md) & thư mục biểu đồ `reports/figures/` (9 ảnh PNG)
- [data/DATA_DICTIONARY.md](data/DATA_DICTIONARY.md) cùng 3 bảng CSV (`papers_catalog.csv`, `paw_master_dataset.csv`, `paw_study_level.csv`) và [data/processed/biomed_stats_v2.json](data/processed/biomed_stats_v2.json)
- 5 kịch bản thực thi trong `scripts/` (`run_statistical_analysis.py`, `run_extended_biomed_stats.py`, `build_and_run_notebooks.py`, `build_academic_poster_hust.py`, `verify_submission_checklist.py`)
- 3 notebook đã chạy sạch trong `notebooks/` (`01_data_audit_and_cleaning.ipynb`, `02_eda_and_power.ipynb`, `03_inference_tobit_and_model_eval.ipynb`)
- [claims/CLAIM_REGISTER.md](claims/CLAIM_REGISTER.md) & [claims/claim_register.csv](claims/claim_register.csv)
- Nhật ký & bản lưu prompt trong `prompts/` (`00`–`05` và `prompts/raw_prompts/`)

### 1.2. Tám hồ sơ thiết kế học thuật & Khai báo AI trong `docs/`
1. [docs/01_CLINICAL_QUESTION_TEMPLATE.md](docs/01_CLINICAL_QUESTION_TEMPLATE.md)
2. [docs/02_DATA_AUDIT_TEMPLATE.md](docs/02_DATA_AUDIT_TEMPLATE.md)
3. [docs/03_LITERATURE_REVIEW_TEMPLATE.md](docs/03_LITERATURE_REVIEW_TEMPLATE.md)
4. [docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md](docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md)
5. [docs/05_STATISTICAL_ANALYSIS_PLAN.md](docs/05_STATISTICAL_ANALYSIS_PLAN.md)
6. [docs/06_MODEL_EVALUATION_TEMPLATE.md](docs/06_MODEL_EVALUATION_TEMPLATE.md)
7. [docs/07_ETHICAL_REVIEW_TEMPLATE.md](docs/07_ETHICAL_REVIEW_TEMPLATE.md)
8. [docs/08_PROJECT_REFLECTION_TEMPLATE.md](docs/08_PROJECT_REFLECTION_TEMPLATE.md)
9. [docs/AI_USAGE_DECLARATION.md](docs/AI_USAGE_DECLARATION.md)

---

## 2. Tóm tắt Kết quả Định lượng Chính

| Mục tiêu / Kiểm toán | Kết quả định lượng kiểm chứng (`biomed_stats_v2.json`) |
|---|---|
| Sàng lọc & Kiểm toán dữ liệu khuyết | 40 PDF OpenAlex → 22 nghiên cứu (120 điều kiện; trọng tâm vi khuẩn kèm `P33` TVC và `P26` bào tử nấm). Thiếu `ph` ở 6/22 bài (gồm 3/3 nghiên cứu đạm động vật); Fisher `2/11` vs `4/11`, `p = 0,6351`. |
| **MT1 — Hiệu quả khử khuẩn** | `N = 20`: Lỏng/Tại chỗ `3,828 ± 1,501 log₁₀` vs Rắn/Tạo sẵn `1,514 ± 1,111 log₁₀`, chênh lệch **+2,313 log₁₀** (Welch `[1,026; 3,601]`, Bootstrap `[1,159; 3,414]`, Welch `p = 0,0017`, Cohen's `d = 1,781`, Power `94,7%`).<br>`N = 22` đạt ngưỡng `≥ 3,0 log₁₀`: **90,9%** vs **18,2%** (Newcombe `[31,6; 87,8]`, Fisher `p = 0,0019`, Power MC `93,6%`); độ nhạy loại `P26` vẫn giữ Welch `p = 0,0033` và Fisher `p = 0,0019`. |
| **MT2 — Hồi quy hiệu chỉnh & Nội bài** | Giữ cố định `ph` và `contact_time_min`: **Tobit MLE** (`N = 16`, bảo toàn `P15 ≥ 4,0` và `P21 > 6,0`) cho **β = −1,998 log₁₀** (Wald `[−3,328; −0,668]`, Bootstrap `[−3,441; −0,612]`, `p = 0,0032`, Power Wald `83,8%`; loại `P26` cho `β = −2,084`, `p = 0,00075`). **OLS-HC3** (`N = 14`) cho **β = −1,720 log₁₀** (`p = 0,0407`). Kết hợp phân tích ghép cặp/đa yếu tố nội bài `P02`, `P05`, `P10`. |
| **MT3 — Dự báo ngoài mẫu (LOOCV)** | Liên tục (`N = 14`): Tobit `R² = −0,472 [−2,891; 0,416]`, `RMSE = 1,741 [1,104; 2,319]` (riêng `P11 + P26` chiếm `58,9%` tổng bình phương sai số Tobit và `47,1%` của OLS); OLS `R² = −0,236 [−1,697; 0,336]`, `RMSE = 1,596 [1,114; 2,038]`.<br>Phân loại (`N = 16`): `AUROC = 0,733 [0,417; 1,000]`, `AUPRC = 0,781 [0,547; 1,000]`, `AP = 0,803 [0,622; 1,000]`, Brier `0,2003 [0,0825; 0,3389]` cao hơn mô hình nền theo phân nhóm `0,1918 [0,0574; 0,3568]`, hiệu chuẩn `intercept = 0,610 · slope = 0,593` *(KTC 95% của AUROC/AUPRC/AP/F1 lấy mẫu có điều kiện trên xác suất LOOCV cố định)*. |
| **Rủi ro quyết định FP / FN** | Ngưỡng `0,50`: `TP = 8, FP = 1 (P11), TN = 5, FN = 2 (P28, P30)` (độ nhạy `0,800 [0,490; 0,943]`, độ đặc hiệu `0,833 [0,436; 0,970]`, `F1 = 0,842 [0,632; 1,000]`). Riêng tầng thực phẩm rắn (`n = 7`): `TP = 0, TN = 5, FN = 2` (độ nhạy `0,000 [0,000; 0,658]`). Ngưỡng `0,70`: `TP = 5, FP = 1, TN = 5, FN = 5` (độ nhạy `0,500 [0,237; 0,763]`, `F1 = 0,625 [0,308; 0,857]`). |

---

## 3. Tái lập Kết quả trên Máy Sạch

Sử dụng môi trường Windows PowerShell với Python 3.12, `.\.venv`, thư viện trong `requirements.txt` và `seed = 42`. Chạy tuần tự `scripts/run_statistical_analysis.py` → `scripts/run_extended_biomed_stats.py` → `scripts/build_and_run_notebooks.py` → `scripts/verify_submission_checklist.py` (xem chi tiết tại [Mục 4 của README.md](README.md)).

---

## 4. Xác minh Tính toàn vẹn SHA-256 (65 Tệp Đóng băng)

Tệp [MANIFEST_SHA256.txt](MANIFEST_SHA256.txt) chứa đúng 65 dòng mã băm SHA-256 (64 ký tự hex) tương ứng 1-1 với toàn bộ 65 tệp đóng băng trong `releases/v1.0.0/`:

```powershell
# Chạy tại thư mục releases/v1.0.0
$lines = @(Get-Content '.\MANIFEST_SHA256.txt' -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })
$errors = 0
$seen = [System.Collections.Generic.HashSet[string]]::new()
foreach ($ln in $lines) {
    if ($ln -notmatch '^([0-9a-f]{64})\s{2}(.+)$') { Write-Error "Malformed line: $ln"; $errors++; continue }
    $hash = $matches[1]; $rel = $matches[2]
    if (-not $seen.Add($rel)) { Write-Error "Duplicate path: $rel"; $errors++ }
    if (-not (Test-Path -LiteralPath $rel)) { Write-Error "Missing file: $rel"; $errors++; continue }
    $actual = (Get-FileHash -LiteralPath $rel -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $hash) { Write-Error "SHA256 mismatch: $rel"; $errors++ }
}
if ($errors -gt 0) { exit 1 }
Write-Host "VERIFIED: $($lines.Count)/$($lines.Count) SHA-256 matches" -ForegroundColor Green
```
