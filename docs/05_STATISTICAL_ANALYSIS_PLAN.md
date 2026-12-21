# KẾ HOẠCH PHÂN TÍCH THỐNG KÊ

**Sinh viên thực hiện:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537) | **Giảng viên hướng dẫn:** TS. Trần Anh Vũ

**Phiên bản mục tiêu:** `v1.0.0`  
**Môi trường phân tích:** Python 3.12 (`.venv`)  
**Hạt giống ngẫu nhiên:** `RANDOM_SEED = 42`  
**Mức ý nghĩa:** α = 0,05, hai phía  
**Mức tin cậy:** 95%  
**Lực kiểm định mục tiêu:** 80%

## 1. Mục tiêu và phạm vi phân tích

### 1.1. Ba mục tiêu phân tích cốt lõi (MT1 – MT2 – MT3)

1. **MT1 — So sánh hai nhóm (`log₁₀` và ngưỡng `≥ 3,0 log₁₀`, bảo toàn LOD):** Ước lượng chênh lệch trung bình mức giảm $\Delta = \mu_{\mathrm{PI}} - \mu_{\mathrm{SF}}$ (trong đó PI biểu thị `Planktonic_or_Insitu` và SF biểu thị `Solid_Food_Offsite`), kiểm định Welch/Mann–Whitney, kiểm định chính xác Fisher cho tỷ lệ đạt ngưỡng `≥ 3,0 log₁₀`, so sánh ba phân tầng (`Planktonic`, `Eggshell_insitu`, `Solid_offsite`), phân tích công suất và độ nhạy theo LOD (gồm cả đối chiếu loại trừ nghiên cứu nấm `P26`).
2. **MT2 — Hồi quy điều chỉnh Tobit/OLS (pH & thời gian tiếp xúc) và phân tích nội bài:** Ước lượng mối liên hệ giữa bối cảnh nghiên cứu và mức giảm tiềm ẩn sau khi điều chỉnh đồng thời theo `ph` và `contact_time_min` bằng Tobit MLE (N = 16, bảo toàn 2 quan sát kiểm duyệt phải) và OLS-HC3 (N = 14), kết hợp phân tích biến thiên nội bài (`P02`, `P05`, `P10`).
3. **MT3 — Dự báo ngoài mẫu LOOCV, hiệu chuẩn xác suất và rủi ro phân loại FP/FN:** Đánh giá sai số dự báo ngoài mẫu (RMSE, MAE, R² LOOCV kèm KTC 95%), khả năng phân biệt ngưỡng `3,0 log₁₀` (AUROC, AUPRC, Brier score, đường cong hiệu chuẩn) và hậu quả của dương tính giả (FP), âm tính giả (FN) trong an toàn thực phẩm.

### 1.2. Phân tách khung phân tích chính và phân tích độ nhạy bổ sung

Toàn bộ bộ ba mục tiêu MT1–MT3 (cùng ngưỡng ý nghĩa $\alpha = 0{,}05$ hai phía, 10.000 mẫu bootstrap với `RANDOM_SEED = 42` và các phương pháp kiểm định chính) tạo thành **khung phân tích chuẩn hóa** được cố định trước khi thực thi quy trình tái lập tại `scripts/run_extended_biomed_stats.py`.

Các kiểm tra bổ sung phát sinh trong quá trình kiểm toán dữ liệu và phản biện — bao gồm dịch chuyển nhãn `P14`, phân tích độ nhạy chỉ giữ vi khuẩn khi loại `P26` (`p26_bacteria_only_sensitivity`), hồi quy hiệu chuẩn và đối chiếu mô hình tham chiếu Brier theo phân nhóm — được phân loại tường minh là **phân tích độ nhạy bổ sung sau kiểm toán dữ liệu**, không phải phép thử đăng ký trước (*not pre-registered*).

### 1.3. Tính minh bạch về thời điểm thiết lập kế hoạch

Theo tiến trình thực hiện dự án tại địa phương trước khi đưa lên GitHub, thứ tự biên soạn gồm ba giai đoạn tách bạch và không gắn lùi thời gian:

1. **Giai đoạn thăm dò và làm sạch dữ liệu:** Trích xuất 40 PDF gốc, đối chiếu sai số bảng biểu và chạy kịch bản phân tích sơ bộ đầu tiên (`scripts/run_statistical_analysis.py`).
2. **Khóa khung phân tích chuẩn hóa (`v2`):** Tài liệu SAP này (`05_STATISTICAL_ANALYSIS_PLAN.md`) được hoàn thiện và khóa trước khi thực thi quy trình tái lập mở rộng `scripts/run_extended_biomed_stats.py` (tạo `biomed_stats_v2.json` và 3 notebook `01–03`).
3. **Phân tích độ nhạy sau kiểm toán (*post-hoc / post-audit*):** Các phân tích bổ sung gồm dịch chuyển nhãn `P14`, loại trừ nấm `P26`, định lượng tỷ trọng sai số LOOCV của `P11`/`P26` và KTC 95% bootstrap cho `AUPRC`/`AP`/`F1` được đánh dấu rõ ràng là phân tích hậu kiểm.

**Giới hạn phương pháp luận:** Dự án **không có dấu thời gian đăng ký trước độc lập từ bên thứ ba** (ví dụ OSF hoặc AsPredicted) được tạo trước khi chạy kịch bản thăm dò ban đầu (`scripts/run_statistical_analysis.py`). Mọi giá trị số trình bày làm tham chiếu đều được sinh tất định từ cùng một quy trình mã nguồn cố định (`seed = 42`), giúp kiểm chứng độc lập toàn bộ phép tính.

## 2. Thiết kế phân tích và đơn vị quan sát

### 2.1. Cấu trúc hai tầng

| Tầng | Đơn vị phân tích | Mục đích | Phương pháp chủ đạo |
|---|---|---|---|
| Tầng 1 | Nghiên cứu độc lập | So sánh phân bố, trung bình và tỷ lệ giữa các nhóm | Welch *t*, Mann–Whitney, Fisher exact, Kruskal–Wallis, Log-Rank |
| Tầng 2 | Nghiên cứu có đủ biến giải thích và các tập dữ liệu nội nghiên cứu | Hiệu chỉnh đồng biến, xử lý kiểm duyệt và khảo sát biến thiên nội nghiên cứu | Tobit MLE, OLS HC3, VIF, kiểm định ghép cặp và mô hình theo khối |

Trong phân tích liên nghiên cứu, mỗi nghiên cứu đóng góp một giá trị đại diện theo quy tắc lựa chọn đã xác định. Các quan sát lặp trong cùng nghiên cứu được giữ trong tập dữ liệu nội nghiên cứu nhằm hạn chế hiện tượng giả lặp (*pseudoreplication*).

### 2.2. Các tập phân tích

| Tập phân tích | Cỡ mẫu | Tiêu chí đưa vào |
|---|---:|---|
| So sánh liên tục chính | 20 | Có giá trị đại diện định lượng không bị kiểm duyệt, gồm 9 PI và 11 SF |
| Phân tích ngưỡng 3 log₁₀ | 22 | Xác định được trạng thái đạt ngưỡng theo quy tắc phân loại chính, gồm 11 PI và 11 SF |
| Phân tích theo cận LOD | 22 | Bao gồm hai quan sát được biểu diễn bằng cận kiểm duyệt |
| Hồi quy Tobit | 16 | Đủ dữ liệu về kết quả, trạng thái kiểm duyệt và ba biến giải thích |
| Hồi quy OLS HC3 | 14 | Đủ dữ liệu hồi quy và có kết quả không bị kiểm duyệt |
| LOSO Tobit | 16 vòng | Mỗi vòng loại một nghiên cứu khỏi tập Tobit ban đầu |
| Phân tích nội nghiên cứu | Theo từng thiết kế | Có thông tin nhận diện cặp, nhóm, khối hoặc điều kiện quan sát |

Cỡ mẫu được báo cáo riêng cho từng phân tích. Mọi thay đổi về mẫu số phải truy xuất được đến mã nghiên cứu và lý do đưa vào hoặc loại ra.

