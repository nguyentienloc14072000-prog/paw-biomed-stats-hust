# 06. Đánh giá mô hình thống kê và khả năng dự báo ngoài mẫu

**Đề tài:** Phân tích hiệu quả giảm mật độ vi sinh vật của nước hoạt hóa plasma (PAW) trên các nhóm nền thực phẩm và huyền phù vi sinh vật.

**Sinh viên:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537) | **Giảng viên hướng dẫn:** TS. Trần Anh Vũ

## 1. Mục tiêu đánh giá

Mục tiêu nghiên cứu thứ hai (MT2) là ước lượng mối liên hệ giữa nhóm nền xử lý và mức giảm mật độ vi sinh vật sau khi điều chỉnh theo pH và thời gian tiếp xúc. Hồi quy Tobit được sử dụng để khai thác thông tin từ các quan sát chịu ảnh hưởng của giới hạn phát hiện (LOD), trong khi hồi quy tuyến tính bình phương tối thiểu thông thường (OLS) đóng vai trò phân tích đối chiếu.

Đánh giá ngoài mẫu nhằm xác định mức độ mà các mối liên hệ thống kê quan sát được có thể chuyển thành dự báo cho một nghiên cứu chưa tham gia ước lượng mô hình. Phân tích phân loại tại ngưỡng 3 log₁₀ CFU mang tính thăm dò, phục vụ đánh giá khả năng phân biệt và nhận diện rủi ro khi diễn giải kết quả.


## 2. Dữ liệu và thiết kế đánh giá

### 2.1. Đơn vị phân tích

Mỗi nghiên cứu đóng góp một kết quả chính trong phân tích cấp bài nhằm hạn chế hiện tượng lặp giả (*pseudoreplication*). Các điều kiện thực nghiệm thuộc cùng một công bố có thể dùng chung mẫu, đối chứng hoặc thiết bị, do đó không được mặc nhiên xem là các quan sát độc lập.

| Tập phân tích | Số bài | Số bài bị kiểm duyệt phải | Mục đích |
|---|---:|---:|---|
| Tổng hợp cấp bài | 22 | 2 | Mô tả và so sánh tỷ lệ đạt 3-log |
| So sánh liên tục giữa hai nhóm | 20 | 0 | Ước lượng chênh lệch mức giảm quan sát được |
| OLS có đủ biến giải thích | 14 | 0 | Phân tích đối chiếu |
| Tobit MLE có đủ biến giải thích | 16 | 2 | Ước lượng MT2 có xét kiểm duyệt |
| Đánh giá sai số hồi quy chung | 14 | 0 | So sánh OLS và Tobit trên cùng tập kết quả định lượng |
| Phân loại từ xác suất Tobit LOOCV | 16 | 2 | Đánh giá khả năng nhận diện mức giảm ≥ 3-log |

Hai nghiên cứu P15 và P21 có mức giảm được biểu diễn bằng cận dưới lần lượt là 4,00 và 6,00 log₁₀ CFU. Cả hai cận đều vượt ngưỡng 3-log, cho phép xác định nhãn nhị phân dù chưa biết chính xác mức giảm thực tế.

### 2.2. Đặc tả mô hình

Biến phụ thuộc là mức giảm mật độ vi sinh vật, tính bằng log₁₀ CFU. Ba biến giải thích gồm pH, thời gian tiếp xúc tính bằng phút và chỉ báo nhóm nền rắn xử lý ngoài vị trí tạo PAW.

Mô hình tuyến tính tiềm ẩn được biểu diễn như sau.

$$
Y_i^* = \beta_0 + \beta_1\mathrm{pH}_i + \beta_2t_i + \beta_3S_i + \varepsilon_i
$$

Trong đó, $S_i=1$ đối với `Solid_Food_Offsite` và $S_i=0$ đối với `Planktonic_or_Insitu`.

Đối với Tobit, giả định $\varepsilon_i\sim N(0,\sigma^2)$. Quan sát có mức giảm bị kiểm duyệt phải tại $L_i$ đóng góp xác suất $P(Y_i^*\geq L_i)$ vào hàm hợp lý. Cách biểu diễn này bảo toàn thông tin về cận dưới mà không gán mức giảm thực tế bằng chính cận phát hiện.

