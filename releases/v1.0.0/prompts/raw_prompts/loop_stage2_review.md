# Phản biện Độc lập (Antigravity Audit) — Giai đoạn 2 (Vòng 2B)

**Phạm vi kiểm duyệt:** `docs/01..08`, `docs/AI_USAGE_DECLARATION.md`, `data/DATA_DICTIONARY.md`, `claims/CLAIM_REGISTER.md`, `claims/claim_register.csv`, và 3 notebook thực thi (`notebooks/01..03`).

## 1. Kết quả Kiểm tra Tự động (Programmatic Audit)
- `data/DATA_DICTIONARY.md`: Khớp 100% toàn bộ `14` cột (`paw_study_level.csv`), `43` cột (`paw_master_dataset.csv`), và `26` cột (`papers_catalog.csv`) — `missing = []`.
- `docs/03_LITERATURE_REVIEW_TEMPLATE.md`: Khớp 100% cả `22/22` DOI độc lập từ `papers_catalog.csv` + bảng 18 bài loại/tách nền — `missing = []`.
- Thực thi 3 Jupyter Notebooks (`notebooks/01_data_audit_and_cleaning.ipynb`, `02_eda_and_power.ipynb`, `03_inference_tobit_and_model_eval.ipynb`): `errors = 0` trên toàn bộ 24 cells qua `nbclient`.
- Quét sạch URL trung gian `consensus.app`, khóa API và PII ở các biểu mẫu nội dung (`docs/01..08`, `claims/`).

## 2. Danh sách Lỗi phát hiện cần Sửa

### `[CRITICAL-1]` Lệnh tái lập trong `docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md` gọi gói/kernel không có thực (`nbconvert`, `pptk-py312`)
1. **Vị trí:** `docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md` dòng 126, 134–135, 250–280.
2. **Lý do sai/yếu:**
   - File `requirements.txt` của môi trường `.venv` cài `nbformat`, `nbclient`, `ipykernel` (tên kernel chuẩn `python3`), **không cài `nbconvert`** và không đăng ký kernel `pptk-py312`. Nếu người chấm chạy đúng khối lệnh PowerShell ở Mục 5.2 của `docs/04`, lệnh `python -m nbconvert --to notebook --execute --ExecutePreprocessor.kernel_name=pptk-py312 ...` sẽ lỗi ngay lập tức.
   - Tương tự, `git rev-parse HEAD` trên máy chưa khởi tạo Git repo cũng trả lỗi nếu chạy trong script `Stop`.
3. **Yêu cầu sửa:** Cập nhật `docs/04` hướng dẫn chính xác lệnh đã kiểm chứng chạy thực tế thành công (`.\.venv\Scripts\python.exe .\scripts\build_and_run_notebooks.py` dùng `nbclient` + `python3` kernel, hoặc `nbclient` API; bỏ giả định cứng `nbconvert`/`pptk-py312` và tách lệnh `git` thành tùy chọn sau khi đẩy lên GitHub).

### `[CRITICAL-2]` Hỏng cú pháp bảng Markdown & ngắt dòng giữa từ trong `docs/06_MODEL_EVALUATION_TEMPLATE.md`
1. **Vị trí:** `docs/06_MODEL_EVALUATION_TEMPLATE.md` dòng 74–75 (`tính bằng log₁₀ CFU\n. Giá trị...`) và dòng 80–81 (hàng tiêu đề 6 cột nhưng dòng ngăn cách `|---|` bị thừa 10 cột `|---|---|---|---|---|---:|...|`).
2. **Lý do sai/yếu:** Bảng 1 (Hiệu năng hồi quy) không render đúng trên GitHub/trình xem Markdown do lệch số cột dòng ngăn cách.
3. **Yêu cầu sửa:** Chuẩn hóa dòng 81 thành đúng 6 cột `|---|---:|---|---:|---:|---:|` và ghép dòng 74–75 liền mạch.

### `[MAJOR-1]` Lỗi ngắt dòng ký hiệu LaTeX `\` trong `docs/05_STATISTICAL_ANALYSIS_PLAN.md`
1. **Vị trí:** `docs/05_STATISTICAL_ANALYSIS_PLAN.md` dòng 712–716 (`{|\` ngắt dòng trước `hat\beta_{3,\mathrm{full}}|}`).
2. **Lý do sai/yếu:** Làm hỏng công thức KaTeX/LaTeX khi hiển thị trên GitHub.
3. **Yêu cầu sửa:** Đưa toàn bộ biểu thức phân số `D_i` thành dòng LaTeX chuẩn không bị gãy lệnh `\hat`.

### `[MAJOR-2]` Đồng bộ tham chiếu tệp JSON chuẩn `output/biomed_stats_v2.json` trong `docs/` và `claims/`
1. **Vị trí:** Cần bảo đảm `docs/04`, `docs/05`, `docs/06`, `claims/CLAIM_REGISTER.md` ghi thống nhất tên tệp JSON mới nhất `output/biomed_stats_v2.json` (và bản sao `data/processed/biomed_stats_v2.json`) cùng `output/figures/fig8_calibration_risk_v2.png` thay vì tên cũ bị khóa ACL ở Vòng 1A.

---
CRITICAL: 2 | MAJOR: 2 | MINOR: 0