## 3. Định nghĩa và mã hóa biến số

Danh mục biến, kiểu dữ liệu, đơn vị đo và quy ước giá trị thiếu được quản lý tại [Từ điển dữ liệu](../data/DATA_DICTIONARY.md), gồm ba bảng với lần lượt 43, 14 và 26 cột.

### 3.1. Biến kết quả Y

| Biến | Loại biến | Định nghĩa và cách sử dụng |
|---|---|---|
| Mức giảm log₁₀ | Liên tục | Kết quả định lượng đại diện của mỗi nghiên cứu, biểu diễn trên thang log₁₀ |
| `ge_3log` | Nhị phân | Bằng 1 khi mức giảm đạt ít nhất 3,00 log₁₀ và bằng 0 khi dưới ngưỡng |
| Trạng thái kiểm duyệt | Nhị phân | Phân biệt kết quả quan sát chính xác với kết quả chỉ xác định được cận |
| Cận kiểm duyệt | Liên tục | Giới hạn của mức giảm có thể xác định từ thông tin LOD trong nghiên cứu nguồn |
| Mức giảm tiềm ẩn $Y^*$ | Liên tục tiềm ẩn | Đại lượng được mô hình hóa trong hồi quy Tobit |

Khi dữ liệu nguồn được biểu diễn bằng mức ban đầu $N_0$ và mức sau quan sát $N_t$ trên cùng đơn vị đo, mức giảm log₁₀ được định nghĩa theo

$$
Y=\log_{10}(N_0)-\log_{10}(N_t).
$$

Giá trị âm hợp lệ được giữ nguyên. Khi kết quả sau quan sát nằm dưới giới hạn phát hiện (LOD), mức giảm chỉ xác định được một cận dưới. Trên thang mức giảm log₁₀, đây là quan sát kiểm duyệt phải.

### 3.2. Biến giải thích chính X

Biến `is_solid_offsite` được mã hóa theo quy ước sau.

| Giá trị | Nhóm | Vai trò trong hồi quy |
|---:|---|---|
| 0 | `Planktonic_or_Insitu` | Nhóm tham chiếu |
| 1 | `Solid_Food_Offsite` | Nhóm so sánh |

Trong phân tích hai nhóm, chênh lệch được tính theo chiều PI trừ SF. Trong hồi quy, hệ số của `is_solid_offsite` biểu thị chênh lệch SF so với PI sau khi hiệu chỉnh các đồng biến. Hai quy ước có chiều dấu ngược nhau.

Phân tích ba phân tầng sử dụng biến phân loại gồm `Planktonic`, `Eggshell_insitu` và `Solid_offsite` nhằm đánh giá ảnh hưởng của việc gộp hai phân tầng đầu.

### 3.3. Biến hiệu chỉnh và yếu tố nhiễu tiềm tàng

| Biến | Kiểu dữ liệu | Đơn vị | Vai trò |
|---|---|---|---|
| `ph` | Liên tục | Đơn vị pH | Đồng biến hiệu chỉnh trong Tobit và OLS |
| `contact_time_min` | Liên tục | Phút | Đồng biến hiệu chỉnh trong Tobit và OLS |
| Loại đối chứng | Phân loại | Theo nghiên cứu nguồn | Phân tích độ nhạy theo tiêu chí đối chứng |
| Quy tắc chọn đại diện | Phân loại | Theo nghiên cứu nguồn | Đánh giá ảnh hưởng của lựa chọn quan sát |
| Giới hạn phát hiện | Liên tục | Theo thang đo tương ứng | Xác định thông tin kiểm duyệt |

Hai đồng biến pH và thời gian tiếp xúc được đưa đồng thời vào mô hình đa biến. Vai trò gây nhiễu của từng biến cần được xem xét theo thiết kế nghiên cứu nguồn. Một số đồng biến có thể nằm trên đường trung gian giữa bối cảnh và kết quả. Vì vậy, hệ số hiệu chỉnh được diễn giải theo nghĩa liên hệ có điều kiện.

### 3.4. Biến nội nghiên cứu (*within-study*)

| Nghiên cứu | Biến và cấu trúc dữ liệu | Phương pháp |
|---|---|---|
| P02 | `temp_c`, `contact_time_min`, `thickness_mm`, `is_ecoli`, `is_rough`, mã cụm | Kiểm định ghép cặp, hồi quy tuyến tính và sai số chuẩn theo cụm |
| P05 | Nhóm thời gian và số quan sát của từng nhóm | ANOVA một yếu tố, Welch từng cặp và hiệu chỉnh Holm |
| P10 | Số tia, thể tích, thời gian, `orp_mv`, `h2o2_mg_l`, `flow_rate_slm` | So sánh ghép cặp, phân tích theo khối và hồi quy tuyến tính |

Các kết quả nội nghiên cứu được diễn giải trong phạm vi thiết kế tương ứng. Số cặp hoặc số ô quan sát nội nghiên cứu không được cộng vào cỡ mẫu nghiên cứu độc lập.

## 4. Quản lý và kiểm tra dữ liệu

### 4.1. Kiểm tra trước phân tích

- Đối chiếu tên cột, kiểu dữ liệu và đơn vị với từ điển dữ liệu.
- Kiểm tra tính duy nhất của mã nghiên cứu trong bảng phân tích liên nghiên cứu.
- Xác nhận tính nhất quán giữa kết quả định lượng, cận LOD và trạng thái kiểm duyệt.
- Xác nhận chiều mã hóa biến phân nhóm và biến kết quả nhị phân.
- Kiểm tra các cặp quan sát bằng khóa ghép đã xác định trong từng nghiên cứu.
- Ghi nhận giá trị thiếu, giá trị bất thường và nguyên nhân thay đổi cỡ mẫu.

### 4.2. Dữ liệu thiếu và kiểm duyệt

Hồi quy đa biến sử dụng các quan sát có đủ thông tin đối với toàn bộ biến trong mô hình (*complete-case analysis*). Báo cáo số nghiên cứu bị loại cùng lý do tương ứng.

Thông tin kiểm duyệt được giữ riêng với dữ liệu thiếu. Với quan sát kiểm duyệt phải tại $c_i$, thông tin khả dụng là $Y_i^*\geq c_i$. Hồi quy Tobit sử dụng trực tiếp thông tin này trong hàm hợp lý.

Việc thay giá trị kiểm duyệt bằng cận LOD chỉ được áp dụng trong các phân tích độ nhạy đã quy định tại Phụ lục A.

### 4.3. Giá trị bất thường và điểm ảnh hưởng

Đánh giá giá trị bất thường thông qua phân bố thực nghiệm, đồ thị phần dư, độ đòn bẩy (*leverage*) và khoảng cách Cook. Mọi quyết định hiệu chỉnh dữ liệu phải có căn cứ từ tài liệu nguồn. Ảnh hưởng của từng nghiên cứu lên hệ số hồi quy được lượng hóa bằng LOSO.

## 5. Nguyên tắc suy luận thống kê

Kiểm định chính sử dụng mức ý nghĩa hai phía α = 0,05. Báo cáo ước lượng điểm, khoảng tin cậy (KTC) 95%, kích thước hiệu ứng và giá trị *p*.

Phân tích chính tập trung vào chênh lệch trung bình giữa hai nhóm trên 20 nghiên cứu không bị kiểm duyệt. Các phân tích tỷ lệ, phân tầng, hồi quy và độ nhạy cung cấp bằng chứng bổ sung.

Các so sánh từng cặp sau kiểm định tổng thể được hiệu chỉnh theo phương pháp Holm trong từng họ giả thuyết. Các kịch bản độ nhạy được trình bày đồng thời để đánh giá tính ổn định của kết quả.

Giá trị *p* nhỏ hơn 0,001 được trình bày bằng số chữ số có nghĩa phù hợp hoặc dạng khoa học. Kết quả tính toán được lưu với độ chính xác đầy đủ trước khi làm tròn để báo cáo.

## 6. Phân tích tầng 1 — So sánh giữa các nghiên cứu

