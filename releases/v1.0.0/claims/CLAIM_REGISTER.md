# SỔ ĐĂNG KÝ TUYÊN BỐ KHOA HỌC

**Đề tài:** Hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW) trong kiểm soát mầm bệnh thực phẩm: Phân tích thứ cấp 22 nghiên cứu thực nghiệm  
**Sinh viên thực hiện:** Phạm Trường Giang, Nguyễn Tiến Lộc  
**Mã số sinh viên:** 202414495, 202414537  
**Giảng viên hướng dẫn:** TS. Trần Anh Vũ

## 1. Mục đích và quy ước

Sổ đăng ký tập hợp 20 tuyên bố khoa học chính của dự án. Mỗi tuyên bố được liên kết với bằng chứng định lượng, nguồn dữ liệu hoặc tài liệu phương pháp tương ứng, đồng thời xác định phạm vi diễn giải được hỗ trợ bởi bằng chứng hiện có.

### 1.1. Đơn vị phân tích

| Tập phân tích | Quy mô | Mục đích |
|---|---:|---|
| Tài liệu nguồn được rà soát | 40 PDF | Sàng lọc và kiểm chứng dữ liệu gốc |
| Toàn bộ điều kiện thực nghiệm | 120 điều kiện thuộc 22 nghiên cứu | Mô tả phân nhóm và phân tích nội bài |
| Tập so sánh nhị phân cấp nghiên cứu | 22 nghiên cứu | Đánh giá tỷ lệ đạt mức giảm ≥ 3,0 log₁₀ CFU |
| Tập so sánh liên tục không bị kiểm duyệt | 20 nghiên cứu | So sánh mức giảm giữa hai nhóm nền |
| Tập hồi quy OLS | 14 nghiên cứu | Ước lượng liên hệ có điều chỉnh trên kết quả không bị kiểm duyệt |
| Tập hồi quy Tobit MLE | 16 nghiên cứu | Ước lượng liên hệ có điều chỉnh, bao gồm hai kết quả bị kiểm duyệt phải |
| Tập đánh giá hồi quy LOOCV | 14 nghiên cứu | So sánh dự báo ngoài mẫu trên kết quả có giá trị quan sát được |
| Tập đánh giá phân loại LOOCV | 16 nghiên cứu | Đánh giá khả năng phân biệt, hiệu chuẩn và sai số phân loại |

### 1.2. Ký hiệu và hướng so sánh

- **G1** là `Planktonic_or_Insitu`, gồm nghiên cứu trên huyền phù vi sinh vật hoặc xử lý tại chỗ theo quy tắc phân nhóm của dự án.
- **G2** là `Solid_Food_Offsite`, gồm nghiên cứu trên thực phẩm rắn sử dụng PAW tạo ngoài hệ.
- **Mức giảm** được biểu diễn bằng log₁₀ CFU. Các kết quả bị kiểm duyệt phải được mô tả bằng cận dưới khi không thể xác định chính xác mức giảm thực.
- **Đạt ngưỡng** được định nghĩa là mức giảm ≥ 3,0 log₁₀ CFU. Đây là tiêu chí phân tích của dự án. Việc xác nhận an toàn xuất lô cần dựa trên kiểm nghiệm vi sinh và tiêu chuẩn áp dụng cho sản phẩm cụ thể.
- Chênh lệch trung bình và chênh lệch tỷ lệ được tính theo hướng G1 − G2. Hệ số `is_solid_offsite` trong hồi quy biểu diễn G2 so với G1 sau điều chỉnh.
- **KTC 95%** là khoảng tin cậy 95%. **HC3** là phương pháp ước lượng phương sai vững đối với phương sai thay đổi. **LOSO** đánh giá độ nhạy của ước lượng khi loại từng nghiên cứu. **LOOCV** đánh giá dự báo trên nghiên cứu được giữ lại ngoài tập huấn luyện.
- Các đường dẫn dạng `a.b.c` trong bảng là khóa phân cấp của kết quả JSON. Mã `Pxx` định danh tài liệu nguồn trong dự án.

### 1.3. Quy ước mức chứng cứ

