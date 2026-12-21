# 02. Kiểm toán dữ liệu

**Đề tài:** Đánh giá hiệu quả bất hoạt vi khuẩn gây bệnh của nước hoạt hóa plasma trong an toàn thực phẩm từ dữ liệu nghiên cứu thứ cấp.

**Sinh viên thực hiện:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537)

**Giảng viên hướng dẫn:** TS. Trần Anh Vũ

## 1. Mục đích và phạm vi kiểm toán

Kiểm toán nhằm đánh giá nguồn gốc, khả năng truy xuất, tính đầy đủ và tính nhất quán của bộ dữ liệu PAW trước khi thực hiện phân tích thống kê. Các nội dung trọng tâm gồm cấu trúc dữ liệu phân cấp, cơ chế khuyết dữ liệu, kiểm duyệt kết cục, ngoại lai và sai lệch phát sinh trong quá trình trích xuất từ tài liệu gốc.

Các số liệu dưới đây được tổng hợp từ kết quả kiểm toán Python được cung cấp. Những nội dung cần đối chiếu với toàn văn hoặc hồ sơ cấp phép được ghi nhận theo mức độ bằng chứng hiện có.

## 2. Danh mục dữ liệu

### 2.1. Các tệp dữ liệu nguồn

| Tệp | Kích thước | Đơn vị quan sát | Vai trò |
|---|---:|---|---|
| `paw_master_dataset.csv` | 120 × 43 | Điều kiện thực nghiệm | Lưu kết quả vi sinh, đối chứng, đặc điểm nền mẫu, thông số thiết bị và đặc tính hóa lý của PAW |
| `paw_study_level.csv` | 22 × 14 | Nghiên cứu | Lưu kết quả đại diện, biến phân nhóm, trạng thái kiểm duyệt và các biến phục vụ suy luận thống kê |
| `papers_catalog.csv` | 40 × 26 | Tài liệu khoa học | Quản lý danh mục tài liệu và hỗ trợ truy xuất nguồn bằng chứng |
| `data/raw/raw_metadata.json` | JSON | Siêu dữ liệu | Lưu thông tin về nguồn gốc và quá trình thu thập dữ liệu thô |

Danh mục gồm 40 tài liệu. Tập phân tích cấp nghiên cứu gồm 22 quan sát đại diện. Việc xác định lý do lựa chọn hoặc loại từng tài liệu cần dựa trên hồ sơ sàng lọc tương ứng.

### 2.2. Cấu trúc phân cấp và điều kiện hợp lệ

| Chỉ tiêu | Số lượng |
|---|---:|
| Tổng số điều kiện thực nghiệm | 120 |
| Điều kiện đủ tiêu chí phân tích liên nghiên cứu | 117 |
| Điều kiện bị loại khỏi phân tích liên nghiên cứu | 3 |
| Nghiên cứu có kết quả đại diện | 22 |
| Nhóm `Planktonic_or_Insitu` | 11 |
| Nhóm `Solid_Food_Offsite` | 11 |

Ba điều kiện bị loại khỏi phân tích liên nghiên cứu gồm `P01_D1_M80`, `P01_D1_25C` và `P26_STORED_1H`. Các điều kiện này vẫn thuộc tập dữ liệu gốc 120 dòng. Kết quả kiểm toán được cung cấp chưa nêu lý do loại riêng cho từng mã.

Các điều kiện thuộc cùng một nghiên cứu có thể chia sẻ thiết kế, đối chứng và nguồn sai số. Phân tích liên nghiên cứu sử dụng một kết quả đại diện cho mỗi công trình để hạn chế giả lặp.

## 3. Nguồn gốc và cấp phép dữ liệu

### 3.1. Nguồn gốc

Bộ dữ liệu được tổng hợp thứ cấp từ các công trình khoa học về PAW, với OpenAlex là nguồn tra cứu thư mục theo thông tin của đề tài. Các tài liệu truy cập mở (*Open Access*) được sử dụng để hỗ trợ trích xuất và đối chiếu kết quả thực nghiệm.