### 6.1. Thống kê mô tả

Đối với biến liên tục, báo cáo cỡ mẫu, trung bình, độ lệch chuẩn (SD), trung vị, khoảng tứ phân vị (IQR), giá trị nhỏ nhất và lớn nhất. Đối với biến phân loại, báo cáo tần số, mẫu số, tỷ lệ và KTC 95%.

| Chỉ tiêu | PI | SF |
|---|---:|---:|
| Cỡ mẫu | 9 | 11 |
| Trung bình | 3,828 | 1,514 |
| SD | 1,501 | 1,111 |
| Trung vị | 3,700 | 1,260 |
| Tứ phân vị thứ nhất | 3,220 | 0,920 |
| Tứ phân vị thứ ba | 5,000 | 2,045 |
| IQR | 1,780 | 1,125 |
| Nhỏ nhất | 0,800 | −0,010 |
| Lớn nhất | 6,000 | 3,460 |

### 6.2. Kiểm tra giả định phân phối

#### 6.2.1. Shapiro–Wilk

Kiểm định giả thuyết $H_0$ rằng dữ liệu trong từng nhóm tuân theo phân phối chuẩn. Kết hợp kết quả kiểm định với đồ thị Q–Q và đánh giá các quan sát cực trị.

| Nhóm | *W* | *p* |
|---|---:|---:|
| PI | 0,9466 | 0,6531 |
| SF | 0,9376 | 0,4923 |

Cả hai nhóm đều có *p* > 0,05. Với cỡ mẫu 9 và 11, khả năng phát hiện sai lệch phân phối của Shapiro–Wilk còn hạn chế.

#### 6.2.2. Levene

Kiểm định giả thuyết $H_0:\sigma_{\mathrm{PI}}^2=\sigma_{\mathrm{SF}}^2$.

Kết quả tham chiếu là *F* = 0,3479 và *p* = 0,5626. Kiểm định Welch được chọn trước cho phân tích chính vì cho phép phương sai và cỡ mẫu giữa hai nhóm khác nhau.

### 6.3. Kiểm định Welch *t*

Giả thuyết nghiên cứu được xác định như sau.

$$
H_0:\mu_{\mathrm{PI}}-\mu_{\mathrm{SF}}=0,
$$

$$
H_1:\mu_{\mathrm{PI}}-\mu_{\mathrm{SF}}\neq0.
$$

Thống kê kiểm định được tính theo

$$
t_W=\frac{\bar Y_1-\bar Y_2}{\sqrt{s_1^2/n_1+s_2^2/n_2}}.
$$

Bậc tự do được xấp xỉ bằng công thức Welch–Satterthwaite

$$
\nu=\frac{(s_1^2/n_1+s_2^2/n_2)^2}
{\dfrac{(s_1^2/n_1)^2}{n_1-1}+\dfrac{(s_2^2/n_2)^2}{n_2-1}}.
$$

Giả định gồm tính độc lập giữa các nghiên cứu, kết quả trên thang liên tục và phân phối trong từng nhóm đủ gần chuẩn để phép xấp xỉ *t* đạt độ chính xác phù hợp với cỡ mẫu.

| Đại lượng | Giá trị tham chiếu |
|---|---:|
| Chênh lệch trung bình PI − SF | 2,3133 log₁₀ |
| Sai số chuẩn | 0,6021 |
| Welch *t* | 3,8423 |
| Bậc tự do | 14,4580 |
| *p* hai phía | 0,001700 |
| KTC 95% Welch | [1,0259; 3,6008] |
| KTC 95% bootstrap | [1,1588; 3,4136] |

### 6.4. Kích thước hiệu ứng chuẩn hóa

Cohen’s *d* được tính bằng độ lệch chuẩn gộp

$$
s_p=\sqrt{\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}},
$$

$$
d=\frac{\bar Y_1-\bar Y_2}{s_p}.
$$

Giá trị tham chiếu của $s_p$ là 1,2988 và Cohen’s *d* là 1,7811. KTC 95% theo phân phối *t* không trung tâm với phương sai gộp là [0,7105; 2,8172]. KTC 95% bootstrap là [0,8290; 3,7619].

KTC dựa trên phương sai gộp được báo cáo kèm giả định tương ứng. Chênh lệch trung bình trên thang log₁₀ là đại lượng chính phục vụ diễn giải định lượng.

### 6.5. Kiểm định Mann–Whitney

Mann–Whitney được sử dụng để đánh giá độ nhạy của kết luận đối với giả định phân phối chuẩn. Phép kiểm định yêu cầu các quan sát độc lập và biến kết quả có thể sắp thứ tự.

Theo giả thuyết không về sự đồng nhất phân phối, xác suất một quan sát từ PI lớn hơn một quan sát từ SF, sau khi phân bổ một nửa xác suất đồng hạng, bằng 0,5. Diễn giải theo chênh lệch vị trí hoặc trung vị cần thêm giả định hai phân phối có hình dạng tương đồng.

Hệ số tương quan nhị phân thứ hạng được tính theo chiều PI trừ SF

$$
r_{rb}=\frac{2U_1}{n_1n_2}-1.
$$

| Đại lượng | Giá trị tham chiếu |
|---|---:|
| Mann–Whitney *U* | 87 |
| *p* hai phía | 0,004938 |
| $r_{rb}$ | 0,7576 |
| KTC 95% bootstrap của $r_{rb}$ | [0,3333; 1,0000] |
| Chênh lệch trung vị | 2,4400 log₁₀ |
| KTC 95% bootstrap của chênh lệch trung vị | [1,2100; 4,0000] |
| KTC 95% theo thống kê thứ tự và Bonferroni | [−2,3300; 5,8211] |

Sự khác biệt giữa các khoảng tin cậy của chênh lệch trung vị phản ánh độ bất định khi ước lượng phân vị từ mẫu nhỏ. Báo cáo đồng thời phương pháp xây dựng khoảng và đại lượng đích.

### 6.6. Phân tích ngưỡng 3 log₁₀

Kết quả được mã hóa theo quy tắc $B_i=\mathbf{1}(Y_i\geq3,00)$. Đối với quan sát kiểm duyệt, chỉ phân loại trực tiếp khi thông tin về cận đủ để xác định trạng thái đạt ngưỡng.

#### 6.6.1. Bảng tần số

| Nhóm | ≥ 3 log₁₀ | < 3 log₁₀ | Tổng | Tỷ lệ đạt ngưỡng |
|---|---:|---:|---:|---:|
| PI | 10 | 1 | 11 | 90,91% |
| SF | 2 | 9 | 11 | 18,18% |
| Tổng | 12 | 10 | 22 | 54,55% |

#### 6.6.2. Kiểm định Fisher chính xác

Sử dụng Fisher exact hai phía cho bảng 2 × 2 do cỡ mẫu nhỏ và có ô tần số thấp. Giả thuyết không là sự độc lập giữa nhóm nghiên cứu và trạng thái đạt ngưỡng, tương ứng với OR = 1.

Các nghiên cứu phải độc lập và mỗi nghiên cứu chỉ được ghi nhận trong một ô của bảng.

| Đại lượng | Ước lượng | KTC 95% |
|---|---:|---|
| Tỷ lệ PI, Wilson | 90,91% | [62,26%; 98,38%] |
| Tỷ lệ SF, Wilson | 18,18% | [5,14%; 47,70%] |
| Chênh lệch tỷ lệ, Newcombe | 72,73 điểm phần trăm | [31,60; 87,76] điểm phần trăm |
| OR theo tích chéo, log-Wald | 45,00 | [3,47; 584,34] |
| OR hợp lý cực đại có điều kiện | 33,98 | [2,66; 2159,94] |

Giá trị *p* Fisher hai phía bằng 0,001905. Ưu tiên chênh lệch tỷ lệ và KTC chính xác có điều kiện của OR khi diễn giải. Độ rộng của KTC phản ánh độ chính xác hạn chế của ước lượng tỷ số chênh.