### 2.3. Kiểm định chéo bỏ từng nghiên cứu

Quy trình kiểm định chéo bỏ từng quan sát (*leave-one-out cross-validation*, LOOCV) lần lượt giữ lại một nghiên cứu để đánh giá và ước lượng lại mô hình trên các nghiên cứu còn lại. Do mỗi hàng tương ứng với một bài báo, mỗi lượt loại trừ cũng là một lượt bỏ từng nghiên cứu (*leave-one-study-out*, LOSO).

Hai cách sử dụng LOSO cần được phân biệt.

- **Phân tích độ nhạy hệ số:** theo dõi sự thay đổi của hệ số hồi quy khi loại từng bài.
- **Đánh giá dự báo:** sử dụng mô hình đã ước lượng lại để dự báo kết quả của bài bị giữ ngoài.

Toàn bộ chỉ số ngoài mẫu được tổng hợp từ các dự báo ngoài từng lượt huấn luyện. LOOCV cung cấp đánh giá nội bộ trên bộ dữ liệu hiện có. Việc xác nhận khả năng khái quát hóa vẫn cần một tập nghiên cứu độc lập.

## 3. Đánh giá hồi quy ngoài mẫu

### 3.1. Chỉ số đánh giá

Sai số căn quân phương (RMSE), sai số tuyệt đối trung bình (MAE) và hệ số xác định ngoài mẫu được tính trên cùng 14 nghiên cứu có kết quả định lượng không bị kiểm duyệt.

$$
\mathrm{RMSE}=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat y_i)^2}
$$

$$
\mathrm{MAE}=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat y_i|
$$

$$
R^2=1-\frac{\sum_{i=1}^{n}(y_i-\hat y_i)^2}{\sum_{i=1}^{n}(y_i-\bar y)^2}
$$

RMSE và MAE có đơn vị log₁₀ CFU. Giá trị càng thấp cho thấy sai số dự báo càng nhỏ. Đối với $R^2$ ngoài mẫu, giá trị âm cho biết tổng bình phương sai số dự báo vượt tổng bình phương độ lệch của các quan sát quanh trung bình chung của tập đánh giá.

### 3.2. So sánh kết quả trong mẫu và ngoài mẫu


| Mô hình | Tập ước lượng | Phương thức đánh giá | RMSE (KTC 95%) | MAE (KTC 95%) | R² (KTC 95%) |
|---|---:|---|---:|---:|---:|
| OLS | 14 | Trong mẫu | 1,138 | 0,969 | 0,371 |
| OLS | 14 | LOOCV | 1,596 [1,114; 2,038] | 1,387 [0,989; 1,827] | −0,236 [−1,697; 0,336] |
| Tobit MLE | 16 | Trong mẫu | 1,209 | 1,050 | 0,291 |
| Tobit MLE | 16 | LOOCV | 1,741 [1,104; 2,319] | 1,466 [1,021; 1,997] | −0,472 [−2,891; 0,416] |

*Ghi chú.* RMSE và MAE có đơn vị log₁₀ CFU. KTC 95% của các chỉ số LOOCV được ước lượng bằng bootstrap ghép cặp 10.000 lần (`seed = 42`) trên 14 cặp quan sát–dự báo ngoài mẫu. Cả hai mô hình được đánh giá trên cùng 14 nghiên cứu có giá trị đáp ứng không bị kiểm duyệt. Tobit sử dụng thêm hai nghiên cứu bị kiểm duyệt phải trong quá trình ước lượng. R² của Tobit trong bảng được tính từ sai số dự báo trên thang đo liên tục, khác với pseudo-R² dựa trên hàm hợp lý.

Cả hai mô hình đều suy giảm hiệu năng khi chuyển từ đánh giá trong mẫu sang LOOCV. OLS có RMSE ngoài mẫu thấp hơn Tobit khoảng 0,145 log₁₀ CFU. Tuy nhiên, mức chênh lệch này chưa đủ để kết luận OLS có khả năng khái quát hóa tốt hơn Tobit, do cỡ mẫu đánh giá chỉ gồm 14 nghiên cứu và chưa có khoảng tin cậy cho chênh lệch sai số giữa hai mô hình.