Chuỗi truy xuất bằng chứng gồm danh mục tài liệu, dữ liệu cấp điều kiện và dữ liệu đại diện cấp nghiên cứu. Mã `study_id` là định danh liên kết nội bộ phục vụ kiểm tra nguồn gốc của từng quan sát.

### 3.2. Phạm vi cấp phép

| Thành phần | Thông tin và giới hạn xác nhận |
|---|---|
| OpenAlex | Nguồn tra cứu thông tin thư mục và tình trạng truy cập mở của công trình |
| Bài báo truy cập mở | Tình trạng Open Access cho biết khả năng tiếp cận tài liệu. Quyền tái sử dụng phụ thuộc vào giấy phép của từng công trình |
| CC BY | Cho phép tái sử dụng và chuyển thể trong phạm vi giấy phép, kèm nghĩa vụ ghi công, dẫn giấy phép và nêu thay đổi khi có |
| Bộ dữ liệu tổng hợp | Cần phân biệt quyền đối với tài liệu gốc, dữ liệu trích xuất và cấu trúc tổng hợp do nhóm nghiên cứu xây dựng |

Thông tin kiểm toán hiện có chưa đủ để xác nhận toàn bộ 40 tài liệu cùng sử dụng giấy phép CC BY, phiên bản giấy phép tương ứng hoặc giấy phép phát hành riêng của bộ dữ liệu tổng hợp.

## 4. Đánh giá theo nguyên tắc FAIR

| Trụ cột | Bằng chứng hiện có | Giới hạn | Đánh giá |
|---|---|---|---|
| **F – Findable** (Có thể tìm thấy) | Có danh mục 40 tài liệu, mã nghiên cứu và tệp siêu dữ liệu nguồn | Chưa có bằng chứng về DOI riêng cho bộ dữ liệu tổng hợp, đăng ký kho lưu trữ hoặc mức độ đầy đủ của định danh bền vững cho từng tài liệu | Đạt một phần |
| **A – Accessible** (Có thể truy cập) | Dữ liệu được tổ chức dưới dạng CSV và JSON. Nguồn tài liệu có thông tin truy cập mở | Chưa xác nhận địa chỉ truy cập công khai, chính sách lưu trữ dài hạn và khả năng truy cập toàn văn của từng tài liệu | Đạt một phần |
| **I – Interoperable** (Có thể liên thông) | Tên biến có cấu trúc, nhiều biến thể hiện đơn vị đo, có mã liên kết và biến phân loại thống nhất | Chưa có bằng chứng về lược đồ dữ liệu có thể kiểm tra tự động, từ điển biến đầy đủ hoặc ánh xạ tới hệ thuật ngữ chuẩn | Đạt một phần |
| **R – Reusable** (Có thể tái sử dụng) | Có nguồn thư mục, thông tin chọn kết quả đại diện, cờ kiểm duyệt, mã băm và cấu hình phân tích | Giấy phép từng nguồn cần được xác nhận. Dữ liệu khuyết, sai khác đối chứng và một số lỗi báo cáo gốc hạn chế khả năng tái sử dụng | Đạt một phần |

**Kết luận FAIR.** Bộ dữ liệu có cơ sở để truy xuất và tái phân tích trong phạm vi dự án. Việc công nhận mức tuân thủ FAIR đầy đủ cần thêm bằng chứng về định danh bền vững, khả năng truy cập lâu dài, chuẩn hóa ngữ nghĩa và quyền tái sử dụng.

## 5. Kiểm toán chất lượng dữ liệu

### 5.1. Kiểm tra kết cục và trạng thái kiểm duyệt

| Trạng thái `censor_flag` | Số nghiên cứu | Tỷ lệ | Cách diễn giải |
|---|---:|---:|---|
| `exact` | 14 | 63,64% | Giá trị được báo cáo dưới dạng xác định |
| `approx` | 6 | 27,27% | Giá trị xấp xỉ, có độ bất định do cách báo cáo hoặc trích xuất |
| `right_censored` | 2 | 9,09% | Chỉ xác định được cận dưới của mức giảm |
| **Tổng** | **22** | **100%** | |