Trong bootstrap, 42,04% mẫu xuất hiện ít nhất một ô bằng 0. Phân tích bổ sung sử dụng OR hiệu chỉnh với ước lượng 26,60 và KTC 95% bootstrap [5,90; 529,00].

### 6.7. Kiểm định Kruskal–Wallis và so sánh hậu nghiệm

Phân tích ba phân tầng sử dụng Kruskal–Wallis với giả thuyết không về sự đồng nhất phân phối giữa các nhóm. Các quan sát phải độc lập và có thể xếp hạng trên cùng một thang đo.

Kích thước hiệu ứng được tính theo

$$
\varepsilon^2=\frac{H-k+1}{N-k},
$$

trong đó $H$ là thống kê Kruskal–Wallis và $k$ là số nhóm.

| Tập phân tích | *N* | *H* | *p* | ε² |
|---|---:|---:|---:|---:|
| Không bị kiểm duyệt | 20 | 8,1679 | 0,016841 | 0,3628 |
| Thay bằng cận LOD | 22 | 10,1638 | 0,006208 | 0,4297 |

Sau kiểm định tổng thể, thực hiện ba so sánh Mann–Whitney từng cặp và hiệu chỉnh Holm trong mỗi tập phân tích.

| Cặp so sánh | *p* Holm, N = 20 | *p* Holm, N = 22 |
|---|---:|---:|
| `Planktonic` và `Eggshell_insitu` | 0,888889 | 0,553882 |
| `Planktonic` và `Solid_offsite` | 0,046192 | 0,014718 |
| `Eggshell_insitu` và `Solid_offsite` | 0,051282 | 0,051282 |

### 6.8. Kiểm định Log-Rank cho dữ liệu kiểm duyệt

Sử dụng Log-Rank như một phân tích bổ sung để so sánh phân phối mức giảm log₁₀ giữa PI và SF khi có quan sát kiểm duyệt phải.

Đại lượng phân tích là mức giảm log₁₀. Với mỗi nghiên cứu, ghi nhận giá trị quan sát hoặc cận kiểm duyệt và biến chỉ báo sự kiện $\delta_i$, trong đó $\delta_i=1$ đối với giá trị quan sát chính xác và $\delta_i=0$ đối với giá trị kiểm duyệt phải.

Giả thuyết không được biểu diễn theo hàm phân phối sống còn của mức giảm

$$
H_0:S_{\mathrm{PI}}(y)=S_{\mathrm{SF}}(y),\quad\forall y.
$$

Thống kê Log-Rank hai nhóm được tính theo

$$
\chi^2=\frac{(O_1-E_1)^2}{V_1},
$$

trong đó $O_1$, $E_1$ và $V_1$ lần lượt là tổng số sự kiện quan sát, tổng số kỳ vọng và phương sai tương ứng của nhóm 1 dưới giả thuyết không.

Các giả định gồm tính độc lập giữa các nghiên cứu, cơ chế kiểm duyệt không mang thông tin về phần kết quả chưa quan sát sau khi xét nhóm và quy ước kiểm duyệt nhất quán. Kiểm định có lực tốt hơn khi tỷ số nguy cơ tương đối ổn định trên miền giá trị phân tích.

Nếu phần mềm yêu cầu miền giá trị không âm, cộng cùng một hằng số vào toàn bộ giá trị và cận kiểm duyệt để bảo toàn thứ hạng và tập nguy cơ.

Báo cáo số sự kiện, số quan sát kiểm duyệt, thống kê χ², bậc tự do và *p*. Bộ kết quả tham chiếu hiện có chưa cung cấp thống kê Log-Rank.

## 7. Phân tích tầng 2 — Hồi quy đa biến

### 7.1. Mô hình Tobit ước lượng hợp lý cực đại

Mô hình chính cho tập dữ liệu hồi quy có kiểm duyệt được xác định bởi

$$
Y_i^*=\beta_0+\beta_1\mathrm{pH}_i+\beta_2\mathrm{Time}_i+\beta_3\mathrm{Solid}_i+\varepsilon_i,
$$

$$
\varepsilon_i\sim\mathcal N(0,\sigma^2).
$$

Với $\mu_i=X_i^T\beta$, $c_i$ là cận kiểm duyệt phải và $\delta_i$ là chỉ báo quan sát chính xác, hàm log-hợp lý có dạng

$$
\ell(\beta,\sigma)=
\sum_{i=1}^{N}\left\{
\delta_i\left[-\log\sigma+\log\phi\left(\frac{y_i-\mu_i}{\sigma}\right)\right]
+(1-\delta_i)\log\left[1-\Phi\left(\frac{c_i-\mu_i}{\sigma}\right)\right]
\right\}.
$$

Trong đó $\phi$ và $\Phi$ lần lượt là hàm mật độ và hàm phân phối tích lũy của phân phối chuẩn tắc.

Các giả định cần đánh giá gồm

- Kỳ vọng có điều kiện của kết quả tiềm ẩn có dạng tuyến tính theo các biến giải thích.
- Sai số tiềm ẩn độc lập giữa các nghiên cứu, có phân phối chuẩn và phương sai đồng nhất.
- Cận kiểm duyệt được xác định đúng theo từng nghiên cứu.
- Cơ chế kiểm duyệt phù hợp với hàm hợp lý đã xác định.
- Ma trận thiết kế đủ hạng và nghiệm cực đại có thể nhận dạng.

Kiểm tra trạng thái hội tụ, giá trị hàm hợp lý, độ ổn định của ma trận hiệp phương sai và độ nhạy của nghiệm đối với giá trị khởi tạo.

### 7.2. Ước lượng tham chiếu của mô hình Tobit

Tập hồi quy gồm 16 nghiên cứu, trong đó có 14 kết quả quan sát chính xác và hai kết quả kiểm duyệt phải.

| Biến | β | SE | Wald *z* | *p* | KTC 95% Wald |
|---|---:|---:|---:|---:|---|
| Hệ số chặn | 5,0426 | 1,9569 | 2,5768 | 0,00997 | [1,2070; 8,8781] |
| `ph` | −0,5553 | 0,6275 | −0,8850 | 0,37618 | [−1,7853; 0,6746] |
| `contact_time_min` | 0,02693 | 0,01886 | 1,4278 | 0,15336 | [−0,01004; 0,06389] |
| `is_solid_offsite` | −1,9984 | 0,6785 | −2,9451 | 0,00323 | [−3,3283; −0,6685] |

| Chỉ tiêu mô hình | Giá trị |
|---|---:|
| Số nghiên cứu | 16 |
| Số quan sát kiểm duyệt | 2 |
| σ | 1,2467 |
| Log-likelihood | −24,5640 |
| *p* kiểm định tỷ số hợp lý | 0,01169 |

Hệ số `is_solid_offsite` được diễn giải trên thang kỳ vọng của kết quả tiềm ẩn, với pH và thời gian tiếp xúc được giữ cố định. KTC 95% bootstrap của hệ số này là [−3,4415; −0,6117].

### 7.3. Hồi quy OLS với sai số chuẩn HC3

Phân tích thay thế sử dụng 14 nghiên cứu có kết quả quan sát chính xác và đủ ba biến giải thích. Đặc tả phần trung bình của mô hình được giữ tương ứng với mô hình Tobit.

Ước lượng OLS được tính theo

$$
\hat\beta=(X^TX)^{-1}X^TY.
$$

Ma trận hiệp phương sai HC3 được tính theo

$$
\widehat{\mathrm{Var}}_{HC3}(\hat\beta)=
(X^TX)^{-1}X^T
\operatorname{diag}\left(\frac{e_i^2}{(1-h_{ii})^2}\right)
X(X^TX)^{-1},
$$

trong đó $e_i$ là phần dư và $h_{ii}$ là độ đòn bẩy của quan sát thứ $i$.

OLS yêu cầu đặc tả tuyến tính phù hợp, kỳ vọng sai số có điều kiện bằng 0, tính độc lập giữa các nghiên cứu và ma trận thiết kế đủ hạng. HC3 điều chỉnh ước lượng phương sai khi có phương sai sai số thay đổi và quan sát có độ đòn bẩy cao. Việc loại các quan sát kiểm duyệt có thể gây sai lệch chọn mẫu, do đó mô hình này được sử dụng để đánh giá độ nhạy.