| Mức chứng cứ | Cách diễn giải |
|---|---|
| Truy xuất dữ liệu | Bằng chứng từ tài liệu gốc, cấu trúc tập dữ liệu hoặc kết quả kiểm tra tính nhất quán |
| Mô tả | Thống kê quan sát được trong tập dữ liệu, có giới hạn về tính đại diện |
| Suy luận có điều kiện | Kết quả kiểm định hoặc hồi quy phụ thuộc vào giả định mô hình, đơn vị phân tích và cơ chế lựa chọn mẫu |
| Phân tích độ nhạy | Đánh giá mức thay đổi của kết quả khi thay đổi giả định, cách mã hóa hoặc thành phần mẫu |
| Dự báo thăm dò | Kết quả đánh giá chéo nội bộ, cần được xác nhận trên dữ liệu độc lập trước khi cân nhắc ứng dụng |

Các mức trên mô tả loại bằng chứng của từng tuyên bố trong phạm vi dự án. Chúng không cấu thành hệ thống phân hạng chất lượng bằng chứng lâm sàng GRADE.

## 2. Danh mục 20 tuyên bố khoa học

| Mã Claim | Phát biểu khoa học súc tích | Bằng chứng cụ thể (Tệp / Notebook / JSON key / Hình-Bảng / DOI) | Thước đo tin cậy & Độ bất định (p-value, 95% CI, Effect size) | Mức chứng cứ & Giới hạn |
|---|---|---|---|---|
| CLM-01 | Sau khi rà soát 40 PDF gốc, tập dữ liệu định lượng gồm 120 điều kiện thuộc 22 nghiên cứu. Mỗi nghiên cứu đóng góp một kết quả chính vào phân tích liên nghiên cứu. | PDF nguồn P01–P40, `bias.study_data`, `subgroups.all_conditions.matrix_stratum`, `docs/AI_USAGE_DECLARATION.md` | 40/40 PDF được đối chiếu, 22 kết quả chính, 120 điều kiện. Hai kết quả chính bị kiểm duyệt phải là P15 và P21. | **Truy xuất dữ liệu.** Quy mô tập tài liệu phản ánh phạm vi sàng lọc của dự án. Các điều kiện cùng nghiên cứu có thể phụ thuộc lẫn nhau. |
| CLM-02 | Thiếu pH làm thay đổi thành phần tập hồi quy và loại toàn bộ nhóm thực phẩm giàu protein động vật khỏi mô hình Tobit. Giả định MAR chưa được xác lập từ dữ liệu quan sát. | P02, P33, P35, `subgroups.study_lower_bounds.matrix_stratum.Food_animal_protein`, `models.tobit.n`, `docs/07_ETHICAL_REVIEW_TEMPLATE.md`, DOI `10.1136/bmj.b2393` | 3/3 nghiên cứu thực phẩm động vật thiếu pH. Tobit sử dụng 16/22 nghiên cứu, OLS sử dụng 14/22 nghiên cứu. | **Mô tả và đánh giá thiên lệch chọn mẫu.** Sự thiếu dữ liệu có cấu trúc theo nhóm nền hạn chế khả năng ngoại suy sang thịt và thủy sản chưa được đo pH. |
| CLM-03 | P02 minh họa nguy cơ lặp giả khi một nghiên cứu đóng góp nhiều điều kiện và bảng nguồn có dữ liệu in trùng. | PDF P02, `bias.study_data` tại `study_id = P02`, `subgroups.all_conditions.matrix_stratum.Food_animal_protein`, `docs/08_PROJECT_REFLECTION_TEMPLATE.md` | P02 đóng góp 36 điều kiện sau rà soát. Tám ô in trùng đã được nhận diện. Kết quả chính là 0,1789 log₁₀ CFU. | **Truy xuất dữ liệu và mô tả nội bài.** Số điều kiện lớn không làm tăng tương ứng số nghiên cứu độc lập. |
| CLM-04 | P05 và P10 cho thấy sự khác biệt giữa kết quả chính cấp nghiên cứu và phân bố kết quả của các điều kiện xử lý trên vỏ trứng tại chỗ. | PDF P05 và P10, `bias.study_data`, `subgroups.all_conditions.matrix_stratum.Food_eggshell_insitu`, `subgroups.study_lower_bounds.matrix_stratum.Food_eggshell_insitu` | Kết quả chính lần lượt là 3,63 và 3,70 log₁₀ CFU. Trên 31 điều kiện thuộc nhóm vỏ trứng, 10/31 đạt ngưỡng, trung bình gộp 2,441, trung bình đều bài 3,135. | **Mô tả nội bài.** Hai nghiên cứu có kết quả chính đạt ngưỡng nhưng tỷ lệ đạt của toàn bộ điều kiện phụ thuộc vào cách lựa chọn và trọng số. |
| CLM-05 | Trên 20 nghiên cứu không bị kiểm duyệt, mức giảm trung bình của G1 cao hơn G2 khoảng 2,31 log₁₀ CFU. | `continuous.comparison`, `continuous.mean_group1`, `continuous.mean_group2`, `continuous.mean_difference` | G1 có trung bình 3,828, n = 9. G2 có trung bình 1,514, n = 11. Chênh lệch 2,313, KTC 95% Welch [1,026, 3,601], t = 3,842, df = 14,458, p = 0,00170. | **Suy luận có điều kiện.** So sánh liên nghiên cứu chưa điều chỉnh có thể chịu ảnh hưởng của khác biệt về đối chứng, vi sinh vật và thiết kế. |
| CLM-06 | Sự khác biệt giữa hai nhóm nền cũng được ghi nhận bằng phương pháp dựa trên thứ hạng và kích thước hiệu ứng chuẩn hóa. | `continuous.comparison.mann_whitney_U`, `continuous.cohen_d`, `continuous.rank_biserial_r`, `continuous.median_difference` | U = 87, p = 0,00494. Cohen's d = 1,781, KTC 95% theo phân phối t không trung tâm [0,710, 2,817]. Tương quan thứ hạng hai chuỗi r = 0,758, KTC bootstrap [0,333, 1,000]. | **Suy luận có điều kiện và độ nhạy.** Các phương pháp cho kết quả cùng hướng. KTC của chênh lệch trung vị phụ thuộc rõ vào phương pháp ước lượng. |
| CLM-07 | Ở cấp nghiên cứu, tỷ lệ đạt mức giảm ≥ 3,0 log₁₀ CFU của G1 cao hơn G2 khoảng 72,73 điểm phần trăm. | `binary.observed`, `binary.groups`, `binary.fisher_p`, `binary.risk_difference`, DOI `10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I` | G1 đạt 10/11, 90,91%, KTC Wilson [62,26%, 98,38%]. G2 đạt 2/11, 18,18%, KTC Wilson [5,14%, 47,70%]. Chênh lệch 0,727, KTC Newcombe [0,316, 0,878], Fisher p = 0,00191. | **Suy luận có điều kiện.** Tiêu chí 3-log là ngưỡng phân tích. Tỷ lệ đạt phụ thuộc vào cách xác định kết quả chính và nhóm so sánh. |
| CLM-08 | Tỷ số odds đạt ngưỡng nghiêng về G1, nhưng độ lớn của liên hệ được ước lượng với độ bất định rất cao. | `binary.odds_ratio_pass`, `binary.odds_ratio_fail_baseline` | OR mẫu = 45,00, KTC log-Wald [3,465, 584,339]. OR hợp lý cực đại có điều kiện = 33,977, KTC chính xác [2,662, 2.159,938]. Tỷ lệ mẫu bootstrap xuất hiện ô bằng 0 là 42,04%. | **Suy luận có điều kiện.** Bảng 2 × 2 thưa làm OR kém ổn định. Chênh lệch tỷ lệ tuyệt đối trong CLM-07 thuận lợi hơn cho diễn giải quy mô khác biệt. |
| CLM-09 | Trong mô hình Tobit MT2, nhóm nền rắn xử lý bằng PAW tạo ngoài hệ có mức giảm tiềm ẩn thấp hơn sau khi điều chỉnh pH và thời gian tiếp xúc. | `models.tobit.coefficients.is_solid_offsite`, `models.tobit.n_censored`, `docs/06_MODEL_EVALUATION_TEMPLATE.md` | n = 16, gồm hai kết quả bị kiểm duyệt. β = −1,998, SE = 0,679, Wald z = −2,945, p = 0,00323. KTC Wald [−3,328, −0,668], KTC bootstrap [−3,441, −0,612]. | **Suy luận có điều kiện.** Hệ số phản ánh liên hệ trên thang kết quả tiềm ẩn của Tobit. Giả định phân phối, dạng hàm và nhiễu chưa đo có thể ảnh hưởng đến ước lượng. |
| CLM-10 | OLS với sai số chuẩn HC3 cho thấy liên hệ âm cùng hướng với Tobit trên tập nghiên cứu không bị kiểm duyệt. | `models.ols.coefficients.is_solid_offsite`, `models.ols.n` | n = 14, β = −1,720, SE HC3 = 0,733, p HC3 = 0,04073. KTC HC3 [−3,353, −0,088], KTC bootstrap [−3,177, −0,175], VIF = 1,131. | **Phân tích độ nhạy.** KTC HC3 có cận trên gần 0. Hai mô hình sử dụng tập quan sát và giả định khác nhau nên mức chênh lệch hệ số cần được diễn giải thận trọng. |
| CLM-11 | Dữ liệu hiện có chưa cung cấp bằng chứng đủ chính xác để xác định liên hệ độc lập của pH và thời gian tiếp xúc trong MT2. | `models.tobit.coefficients.ph`, `models.tobit.coefficients.contact_time_min`, `models.ols.coefficients`, `power.multivariable.local_wald` | Tobit cho pH β = −0,555, KTC [−1,785, 0,675], p = 0,376. Thời gian có β = 0,0269/phút, KTC [−0,0100, 0,0639], p = 0,153. OLS HC3 có p tương ứng 0,607 và 0,844. | **Suy luận có điều kiện.** KTC rộng và cỡ mẫu nhỏ vẫn tương thích với nhiều mức liên hệ khác nhau. Kết quả chưa đủ để khẳng định hai biến không có ảnh hưởng. |
| CLM-12 | Việc tính lại hệ số nền rắn khi lần lượt loại từng nghiên cứu cho kết quả nhất quán về mặt số học với triển khai tham chiếu. | `baseline_checks.shared_statistics_agree`, `baseline_checks.ols.max_abs_difference_loo_beta_solid`, `baseline_checks.tobit.max_abs_difference_loo_beta_solid` | Sai khác tuyệt đối lớn nhất giữa hai triển khai LOSO là 2,73 × 10⁻¹⁴ đối với OLS và 2,90 × 10⁻⁷ đối với Tobit. | **Kiểm chứng tính tái lập số học.** Các sai khác này đo mức nhất quán giữa hai triển khai. Để định lượng ảnh hưởng của từng bài lên hệ số cần xem trực tiếp dãy ước lượng LOSO. |
| CLM-13 | Cả OLS và Tobit đều có sai số hồi quy ngoài mẫu cao hơn trong mẫu và $R^2$ LOOCV âm. | `models.ols.in_sample`, `models.ols.loocv`, `models.tobit.in_sample`, `models.tobit.loocv`, `bias.study_data` tại P26 và P11 | OLS có RMSE 1,138 → 1,596, MAE 0,969 → 1,387 và $R^2$ 0,371 → −0,236. Tobit có RMSE 1,209 → 1,741, MAE 1,050 → 1,466 và $R^2$ 0,291 → −0,472. Cùng đánh giá trên 14 kết quả. | **Dự báo thăm dò.** P26 và P11 cần được xem xét ở cấp từng dự báo do tính không đồng nhất giữa các nghiên cứu. Chỉ số tổng hợp chưa cho phép quy toàn bộ sai số cho hai trường hợp này. |
| CLM-14 | Xác suất LOOCV từ Tobit có khả năng phân biệt nhất định giữa hai trạng thái đạt và chưa đạt ngưỡng 3-log, với độ bất định lớn. | `classification.auroc`, `classification.auroc_bootstrap_ci95`, `classification.auroc_bootstrap_method`, `classification.auprc_trapezoid`, `classification.average_precision`, DOI `10.1186/s41512-023-00146-0` | n = 16, 10 trường hợp đạt. AUROC = 0,733, KTC bootstrap 95% [0,417, 1,000]. AUPRC hình thang = 0,781, AP = 0,803. Tỷ lệ đạt chung 0,625. | **Dự báo thăm dò.** Bootstrap phân tầng trên dự báo ngoài mẫu cố định chưa bao hàm toàn bộ bất định do tái huấn luyện. KTC AUROC bao gồm 0,5. |
| CLM-15 | Sai số xác suất của Tobit thấp hơn mô hình tham chiếu theo tỷ lệ chung nhưng cao hơn mô hình chỉ sử dụng nhóm nền. | `classification.brier`, `classification.brier_loo_prevalence`, `classification.brier_loo_matrix_only`, `classification.matches_matrix_only_at_half` | Brier Tobit = 0,2003. Tham chiếu LOO theo tỷ lệ chung = 0,2667. Tham chiếu LOO theo nhóm nền = 0,1918. Chênh lệch Tobit so với nhóm nền là +0,0084. | **Dự báo thăm dò.** Chưa ghi nhận lợi ích dự báo tăng thêm của pH và thời gian trên thước đo Brier. Hai cách phân loại trùng nhau tại ngưỡng 0,50 trong mẫu hiện có. |
| CLM-16 | Xác suất dự báo trung bình thấp hơn tỷ lệ đạt quan sát và các tham số hiệu chuẩn được ước lượng với độ chính xác hạn chế. | `classification.calibration.mean_predicted`, `classification.calibration.observed_rate`, `classification.calibration.intercept`, `classification.calibration.slope`, `classification.calibration.bins` | Dự báo 51,15% so với quan sát 62,50%, chênh lệch −11,35 điểm phần trăm. Intercept = 0,610, SE = 0,596, KTC [−0,558, 1,777]. Slope = 0,593, SE = 0,396, KTC [−0,183, 1,368]. | **Dự báo thăm dò.** Mỗi khoảng xác suất chỉ có 2–5 quan sát. KTC chứa giá trị hiệu chuẩn lý tưởng tương ứng 0 và 1, đồng thời vẫn cho phép sai lệch đáng kể. |
| CLM-17 | Nâng ngưỡng quyết định từ 0,50 lên 0,70 làm tăng số âm tính giả, trong khi P11 vẫn là dương tính giả. Trên nền rắn, cả hai ngưỡng đều bỏ sót hai kết quả đạt. | `classification.thresholds["0.50"]`, `classification.thresholds["0.70"]`, các khóa `by_matrix`, `fp_ids`, `fn_ids`, `docs/06_MODEL_EVALUATION_TEMPLATE.md` | Ngưỡng 0,50 có TP/FP/TN/FN = 8/1/5/2, độ nhạy 0,80, độ đặc hiệu 0,833. Ngưỡng 0,70 có 5/1/5/5, độ nhạy 0,50, độ đặc hiệu 0,833. Nền rắn có TP = 0, FN = 2 tại cả hai ngưỡng. | **Dự báo thăm dò và đánh giá rủi ro.** P11 thể hiện nguy cơ đánh giá nhầm một trường hợp chưa đạt. P28 và P30 là FN trên nền rắn. Dữ liệu không hỗ trợ sử dụng mô hình để phê duyệt xuất lô. |
| CLM-18 | Kết quả mô tả thay đổi theo nhóm nền, vi sinh vật, đối chứng, tình trạng tiền công bố và cách phân bổ trọng số giữa các nghiên cứu. | `subgroups.all_conditions.organism_group`, `subgroups.all_conditions.matrix_stratum`, `subgroups.all_conditions.control_type`, `subgroups.study_lower_bounds`, `docs/07_ETHICAL_REVIEW_TEMPLATE.md` | Trung bình đều bài trên toàn bộ điều kiện là 0,908 ở thực phẩm động vật và 3,123 ở huyền phù. Trung bình kết quả chính cấp bài tương ứng là 0,886 và 4,124. P04 là tiền công bố duy nhất, mức giảm xấp xỉ 6,0. | **Mô tả phân nhóm.** Số bài và số điều kiện không cân bằng. Một bài có thể đóng góp cho nhiều nhóm ở cấp điều kiện. Chưa thể quy khác biệt quan sát cho riêng từng đặc điểm phân nhóm. |
| CLM-19 | Phân tích Spearman chưa phát hiện bằng chứng rõ về liên hệ đơn điệu giữa độ lớn mức giảm với năm công bố hoặc số điều kiện được báo cáo. | `bias.spearman_abs_log_reduction.all_lower_bounds`, `bias.spearman_abs_log_reduction.uncensored`, `bias.study_data` | Với n = 22, năm có ρ = −0,072, p hoán vị = 0,747. Số điều kiện có ρ = 0,335, p = 0,130. Với n = 20, các hệ số lần lượt là −0,047 và 0,354, p = 0,837 và 0,130. | **Mô tả và độ nhạy.** Tương quan với số điều kiện có xu hướng dương nhưng chưa được ước lượng đủ chính xác. Phân tích này chưa loại trừ thiên lệch công bố hoặc báo cáo chọn lọc. |
| CLM-20 | Các phân tích độ nhạy cho thấy khác biệt tỷ lệ đạt giữa hai nhóm vẫn được ghi nhận khi đổi nhãn P14, trong khi hiệu năng phân loại LOOCV suy giảm đáng kể về mặt số học. | Phụ lục A, `baseline_checks.condition_fail_pass`, `binary.p14_boundary_sensitivity_n22`, `classification.p14_boundary_sensitivity`, `continuous.mean_difference.bootstrap_ci95` | Khi P14 chuyển sang chưa đạt, tỷ lệ cấp bài là 9/11 và 2/11, Fisher p = 0,00892. Trên 16 dự báo LOOCV, AUROC giảm từ 0,7333 xuống 0,6508, Brier tăng từ 0,2003 lên 0,2379. KTC bootstrap chênh lệch trung bình [1,159, 3,414]. | **Phân tích độ nhạy.** P14 có giá trị xấp xỉ 3,00 với đối chứng PBS. Độ bền của kết quả so sánh nhóm và độ ổn định của chỉ số dự báo cần được đánh giá riêng. |