Tập không kiểm duyệt gồm 20 nghiên cứu, trong đó có 6 kết quả xấp xỉ. Hai kết quả kiểm duyệt phải được xem xét bằng phương pháp phù hợp với dữ liệu cận dưới.

- Trong phân tích độ nhạy, sử dụng cận dưới đã ghi nhận.
- Trong hồi quy Tobit, đóng góp của quan sát kiểm duyệt được xác định bằng xác suất vượt cận thông qua hàm sống.
- Trong phân loại, nhãn đạt được xác định khi cận dưới đã bằng hoặc vượt 3 log₁₀.

### 5.2. Chất lượng đối chứng và độ chính xác của kết quả

Hai biến `log_red_vs_water` và `log_red_vs_unwashed` phản ánh hai cơ sở so sánh khác nhau. Việc diễn giải kết quả cần kết hợp thông tin từ `control_type` để tránh đồng nhất các hiệu số có đối chứng khác nhau.

Ở cấp điều kiện, 40/120 dòng thiếu độ lệch chuẩn (`sd`) và 25/120 dòng thiếu số lần lặp (`n_rep`). Mức thiếu này hạn chế khả năng áp dụng nhất quán phương pháp tổng hợp có trọng số nghịch đảo phương sai.

## 6. Kiểm toán dữ liệu khuyết

### 6.1. Dữ liệu cấp điều kiện thực nghiệm

Trong 43 cột của `paw_master_dataset.csv`, có 21 cột xuất hiện giá trị khuyết và 22 cột đầy đủ theo kết quả kiểm toán. Mẫu số của mỗi tỷ lệ là 120 điều kiện thực nghiệm.

| Biến | Số ô khuyết | Tỷ lệ khuyết |
|---|---:|---:|
| `log_red_vs_water` | 23 | 19,17% |
| `log_red_vs_unwashed` | 66 | 55,00% |
| `sd` | 40 | 33,33% |
| `n_rep` | 25 | 20,83% |
| `activation_time_min` | 11 | 9,17% |
| `contact_time_min` | 8 | 6,67% |
| `storage_hours` | 1 | 0,83% |
| `temp_c` | 79 | 65,83% |
| `thickness_mm` | 84 | 70,00% |
| `water_volume_ml` | 37 | 30,83% |
| `flow_rate_slm` | 47 | 39,17% |
| `jets` | 93 | 77,50% |
| `power_w` | 75 | 62,50% |
| `ph` | 48 | 40,00% |
| `orp_mv` | 54 | 45,00% |
| `ec_us_cm` | 61 | 50,83% |
| `h2o2_mg_l` | 83 | 69,17% |
| `no2_mg_l` | 81 | 67,50% |
| `no3_mg_l` | 83 | 69,17% |
| `o3_mg_l` | 103 | 85,83% |
| `missing_reason` | 18 | 15,00% |

Các biến hóa học và thông số thiết bị có mức thiếu cao, đặc biệt là `o3_mg_l` (85,83%), `jets` (77,50%) và `power_w` (62,50%). Một phần dữ liệu khuyết có thể xuất phát từ sự khác biệt về thiết kế hoặc phạm vi báo cáo của từng công trình.

Trường `missing_reason` còn thiếu ở 18 dòng. Vì vậy, chưa thể phân loại đầy đủ các ô trống thành trường hợp không áp dụng, không đo lường, không báo cáo hoặc không thể trích xuất.

### 6.2. Dữ liệu cấp nghiên cứu

Bảng `paw_study_level.csv` gồm 22 dòng và 14 cột. Có 11 cột đầy đủ và 3 cột xuất hiện giá trị khuyết.