| Biến | β | SE HC3 | *p* HC3 | KTC 95% HC3 | VIF |
|---|---:|---:|---:|---|---:|
| Hệ số chặn | 4,5294 | 2,1315 | 0,05952 | [−0,2198; 9,2786] | — |
| `ph` | −0,3948 | 0,7438 | 0,60716 | [−2,0522; 1,2625] | 1,117 |
| `contact_time_min` | 0,00777 | 0,03842 | 0,84380 | [−0,07783; 0,09337] | 1,102 |
| `is_solid_offsite` | −1,7205 | 0,7325 | 0,04073 | [−3,3526; −0,0883] | 1,131 |

Mô hình có 10 bậc tự do phần dư, R² trong mẫu bằng 0,3710, RMSE bằng 1,1385 và MAE bằng 0,9692. Giá trị *p* của kiểm định tổng thể được cung cấp bằng 0,1832. KTC 95% bootstrap của hệ số nhóm là [−3,1772; −0,1748].

Kiểm định tổng thể và kiểm định từng hệ số có giả thuyết đích khác nhau. Các chỉ số sai số trên tập huấn luyện chỉ phản ánh mức độ phù hợp trong mẫu.

### 7.4. Đánh giá đa cộng tuyến

Tính hệ số phóng đại phương sai cho từng biến giải thích

$$
\mathrm{VIF}_j=\frac{1}{1-R_j^2},
$$

trong đó $R_j^2$ được xác định từ hồi quy biến giải thích thứ $j$ theo các biến giải thích còn lại.

VIF từ 5 trở lên được sử dụng như ngưỡng rà soát đa cộng tuyến. Khi phát hiện VIF cao, đánh giá cấu trúc tương quan, độ ổn định hệ số và cơ sở lựa chọn biến trước khi thay đổi đặc tả.

Trong mô hình OLS liên nghiên cứu, VIF nằm trong khoảng 1,102–1,131. Các giá trị này cho thấy mức phóng đại phương sai do quan hệ tuyến tính giữa ba biến giải thích tương đối thấp.

### 7.5. Chẩn đoán mô hình

| Nội dung | Phương pháp đánh giá |
|---|---|
| Tuyến tính | Đồ thị phần dư theo giá trị dự báo và từng biến liên tục |
| Phân phối sai số OLS | Đồ thị Q–Q và Shapiro–Wilk trên phần dư |
| Phương sai thay đổi | Đồ thị phần dư và kiểm định Breusch–Pagan |
| Đa cộng tuyến | VIF và hạng ma trận thiết kế |
| Điểm ảnh hưởng | Độ đòn bẩy, khoảng cách Cook và LOSO |
| Hội tụ Tobit | Trạng thái tối ưu hóa, hàm hợp lý và ma trận hiệp phương sai |
| Độ ổn định của KTC | Đối chiếu KTC Wald, HC3 và bootstrap |

Các chẩn đoán phần dư OLS được thực hiện trên tập quan sát chính xác. Đối với Tobit, sử dụng chẩn đoán phù hợp với mô hình kiểm duyệt khi đánh giá phân phối sai số tiềm ẩn.

## 8. Phân tích nội nghiên cứu

### 8.1. So sánh ghép cặp

Với các cặp quan sát được xác định trước, tính hiệu số $D_i=Y_{iA}-Y_{iB}$ và kiểm tra phân phối của hiệu số bằng Shapiro–Wilk.

Kiểm định *t* ghép cặp giả định các hiệu số độc lập giữa các cặp và có phân phối gần chuẩn. Kiểm định Wilcoxon signed-rank được dùng để đánh giá độ nhạy theo thứ hạng, với giả định phân phối hiệu số đối xứng khi diễn giải theo tham số vị trí.

Kích thước hiệu ứng ghép cặp được tính bằng

$$
d_z=\frac{\bar D}{s_D}.
$$

| Phân tích | Số cặp | Chênh lệch trung bình | *p* Shapiro–Wilk | *p* ghép cặp | *p* Wilcoxon | $d_z$ |
|---|---:|---:|---:|---:|---:|---:|
| P02, so sánh theo loài | 18 | 0,0706 | 0,2829 | 9,15 × 10⁻⁷ | 0,000194 | 1,761 |
| P02, so sánh theo nền mẫu | 18 | 0,1806 | 0,8873 | 1,55 × 10⁻⁹ | 7,63 × 10⁻⁶ | 2,750 |
| P10, so sánh theo số tia | 12 | 1,5175 | 0,3366 | 0,004366 | 0,004883 | 1,032 |

### 8.2. Phân tích nhiều nhóm

Đối với P05, sử dụng ANOVA một yếu tố trên bốn nhóm. Giả định gồm tính độc lập giữa các đơn vị, phân phối phần dư gần chuẩn và phương sai tương đối đồng nhất. Phân tích hậu nghiệm sử dụng Welch từng cặp với hiệu chỉnh Holm cho sáu phép so sánh.

Đánh giá độ nhạy của kết quả khi thay đổi giả định về số quan sát độc lập trong mỗi nhóm.

| Kịch bản P05 | Tổng số quan sát | Bậc tự do | *F* | *p* | η² |
|---|---:|---|---:|---:|---:|
| 6 quan sát mỗi nhóm | 24 | (3, 20) | 244,6061 | 6,32 × 10⁻¹⁶ | 0,9735 |
| 3 quan sát mỗi nhóm | 12 | (3, 8) | 122,3030 | 5,06 × 10⁻⁷ | 0,9787 |

Đối với P10, phân tích cấu trúc hai yếu tố có tương tác và sử dụng thời gian làm biến khối. Tập phân tích gồm 24 ô quan sát và 14 bậc tự do phần dư. Báo cáo riêng hiệu ứng chính, tương tác, hiệu ứng khối và η² từng phần. Khi có tương tác, diễn giải hiệu ứng chính trong phạm vi sự phụ thuộc giữa các yếu tố.

### 8.3. Hồi quy nội nghiên cứu

| Mô hình | *N* | Bậc tự do phần dư | R² | R² hiệu chỉnh | RMSE |
|---|---:|---:|---:|---:|---:|
| P02, mô hình gộp | 36 | 30 | 0,9075 | 0,8921 | 0,0434 |
| P10, mô hình biến hóa học | 15 | 11 | 0,8460 | 0,8041 | 0,2850 |
| P10, mô hình biến quá trình | 15 | 11 | 0,8641 | 0,8271 | 0,2677 |

Mô hình P02 gồm 36 quan sát thuộc 18 cụm. Sử dụng sai số chuẩn theo cụm để phản ánh sự phụ thuộc nội cụm, với bậc tự do tham chiếu $G-1=17$. Đối chiếu kết quả với sai số chuẩn HC3.

Hai mô hình P10 được đánh giá riêng theo tập biến giải thích tương ứng. Báo cáo hệ số, sai số chuẩn HC3, VIF, kiểm định Breusch–Pagan, Shapiro–Wilk trên phần dư, độ đòn bẩy cực đại và khoảng cách Cook cực đại.

Các mô hình nội nghiên cứu có mục đích thăm dò. Khả năng khái quát sang nghiên cứu khác cần được đánh giá bằng dữ liệu độc lập.

## 9. Cỡ mẫu và lực kiểm định

### 9.1. Cơ sở xác định cỡ mẫu

Cỡ mẫu phân tích được xác định bởi số nghiên cứu thỏa mãn tiêu chí lựa chọn và mức độ đầy đủ của dữ liệu. Phân tích lực kiểm định sử dụng cỡ mẫu thực tế và kích thước hiệu ứng quan sát để mô tả đặc tính thống kê của thiết kế hiện có.

Các giả định chung gồm mức ý nghĩa hai phía α = 0,05 và lực kiểm định mục tiêu $1-\beta=0,80$.