## 3. Chú giải bằng chứng và kiểm tra chéo

### 3.1. Đối chiếu các mẫu số

Ba mức dữ liệu cần được phân biệt khi kiểm tra các tuyên bố.

| Cấp dữ liệu | Số quan sát | Số đạt ngưỡng | Cách sử dụng |
|---|---:|---:|---|
| Toàn bộ điều kiện thực nghiệm | 120 | 28 | Mô tả tổng thể và phân nhóm theo đặc điểm thực nghiệm |
| Bảng kiểm tra điều kiện trong Phụ lục A | 117 | 27 | Đối chiếu bảng phân loại điều kiện được lưu trong `baseline_checks.condition_fail_pass` |
| Kết quả chính cấp nghiên cứu | 22 | 12 | So sánh tỷ lệ đạt bằng kiểm định Fisher |
| Tập phân loại LOOCV Tobit | 16 | 10 | Đánh giá xác suất dự báo ngoài mẫu |

Ma trận `condition_fail_pass` ghi nhận 34 trường hợp chưa đạt và 24 trường hợp đạt ở hàng thứ nhất, 56 trường hợp chưa đạt và 3 trường hợp đạt ở hàng thứ hai. Tổng số quan sát của bảng này là 117, ít hơn ba điều kiện so với tập mô tả đầy đủ.