| Biến | Số ô khuyết | Tỷ lệ khuyết |
|---|---:|---:|
| `study_id` | 0 | 0,00% |
| `is_preprint` | 0 | 0,00% |
| `matrix_stratum` | 0 | 0,00% |
| `matrix_binary` | 0 | 0,00% |
| `paw_mode` | 0 | 0,00% |
| `control_type` | 0 | 0,00% |
| `censor_flag` | 0 | 0,00% |
| `primary_log_reduction` | 0 | 0,00% |
| `p02_all36_mean` | 21 | 95,45% |
| `effective_3log` | 0 | 0,00% |
| `ph` | 6 | 27,27% |
| `activation_time_min` | 3 | 13,64% |
| `contact_time_min` | 0 | 0,00% |
| `selection_note` | 0 | 0,00% |

Biến `p02_all36_mean` là trường chuyên biệt phục vụ kiểm tra độ nhạy của nghiên cứu P02. Việc thiếu ở 21 nghiên cứu còn lại mang tính cấu trúc và được loại khỏi đánh giá mức độ đầy đủ của các biến giải thích chung.

| Biến | Nghiên cứu thiếu dữ liệu | Số nghiên cứu có dữ liệu |
|---|---|---:|
| `ph` | P02, P04, P20, P24, P33, P35 | 16/22 |
| `activation_time_min` | P11, P28, P30 | 19/22 |

**Cả 3/3 nghiên cứu thuộc phân nhóm thực phẩm có nguồn gốc động vật đều thiếu thông tin pH.** Do đó, phân tích trên các quan sát đầy đủ có sử dụng pH sẽ loại toàn bộ phân nhóm này. Hệ quả là khả năng đại diện của mô hình đối với thực phẩm có nguồn gốc động vật bị hạn chế.

### 6.3. Đánh giá cơ chế khuyết dữ liệu

Ba cơ chế khuyết dữ liệu được xem xét gồm MCAR (*missing completely at random*), MAR (*missing at random*) và MNAR (*missing not at random*).

Đối với từng biến `ph` và `activation_time_min`, định nghĩa chỉ báo $M=1$ nếu giá trị bị khuyết và $M=0$ nếu được báo cáo.

Hai phép kiểm định được sử dụng để khảo sát mối liên hệ giữa tình trạng khuyết và các biến quan sát được.

- **Kiểm định chính xác Fisher:** kiểm tra sự độc lập giữa tình trạng khuyết và nhóm nền mẫu.
- **Kiểm định Mann–Whitney U:** so sánh phân bố mức giảm vi khuẩn giữa các nghiên cứu thiếu và có báo cáo biến đang xét. Giá trị *p* được xác định bằng hoán vị chính xác.

Các kiểm định được thực hiện trên tập 22 nghiên cứu sử dụng cận dưới và lặp lại trên tập 20 nghiên cứu không kiểm duyệt.

#### 6.3.1. Kiểm định chính xác Fisher

Quy ước nhóm A là `Planktonic_or_Insitu` và nhóm B là `Solid_Food_Offsite`. OR biểu thị tỷ số odds thiếu dữ liệu của nhóm A so với nhóm B.

| Tập phân tích | Biến | A, thiếu/có | B, thiếu/có | OR | *p* Fisher |
|---|---|---:|---:|---:|---:|
| Cận dưới, n = 22 | `ph` | 2/9 | 4/7 | 0,389 | 0,6351 |
| Cận dưới, n = 22 | `activation_time_min` | 1/10 | 2/9 | 0,450 | 1,0000 |
| Không kiểm duyệt, n = 20 | `ph` | 2/7 | 4/7 | 0,500 | 0,6424 |
| Không kiểm duyệt, n = 20 | `activation_time_min` | 1/8 | 2/9 | 0,563 | 1,0000 |

Cả hai tập phân tích đều chưa ghi nhận bằng chứng thống kê về mối liên hệ giữa tình trạng khuyết và biến phân nhóm nhị phân ở mức ý nghĩa 5%.

Tuy nhiên, cách phân nhóm nhị phân có thể che khuất sự tập trung dữ liệu khuyết trong các phân nhóm nhỏ hơn, như trường hợp thiếu pH ở cả ba nghiên cứu thực phẩm có nguồn gốc động vật.

