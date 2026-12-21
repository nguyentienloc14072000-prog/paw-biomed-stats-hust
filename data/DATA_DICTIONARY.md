# Từ điển Dữ liệu Chuẩn hóa (Data Dictionary)

Tài liệu này mô tả chính xác 100% toàn bộ cấu trúc cột của 3 tệp dữ liệu đã kiểm toán trong `data/processed/` và được kiểm chứng tự động khớp hoàn toàn với tệp CSV thực tế (0 cột thừa/thiếu).

## Bảng biến tệp `data/processed/paw_study_level.csv` (22 dòng × 14 cột)

| STT | Tên biến (`column`) | Mô tả ý nghĩa y sinh | Kiểu dữ liệu (`dtype` / phân loại) | Đơn vị | Khoảng / Giá trị hợp lệ | Khuyết (NA / %) |
|---:|---|---|---|---|---|---:|
| 1 | `study_id` | Mã nghiên cứu cấp bài báo (khớp với `papers_catalog.csv` & `paw_study_level.csv`) | Nominal (`str`) | Mã định danh | P01..P38 (22 mã) | 0 (0.00%) |
| 2 | `is_preprint` | Cờ đánh dấu bản thảo tiền ấn phẩm tại thời điểm thu thập (P04) | Binary/Nominal (`int64`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 3 | `matrix_stratum` | Phân tầng nền mẫu chi tiết (Huyền phù / Vỏ trứng tại chỗ / Thực phẩm thực vật / Động vật) | Nominal (`str`) | Phân loại | 4 tầng nền mẫu | 0 (0.00%) |
| 4 | `matrix_binary` | Phân nhóm nhị phân chính cho đối chứng cấp bài (Huyền phù/Tại chỗ vs Thực phẩm rắn tạo sẵn) | Nominal (`str`) | Nhị phân | Planktonic_or_Insitu / Solid_Food_Offsite | 0 (0.00%) |
| 5 | `paw_mode` | Chế độ tạo và sử dụng PAW (tại chỗ hay tạo sẵn tươi/lưu trữ) | Nominal (`str`) | Phân loại | in_situ / off_site_fresh / off_site_stored | 0 (0.00%) |
| 6 | `control_type` | Loại đối chứng nền được dùng để tính mức giảm log₁₀ | Nominal (`str`) | Phân loại | vs_water_control / vs_pbs_control / vs_untreated / vs_water_control_unreported_baseline | 0 (0.00%) |
| 7 | `censor_flag` | Trạng thái kiểm duyệt ngưỡng phát hiện LOD của phép đo | Nominal (`str`) | Phân loại | exact / approx / right_censored | 0 (0.00%) |
| 8 | `primary_log_reduction` | Mức giảm đại diện cấp bài (hoặc cận dưới LOD) tránh lặp giả | Continuous (`float64`) | log₁₀ CFU | [-0,01; 6,00] | 0 (0.00%) |
| 9 | `p02_all36_mean` | Trung bình cộng toàn bộ 36 ô thiết kế L9 của P02 (dùng đối chiếu độ nhạy) | Continuous (`float64`) | log₁₀ CFU/g | 0,2447 ở P02; NA ở 21 bài còn lại | 21 (95.45%) |
| 10 | `effective_3log` | Cờ nhị phân đạt ngưỡng khử khuẩn thực tiễn tốt (>= 3,0 log₁₀ CFU) | Binary/Nominal (`int64`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 11 | `ph` | Độ axit pH đo được của dung dịch PAW | Continuous (`float64`) | Đơn vị pH | [1,5; 8,0] hoặc NA | 6 (27.27%) |
| 12 | `activation_time_min` | Thời gian phóng điện plasma để hoạt hóa nước | Continuous (`float64`) | Phút (min) | > 0 hoặc NA | 3 (13.64%) |
| 13 | `contact_time_min` | Thời gian PAW tiếp xúc/ngâm rửa mẫu | Continuous (`float64`) | Phút (min) | > 0 hoặc NA | 0 (0.00%) |
| 14 | `selection_note` | Thuyết minh tiêu chí chọn 1 quan sát đại diện chuẩn cho từng bài báo | Nominal (`str`) | Ghi chú | Chuỗi không rỗng | 0 (0.00%) |

## Bảng biến tệp `data/processed/paw_master_dataset.csv` (120 dòng × 43 cột)

| STT | Tên biến (`column`) | Mô tả ý nghĩa y sinh | Kiểu dữ liệu (`dtype` / phân loại) | Đơn vị | Khoảng / Giá trị hợp lệ | Khuyết (NA / %) |
|---:|---|---|---|---|---|---:|
| 1 | `obs_id` | Định danh duy nhất của dòng điều kiện thực nghiệm | Nominal (`str`) | Mã định danh | Không khuyết, duy nhất (120 giá trị) | 0 (0.00%) |
| 2 | `study_id` | Mã nghiên cứu cấp bài báo (khớp với `papers_catalog.csv` & `paw_study_level.csv`) | Nominal (`str`) | Mã định danh | P01..P38 (22 mã) | 0 (0.00%) |
| 3 | `source_location` | Vị trí trang/bảng/hình trong PDF gốc cho biến kết cục Y | Nominal (`str`) | Chuỗi trích dẫn | Văn bản không rỗng | 0 (0.00%) |
| 4 | `source_location_x` | Vị trí trong PDF gốc cho biến độc lập/hóa lý X | Nominal (`str`) | Chuỗi trích dẫn | Văn bản hoặc N/A | 0 (0.00%) |
| 5 | `source_location_y` | Vị trí trong PDF gốc cho biến đầu ra Y | Nominal (`str`) | Chuỗi trích dẫn | Văn bản không rỗng | 0 (0.00%) |
| 6 | `chem_pairing_scope` | Phạm vi ghép cặp thông số hóa lý với phép đo vi sinh trong bài gốc | Nominal (`str`) | Phân loại | same_condition_fresh / group_matched / not_tabulated_day1... | 0 (0.00%) |
| 7 | `rep_unit_note` | Đơn vị lặp thực nghiệm độc lập trong bài gốc | Nominal (`str`) | Ghi chú | triplicate_runs / balanced_blocks... | 0 (0.00%) |
| 8 | `is_preprint` | Cờ đánh dấu bản thảo tiền ấn phẩm tại thời điểm thu thập (P04) | Binary/Nominal (`int64`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 9 | `paw_mode` | Chế độ tạo và sử dụng PAW (tại chỗ hay tạo sẵn tươi/lưu trữ) | Nominal (`str`) | Phân loại | in_situ / off_site_fresh / off_site_stored | 0 (0.00%) |
| 10 | `control_type` | Loại đối chứng nền được dùng để tính mức giảm log₁₀ | Nominal (`str`) | Phân loại | vs_water_control / vs_pbs_control / vs_untreated / vs_water_control_unreported_baseline | 0 (0.00%) |
| 11 | `censor_flag` | Trạng thái kiểm duyệt ngưỡng phát hiện LOD của phép đo | Nominal (`str`) | Phân loại | exact / approx / right_censored | 0 (0.00%) |
| 12 | `unit_basis` | Đơn vị đo lường của biến giảm mật độ vi sinh | Nominal (`str`) | Đơn vị CFU | log_CFU_mL / log_CFU_g / log_CFU_egg | 0 (0.00%) |
| 13 | `raw_value_text` | Chuỗi giá trị gốc ghi trong bài báo trước khi chuẩn hóa số | Nominal (`str`) | Chuỗi văn bản | Không rỗng | 0 (0.00%) |
| 14 | `log_reduction` | Mức giảm mật độ vi sinh chuẩn hóa theo cơ số 10 (hoặc cận dưới nếu bị chặn LOD) | Continuous (`float64`) | log₁₀ CFU | [-0,01; 6,00+] | 0 (0.00%) |
| 15 | `log_red_vs_water` | Mức giảm so với đối chứng rửa nước vô trùng/PBS (nếu tách riêng được) | Continuous (`float64`) | log₁₀ CFU | [-0,01; 6,00] hoặc NA | 23 (19.17%) |
| 16 | `log_red_vs_unwashed` | Mức giảm so với mẫu ban đầu chưa rửa | Continuous (`float64`) | log₁₀ CFU | [0,15; 6,00] hoặc NA | 66 (55.00%) |
| 17 | `sd` | Độ lệch chuẩn lặp lại do bài gốc báo cáo | Continuous (`float64`) | log₁₀ CFU | >= 0 hoặc NA | 40 (33.33%) |
| 18 | `n_rep` | Số lần lặp thực nghiệm (replicates) cho dòng điều kiện | Continuous/Discrete (`float64`) | Lần lặp | >= 2 hoặc NA | 25 (20.83%) |
| 19 | `effective_3log` | Cờ nhị phân đạt ngưỡng khử khuẩn thực tiễn tốt (>= 3,0 log₁₀ CFU) | Binary/Nominal (`int64`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 20 | `activation_time_min` | Thời gian phóng điện plasma để hoạt hóa nước | Continuous (`float64`) | Phút (min) | > 0 hoặc NA | 11 (9.17%) |
| 21 | `contact_time_min` | Thời gian PAW tiếp xúc/ngâm rửa mẫu | Continuous (`float64`) | Phút (min) | > 0 hoặc NA | 8 (6.67%) |
| 22 | `storage_hours` | Thời gian lưu trữ PAW trước khi dùng (0 = dùng tươi ngay) | Continuous (`float64`) | Giờ (h) | >= 0 hoặc NA | 1 (0.83%) |
| 23 | `temp_c` | Nhiệt độ xử lý hoặc lưu trữ PAW | Continuous (`float64`) | °C | [-80; 60] hoặc NA | 79 (65.83%) |
| 24 | `thickness_mm` | Độ dày mô thực phẩm (đặc biệt trên thịt/da gà P02) | Continuous (`float64`) | mm | > 0 hoặc NA | 84 (70.00%) |
| 25 | `water_volume_ml` | Thể tích nước được hoạt hóa hoặc thể tích bồn rửa | Continuous (`float64`) | mL | > 0 hoặc NA | 37 (30.83%) |
| 26 | `flow_rate_slm` | Lưu lượng khí cấp vào nguồn plasma | Continuous (`float64`) | L/phút chuẩn (SLM) | > 0 hoặc NA | 47 (39.17%) |
| 27 | `jets` | Số lượng đầu phun plasma (ví dụ 1 so với 2 đầu phun ở P10) | Discrete (`float64`) | Đầu phun | {1, 2, ...} hoặc NA | 93 (77.50%) |
| 28 | `power_w` | Công suất điện cấp cho nguồn phóng điện plasma | Continuous (`float64`) | Watt (W) | > 0 hoặc NA | 75 (62.50%) |
| 29 | `ph` | Độ axit pH đo được của dung dịch PAW | Continuous (`float64`) | Đơn vị pH | [1,5; 8,0] hoặc NA | 48 (40.00%) |
| 30 | `orp_mv` | Thế oxy hóa–khử (Oxidation-Reduction Potential) của PAW | Continuous (`float64`) | mV | [100; 900] hoặc NA | 54 (45.00%) |
| 31 | `ec_us_cm` | Độ dẫn điện của dung dịch PAW | Continuous (`float64`) | µS/cm | >= 0 hoặc NA | 61 (50.83%) |
| 32 | `h2o2_mg_l` | Nồng độ Hydro peroxide (H₂O₂) trong PAW | Continuous (`float64`) | mg/L | >= 0 hoặc NA | 83 (69.17%) |
| 33 | `h2o2_status` | Trạng thái đo lường định lượng của H₂O₂ (measured / below_lod / not_reported) | Nominal (`str`) | Phân loại | measured / below_lod / not_reported | 0 (0.00%) |
| 34 | `no2_mg_l` | Nồng độ ion Nitrit (NO₂⁻) trong PAW | Continuous (`float64`) | mg/L | >= 0 hoặc NA | 81 (67.50%) |
| 35 | `no2_status` | Trạng thái đo lường định lượng của NO₂⁻ | Nominal (`str`) | Phân loại | measured / below_lod / not_reported | 0 (0.00%) |
| 36 | `no3_mg_l` | Nồng độ ion Nitrat (NO₃⁻) trong PAW | Continuous (`float64`) | mg/L | >= 0 hoặc NA | 83 (69.17%) |
| 37 | `o3_mg_l` | Nồng độ Ozon hòa tan (O₃) trong PAW | Continuous (`float64`) | mg/L | >= 0 hoặc NA | 103 (85.83%) |
| 38 | `organism_group` | Phân nhóm vi sinh vật đích (Gram âm, Gram dương, Nấm men/mốc, Hỗn hợp) | Nominal (`str`) | Phân loại | 5 nhóm vi sinh vật | 0 (0.00%) |
| 39 | `species` | Tên loài hoặc hệ vi sinh mục tiêu kiểm định | Nominal (`str`) | Tên khoa học | Chuỗi không rỗng | 0 (0.00%) |
| 40 | `matrix_stratum` | Phân tầng nền mẫu chi tiết (Huyền phù / Vỏ trứng tại chỗ / Thực phẩm thực vật / Động vật) | Nominal (`str`) | Phân loại | 4 tầng nền mẫu | 0 (0.00%) |
| 41 | `discharge_type` | Loại nguồn phóng điện tạo plasma (Plasma jet / DBD / Gliding arc / Microwave...) | Nominal (`str`) | Phân loại | Chuỗi không rỗng | 0 (0.00%) |
| 42 | `include_cross_study` | Cờ đưa dòng vào thống kê thăm dò cấp điều kiện N=117 (1 = có, 0 = loại 3 dòng đặc biệt) | Binary/Nominal (`int64`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 43 | `missing_reason` | Lý do khuyết thông số hóa lý hoặc ghi chú kiểm toán dữ liệu gốc | Nominal (`str`) | Ghi chú | Chuỗi hoặc NA | 18 (15.00%) |

## Bảng biến tệp `data/processed/papers_catalog.csv` (40 dòng × 26 cột)

| STT | Tên biến (`column`) | Mô tả ý nghĩa y sinh | Kiểu dữ liệu (`dtype` / phân loại) | Đơn vị | Khoảng / Giá trị hợp lệ | Khuyết (NA / %) |
|---:|---|---|---|---|---|---:|
| 1 | `paper_id` | Mã định danh gốc của 40 bài báo ứng viên (P01..P40) | Nominal (`str`) | Mã định danh | P01..P40 | 0 (0.00%) |
| 2 | `filename` | Tên tệp PDF toàn văn lưu trữ trong `00_sources/pdfs/` | Nominal (`str`) | Tên tệp | Chuỗi không rỗng | 0 (0.00%) |
| 3 | `year` | Năm xuất bản công bố (2016–2026) | Discrete (`int64`) | Năm dương lịch | 2016–2026 | 0 (0.00%) |
| 4 | `first_author` | Họ tên tác giả đứng đầu công bố | Nominal (`str`) | Chuỗi tên | Không rỗng | 0 (0.00%) |
| 5 | `journal` | Tên tạp chí khoa học hoặc nguồn xuất bản | Nominal (`str`) | Tên tạp chí | Chuỗi không rỗng | 0 (0.00%) |
| 6 | `title` | Tiêu đề đầy đủ của công bố gốc | Nominal (`str`) | Tiêu đề | Chuỗi không rỗng | 0 (0.00%) |
| 7 | `doi` | Định danh đối tượng số (DOI) chính thức của bài báo | Nominal (`str`) | URL/DOI | https://doi.org/... | 0 (0.00%) |
| 8 | `pdf_url` | Đường dẫn tải Open Access tại thời điểm thu thập OpenAlex | Nominal (`str`) | URL | HTTP URL hoặc NA | 0 (0.00%) |
| 9 | `cited_by_count` | Số lượt trích dẫn ghi nhận từ OpenAlex API | Discrete (`int64`) | Lượt trích dẫn | >= 0 | 0 (0.00%) |
| 10 | `pages` | Số trang PDF của bài báo toàn văn | Discrete (`int64`) | Trang | > 0 | 0 (0.00%) |
| 11 | `plasma_sources` | Các thiết bị/nguồn plasma trích tự động từ toàn văn | Nominal (`str`) | Từ khóa | Chuỗi hoặc NA | 2 (5.00%) |
| 12 | `microbes` | Các vi sinh vật xuất hiện trong bài từ OpenAlex/PDF scan | Nominal (`str`) | Từ khóa | Chuỗi hoặc NA | 0 (0.00%) |
| 13 | `is_review_flag` | Cờ sàng lọc tự động phát hiện bài tổng quan (review) | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 14 | `blood_plasma_flag` | Cờ loại nhầm 'huyết tương máu y học' (blood plasma) | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 15 | `has_log_cfu` | Cờ bài có báo cáo giảm mật độ vi sinh log CFU | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 16 | `has_ph` | Cờ bài có báo cáo thông số pH | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 17 | `has_orp` | Cờ bài có báo cáo ORP | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 18 | `has_cond` | Cờ bài có báo cáo độ dẫn điện EC | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 19 | `has_h2o2` | Cờ bài có báo cáo H₂O₂ | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 20 | `has_no2` | Cờ bài có báo cáo NO₂⁻ | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 21 | `has_no3` | Cờ bài có báo cáo NO₃⁻ | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 22 | `has_time` | Cờ bài có báo cáo thời gian xử lý | Binary (`bool`) | 0 / 1 | {0, 1} | 0 (0.00%) |
| 23 | `table_count` | Số bảng trích xuất được trong bài | Discrete (`int64`) | Số bảng | >= 0 | 0 (0.00%) |
| 24 | `numeric_table_rows` | Số dòng số liệu trong các bảng trích từ PDF | Discrete (`int64`) | Số dòng | >= 0 | 0 (0.00%) |
| 25 | `initial_status` | Trạng thái sàng lọc sơ bộ ban đầu | Nominal (`str`) | Phân loại | Chuỗi | 0 (0.00%) |
| 26 | `codex_audit_status` | Kết quả kiểm toán cuối cùng trên toàn văn PDF để giữ đưa vào bộ bằng chứng/tài liệu nền (`KEEP`) hay loại trừ (`DROP`); cột này nằm trong `papers_catalog.csv` | Nominal (`str`) | Phân loại | `KEEP` (25 bài: 22 định lượng + 3 nền P03/P13/P23) / `DROP` (15 bài bị loại) | 0 (0.00%) |