R² ngoài mẫu của OLS và Tobit lần lượt bằng −0,236 và −0,472. Theo định nghĩa R² sử dụng trung bình quan sát của tập đánh giá làm mốc, tổng bình phương sai số dự báo tương ứng cao hơn 23,6% và 47,2% so với tổng bình phương độ lệch quanh trung bình. Kết quả cho thấy hạn chế đáng kể khi dự báo mức giảm vi sinh của một nghiên cứu mới.

#### 3.2.1. Vai trò của P26 và P11

Hai nghiên cứu cần được xem xét riêng khi diễn giải sai số ngoài mẫu.

| Nghiên cứu | Mức giảm ghi nhận (log₁₀ CFU) | Ý nghĩa đối với đánh giá mô hình |
|---|---:|---|
| P26 | 3,22 | Thuộc nhóm huyền phù, có kết quả tương đối gần ngưỡng 3-log. Việc loại nghiên cứu này khỏi tập huấn luyện giúp khảo sát độ nhạy của dự báo đối với sự không đồng nhất giữa các nghiên cứu cùng nhóm nền. |
| P11 | 0,80 | Có mức giảm thấp hơn rõ rệt so với phần lớn nghiên cứu thuộc nhóm huyền phù. Mô hình vẫn dự báo đạt ngưỡng ở cả hai điểm cắt xác suất 0,50 và 0,70. |

P11 cho thấy biến phân nhóm nền chưa giải thích đầy đủ sự khác biệt về hiệu quả xử lý giữa các nghiên cứu. P26 minh họa sự khác biệt giữa dự báo giá trị liên tục và dự báo khả năng đạt một ngưỡng cụ thể. Một nghiên cứu có thể được phân loại đúng nhưng vẫn có sai số dự báo liên tục đáng kể.

Định lượng trực tiếp phần dư và đóng góp bình phương sai số LOOCV (`models.tobit.loocv_error_contributions` và `models.ols.loocv_error_contributions` trên $N = 14$ quan sát không kiểm duyệt) cho thấy P11 và P26 giải thích phần lớn tổng sai số dự báo ngoài mẫu:

| Mô hình (LOOCV $N = 14$) | Tổng SSE | P11 (obs = 0,80; pred; phần dư) | Đóng góp SSE của P11 | P26 (obs = 3,22; pred; phần dư) | Đóng góp SSE của P26 | Tổng hợp P11 + P26 |
|---|---:|---|---:|---|---:|---:|
| Tobit MLE | 42,452 | pred = 4,098; phần dư = −3,298 | 10,880 (**25,63%**) | pred = 6,979; phần dư = −3,759 | 14,134 (**33,29%**) | 25,014 / 42,452 (**58,92%**) |
| OLS HC3 | 35,663 | pred = 3,942; phần dư = −3,142 | 9,870 (**27,68%**) | pred = 5,855; phần dư = −2,635 | 6,942 (**19,46%**) | 16,812 / 35,663 (**47,14%**) |

Như vậy, chỉ riêng P11 và P26 đã chiếm **58,9% tổng bình phương sai số dự báo Tobit** (và **47,1% đối với OLS**). Giá trị `leverage` ($h_{ii}$) và Cook’s distance chưa được báo cáo tách riêng trong bộ kết quả tổng hợp.

### 3.3. Phân biệt giá trị suy luận và giá trị dự báo

Mục tiêu MT2 sử dụng mô hình đa biến để ước lượng mối liên hệ giữa nhóm nền và mức giảm vi sinh sau khi điều chỉnh pH và thời gian tiếp xúc.

| Mô hình | Hệ số `is_solid_offsite` | KTC 95% | Giá trị p | KTC 95% bootstrap |
|---|---:|---:|---:|---:|
| OLS, sai số chuẩn HC3 | −1,720 | [−3,353; −0,088] | 0,0407 | [−3,177; −0,175] |
| Tobit MLE, Wald | −1,998 | [−3,328; −0,668] | 0,0032 | [−3,441; −0,612] |

Sau khi điều chỉnh các biến đồng hành, nhóm thực phẩm rắn xử lý bằng PAW tạo ngoài mẫu có mức giảm vi sinh tiềm ẩn thấp hơn khoảng 2,00 log₁₀ CFU so với nhóm huyền phù hoặc xử lý tại chỗ theo mô hình Tobit.