Sự khác biệt về mẫu số phải được giữ nguyên khi trình bày kết quả. Khối kết quả JSON hiện có chưa cung cấp mã định danh của ba điều kiện chênh lệch hoặc lý do loại từng điều kiện. Vì vậy, việc xác nhận nguyên nhân cụ thể cần dựa trên danh sách điều kiện và quy tắc lựa chọn của Phụ lục A.

### 3.2. Phân biệt hai cách tính trung bình đều bài

Với nghiên cứu $i$ có $n_i$ điều kiện thuộc nhóm đang xét, trung bình đều bài trên toàn bộ điều kiện được tính bằng cách lấy trung bình trong từng nghiên cứu trước, sau đó lấy trung bình giữa các nghiên cứu.

$$
\bar{Y}_{\mathrm{đều\ bài}} = \frac{1}{K}\sum_{i=1}^{K}\left(\frac{1}{n_i}\sum_{j=1}^{n_i}Y_{ij}\right).
$$

Trong phân tích kết quả chính cấp bài, mỗi nghiên cứu đóng góp giá trị đại diện $Y_i^{\mathrm{primary}}$ theo quy tắc lựa chọn của dự án.

$$
\bar{Y}_{\mathrm{chính}} = \frac{1}{K}\sum_{i=1}^{K}Y_i^{\mathrm{primary}}.
$$