### 9.2. Lực kiểm định Welch

Với $n_1=9$, $n_2=11$ và chênh lệch trung bình giả định $\Delta$, tham số không trung tâm được xấp xỉ bằng

$$
\lambda_W=\frac{\Delta}{\sqrt{s_1^2/n_1+s_2^2/n_2}}.
$$

Tại kích thước hiệu ứng quan sát, $\lambda_W=3,8423$ và $\nu=14,4580$.

Lực kiểm định hai phía được tính theo phân phối *t* không trung tâm

$$
\pi_W=P(T_{\nu,\lambda_W}<-t_{1-\alpha/2,\nu})+
P(T_{\nu,\lambda_W}>t_{1-\alpha/2,\nu}).
$$

Lực kiểm định Welch xấp xỉ đạt **94,70%** với Cohen’s *d* chưa làm tròn bằng 1,781145.

### 9.3. Lực kiểm định theo phương sai gộp

Với giả định phương sai hai nhóm bằng nhau, tham số không trung tâm được tính theo

$$
\lambda_P=d\sqrt{\frac{n_1n_2}{n_1+n_2}}.
$$

Tại $d=1,781145$, tham số không trung tâm bằng 3,9628 và bậc tự do bằng 18. Lực kiểm định theo phương sai gộp đạt **96,28%**.

| Phương pháp | Bậc tự do | Tham số không trung tâm | Lực tại *d* quan sát | Lực tại *d* = 1,78 |
|---|---:|---:|---:|---:|
| Welch xấp xỉ | 14,458 | 3,8423 | 94,70% | 94,68% |
| Phương sai gộp | 18 | 3,9628 | 96,28% | 96,26% |

Welch là phương pháp tham chiếu chính trong đánh giá lực kiểm định hai nhóm. Kết quả theo phương sai gộp được báo cáo để đối chiếu ảnh hưởng của giả định phương sai.

### 9.4. Kích thước hiệu ứng tối thiểu có thể phát hiện

Kích thước hiệu ứng tối thiểu có thể phát hiện (*minimum detectable effect size*, MDES) được xác định bằng nghiệm dương của phương trình

$$
\pi(d;\alpha,n_1,n_2)=0,80.
$$

Khi quy đổi về đơn vị gốc, sử dụng $\Delta_{\min}=d_{\min}s_p$.

| Phương pháp | MDES chuẩn hóa | MDES trên thang log₁₀ |
|---|---:|---:|
| Welch xấp xỉ | **1,393** | **1,810** |
| Phương sai gộp | 1,332 | 1,729 |

Với phân bổ mẫu 9 và 11 cùng cấu trúc phương sai quan sát, thiết kế đạt lực 80% đối với chênh lệch khoảng 1,810 log₁₀ theo xấp xỉ Welch. Khả năng phát hiện các chênh lệch nhỏ hơn giảm theo kích thước hiệu ứng giả định.

### 9.5. Lực kiểm định Fisher bằng Monte Carlo

Mô phỏng 10.000 bảng tần số độc lập với cỡ mẫu 11 nghiên cứu mỗi nhóm và xác suất đạt ngưỡng lần lượt bằng $10/11$ và $2/11$.

Trong mỗi lần lặp, sinh số nghiên cứu đạt ngưỡng theo hai phân phối nhị thức độc lập, lập bảng 2 × 2 và thực hiện Fisher exact hai phía. Ghi nhận một lần bác bỏ khi *p* < 0,05.

Ước lượng lực kiểm định Monte Carlo được tính bằng

$$
\hat\pi_{MC}=\frac{1}{B}\sum_{b=1}^{B}\mathbf{1}(p_b<0,05).
$$

Sai số chuẩn Monte Carlo được xác định theo

$$
SE_{MC}=\sqrt{\frac{\hat\pi_{MC}(1-\hat\pi_{MC})}{B}}.
$$

| Chỉ tiêu | Kết quả |
|---|---:|
| Số lần mô phỏng | 10.000 |
| Số lần bác bỏ $H_0$ | 9.361 |
| Lực kiểm định Monte Carlo | **93,61%** |
| Sai số chuẩn Monte Carlo | 0,2446 điểm phần trăm |
| KTC 95% Wilson của ước lượng Monte Carlo | [93,11%; 94,07%] |
| Lực kiểm định theo liệt kê toàn bộ bảng khả dĩ | 93,50% |

Phép liệt kê toàn bộ bảng khả dĩ cung cấp giá trị đối chiếu độc lập với sai số mô phỏng. KTC Monte Carlo biểu thị độ bất định do số lần lặp hữu hạn.

### 9.6. Cỡ mẫu và bậc tự do của mô hình Tobit

Mô hình Tobit có $N=16$, ba hệ số dốc, một hệ số chặn và một tham số tỷ lệ σ.

| Đại lượng | Công thức | Giá trị |
|---|---|---:|
| Số nghiên cứu | $N$ | 16 |
| Số quan sát chính xác | $N_u$ | 14 |
| Số quan sát kiểm duyệt | $N_c$ | 2 |
| Số hệ số dốc | $k$ | 3 |
| Tổng số tham số | $k+2$ | 5 |
| Số nghiên cứu trên mỗi hệ số dốc | $N/k$ | 5,33 |
| Bậc tự do theo ma trận thiết kế tuyến tính | $N-k-1$ | 12 |
| Số quan sát trừ tổng số tham số | $N-(k+2)$ | 11 |
| Bậc tự do của kiểm định LR đồng thời ba hệ số dốc | $k$ | 3 |

Hai giá trị 12 và 11 mô tả mức độ hạn chế của thông tin so với số tham số cần ước lượng. Suy luận Wald của Tobit dựa trên xấp xỉ chuẩn tiệm cận. Hai đại lượng này không được sử dụng trực tiếp làm bậc tự do của phân phối *t* cho kiểm định Wald.

Nếu xét riêng kết quả nhị phân trên tập 16 nghiên cứu, có 10 trường hợp đạt ngưỡng và 6 trường hợp dưới ngưỡng. Tỷ số tương ứng là 3,33 trường hợp đạt ngưỡng và 2,00 trường hợp dưới ngưỡng trên mỗi hệ số dốc. Các tỷ số này chỉ mô tả lượng thông tin của một mô hình nhị phân giả định.

### 9.7. Lực kiểm định Wald cục bộ tại N = 16

Với từng hệ số hồi quy, sử dụng sai số chuẩn ước lượng từ mô hình Tobit và xấp xỉ chuẩn cục bộ

$$
\lambda_j=\frac{|\beta_j|}{SE(\hat\beta_j)}.
$$

Lực kiểm định hai phía được tính theo

$$
\pi_j=\Phi(-z_{1-\alpha/2}-\lambda_j)
+1-\Phi(z_{1-\alpha/2}-\lambda_j).
$$

Giá trị tối thiểu của $|\beta_j|$ được xác định tại $\pi_j=0,80$, với sai số chuẩn được giữ cố định theo mô hình tham chiếu.

| Biến | β quan sát | SE | Lực Wald cục bộ | MDES theo trị tuyệt đối của β |
|---|---:|---:|---:|---:|
| `ph` | −0,5553 | 0,6275 | 14,34% | 1,7581 |
| `contact_time_min` | 0,02693 | 0,01886 | 29,76% | 0,05284 |
| `is_solid_offsite` | −1,9984 | 0,6785 | 83,77% | 1,9010 |

Tại cấu trúc sai số chuẩn quan sát, mô hình có độ nhạy hạn chế đối với hệ số pH và thời gian tiếp xúc. KTC của hai hệ số này còn bao phủ các giá trị có ý nghĩa về mặt định lượng.

Lực Wald cục bộ của biến nhóm đạt 83,77%. Với 16 nghiên cứu và hai quan sát kiểm duyệt, độ chính xác của xấp xỉ tiệm cận cần được xem xét cùng kết quả bootstrap và LOSO.

### 9.8. Giới hạn diễn giải lực kiểm định