Hai phương pháp ước lượng cho kết quả cùng chiều. Khoảng tin cậy bootstrap của hệ số nhóm nền đều nằm dưới 0. Mỗi mô hình đạt 10.000 lần bootstrap hợp lệ. Đối với Tobit, 3 trong 10.003 lần lấy mẫu bị loại do ma trận thiết kế của phần dữ liệu không kiểm duyệt thiếu hạng.

Các hệ số pH và thời gian tiếp xúc còn có độ bất định lớn.

| Biến | β Tobit | SE | KTC 95% Wald | Giá trị p |
|---|---:|---:|---:|---:|
| pH | −0,555 | 0,628 | [−1,785; 0,675] | 0,3762 |
| Thời gian tiếp xúc (phút) | 0,0269 | 0,0189 | [−0,0100; 0,0639] | 0,1534 |

Với 16 nghiên cứu và ba hệ số góc, mô hình chỉ có khoảng 5,33 nghiên cứu cho mỗi biến giải thích. Dữ liệu chưa đủ mạnh để loại trừ những mối liên hệ có ý nghĩa thực tiễn của pH và thời gian tiếp xúc.

Ý nghĩa thống kê của hệ số nhóm nền phản ánh bằng chứng về một mối liên hệ có điều kiện trong tập nghiên cứu hiện có. R² LOOCV âm phản ánh khả năng dự báo hạn chế đối với các nghiên cứu chưa tham gia ước lượng. Hai kết quả này có thể đồng thời xuất hiện khi sự khác biệt giữa nhóm tương đối rõ nhưng biến thiên trong từng nhóm còn lớn.

## 4. Đánh giá khả năng phân loại ngưỡng 3-log

### 4.1. Định nghĩa biến đích và xác suất dự báo

Ngưỡng đánh giá được quy ước là mức giảm ít nhất 3,0 log₁₀ CFU so với đối chứng tương ứng.

$$
Y_i = \mathbb{1}(R_i \geq 3{,}0)
$$

Trong đó, $R_i$ là mức giảm vi sinh của nghiên cứu thứ $i$. Nhãn dương tính biểu thị nghiên cứu đạt ngưỡng quy ước.

Với mô hình Tobit giả định sai số chuẩn, xác suất đạt ngưỡng được suy ra từ phân phối của biến đáp ứng tiềm ẩn trong từng vòng LOOCV.

$$
\widehat{p}_i = 1-\Phi\left(\frac{3{,}0-\mathbf{x}_i^\top\widehat{\boldsymbol{\beta}}_{-i}}{\widehat{\sigma}_{-i}}\right)
$$

Các tham số có chỉ số $-i$ được ước lượng sau khi loại nghiên cứu thứ $i$. Hàm $\Phi$ là hàm phân phối tích lũy chuẩn tắc.

Tập đánh giá nhị phân gồm 16 nghiên cứu, trong đó 10 nghiên cứu đạt ngưỡng và 6 nghiên cứu dưới ngưỡng. Hai quan sát kiểm duyệt phải được giữ lại vì cận dưới đã đủ để xác định nhãn đạt 3-log.

Ngưỡng 3-log là tiêu chí phân tích được lựa chọn trong nghiên cứu. Việc áp dụng một tiêu chí an toàn cho sản phẩm cụ thể còn phụ thuộc vào loại thực phẩm, vi sinh vật đích, mức nhiễm ban đầu và yêu cầu kiểm nghiệm tương ứng.

### 4.2. Khả năng phân biệt và độ chính xác của xác suất

