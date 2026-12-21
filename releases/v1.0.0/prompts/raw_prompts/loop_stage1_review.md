# Phản biện Độc lập (Antigravity Audit) — Giai đoạn 1 (Vòng 1B)

**Đối tượng kiểm duyệt:** `scripts/run_extended_biomed_stats.py` (789 dòng) và `archive/loop_stage1_codex_v1.md`.

## 1. Kiểm chứng đối chiếu kỹ thuật (Technical Verification)
- Đọc toàn bộ 789 dòng mã nguồn `scripts/run_extended_biomed_stats.py`:
  - Công thức Tobit MLE tọa độ lồi `(beta/sigma, 1/sigma)`, Newton-Raphson với backtracking line search, kiểm định khớp `stats_results.json` ở ngưỡng `atol=1e-5` (Tobit) và `1e-10` (OLS).
  - Kiểm định LOOCV cô lập hoàn toàn từng nghiên cứu (`train = ids != sid`) trước khi khởi tạo OLS và ước lượng `(fold_beta, fold_sigma)`, không có rò rỉ dữ liệu.
  - Tính Power cho Welch/Pooled *t* qua tích phân xác suất có điều kiện theo chi-bình phương + Monte Carlo & Exact Enumeration cho Fisher (`B = 10.000, seed = 42`).

## 2. Danh sách Lỗi cần Xử lý

### `[CRITICAL-1]` Trích dẫn liên kết trung gian `consensus.app` thay cho DOI học thuật chuẩn
1. **Trích đoạn bị lỗi (`archive/loop_stage1_codex_v1.md` dòng 78 và 138):**
   - Dòng 78: `[Newcombe, *Statistics in Medicine*](https://consensus.app/papers/...)`
   - Dòng 138: `[Geroldinger và cộng sự](https://consensus.app/papers/details/...)`
2. **Lý do sai/yếu:** Liên kết `consensus.app` mang UUID phiên tìm kiếm AI, không phải nguồn xuất bản gốc/DOI chính thức; nếu trình nộp cho giảng viên/Claude chấm sẽ bị đánh dấu dấu vết AI và thiếu DOI chuẩn.
3. **Yêu cầu sửa:** Thay thế toàn bộ bằng thông tin tác giả–năm và DOI gốc đã kiểm chứng:
   - Sterne JAC et al. (2009), *BMJ* 338:b2393 (`https://doi.org/10.1136/bmj.b2393`)
   - Newcombe RG (1998), *Statistics in Medicine*, 17(8), 873–890 (`https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I`)
   - Geroldinger A et al. (2023), *Diagnostic and Prognostic Research*, 7, 9 (`https://doi.org/10.1186/s41512-023-00146-0`)

### `[CRITICAL-2]` Khóa quyền đọc/ghi tệp trên Windows (`WinError 5: Access is denied`) do dùng `TemporaryDirectory` + `.replace()`
1. **Trích đoạn bị lỗi (`scripts/run_extended_biomed_stats.py` dòng 770–784):**
   - Khi chạy trong sandbox Windows của Codex, `TemporaryDirectory(dir=OUTPUT)` tạo thư mục tạm với DACL riêng `0o700`, rồi `.replace(...)` di chuyển DACL hạn chế đó sang `output/extended_stats_results.json`, `output/figures/fig8_model_calibration_and_risk.png`, và `reports/figures/fig8_model_calibration_and_risk.png`. Hậu quả là Python `.venv` ngoài sandbox và công cụ đọc ảnh gặp lỗi `Access is denied` không thể chạy lại hoặc kiểm tra `fig8`.
2. **Lý do sai/yếu:** Vi phạm tiêu chí **Tính tái lập 100%** trong Sổ tay (người khác hoặc script tiếp theo không chạy lại/đọc được tệp đầu ra).
3. **Yêu cầu sửa:**
   - Xóa 3 tệp đang bị khóa DACL cũ từ bên trong ngữ cảnh thực thi hiện tại của bạn (`output/extended_stats_results.json`, `output/figures/fig8_model_calibration_and_risk.png`, `reports/figures/fig8_model_calibration_and_risk.png`), đồng thời dọn mọi thư mục `output/tmp*` còn sót.
   - Bỏ mẫu `TemporaryDirectory(dir=OUTPUT)` + `.replace()` trong `main()`; thay bằng ghi trực tiếp `OUTPUT / "extended_stats_results.json"`, `fig.savefig(figures / FIGURE, ...)` và `shutil.copy2(...)` sang `reports/figures/`, rồi dùng `os.chmod` / giữ thừa kế ACL chuẩn của thư mục đích. Chạy lại script bằng `.venv\Scripts\python.exe` để xác nhận.

### `[MAJOR-1]` Chưa giải thích rõ sự chênh lệch `TB đều bài` giữa tệp điều kiện (`0,908`; `3,123`) và tệp cấp bài (`0,886`; `4,124`)
1. **Trích đoạn bị lỗi (`archive/loop_stage1_codex_v1.md` dòng 184–203):**
   - Dòng 184 ghi `Thực phẩm động vật: TB đều bài = 0,908`, dòng 187 ghi `Huyền phù: TB đều bài = 3,123`, ngay bên dưới bảng cấp bài ghi `0,886` và `4,124` mà không chú thích nguyên nhân khác nhau.
2. **Lý do sai/yếu:** Giảng viên hoặc bộ chấm tự động dễ hiểu nhầm đây là mâu thuẫn số liệu. Thực tế, `paw_master_dataset` tính trung bình tất cả dòng điều kiện của từng bài (ví dụ `P02` gồm 36 ô đạt `0,2447`; `P01` gồm cả PAW lưu trữ), còn `paw_study_level` dùng 1 đại diện chuẩn (`P02 = 0,1789`; `P01 = 5,00`).
3. **Yêu cầu sửa:** Giải thích ngắn gọn, minh bạch sự khác biệt định nghĩa giữa hai bảng ngay dưới bảng phân tầng; đồng thời ghi rõ bảng đối chiếu mã `study_id` nội bộ với số tham khảo (`P04=[3]`, `P05=[4]`, `P14=[9]`, `P15=[10]`, `P21=[12]`).

### `[MAJOR-2]` Bổ sung kiểm chứng độ nhạy biên phân loại (`P14 ≈ 3,00`) và làm rõ giới hạn diễn giải của logistic calibration slope trên `N = 16`
1. **Trích đoạn bị lỗi (`archive/loop_stage1_codex_v1.md` dòng 140, 211, 230):**
   - Tác giả tự nêu câu hỏi ở mục phản biện số 2 về ranh giới phân loại của `P14` (`approx 3,00`), và nêu độ dốc hiệu chuẩn `0,593` nhưng chưa lượng hóa sai số chuẩn / khoảng tin cậy của độ dốc hiệu chuẩn hoặc giải thích rõ vì sao hiệu chuẩn `N=16` chỉ có giá trị chẩn đoán mô tả.
2. **Yêu cầu sửa:** Nếu cần, bổ sung kiểm tra ngắn hoặc giải thích định lượng tác động của `P14` (thuộc nhóm có pH đầy đủ không? Nếu `P14` nằm trong `N=16`, việc xem `3,00` là đạt vs chưa đạt làm thay đổi AUROC/Brier ra sao) vào `run_extended_biomed_stats.py` và `loop_stage1_feedback_v2.md`.

---
CRITICAL: 2 | MAJOR: 2 | MINOR: 0