Các ước lượng lực kiểm định tại hiệu ứng quan sát mang tính hồi cứu và phụ thuộc vào cùng dữ liệu đã dùng để ước lượng hiệu ứng. Vì vậy, khoảng tin cậy và MDES được ưu tiên khi đánh giá độ chính xác và khả năng phát hiện của thiết kế.

Khi xây dựng nghiên cứu tiếp theo, cỡ mẫu cần được xác định từ kích thước hiệu ứng có ý nghĩa chuyên môn, phương sai dự kiến và tỷ lệ kiểm duyệt giả định độc lập với kết quả quan sát hiện tại.

## 10. Bootstrap và đánh giá độ bất định

Sử dụng hạt giống `RANDOM_SEED = 42` cho các thủ tục ngẫu nhiên. Đơn vị lấy mẫu lại trong phân tích liên nghiên cứu là nghiên cứu độc lập.

Đối với so sánh hai nhóm, lấy mẫu lại có hoàn lại trong từng nhóm, duy trì cỡ mẫu ban đầu. Tính lại chênh lệch trung bình, chênh lệch trung vị, Cohen’s *d*, hệ số tương quan nhị phân thứ hạng và các đại lượng nhị phân tương ứng.

Đối với hồi quy, lấy mẫu lại toàn bộ bản ghi của từng nghiên cứu, bao gồm biến kết quả, đồng biến, cận và trạng thái kiểm duyệt. Kiểm tra hạng ma trận thiết kế và trạng thái hội tụ trong từng lần lặp.

| Mô hình | Số lần thử | Số mẫu hợp lệ | Số mẫu bị loại | KTC 95% bootstrap của hệ số nhóm |
|---|---:|---:|---:|---|
| Tobit | 10.003 | 10.000 | 3 | [−3,4415; −0,6117] |
| OLS | 10.000 | 10.000 | 0 | [−3,1772; −0,1748] |

Ba mẫu Tobit bị loại do ma trận thiết kế của phần dữ liệu không bị kiểm duyệt thiếu hạng. Báo cáo tổng số lần thử và nguyên nhân loại để đánh giá mức độ ổn định của thủ tục lấy mẫu lại.

## 11. Phân tích độ nhạy và phương pháp thay thế định trước

### 11.1. Sáu kịch bản cấp nghiên cứu

Thực hiện đầy đủ sáu kịch bản tại Phụ lục A. Trong từng kịch bản, tính lại thống kê mô tả, kiểm định Welch, Mann–Whitney, Cohen’s *d* và hệ số tương quan nhị phân thứ hạng.

Đối chiếu kết quả với phân tích chính theo bốn tiêu chí.

1. Chiều của chênh lệch trung bình.
2. Mức thay đổi của kích thước hiệu ứng.
3. Độ nhất quán giữa phương pháp tham số và phương pháp thứ hạng.
4. Mức độ thay đổi của độ bất định khi thu hẹp tập nghiên cứu.

### 11.2. Phân tích giá trị biên P14 = 3,00

Trong phân tích chính, P14 có giá trị đúng bằng 3,00 log₁₀ và được xếp vào nhóm đạt ngưỡng theo quy tắc $Y\geq3,00$.

Phân tích độ nhạy chuyển riêng P14 sang nhóm dưới ngưỡng nhằm đánh giá ảnh hưởng của quyết định phân loại tại điểm biên. Các nghiên cứu còn lại giữ nguyên trạng thái phân loại.

| Kịch bản | PI đạt | PI dưới ngưỡng | SF đạt | SF dưới ngưỡng | *p* Fisher |
|---|---:|---:|---:|---:|---:|
| Phân loại chính | 10 | 1 | 2 | 9 | 0,001905 |
| P14 được xếp dưới ngưỡng | 9 | 2 | 2 | 9 | 0,008922 |

Cả hai kịch bản sử dụng 22 nghiên cứu. Giá trị *p* tăng khi thay đổi phân loại P14 nhưng vẫn thấp hơn mức ý nghĩa 0,05.

### 11.3. Loại lần lượt từng nghiên cứu — LOSO

Thực hiện 16 vòng LOSO trên tập hồi quy Tobit. Mỗi vòng loại đúng một nghiên cứu, ước lượng lại mô hình trên 15 nghiên cứu còn lại và duy trì đặc tả ba biến giải thích.

Với nghiên cứu thứ $i$, tính mức thay đổi của hệ số nhóm

$$
\Delta\beta_{3,(-i)}=\hat\beta_{3,(-i)}-\hat\beta_{3,\mathrm{full}},
$$

trong đó $\hat\beta_{3,\mathrm{full}}=-1,998420$.

Mức thay đổi tương đối được xác định theo

$$
D_i=\frac{|\hat\beta_{3,(-i)}-\hat\beta_{3,\mathrm{full}}|}{|\hat\beta_{3,\mathrm{full}}|}\times100\%.
$$

Mỗi vòng LOSO ghi nhận các chỉ tiêu sau.

| Chỉ tiêu | Nội dung theo dõi |
|---|---|
| Mã nghiên cứu bị loại | Định danh nghiên cứu tương ứng với từng vòng |
| Số quan sát còn lại | 15 nghiên cứu |
| Số quan sát kiểm duyệt | Một hoặc hai, tùy nghiên cứu bị loại |
| Trạng thái hội tụ | Kết quả tối ưu hóa hàm hợp lý |
| $\hat\beta_{3,(-i)}$ | Hệ số nhóm sau khi loại nghiên cứu thứ $i$ |
| $SE_{(-i)}$ | Sai số chuẩn của hệ số nhóm |
| KTC 95% Wald | Khoảng tin cậy của hệ số nhóm |
| $p_{(-i)}$ | Giá trị *p* của kiểm định Wald hai phía |
| $\Delta\beta_{3,(-i)}$ | Mức thay đổi tuyệt đối theo chiều đại số |
| $D_i$ | Độ lớn thay đổi tương đối so với mô hình đầy đủ |

Tổng hợp kết quả của 16 vòng bằng khoảng biến thiên của hệ số nhóm, trung vị của $D_i$, giá trị $D_i$ lớn nhất, số vòng đổi dấu hệ số và số vòng có khoảng tin cậy 95% chứa 0. Báo cáo riêng các vòng gặp vấn đề hội tụ hoặc suy biến ma trận thiết kế.

Biểu diễn hệ số nhóm và khoảng tin cậy 95% của từng vòng trên biểu đồ rừng (*forest plot*). Đường tham chiếu tại 0 thể hiện giả thuyết không. Đường tham chiếu tại −1,998420 thể hiện ước lượng của mô hình đầy đủ.

Đánh giá ảnh hưởng của từng nghiên cứu dựa trên đồng thời chiều, độ lớn và độ bất định của hệ số. Trường hợp giá trị *p* vượt 0,05 sau khi loại một nghiên cứu cần được xem xét cùng với sự thay đổi của sai số chuẩn và cỡ mẫu.

Bộ kết quả hiện có chưa cung cấp các ước lượng riêng của 16 vòng LOSO. Kết luận về mức độ ảnh hưởng của từng nghiên cứu được dành cho bước tổng hợp kết quả sau khi hoàn thành toàn bộ các vòng phân tích.

## 12. Nguyên tắc diễn giải và báo cáo kết quả

### 12.1. Thứ tự ưu tiên của bằng chứng

Ưu tiên diễn giải chênh lệch trung bình và khoảng tin cậy 95% từ kiểm định Welch ở tầng 1, cùng hệ số nhóm đã hiệu chỉnh từ mô hình Tobit ở tầng 2. Sử dụng kết quả kiểm định Fisher để mô tả sự khác biệt về xác suất đạt ngưỡng 3 log₁₀.

Các kiểm định thứ hạng, phân tích ba nhóm, hồi quy OLS với sai số chuẩn HC3, bootstrap và phân tích độ nhạy cung cấp bằng chứng bổ trợ về mức độ phụ thuộc của kết quả vào giả định phân phối, quy tắc lựa chọn quan sát và phương pháp ước lượng.