#### 6.3.2. Kiểm định Mann–Whitney U

Các trung vị được biểu diễn theo đơn vị log₁₀. Thống kê U được tính cho nhóm thiếu dữ liệu.

| Tập phân tích | Biến | Trung vị nhóm thiếu | Trung vị nhóm có | U | Số hoán vị | *p* chính xác |
|---|---|---:|---:|---:|---:|---:|
| Cận dưới, n = 22 | `ph` | 1,875 | 3,175 | 38 | 74.613 | 0,4820 |
| Cận dưới, n = 22 | `activation_time_min` | 3,130 | 3,000 | 23 | 1.540 | 0,6370 |
| Không kiểm duyệt, n = 20 | `ph` | 1,875 | 3,065 | 36 | 38.760 | 0,6590 |
| Không kiểm duyệt, n = 20 | `activation_time_min` | 3,130 | 2,490 | 23 | 1.140 | 0,8421 |

Trong tập 22 nghiên cứu, trung vị mức giảm ở nhóm thiếu pH thấp hơn nhóm có báo cáo pH. Kiểm định hoán vị chưa cung cấp đủ bằng chứng để xác nhận sự khác biệt về phân bố kết cục (*p* = 0,4820). Kết quả tương tự được ghi nhận khi loại hai quan sát kiểm duyệt phải (*p* = 0,6590).

Đối với thời gian hoạt hóa, các giá trị *p* lần lượt là 0,6370 và 0,8421.

#### 6.3.3. Kết luận về MAR và MNAR

Các kiểm định Fisher và Mann–Whitney khảo sát mối liên hệ giữa tình trạng khuyết và những đặc điểm quan sát được. Kết quả *p* > 0,05 chưa đủ để xác nhận giả định MCAR hoặc MAR. Cơ chế MNAR vẫn có thể tồn tại vì xác suất khuyết có thể phụ thuộc vào chính giá trị chưa quan sát được.

**Không thể định danh MAR và MNAR chỉ từ các kiểm định hiện có.** Quy mô mẫu nhỏ và tình trạng thiếu pH có hệ thống trong phân nhóm thực phẩm nguồn gốc động vật làm tăng nguy cơ sai lệch chọn mẫu khi sử dụng phân tích trường hợp đầy đủ.

### 6.4. Quy tắc xử lý dữ liệu khuyết

| Tình huống | Quy tắc xử lý |
|---|---|
| Thiếu pH | Giữ trạng thái khuyết và báo cáo số nghiên cứu thực tế tham gia mô hình có pH |
| Thiếu thời gian hoạt hóa | Giữ trạng thái khuyết và sử dụng các quan sát có dữ liệu khi phân tích biến này |
| Thiếu do thiết kế hoặc biến chuyên biệt | Phân loại là khuyết cấu trúc khi có căn cứ từ tài liệu gốc |
| Thiếu độ lệch chuẩn hoặc số lần lặp | Ghi nhận giới hạn đối với ước lượng phương sai và phân tích có trọng số |
| Kết quả dưới giới hạn phát hiện | Bảo toàn thông tin kiểm duyệt và giới hạn phát hiện nếu có |
| Ký hiệu `ND` | Giữ ký hiệu gốc và xác định ý nghĩa theo chú giải của từng công trình. Không gán `ND = 0` |

## 7. Kiểm toán ngoại lai

### 7.1. Phương pháp khoảng tứ phân vị

Ngoại lai được sàng lọc trên biến `primary_log_reduction` theo quy tắc Tukey.

$$
IQR=Q_3-Q_1
$$

$$
L=Q_1-1{,}5\times IQR,\qquad U=Q_3+1{,}5\times IQR.
$$

Quan sát nằm ngoài khoảng $[L,U]$ được gắn cờ để rà soát. Quyết định giữ hoặc loại còn phụ thuộc vào tính hợp lệ của dữ liệu gốc, trạng thái kiểm duyệt và ảnh hưởng đến kết quả suy luận.

### 7.2. Kết quả trên tập không kiểm duyệt