| Chỉ số | Kết quả LOOCV | Diễn giải |
|---|---:|---|
| AUROC | 0,733 | Khả năng xếp hạng nghiên cứu đạt ngưỡng cao hơn nghiên cứu dưới ngưỡng. |
| KTC 95% bootstrap của AUROC | [0,417; 1,000] | Khoảng bất định rộng, bao gồm mức phân biệt ngẫu nhiên 0,50. |
| AUPRC, tích phân hình thang | 0,781 (KTC 95%: [0,547; 1,000]) | Diện tích dưới đường cong precision–recall theo quy tắc hình thang. |
| Average Precision (AP) | 0,803 (KTC 95%: [0,622; 1,000]) | Trung bình có trọng số của precision theo mức tăng recall. |
| Tỷ lệ dương tính quan sát | 0,625 | Mốc tham chiếu khi diễn giải đường cong precision–recall. |
| Brier score của Tobit | 0,2003 (KTC 95%: [0,0825; 0,3389]) | Sai số bình phương trung bình của xác suất dự báo. |
| Brier LOO theo tỷ lệ chung | 0,2667 (KTC 95%: [0,1956; 0,3378]) | Mô hình tham chiếu chỉ sử dụng tỷ lệ đạt ngưỡng trong tập huấn luyện. |
| Brier LOO theo nhóm nền | 0,1918 (KTC 95%: [0,0574; 0,3568]) | Mô hình tham chiếu sử dụng tỷ lệ đạt trong nhóm nền tương ứng của tập huấn luyện. |

AUROC đạt 0,733, song KTC 95% từ 0,417 đến 1,000 cho thấy độ chính xác của ước lượng còn thấp. Các KTC 95% của AUROC, AUPRC ([0,547; 1,000]) và AP ([0,622; 1,000]) được xây dựng bằng bootstrap phân tầng theo nhãn (10.000 lần lặp, `seed = 42`) trên các dự báo ngoài mẫu đã cố định tại $N = 16$. Phương pháp này phản ánh biến thiên có điều kiện theo các mô hình đã khớp và chưa bao quát toàn bộ bất định phát sinh khi ước lượng lại mô hình trong từng mẫu bootstrap.

Geroldinger và cộng sự (2023) chỉ ra rằng LOOCV có thể tạo ra sai lệch khác nhau giữa các thước đo hiệu năng dự báo, đặc biệt trong những tập dữ liệu nhỏ. Do đó, AUROC, AUPRC và AP trong nghiên cứu này được xem là các kết quả thăm dò.

Brier score được tính theo công thức

$$
\mathrm{BS}=\frac{1}{n}\sum_{i=1}^{n}(\widehat p_i-Y_i)^2.
$$

Tobit giảm Brier score khoảng 0,0664 so với mô hình chỉ sử dụng tỷ lệ chung. Tuy nhiên, Brier score của Tobit cao hơn khoảng 0,0084 so với mô hình chỉ sử dụng nhóm nền. Ở điểm cắt 0,50, hai phương pháp còn cho cùng kết quả phân loại trên toàn bộ 16 nghiên cứu.

Như vậy, dữ liệu hiện có chưa chứng minh được giá trị dự báo tăng thêm của pH và thời gian tiếp xúc so với thông tin nhóm nền đơn thuần.

## 5. Đánh giá hiệu chuẩn xác suất

### 5.1. Hiệu chuẩn tổng thể

| Đại lượng | Ước lượng | SE | KTC 95% |
|---|---:|---:|---:|
| Xác suất dự báo trung bình | 51,15% | — | — |
| Tỷ lệ đạt quan sát | 62,50% | — | — |
| Chênh lệch dự báo − quan sát | −11,35 điểm phần trăm | — | — |
| Hệ số chặn hiệu chuẩn | 0,610 | 0,596 | [−0,558; 1,777] |
| Hệ số góc hiệu chuẩn | 0,593 | 0,396 | [−0,183; 1,368] |

Hồi quy hiệu chuẩn logistic được biểu diễn bằng

$$
\operatorname{logit}\{P(Y_i=1)\}=a+b\operatorname{logit}(\widehat p_i).
$$

Trong điều kiện hiệu chuẩn lý tưởng, $a=0$ và $b=1$.

Xác suất dự báo trung bình thấp hơn tỷ lệ quan sát 11,35 điểm phần trăm. Hệ số góc 0,593 gợi ý các xác suất dự báo có thể phân tán quá mức. Tuy nhiên, KTC 95% của hệ số góc bao gồm cả 0 và 1. KTC 95% của hệ số chặn cũng bao gồm 0.

Cỡ mẫu hiện tại chưa cho phép xác định chắc chắn mức độ sai lệch hiệu chuẩn hoặc xây dựng một phương trình hiệu chỉnh ổn định. Hệ số chặn được báo cáo thuộc mô hình ước lượng đồng thời cả hệ số chặn và hệ số góc.

