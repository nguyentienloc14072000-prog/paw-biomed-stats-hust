# Báo cáo Phản biện Vòng 3 — Stage 3B (`paper_standard_v4.md`, `research_paper_final.docx`, `CASE_STUDY.md`)

**Người phản biện:** Antigravity (Independent Reviewer)  
**Đối tượng kiểm toán:**
- `debate\paper_standard_v4.md` (73.661 ký tự, 540 dòng)
- `reports\research_paper_final.docx` (1.196 KB, 223 đoạn, 10 bảng, 6 hình)
- `reports\CASE_STUDY.md` (59.038 ký tự, 1.573 dòng, 22 khối mã Python)

## 1. Kết quả Kiểm toán Tự động (Pass)
- **Độ khớp số liệu (`biomed_stats_v2.json`):** 28/28 chỉ số cốt lõi trong `paper_standard_v4.md` (Welch `2,313 [1,026; 3,601]`, `p = 0,0017`, lực kiểm định `94,7%`; Fisher `90,9% vs 18,2%`, Newcombe `[31,60; 87,76]`, `p = 0,0019`, `P14` `p = 0,0089`; Tobit `−1,9984`, `p = 0,0032`; OLS HC3 `−1,7205`, `p = 0,0407`; LOOCV `R² = −0,236 / −0,472`, `AUROC = 0,733 [0,417; 1,000]`, `AUPRC = 0,781`, `Brier = 0,2003 vs 0,2667 vs 0,1918`, hiệu chuẩn `intercept = 0,610`, `slope = 0,593`, `P14`-as-fail `AUROC = 0,6508 / Brier = 0,2379`; phân nhóm `0,908 / 3,123` vs `0,886 / 4,124`; Spearman `−0,072 / 0,335`) khớp 100%.
- **Toàn vẹn file Word & mã nguồn:** `testzip() = None`, `Non-TNR runs = []`, `Bad markup = []`, 6/6 hình ảnh tồn tại trên đĩa và khớp chú thích, 22/22 khối Python trong `CASE_STUDY.md` đạt `ast.parse`, 0 liên kết `consensus.app`, 0 từ khóa rò rỉ.

## 2. Phát hiện cần Khắc phục (`0 CRITICAL`, `0 MAJOR`, `4 MINOR`)

1. **[MINOR-01] Không đồng nhất chuẩn trích dẫn `[23]–[25]` so với `[1]–[22]` trong `paper_standard_v4.md`:**
   - Các tài liệu `[1]–[22]` dùng định dạng APA (`Author, A. (Year). Title. *Journal*, vol(issue), pages. https://doi.org/...`), trong khi `[23]–[25]` ở cuối bài đang dùng định dạng Vancouver (`Sterne JAC, ... 2009;338:b2393`). Cần chuẩn hóa `[23]–[25]` về đúng kiểu APA để thống nhất toàn bộ danh mục 25 tài liệu tham khảo.
2. **[MINOR-02] Tích hợp lời văn Mục 3.5 với `Hình 6` (`fig3_multigroup_anova.png`):**
   - Trong `paper_standard_v4.md`, Mục 3.5 mới nhắc thoáng đến `Hình 6` ở câu dẫn bảng, còn thông số của P05 (`ANOVA F = 244,6, p < 0,0001` qua mốc `30–120 s`) và P10 (`tương tác thể tích × đầu phun F(3, 14) = 27,8, p < 0,0001`) mới nằm trong chú thích hình. Cần thêm 2 câu phân tích súc tích ngay trong phần văn bản Mục 3.5 để nối mạch logic giữa hạn chế của PAW tạo sẵn với vai trò của xử lý tại chỗ và cấu hình phun.
3. **[MINOR-03] Lỗi ngắt dòng nội câu & bổ sung số liệu tham chiếu trong `CASE_STUDY.md`:**
   - Dòng 1057–1058 có một vết ghép ngắt dòng giữa câu: `"Mô hình chỉ sử dụng nhóm bối cảnh\n có Brier score thấp nhất..."`.
   - Phần giải thích/Đáp án trong `CASE_STUDY.md` đã nêu `AUROC = 0,733` và `Brier = 0,2003 vs 0,1918`, nhưng nên bổ sung ngắn gọn 3 con số tham chiếu bổ trợ trong bảng đáp án cuối bài: tham số đường hiệu chuẩn (`intercept = 0,610`, `slope = 0,593`), phân tích độ nhạy `P14`-as-fail (`AUROC = 0,6508`, `Brier = 0,2379`), và kiểm tra thiên kiến Spearman (`ρ = −0,072, p = 0,747`; `ρ = 0,335, p = 0,130`) để khớp 100% với `biomed_stats_v2.json`.
4. **[MINOR-04] Định dạng bảng rộng (`>= 8` cột) trong `scripts/generate_standard_docx.py`:**
   - Hiện `add_three_line_table` đặt cố định `font_size=10.5` và lề ngang `80 dxa` cho mọi bảng. Trên khổ A4 dọc, các bảng 8–9 cột (`Bảng 5D`, `Bảng 6`, `Bảng A1`) nên giảm cỡ chữ xuống `8.5 pt` (Times New Roman) và `left/right margin = 45 dxa` để tránh xuống dòng gãy chữ ở tiêu đề cột.

## 3. Đề xuất Chốt Loop 3
Không có lỗi `[CRITICAL]` hoặc `[MAJOR]`. Chờ Codex rà soát, phản biện/xác nhận 4 điểm `[MINOR]` và cung cấp đoạn văn chuẩn hóa cho `[MINOR-01]..[MINOR-03]` trong `archive/loop_stage3_feedback_v2.md`.