| Phạm vi | n | Q1 | Q3 | IQR | Cận dưới | Cận trên | Mã bị gắn cờ |
|---|---:|---:|---:|---:|---:|---:|---|
| Toàn bộ | 20 | 1,1500 | 3,6475 | 2,4975 | −2,59625 | 7,39375 | Không có |
| Nhóm A | 9 | 3,2200 | 5,0000 | 1,7800 | 0,5500 | 7,6700 | Không có |
| Nhóm B | 11 | 0,9200 | 2,0450 | 1,1250 | −0,7675 | 3,7325 | Không có |

Trong tập 20 nghiên cứu không kiểm duyệt, toàn bộ quan sát đều nằm trong giới hạn IQR, xét trên cả tập dữ liệu và từng nhóm nền mẫu.

### 7.3. Kết quả khi sử dụng cận dưới của dữ liệu kiểm duyệt

| Phạm vi | n | Q1 | Q3 | IQR | Cận dưới | Cận trên | Mã bị gắn cờ |
|---|---:|---:|---:|---:|---:|---:|---|
| Toàn bộ | 22 | 1,2150 | 3,9250 | 2,7100 | −2,8500 | 7,9900 | Không có |
| Nhóm A | 11 | 3,4250 | 5,0500 | 1,6250 | 0,9875 | 7,4875 | P11 |
| Nhóm B | 11 | 0,9200 | 2,0450 | 1,1250 | −0,7675 | 3,7325 | Không có |

P11 có mức giảm 0,8 log₁₀, thấp hơn cận dưới 0,9875 log₁₀ của nhóm A trong phân tích sử dụng cận dưới. Khi xét tập không kiểm duyệt, cận dưới của nhóm A là 0,55 log₁₀ và P11 nằm trong khoảng cho phép.

Sự thay đổi trạng thái gắn cờ cho thấy kết quả sàng lọc ngoại lai phụ thuộc vào thành phần mẫu và cách xử lý dữ liệu kiểm duyệt.

### 7.4. Rà soát năm nghiên cứu trọng điểm

| Mã | Giá trị báo cáo (log₁₀) | Trạng thái | Kết quả kiểm toán và quyết định |
|---|---:|---|---|
| **P33** | −0,01 | `exact` | Giữ chênh lệch âm nhỏ so với nước. Việc cắt giá trị về 0 sẽ làm tăng ước lượng hiệu quả. Quan sát nằm trong giới hạn IQR. |
| **P02** | 0,1789 | `exact` | Giữ một giá trị trung bình đại diện đã kiểm toán nhằm hạn chế tác động của các ô trùng và số lượng điều kiện thực nghiệm lớn. |
| **P11** | 0,80 | `exact` | Giữ đáp ứng thấp trong huyền phù. Quan sát chỉ bị gắn cờ ở nhóm A khi sử dụng hai cận dưới và có thể phản ánh biến thiên nội nhóm. |
| **P04** | ≈ 6,00 | `approx` | Giữ trạng thái xấp xỉ và thông tin tiền ấn phẩm. Đánh giá độ nhạy khi loại nghiên cứu này. |
| **P21** | ≥ 6,00 | `right_censored` | Bảo toàn trạng thái kiểm duyệt phải. Sử dụng cận dưới trong kiểm tra độ nhạy, hàm sống trong Tobit và nhãn đạt trong phân loại. |

P04 và P21 có cùng giá trị số được lưu là 6,0 nhưng khác nhau về ý nghĩa đo lường. P04 là ước lượng xấp xỉ, còn P21 chỉ xác định được cận dưới của mức giảm thực.

### 7.5. Phân tích ảnh hưởng khi lần lượt loại từng nghiên cứu

Chênh lệch được xác định theo thứ tự trung bình nhóm A trừ trung bình nhóm B. Giá trị *p* được tính bằng kiểm định Welch sau khi loại từng nghiên cứu.