| Nhóm nền | Trung bình gộp tất cả điều kiện | Trung bình đều bài trên các điều kiện | Trung bình kết quả chính cấp bài |
|---|---:|---:|---:|
| Thực phẩm giàu protein động vật | 0,297 | 0,908 | 0,886 |
| Vỏ trứng xử lý tại chỗ | 2,441 | 3,135 | 3,665 |
| Rau quả và thực phẩm thực vật | 1,591 | 1,436 | 1,750 |
| Huyền phù vi sinh vật | 2,837 | 3,123 | 4,124 |

Ở nhóm huyền phù, tập toàn bộ điều kiện có 10 nghiên cứu, trong khi tập kết quả chính có 9 nghiên cứu. P05 đóng góp điều kiện thuộc nhóm huyền phù nhưng kết quả chính được xếp vào nhóm vỏ trứng xử lý tại chỗ. Do đó, sự khác biệt giữa hai đại lượng còn phản ánh thành phần nghiên cứu của từng tập.

Các thống kê có chứa kết quả bị kiểm duyệt sử dụng cận dưới theo quy ước mô tả của dự án.

### 3.3. Độ nhạy của suy luận liên tục

| Đại lượng | Ước lượng | Phương pháp xác định KTC 95% | KTC 95% |
|---|---:|---|---|
| Chênh lệch trung bình | 2,313 | Welch | [1,026, 3,601] |
| Chênh lệch trung bình | 2,313 | Bootstrap | [1,159, 3,414] |
| Chênh lệch trung vị | 2,440 | Xấp xỉ Gaussian | [0,961, 3,919] |
| Chênh lệch trung vị | 2,440 | Thống kê thứ tự và hiệu chỉnh Bonferroni | [−2,330, 5,821] |
| Chênh lệch trung vị | 2,440 | Bootstrap | [1,210, 4,000] |
| Cohen's d | 1,781 | Phân phối t không trung tâm | [0,710, 2,817] |
| Cohen's d | 1,781 | Bootstrap | [0,829, 3,762] |
| Tương quan thứ hạng hai chuỗi | 0,758 | Bootstrap | [0,333, 1,000] |