Các phân tích trong từng nghiên cứu được diễn giải trong phạm vi thiết kế và điều kiện đo lường của nghiên cứu tương ứng. Số quan sát nội nghiên cứu được báo cáo riêng với số nghiên cứu độc lập.

### 12.2. Đánh giá độ bất định

Báo cáo đồng thời ước lượng điểm, đơn vị đo, khoảng tin cậy 95%, cỡ mẫu thực tế và giá trị *p*. Với các phân tích bootstrap, ghi rõ số lần lấy mẫu hợp lệ, số lần thử và nguyên nhân loại mẫu.

Khi các phương pháp ước lượng khoảng tin cậy cho kết quả khác nhau, trình bày đầy đủ các khoảng tương ứng và giải thích trên cơ sở giả định thống kê. Đặc biệt lưu ý độ bất định của chênh lệch trung vị, tỷ số odds và các hệ số hồi quy trong mẫu nhỏ.

Đối với pH và thời gian tiếp xúc, lực kiểm định Wald cục bộ thấp làm hạn chế khả năng phát hiện các liên hệ có độ lớn tương đương hệ số quan sát. Giá trị *p* trên 0,05 cần được diễn giải cùng khoảng tin cậy và ngưỡng hiệu ứng tối thiểu có thể phát hiện.

### 12.3. Kiểm soát tính nhất quán

Trước khi hoàn thiện báo cáo, đối chiếu các điều kiện sau.

- Tổng số nghiên cứu bằng 20 trong phân tích liên tục chính, 22 trong phân tích nhị phân, 16 trong mô hình Tobit và 14 trong mô hình OLS đối chứng.
- Hai quan sát kiểm duyệt được nhận diện nhất quán giữa dữ liệu đầu vào, mô hình Tobit và các kịch bản sử dụng cận LOD.
- Chiều chênh lệch trung bình ở tầng 1 được quy ước là PI trừ SF. Hệ số `is_solid_offsite` ở tầng 2 biểu thị SF so với PI.
- Các giá trị *p* hậu kiểm được hiệu chỉnh theo Holm trong từng họ so sánh đã xác định.
- Sáu kịch bản tại Phụ lục A, phân tích giá trị biên P14 và 16 vòng LOSO được báo cáo theo đặc tả tương ứng.
- Các bảng, hình và nội dung diễn giải sử dụng cùng phiên bản dữ liệu và mã phân tích.

### 12.4. Sai lệch so với kế hoạch phân tích

Mọi thay đổi về tiêu chí chọn nghiên cứu, định nghĩa biến, quy tắc xử lý kiểm duyệt, đặc tả hồi quy hoặc phương pháp kiểm định phải được ghi nhận trong lịch sử phiên bản. Hồ sơ thay đổi bao gồm lý do, thời điểm, phạm vi ảnh hưởng và kết quả đối chiếu với phương án ban đầu.

Phân biệt các phân tích đã được xác định trước khi xem kết quả với các phân tích bổ sung sau khi quan sát dữ liệu. Thời điểm xác lập kế hoạch được đối chiếu với lịch sử commit và hồ sơ nghiên cứu.

## Phụ lục A. Sáu kịch bản phân tích độ nhạy ở cấp nghiên cứu

### A.1. Đặc tả từng kịch bản

| Mã | Kịch bản | Quy tắc phân tích | PI | SF | Tổng |
|---|---|---|---:|---:|---:|
| A1 | Sử dụng cận LOD | Bổ sung hai quan sát kiểm duyệt bằng giá trị tại cận tương ứng | 11 | 11 | 22 |
| A2 | Loại P04 | Loại P04 khỏi tập sử dụng cận LOD | 10 | 11 | 21 |
| A3 | Giá trị đại diện thay thế | Áp dụng quy tắc lựa chọn giá trị đại diện thay thế `altRep` | 9 | 11 | 20 |
| A4 | Thay thế tại sáu nghiên cứu | Áp dụng quy tắc `alt6` cho sáu nghiên cứu được xác định trong dữ liệu | 9 | 11 | 20 |
| A5 | Đối chứng nước | Giới hạn tập phân tích ở các nghiên cứu thỏa tiêu chí đối chứng nước | 7 | 6 | 13 |
| A6 | Đối chứng nước nghiêm ngặt | Áp dụng tiêu chí đối chứng nước nghiêm ngặt `WaterCtrl_strict` | 7 | 5 | 12 |

PI tương ứng với `Planktonic_or_Insitu`. SF tương ứng với `Solid_Food_Offsite`. Các quy tắc lựa chọn giá trị đại diện và nhận diện loại đối chứng được đối chiếu với [từ điển dữ liệu](../data/DATA_DICTIONARY.md) và mã phân tích của phiên bản nghiên cứu.

### A.2. Kết quả đối chiếu định lượng

| Phân tích | Trung bình PI | Trung bình SF | Chênh lệch | Cohen’s *d* | *p* Welch | *p* Mann–Whitney |
|---|---:|---:|---:|---:|---:|---:|
| Chính | 3,828 | 1,514 | 2,313 | 1,781 | 0,001700 | 0,004938 |
| A1 | 4,041 | 1,514 | 2,526 | 1,921 | 0,000259 | 0,001612 |
| A2 | 3,845 | 1,514 | 2,331 | 1,843 | 0,000640 | 0,002756 |
| A3 | 3,661 | 1,409 | 2,252 | 1,766 | 0,002708 | 0,004938 |
| A4 | 3,683 | 1,523 | 2,161 | 1,568 | 0,004587 | 0,007835 |
| A5 | 3,350 | 1,578 | 1,772 | 1,285 | 0,044382 | 0,051282 |
| A6 | 3,350 | 1,268 | 2,082 | 1,551 | 0,029152 | 0,047980 |

Các giá trị trung bình và chênh lệch được biểu thị bằng log₁₀. Chênh lệch được tính từ số liệu có độ chính xác đầy đủ trước khi làm tròn.

### A.3. Đối chiếu kiểm định thứ hạng

| Phân tích | Mann–Whitney *U* | Hệ số tương quan nhị phân thứ hạng | *p* Levene |
|---|---:|---:|---:|
| Chính | 87 | 0,758 | 0,562626 |
| A1 | 109 | 0,802 | 0,509604 |
| A2 | 98 | 0,782 | 0,680077 |
| A3 | 87 | 0,758 | 0,163676 |
| A4 | 85 | 0,717 | 0,331466 |
| A5 | 35 | 0,667 | 0,576912 |
| A6 | 30 | 0,714 | 0,815604 |

### A.4. Diễn giải kết quả độ nhạy

Chênh lệch trung bình PI trừ SF mang dấu dương trong cả sáu kịch bản, dao động từ 1,772 đến 2,526 log₁₀. Cohen’s *d* dao động từ 1,285 đến 1,921. Hệ số tương quan nhị phân thứ hạng dao động từ 0,667 đến 0,802.

Kịch bản A5 có chênh lệch trung bình và kích thước hiệu ứng thấp nhất. Khi giới hạn phân tích ở 13 nghiên cứu sử dụng đối chứng nước, kiểm định Welch cho *p* = 0,044382 và Mann–Whitney cho *p* = 0,051282. Hai kết quả nằm gần ngưỡng 0,05, phản ánh độ nhạy của suy luận thống kê đối với phương pháp kiểm định trong tập mẫu thu hẹp.

Ở kịch bản A6, chênh lệch trung bình đạt 2,082 log₁₀, với *p* Welch = 0,029152 và *p* Mann–Whitney = 0,047980. Việc thay đổi tiêu chí đối chứng đồng thời làm thay đổi thành phần và quy mô tập nghiên cứu. Do đó, mức thay đổi của ước lượng cần được diễn giải trong bối cảnh lựa chọn mẫu.

Nhìn chung, chiều chênh lệch giữa hai nhóm nhất quán qua sáu kịch bản. Độ lớn của chênh lệch và mức độ bất định phụ thuộc vào quy tắc xử lý quan sát kiểm duyệt, lựa chọn giá trị đại diện và tiêu chí đối chứng.
