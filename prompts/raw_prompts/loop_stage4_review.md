# Báo cáo Phản biện Vòng 4 — Stage 4B (Bản trình chiếu 23 slide HUST Red 2026 Lato)

**Người phản biện:** Antigravity (Independent Reviewer)  
**Đối tượng kiểm toán:**
- `scripts\build_hust_template_2026_lato.py`
- `reports\presentation_HUST_final_Lato.pptx` (4.375.452 bytes, 23 slide)
- Kết xuất kiểm định `hust2026_slide_01.png` .. `hust2026_slide_23.png` (1200×900 px)

## 1. Kết quả Kiểm định Tự động & Độ khớp Số liệu (Pass)
- **Toàn vẹn cấu trúc PPTX:** `testzip() = None`, `duplicate entries = 0`, `slides = 23`, `empty_notes = []` (23/23 Speaker Notes tiếng Việt), `non_lato = []` (100% font Lato, đã cài đủ `Lato-Regular/Bold/Italic` trên Windows), `bad_txt = []` (0 backtick thô, 0 liên kết cũ `research_paper_v3`), `-W error::UserWarning` đạt 0 cảnh báo.
- **Kiểm định bố cục (`audit_pptx_layout.py`):** `warnings = 0` trên toàn bộ 23 slide; tỷ lệ khung hình 4:3; không có khung hồng/pastel đại trà; hình `fig8_calibration_risk_v2.png` (Slide 16) và `fig2b_p02_paired.png` (Slide 18) sắc nét, giữ nguyên tỷ lệ gốc.
- **Độ khớp khoa học vs `biomed_stats_v2.json` & `CLAIM_REGISTER.md`:**
  - Slide 8 ghi đúng so sánh Fisher cho biến thiếu pH `2/11` vs `4/11` (`p = 0,6351`) tách bạch khỏi thống kê mô tả `3/3` nhóm đạm động vật.
  - Slide 20 liệt kê chính xác 7 thư mục thực tế (`docs/`, `data/`, `notebooks/`, `prompts/`, `claims/`, `reports/`, `releases/`).
  - Slide 22 gắn đúng mã `CLM-01–CLM-20` theo `claims/CLAIM_REGISTER.md`.

## 2. Phát hiện qua Kiểm định Trực quan & Glyph Map (`0 CRITICAL`, `0 MAJOR`, `5 MINOR`)

1. **[MINOR-01] Thiếu glyph Unicode `∈` (`0x2208`) trong font `Lato-Regular.ttf` trên Slide 6:**
   - Kiểm tra trực quan `hust2026_slide_06.png` và đối chiếu `cmap` cho thấy ký tự `∈` hiển thị ô vuông lỗi `[?]`. Cần thay `"θ ∈ {Δμ, Δπ, β_rắn}"` bằng `"θ đại diện cho Δμ, Δπ, β_rắn"`.
2. **[MINOR-02] Ký tự dấu mũ ghép `P̂` trên Slide 16 và Slide 19:**
   - Dấu mũ kết hợp `\u0302` sau chữ `P` bị mất khi render rasterizer không dùng HarfBuzz (`hust2026_slide_16.png` tiêu đề bảng `"Ngưỡng P"`, `hust2026_slide_19.png` `"P = 86,2%"`). Cần thay bằng `"Ngưỡng xác suất"` (Slide 16) và `"P_dự báo = 86,2%"` (Slide 19).
3. **[MINOR-03] Ngắt dòng cột bảng trên Slide 12 và Slide 15:**
   - Trên Slide 12 (`hust2026_slide_12.png`), ô `[62,3%; 98,4%]` bị gãy xuống 2 dòng; nới độ rộng cột 3 từ `1,20` lên `1,42` inch (`[1.28, 0.78, 1.42]`) sẽ giữ toàn bộ KTC trên 1 dòng.
   - Trên Slide 15 (`hust2026_slide_15.png`), ô `Wald [−3,328; −0,668] · Boot [−3,441; −0,612]` bị gãy số `−0,612]`; nới cột 3 lên `4,15` inch (`[2.40, 1.45, 4.15, 1.20]`) sẽ giữ gọn trên 1 dòng.
4. **[MINOR-04] Ngắt dòng lẻ chữ `0,593` ở khối chữ phải Slide 16:**
   - Trên `hust2026_slide_16.png`, cụm `"Hiệu chuẩn: intercept 0,610 · slope 0,593"` rớt riêng số `0,593` sang dòng dưới; rút gọn thành `"Hiệu chuẩn: chặn 0,610 · góc 0,593"` giúp nằm gọn trên 1 dòng.
5. **[MINOR-05] Điểm chấm đỏ nền Layout 2 chạm sát chữ `"2026."` trên Slide 1:**
   - Trên `hust2026_slide_01.png`, dòng eyebrow `"ĐẠI HỌC BÁCH KHOA HÀ NỘI · 2026."` ở `y = 1,76` in nằm sát viền chấm đỏ phía trên của nền template; hạ khối tiêu đề xuống `y = 1,92` in và bỏ dấu chấm cuối giúp vùng chữ nằm hoàn toàn trong nền trắng sạch.

## 3. Kết luận Phản biện Vòng 4
Không có lỗi `[CRITICAL]` hoặc `[MAJOR]`. Chỉ cần xử lý 5 tinh chỉnh trực quan `[MINOR-01..05]`, biên dịch lại và chụp kiểm định 6 slide đã sửa.