KTC của chênh lệch trung bình duy trì cùng hướng ở hai phương pháp. Đối với chênh lệch trung vị, khoảng dựa trên thống kê thứ tự rộng hơn và bao gồm 0. Vì vậy, CLM-06 được giới hạn ở bằng chứng về sự khác biệt phân bố và hướng của hiệu ứng.

### 3.4. Độ nhạy của phân loại đối với P14

| Chỉ số | Phân tích chính | P14 được mã hóa là chưa đạt | Thay đổi |
|---|---:|---:|---:|
| Số kết quả đạt trong G1, tập 22 bài | 10/11 | 9/11 | −1 trường hợp |
| Số kết quả đạt trong G2, tập 22 bài | 2/11 | 2/11 | 0 |
| Fisher p | 0,00191 | 0,00892 | Tăng |
| Số kết quả đạt trong tập LOOCV | 10/16 | 9/16 | −1 trường hợp |
| AUROC | 0,7333 | 0,6508 | −0,0825 |
| Brier | 0,2003 | 0,2379 | +0,0376 |

P14 có kết quả xấp xỉ ngưỡng và sử dụng đối chứng PBS. Phân tích độ nhạy thay đổi nhãn của trường hợp này trên tập dự báo LOOCV đã có. Kết quả cho thấy chỉ một thay đổi nhãn cũng có thể làm dịch chuyển đáng kể các chỉ số dự báo trong mẫu nhỏ.