### 5.2. Hiệu chuẩn theo khoảng xác suất

| Khoảng xác suất dự báo | n | Số đạt | Xác suất dự báo trung bình | Tỷ lệ đạt quan sát | KTC 95% Wilson của tỷ lệ quan sát |
|---|---:|---:|---:|---:|---:|
| [0,00; 0,25) | 5 | 2 | 13,84% | 40,00% | [11,76%; 76,93%] |
| [0,25; 0,50) | 2 | 0 | 35,26% | 0,00% | [0,00%; 65,76%] |
| [0,50; 0,75) | 4 | 4 | 63,21% | 100,00% | [51,01%; 100,00%] |
| [0,75; 1,00] | 5 | 4 | 85,18% | 80,00% | [37,55%; 96,38%] |

Mỗi khoảng chỉ gồm 2–5 nghiên cứu. Tỷ lệ quan sát bằng 0% hoặc 100% trong một khoảng vì vậy vẫn đi kèm độ bất định lớn. Chẳng hạn, với 4/4 nghiên cứu đạt ngưỡng, cận dưới Wilson 95% chỉ đạt 51,01%.

Các khoảng Wilson mô tả bất định của tỷ lệ quan sát trong từng nhóm xác suất. Chúng chưa phản ánh đầy đủ sự phụ thuộc giữa các dự báo LOOCV có tập huấn luyện chồng lấn.

### 5.3. Phân tích độ nhạy đối với P14

P14 báo cáo mức giảm xấp xỉ 3,00 log₁₀ CFU với đối chứng PBS. Đây là quan sát nằm ngay tại ranh giới phân loại. Phân tích chính sử dụng quy ước ≥ 3,0 log₁₀ CFU. Phân tích độ nhạy chuyển nhãn P14 sang dưới ngưỡng, giữ nguyên các xác suất LOOCV đã tính.

| Chỉ số | Phân tích chính | P14 được mã hóa dưới ngưỡng |
|---|---:|---:|
| Số nghiên cứu | 16 | 16 |
| Số nghiên cứu đạt | 10 | 9 |
| Tỷ lệ đạt | 62,50% | 56,25% |
| AUROC | 0,7333 | 0,6508 |
| Brier score | 0,2003 | 0,2379 |

Việc thay đổi nhãn của một nghiên cứu làm AUROC giảm khoảng 0,0825 và Brier score tăng khoảng 0,0376. Kết quả cho thấy đánh giá phân loại phụ thuộc đáng kể vào độ chính xác của số liệu tại ngưỡng.

Ở tập so sánh nhị phân đầy đủ gồm 22 nghiên cứu, việc thay đổi nhãn P14 làm giá trị p của kiểm định Fisher tăng từ 0,0019 lên 0,0089. Bằng chứng về khác biệt giữa hai nhóm vẫn được duy trì trong phân tích này, trong khi hiệu năng phân loại ngoài mẫu suy giảm rõ rệt.

### 5.4. Phân tích độ nhạy loại trừ nghiên cứu nấm P26 (`p26_bacteria_only_sensitivity`)

Để kiểm tra xem việc bao gồm `P26` (bào tử nấm *Aspergillus flavus*, 3,22 log₁₀) trong tập `Planktonic_or_Insitu` có làm sai lệch kết luận đối với trọng tâm vi khuẩn hay không, phân tích độ nhạy loại bỏ `P26` và chỉ giữ các nghiên cứu vi khuẩn cho kết quả đồng nhất về chiều hướng và ý nghĩa thống kê: trên tập không kiểm duyệt ($n = 19$), chênh lệch trung bình Welch tăng từ 2,313 lên 2,389 log₁₀ ($p = 0{,}0033$); kiểm định chính xác Fisher trên $n = 21$ giữ nguyên $p = 0{,}0019$; và hồi quy Tobit đa biến ($n = 15$) cho hệ số `is_solid_offsite` $\beta = -2{,}084$ ($\mathrm{SE} = 0{,}618$, $p = 0{,}00075$), thậm chí đậm hơn nhẹ so với mức −1,998 trên toàn bộ 16 nghiên cứu.

## 6. Đánh giá sai số phân loại và rủi ro an toàn sinh học

### 6.1. Ma trận nhầm lẫn tại hai điểm cắt xác suất