| Nghiên cứu bị loại | Chênh lệch, tập không kiểm duyệt | *p* Welch | Chênh lệch, tập cận dưới | *p* Welch |
|---|---:|---:|---:|---:|
| P33 | 2,1609 | 0,002833 | 2,3740 | 0,000481 |
| P02 | 2,1798 | 0,002766 | 2,3929 | 0,000481 |
| P11 | 2,6918 | 0,000064 | 2,8506 | 0,000011 |
| P04 | 2,0418 | 0,003730 | 2,3306 | 0,000640 |
| P21 | Không áp dụng | — | 2,3306 | 0,000640 |

Trong các kịch bản loại lần lượt năm nghiên cứu được rà soát, chênh lệch trung bình luôn dương và các giá trị *p* Welch đều nhỏ hơn 0,01. P21 vốn nằm ngoài tập không kiểm duyệt nên không có phép loại tương ứng trong tập này.

Kết quả cho thấy chiều chênh lệch giữa hai nhóm được duy trì trong các kịch bản đã kiểm tra. Mức độ chênh lệch vẫn thay đổi theo thành phần mẫu, đặc biệt khi loại P11 hoặc P04.

## 8. Nhật ký làm sạch và xử lý sai lệch từ tài liệu gốc

### 8.1. Các trường hợp cần truy xuất riêng

| Mã | Vấn đề phát hiện | Quyết định kiểm toán | Trạng thái bằng chứng |
|---|---|---|---|
| **P02** | Có 8 ô trùng liên quan đến nhóm da trơn trong bảng nguồn | Tránh tính lặp các ô trùng trong kết quả đại diện. Sử dụng giá trị đã kiểm toán 0,1789 log₁₀ và lưu `p02_all36_mean` để kiểm tra độ nhạy với phương án tính trên toàn bộ 36 ô | Đã có giá trị đại diện trong kết quả kiểm toán. Cần giữ dấu vết đối chiếu từng ô nguồn |
| **P08** | Giá trị H₂O₂ được mô phỏng và có vấn đề cần rà soát tại mốc 20 phút | Phân biệt giá trị mô phỏng với phép đo thực nghiệm. Đối chiếu mốc 20 phút với nhãn thời gian và mô tả trong công trình gốc trước khi xác lập giá trị chuẩn hóa | Kết quả kiểm toán được cung cấp chưa xác nhận giá trị hiệu chỉnh cuối cùng |
| **P23** | Thông tin pH mâu thuẫn trong tài liệu gốc | Ghi nhận các báo cáo không nhất quán và lưu căn cứ lựa chọn giá trị đại diện. Tránh tự lấy trung bình giữa các giá trị mâu thuẫn | P23 có dữ liệu pH ở cấp nghiên cứu, nhưng căn cứ lựa chọn giá trị chưa được thể hiện trong kết quả kiểm toán được cung cấp |
| **Nhiều nghiên cứu** | Ký hiệu `ND` có thể mang nghĩa khác nhau theo chú giải nguồn | Bảo toàn ký hiệu, xác định ý nghĩa theo bài gốc và mã hóa trạng thái khuyết hoặc kiểm duyệt tương ứng. Không gán `ND = 0` | Áp dụng theo định nghĩa của từng nguồn |

### 8.2. Nguyên tắc bảo toàn dữ liệu gốc

1. Giữ nguyên thông tin trích xuất ban đầu để phục vụ đối chiếu.
2. Ghi nhận giá trị gốc, giá trị chuẩn hóa, vị trí trong tài liệu và căn cứ hiệu chỉnh đối với từng thay đổi.
3. Phân biệt lỗi in, dữ liệu mô phỏng, kết quả xấp xỉ, dữ liệu khuyết và dữ liệu kiểm duyệt.
4. Bảo toàn các giá trị âm hợp lệ và các đáp ứng thấp có căn cứ thực nghiệm.
5. Lưu riêng các phương án lựa chọn kết quả đại diện phục vụ phân tích độ nhạy.

## 9. Khả năng tái lập và tính toàn vẹn dữ liệu

### 9.1. Môi trường phân tích