### 3.5. Giới hạn về cỡ mẫu và khả năng phát hiện hiệu ứng

| Phân tích | Đại lượng | Kết quả | Phạm vi diễn giải |
|---|---|---:|---|
| So sánh liên tục | Cỡ hiệu ứng tối thiểu có thể phát hiện với công suất 80%, giả định phương sai gộp | d = 1,332 | Tương ứng khoảng 1,729 log₁₀ CFU theo độ lệch chuẩn gộp quan sát |
| So sánh liên tục | Cỡ hiệu ứng tối thiểu có thể phát hiện với công suất 80%, xấp xỉ Welch | d = 1,393 | Tương ứng khoảng 1,810 log₁₀ CFU theo quy ước của phép tính |
| So sánh nhị phân | Công suất Fisher theo phép liệt kê với tỷ lệ quan sát | 0,9350 | Phụ thuộc vào việc sử dụng tỷ lệ quan sát làm tham số giả định |
| Tobit MT2 | Số nghiên cứu trên mỗi hệ số góc | 5,33 | 16 nghiên cứu cho ba hệ số góc |
| Tobit MT2 | Số tham số gồm hằng số và độ lệch chuẩn | 5 | Số tham số tương đối lớn so với quy mô mẫu |
| Tobit MT2 | Độ lớn hệ số tối thiểu theo xấp xỉ Wald cục bộ đối với pH | 1,758 | Phụ thuộc sai số chuẩn quan sát và giả định xấp xỉ |
| Tobit MT2 | Độ lớn hệ số tối thiểu theo xấp xỉ Wald cục bộ đối với thời gian | 0,0528/phút | Khả năng phát hiện các liên hệ nhỏ còn hạn chế |
| Tobit MT2 | Độ lớn hệ số tối thiểu theo xấp xỉ Wald cục bộ đối với nhóm nền | 1,901 | Ước lượng cục bộ dựa trên mô hình hiện tại |

Nguồn bằng chứng gồm `power.pooled`, `power.welch_approx`, `power.fisher` và `power.multivariable`.