Quy ước dự báo dương tính khi $\widehat p_i\geq c$, với $c$ là điểm cắt xác suất. Dương tính thực tế tương ứng với mức giảm vi sinh đạt ít nhất 3-log.

| Điểm cắt | TP | FP | TN | FN | Độ nhạy (KTC 95% Wilson) | Độ đặc hiệu (KTC 95% Wilson) | PPV (KTC 95% Wilson) | NPV (KTC 95% Wilson) | F1 (KTC 95% bootstrap) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,50 | 8 | 1 | 5 | 2 | 80,00% [49,0%; 94,3%] | 83,33% [43,6%; 97,0%] | 88,89% [56,5%; 98,0%] | 71,43% [35,9%; 91,8%] | 0,842 [0,632; 1,000] |
| 0,70 | 5 | 1 | 5 | 5 | 50,00% [23,7%; 76,3%] | 83,33% [43,6%; 97,0%] | 83,33% [43,6%; 97,0%] | 50,00% [23,7%; 76,3%] | 0,625 [0,308; 0,857] |

*Ghi chú.* TP là dương tính thật, FP là dương tính giả, TN là âm tính thật, FN là âm tính giả, PPV là giá trị dự báo dương và NPV là giá trị dự báo âm. KTC 95% của F1 sử dụng bootstrap phân tầng theo nhãn (10.000 lần lặp, `seed = 42`) trên các xác suất ngoài mẫu cố định (có điều kiện theo mô hình đã khớp).

| Điểm cắt | Dương tính giả (FP) | Âm tính giả (FN) |
|---|---|---|
| 0,50 | P11 | P28, P30 |
| 0,70 | P11 | P05, P08, P10, P28, P30 |

Tăng điểm cắt từ 0,50 lên 0,70 làm độ nhạy giảm 30 điểm phần trăm và tăng số âm tính giả từ 2 lên 5. Dương tính giả P11 vẫn tồn tại. Trong tập dữ liệu này, điểm cắt cao hơn chưa cải thiện khả năng loại trừ các trường hợp dưới ngưỡng.

### 6.2. Hệ quả của dương tính giả và âm tính giả

**Dương tính giả — P11.** Mức giảm quan sát chỉ đạt 0,80 log₁₀ CFU, thấp hơn tiêu chí 3-log tới 2,20 log₁₀ CFU. Nếu sử dụng kết quả dự báo làm căn cứ duy nhất để phê duyệt xuất lô, sai số cùng loại có thể dẫn đến chấp nhận thực phẩm chưa đạt yêu cầu kiểm soát vi sinh. Hệ quả tiềm tàng là nguy cơ bỏ lọt các tác nhân gây bệnh như *Salmonella* spp., *Escherichia coli* gây bệnh hoặc *Staphylococcus aureus*.

Danh sách tác nhân trên minh họa hậu quả an toàn thực phẩm có thể xảy ra. Việc xác định tác nhân cụ thể của P11 phải căn cứ vào tài liệu gốc. Dữ liệu tổng hợp hiện tại cũng chưa cho phép ước lượng xác suất mắc bệnh hoặc nguy cơ tồn dư tuyệt đối của từng tác nhân.

**Âm tính giả — P28 và P30.** Hai nghiên cứu ghi nhận mức giảm lần lượt là 3,13 và 3,46 log₁₀ CFU nhưng đều bị dự báo dưới ngưỡng tại cả hai điểm cắt. Trong nghiên cứu phát triển công nghệ, sai số này có thể dẫn đến loại bỏ sớm những phương án có triển vọng, tăng nhu cầu kiểm tra bổ sung hoặc đánh giá thấp hiệu quả trên một số nền thực phẩm.

Chi phí của hai loại sai số có tính bất đối xứng. Dương tính giả đặc biệt đáng quan ngại nếu kết quả mô hình được sử dụng trong quyết định liên quan trực tiếp đến sức khỏe người tiêu dùng. Nghiên cứu chưa có dữ liệu để quy đổi các sai số này thành chi phí kinh tế hoặc gánh nặng bệnh tật.

### 6.3. Sai số phân loại theo nhóm nền