| Thành phần | Phiên bản hoặc cấu hình |
|---|---|
| Môi trường Python | `.venv` |
| NumPy | 2.5.5 |
| pandas | 3.1.2 |
| SciPy | 1.18.1 |
| Matplotlib | 3.11.2 |
| Hạt giống ngẫu nhiên | 42 |
| Số lần lấy mẫu bootstrap | 10.000 |
| Mức tin cậy | 95% |
| Ngưỡng phân loại | 3,0 log₁₀ |

Bootstrap được thực hiện ở cấp nghiên cứu theo phương pháp phân vị. Các phép so sánh nhóm được phân tầng theo nền mẫu và AUROC được phân tầng theo kết cục. Mô hình hồi quy được ước lượng lại trên các quan sát đầy đủ trong từng mẫu bootstrap. Bộ sinh số ngẫu nhiên được khởi tạo lại với cùng hạt giống cho từng phân tích.

### 9.2. Mã băm SHA-256

Các mã băm dưới đây được ghi nhận trong siêu dữ liệu kiểm toán và là căn cứ đối chiếu phiên bản đầu vào.

| Tệp | SHA-256 |
|---|---|
| `paw_master_dataset.csv` | `3f03d7aeb90587332c021b2dfc41a2730cbfa5f3e7099eb906070b5e686153e0` |
| `paw_study_level.csv` | `59d5d448da78a1e87d04187a6e4d4c6066058eb845f943411a5ac53eaa7236ab` |
| `papers_catalog.csv` | `90e36dd0d4a4b4a8a5a05e655d3554872a228557769c10a6169fee29492712bd` |
| `stats_results.json` | `90edc25e094c15adcbdab6af705f669d00cfdc089d4f1cd824bf9898c0a5841b` |

Mã băm của `data/raw/raw_metadata.json` chưa được cung cấp trong kết quả kiểm toán.

## 10. Kết luận kiểm toán

| Tiêu chí | Kết luận |
|---|---|
| Cấu trúc dữ liệu | Xác định được 120 điều kiện thực nghiệm, 117 điều kiện hợp lệ và 22 kết quả đại diện cấp nghiên cứu |
| Tính đầy đủ của kết cục | Cả 22 nghiên cứu có giá trị kết cục, gồm 6 kết quả xấp xỉ và 2 kết quả kiểm duyệt phải |
| Dữ liệu khuyết | pH thiếu 27,27% và thời gian hoạt hóa thiếu 13,64% ở cấp nghiên cứu. Cả 3/3 nghiên cứu thực phẩm có nguồn gốc động vật đều thiếu pH |
| Cơ chế khuyết | Các kiểm định trên biến quan sát chưa phát hiện liên hệ có ý nghĩa thống kê. MAR và MNAR chưa thể phân biệt từ dữ liệu hiện có |
| Ngoại lai | P11 bị gắn cờ trong một kịch bản phân tầng. Cả năm nghiên cứu trọng điểm được giữ theo trạng thái đo lường tương ứng |
| Sai lệch nguồn | P02 có giá trị đại diện đã kiểm toán. P08 và P23 cần bổ sung bằng chứng đối chiếu cho các quyết định hiệu chỉnh |
| FAIR và cấp phép | Đạt một phần trên cả bốn trụ cột. Cần xác nhận giấy phép từng nguồn và điều kiện tái sử dụng bộ dữ liệu tổng hợp |
| Khả năng tái lập | Có cấu hình phân tích, phiên bản thư viện và mã băm của ba CSV cùng tệp kết quả thống kê |

Bộ dữ liệu phù hợp cho phân tích so sánh ở cấp nghiên cứu và các phân tích thăm dò có xét đến kiểm duyệt. Hai hạn chế chính đối với suy luận đa biến là quy mô mẫu nhỏ và sự thiếu hụt có hệ thống của thông tin pH trong phân nhóm thực phẩm nguồn gốc động vật. Các kết luận cần đi kèm số quan sát thực tế, khoảng tin cậy và kết quả phân tích độ nhạy tương ứng.