Các phép tính công suất sử dụng hiệu ứng quan sát mang tính mô tả hậu nghiệm. Khoảng tin cậy và độ lớn hiệu ứng tối thiểu có thể phát hiện cung cấp thông tin trực tiếp hơn về độ chính xác và giới hạn của thiết kế hiện tại. Công suất hậu nghiệm không được sử dụng như bằng chứng độc lập để củng cố một kết quả kiểm định đã có.

## 4. Phạm vi sử dụng các tuyên bố

| Nhóm tuyên bố | Mục đích sử dụng được hỗ trợ | Giới hạn diễn giải |
|---|---|---|
| CLM-01–CLM-04 | Mô tả nguồn dữ liệu, lựa chọn đơn vị phân tích và nhận diện lặp giả | Phụ thuộc chất lượng báo cáo của tài liệu gốc |
| CLM-05–CLM-08 | So sánh hiệu quả quan sát giữa hai nhóm nền | Khác biệt giữa các nghiên cứu có thể chịu ảnh hưởng của nhiễu và lựa chọn điều kiện |
| CLM-09–CLM-12 | Suy luận MT2, kiểm tra độ nhạy theo phương pháp và tính tái lập số học | Phụ thuộc giả định mô hình, cơ chế thiếu dữ liệu và phạm vi đại diện |
| CLM-13–CLM-17 | Đánh giá khả năng dự báo ngoài mẫu và rủi ro phân loại | Mẫu nhỏ, hiệu chuẩn thiếu chính xác, chưa có xác nhận ngoài độc lập |
| CLM-18–CLM-20 | Đánh giá tính không đồng nhất, thiên lệch và độ nhạy | Các phân tích phân nhóm mang tính thăm dò, một số nhóm chỉ có một đến ba nghiên cứu |

## 5. Tài liệu phương pháp có thể truy xuất

1. Geroldinger et al. (2023). Nghiên cứu về LOOCV và thiên lệch của các thước đo hiệu năng mô hình dự báo. DOI [10.1186/s41512-023-00146-0](https://doi.org/10.1186/s41512-023-00146-0).
2. Newcombe, R. G. (1998). Interval estimation for the difference between independent proportions: comparison of eleven methods. *Statistics in Medicine*, 17(8), 873–890. DOI [10.1002/(SICI)1097-0258(19980430)17:8&lt;873::AID-SIM779&gt;3.0.CO;2-I](https://doi.org/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C873%3A%3AAID-SIM779%3E3.0.CO%3B2-I).
3. Sterne, J. A. C., et al. (2009). Multiple imputation for missing data in epidemiological and clinical research: potential and pitfalls. *BMJ*, 338, b2393. DOI [10.1136/bmj.b2393](https://doi.org/10.1136/bmj.b2393).

## 6. Kết luận về mức độ hỗ trợ của bằng chứng

Bằng chứng hiện có hỗ trợ nhận định rằng mức giảm vi sinh vật và tỷ lệ đạt ngưỡng 3-log khác nhau giữa hai nhóm nền trong tập nghiên cứu được tổng hợp. Liên hệ âm của nhóm thực phẩm rắn xử lý bằng PAW tạo ngoài hệ tiếp tục được ghi nhận sau khi điều chỉnh pH và thời gian tiếp xúc trong mô hình MT2.

Phạm vi suy luận bị giới hạn bởi cỡ mẫu, sự không đồng nhất giữa các nghiên cứu, thông tin bị kiểm duyệt và việc thiếu hoàn toàn đại diện của nhóm thực phẩm giàu protein động vật trong tập hồi quy.

Khả năng dự báo ngoài mẫu còn hạn chế. Cả hai mô hình đều có $R^2$ LOOCV âm. Xác suất từ Tobit có KTC AUROC rộng, điểm Brier cao hơn mô hình tham chiếu chỉ sử dụng nhóm nền và bỏ sót cả hai trường hợp đạt ngưỡng trên nền rắn tại các ngưỡng quyết định đã khảo sát.

Do đó, kết quả của dự án phù hợp với mục tiêu phân tích thứ cấp, suy luận có điều chỉnh và xác định khoảng trống nghiên cứu. Việc phê duyệt xuất lô thực phẩm phải dựa trên kiểm nghiệm vi sinh trực tiếp, tiêu chí an toàn áp dụng cho từng sản phẩm và quyết định của người có thẩm quyền.