| Điểm cắt | Nhóm nền | n | TP | FP | TN | FN | Độ nhạy (KTC 95% Wilson) | Độ đặc hiệu (KTC 95% Wilson) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0,50 | Huyền phù hoặc xử lý tại chỗ | 9 | 8 | 1 | 0 | 0 | 100,00% [67,6%; 100,0%] | 0,00% [0,0%; 79,3%] |
| 0,50 | Thực phẩm rắn, PAW tạo ngoài mẫu | 7 | 0 | 0 | 5 | 2 | 0,00% [0,0%; 65,8%] | 100,00% [56,6%; 100,0%] |
| 0,70 | Huyền phù hoặc xử lý tại chỗ | 9 | 5 | 1 | 0 | 3 | 62,50% [30,6%; 86,3%] | 0,00% [0,0%; 79,3%] |
| 0,70 | Thực phẩm rắn, PAW tạo ngoài mẫu | 7 | 0 | 0 | 5 | 2 | 0,00% [0,0%; 65,8%] | 100,00% [56,6%; 100,0%] |

Tại điểm cắt 0,50, mô hình dự báo toàn bộ chín nghiên cứu thuộc nhóm huyền phù hoặc xử lý tại chỗ là đạt ngưỡng và toàn bộ bảy nghiên cứu thuộc nhóm thực phẩm rắn là dưới ngưỡng.

Trên nền thực phẩm rắn, cả hai điểm cắt đều cho TP = 0 và FN = 2. Độ nhạy bằng 0% được tính từ hai trường hợp thực sự đạt ngưỡng. PPV tại nhóm này không xác định vì không có dự báo dương tính.

Kết quả chung 80% độ nhạy tại điểm cắt 0,50 che khuất sự khác biệt lớn giữa hai nhóm. Cỡ mẫu phân nhóm nhỏ khiến các tỷ lệ này chưa ổn định, nhưng dạng sai số quan sát được đủ để hạn chế phạm vi sử dụng mô hình.

## 7. Kết luận đánh giá mô hình

| Mục đích sử dụng | Kết luận |
|---|---|
| Ước lượng mối liên hệ đã điều chỉnh trong MT2 | Có thể sử dụng với diễn giải thận trọng về nhiễu còn sót, dữ liệu thiếu và kiểm duyệt. |
| Dự báo mức giảm vi sinh của nghiên cứu mới | Khả năng khái quát hóa còn hạn chế, với R² LOOCV âm ở cả hai mô hình. |
| Phân loại khả năng đạt 3-log | Có giá trị thăm dò, độ bất định lớn và chưa chứng minh lợi ích tăng thêm so với mô hình chỉ dùng nhóm nền. |
| Hỗ trợ xây dựng giả thuyết nghiên cứu | Có thể sử dụng trong phạm vi các nhóm nền và điều kiện có dữ liệu đại diện. |
| Phê duyệt xuất lô thực phẩm | Không đủ cơ sở sử dụng. Quyết định phải dựa trên kiểm nghiệm vi sinh trực tiếp và quy trình đánh giá an toàn phù hợp. |

Mô hình Tobit đáp ứng mục tiêu suy luận điều chỉnh nhiễu của MT2 trong giới hạn dữ liệu hiện có. Việc chuyển mô hình này thành một công cụ quyết định an toàn thực phẩm đòi hỏi dữ liệu kiểm định độc lập, đánh giá hiệu chuẩn trên quần thể đích và xác định trước mức rủi ro chấp nhận được.

## 8. Tài liệu tham khảo phương pháp

1. Geroldinger A. và cộng sự (2023). Nghiên cứu mô phỏng về sai lệch của các thước đo hiệu năng dự báo khi sử dụng leave-one-out cross-validation. *Diagnostic and Prognostic Research*. DOI: [10.1186/s41512-023-00146-0](https://doi.org/10.1186/s41512-023-00146-0).
2. Newcombe R. G. (1998). Interval estimation for the difference between independent proportions: comparison of eleven methods. *Statistics in Medicine*, 17(8), 873–890. DOI: `10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I`.
3. Sterne J. A. C. và cộng sự (2009). Multiple imputation for missing data in epidemiological and clinical research: potential and pitfalls. *BMJ*, 338, b2393. DOI: [10.1136/bmj.b2393](https://doi.org/10.1136/bmj.b2393).
