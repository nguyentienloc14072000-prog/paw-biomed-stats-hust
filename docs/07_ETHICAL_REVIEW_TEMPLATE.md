# 07. Đánh giá đạo đức nghiên cứu, thiên kiến dữ liệu và an toàn triển khai

**Đề tài:** Phân tích hiệu quả giảm vi sinh của nước hoạt hóa plasma (PAW) trên các nhóm nền khác nhau.

**Sinh viên thực hiện:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537) | **Giảng viên hướng dẫn:** TS. Trần Anh Vũ

## 1. Phạm vi đánh giá đạo đức

Nghiên cứu sử dụng dữ liệu thứ cấp tổng hợp từ các công bố khoa học mở để khảo sát mức giảm vi sinh, so sánh giữa các nhóm nền và ước lượng các mối liên hệ sau khi điều chỉnh biến đồng hành.

Đánh giá đạo đức tập trung vào bốn vấn đề chính.

- Quyền riêng tư, bảo mật và nguồn gốc dữ liệu.
- Tính đại diện của các nhóm nghiên cứu và cơ chế thiếu dữ liệu.
- Nguy cơ diễn giải quá mức kết quả thống kê hoặc hiệu năng dự báo.
- Trách nhiệm của con người khi sử dụng kết quả trong nghiên cứu và an toàn thực phẩm.

## 2. Quyền riêng tư và bảo mật dữ liệu

### 2.1. Nguồn gốc và mức độ nhạy cảm

Dữ liệu được trích xuất ở cấp nhóm thí nghiệm hoặc cấp nghiên cứu từ các bài báo khoa học công khai. Các trường phân tích gồm mã nghiên cứu, năm công bố, nhóm vi sinh vật, loại nền, đối chứng, đặc điểm xử lý và mức giảm vi sinh tổng hợp.

| Nội dung rà soát | Kết quả |
|---|---|
| Thông tin nhận dạng cá nhân (PII) | Không có trong bộ dữ liệu phân tích. |
| Thông tin sức khỏe được bảo vệ (PHI) | Không có. |
| Hồ sơ bệnh nhân hoặc dữ liệu cá thể người | Không sử dụng. |
| Mã định danh P01–P40 | Mã quản lý tài liệu khoa học của dự án. |
| Khóa API trong mã nguồn | Không lưu khóa API trong mã nguồn dự án. |
| Khả năng truy nguyên dữ liệu | Duy trì mã nghiên cứu và thông tin nguồn để đối chiếu với công bố gốc. |

Nghiên cứu không thu thập mẫu sinh học mới, không tuyển người tham gia và không can thiệp trên người. Việc xác định yêu cầu phê duyệt đạo đức chính thức thuộc thẩm quyền của cơ sở đào tạo hoặc đơn vị quản lý nghiên cứu.

### 2.2. Liêm chính dữ liệu và quyền tác giả

Mỗi giá trị trích xuất cần được đối chiếu với bài báo gốc, bao gồm đơn vị, loại đối chứng, điều kiện thí nghiệm, độ chính xác của số liệu và tình trạng giới hạn phát hiện.

Các giá trị đọc xấp xỉ từ hình hoặc số liệu được công bố dưới dạng cận phải được giữ dấu nhận diện tương ứng. Việc chuẩn hóa dữ liệu cần bảo toàn ý nghĩa của phép đo ban đầu.

Khi sử dụng lại bảng, hình hoặc tài liệu toàn văn, phạm vi phân phối cần tuân theo giấy phép của từng công bố. Mã nghiên cứu nội bộ hỗ trợ truy xuất nguồn và không thay thế nghĩa vụ trích dẫn tác giả.

## 3. Đơn vị phân tích và nguyên tắc đánh giá công bằng

### 3.1. Phân biệt các tập dữ liệu

| Tập phân tích | Quy mô | Mục đích |
|---|---:|---|
| Tài liệu được đối chiếu | 40 PDF | Sàng lọc, kiểm tra nguồn và xác định khả năng trích xuất. |
| Toàn bộ điều kiện đã trích xuất | 120 điều kiện | Mô tả phân bố điều kiện, mức độ đóng góp của từng bài và khác biệt phân nhóm. |
| Dữ liệu đại diện cấp bài | 22 nghiên cứu | So sánh tỷ lệ đạt 3-log và đánh giá thiên kiến theo nghiên cứu. |
| Dữ liệu liên tục không kiểm duyệt | 20 nghiên cứu | So sánh mức giảm liên tục giữa hai nhóm. |
| Dữ liệu Tobit có đủ biến giải thích | 16 nghiên cứu | Suy luận đa biến và đánh giá xác suất ngoài mẫu. |
| Dữ liệu OLS có đủ biến, không kiểm duyệt | 14 nghiên cứu | Phân tích đối chiếu với Tobit. |

Công bằng trong nghiên cứu này được xem xét theo khả năng đại diện của từng nhóm nền, nhóm vi sinh vật, loại đối chứng và tình trạng công bố. Một nhóm có nhiều điều kiện thí nghiệm chưa chắc có nhiều nghiên cứu độc lập.

### 3.2. Định nghĩa trung bình theo điều kiện và trung bình đều bài

Với nghiên cứu $j$ đóng góp $m_j$ điều kiện trong một phân nhóm, ký hiệu $R_{ij}$ là mức giảm của điều kiện thứ $i$ thuộc nghiên cứu đó.

**Trung bình theo điều kiện** gán trọng số bằng nhau cho từng dòng dữ liệu.

$$
\overline R_{\mathrm{condition}}=
\frac{\sum_{j=1}^{J}\sum_{i=1}^{m_j}R_{ij}}
{\sum_{j=1}^{J}m_j}.
$$

**Trung bình đều bài (TB đều bài)** tính trung bình các điều kiện trong từng nghiên cứu trước khi lấy trung bình giữa các nghiên cứu.

$$
\overline R_{\mathrm{equal\ study}}=
\frac{1}{J}\sum_{j=1}^{J}
\left(\frac{1}{m_j}\sum_{i=1}^{m_j}R_{ij}\right).
$$

**Trung bình cấp bài** được tính từ một giá trị đại diện đã chọn cho mỗi nghiên cứu theo quy tắc của tập phân tích chính.

$$
\overline R_{\mathrm{primary}}=
\frac{1}{J}\sum_{j=1}^{J}R_j^{\mathrm{primary}}.
$$

Ba đại lượng trả lời ba câu hỏi khác nhau. Trung bình theo điều kiện mô tả toàn bộ các dòng được trích xuất. TB đều bài giảm ảnh hưởng của những công bố có nhiều điều kiện. Trung bình cấp bài mô tả kết quả đại diện của các nghiên cứu được chọn vào phân tích chính.

Các quan sát kiểm duyệt được biểu diễn bằng cận dưới trong những bảng mô tả tương ứng. Vì vậy, trung bình có chứa các quan sát này cần được diễn giải theo giá trị cận dưới đã sử dụng.

## 4. Kiểm tra thiên kiến theo phân nhóm

### 4.1. Nhóm vi sinh vật — `organism_group`

Bảng dưới sử dụng toàn bộ 120 điều kiện. Một nghiên cứu có thể đóng góp dữ liệu cho nhiều nhóm vi sinh vật.

| Nhóm vi sinh vật | Số điều kiện | Số bài | Số điều kiện LOD | TB theo điều kiện | TB đều bài | Đạt 3-log theo điều kiện | Tỷ lệ đạt đều bài |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nấm và nấm men | 8 | 4 | 0 | 1,541 | 1,224 | 1/8 (12,50%) | 12,50% |
| Vi khuẩn Gram âm | 70 | 10 | 1 | 1,919 | 2,933 | 19/70 (27,14%) | 54,26% |
| Vi khuẩn Gram dương | 26 | 6 | 2 | 1,368 | 3,727 | 6/26 (23,08%) | 69,44% |
| Hệ vi sinh hiếu khí hỗn hợp | 13 | 9 | 0 | 1,068 | 1,226 | 0/13 (0,00%) | 0,00% |
| Hệ vi khuẩn hỗn hợp | 3 | 2 | 1 | 3,133 | 3,100 | 2/3 (66,67%) | 75,00% |

*Đơn vị của các giá trị trung bình là log₁₀ CFU. Tỷ lệ đạt đều bài là trung bình cộng của các tỷ lệ đạt trong từng bài thuộc phân nhóm.*

Vi khuẩn Gram âm chiếm 70/120 điều kiện, trong khi nhóm vi khuẩn hỗn hợp chỉ có ba điều kiện từ hai bài. Sự mất cân đối này làm cho độ chính xác của các ước lượng giữa nhóm khác nhau đáng kể.

Ở nhóm Gram dương, mức giảm trung bình thay đổi từ 1,368 lên 3,727 log₁₀ CFU khi chuyển từ trọng số theo điều kiện sang trọng số đều bài. Tỷ lệ đạt tương ứng thay đổi từ 23,08% lên 69,44%.

Sự thay đổi lớn cho thấy phân bố số điều kiện giữa các bài có ảnh hưởng đáng kể đến kết quả tổng hợp. Chưa đủ căn cứ để xếp hạng độ nhạy của các nhóm vi sinh vật đối với PAW chỉ từ những tỷ lệ mô tả này, do còn khác biệt về nền, đối chứng và thiết kế thí nghiệm.

### 4.2. Phân tầng nền — `matrix_stratum`

#### 4.2.1. Phân tích toàn bộ điều kiện

| Nhóm nền | Điều kiện | Số bài | LOD | TB theo điều kiện | TB đều bài | Đạt 3-log theo điều kiện | Tỷ lệ đạt đều bài |
|---|---:|---:|---:|---:|---:|---:|---:|
| Thực phẩm protein động vật | 38 | 3 | 0 | 0,297 | 0,908 | 0/38 (0,00%) | 0,00% |
| Vỏ trứng xử lý tại chỗ | 31 | 2 | 0 | 2,441 | 3,135 | 10/31 (32,26%) | 50,46% |
| Rau quả và thực phẩm thực vật | 21 | 8 | 0 | 1,591 | 1,436 | 3/21 (14,29%) | 9,38% |
| Huyền phù vi sinh | 30 | 10 | 4 | 2,837 | 3,123 | 15/30 (50,00%) | 60,58% |

#### 4.2.2. Phân tích giá trị đại diện cấp bài

| Nhóm nền | Số bài | Số bài LOD | Trung bình | Trung vị | Đạt 3-log |
|---|---:|---:|---:|---:|---:|
| Thực phẩm protein động vật | 3 | 0 | 0,886 | 0,179 | 0/3 (0,00%) |
| Vỏ trứng xử lý tại chỗ | 2 | 0 | 3,665 | 3,665 | 2/2 (100,00%) |
| Rau quả và thực phẩm thực vật | 8 | 0 | 1,750 | 1,385 | 2/8 (25,00%) |
| Huyền phù vi sinh | 9 | 2 | 4,124 | 4,000 | 8/9 (88,89%) |

Sự khác biệt giữa 0,908 và 0,886 log₁₀ CFU trên nền protein động vật bắt nguồn từ cách tổng hợp trong từng bài. Giá trị 0,908 là trung bình đều bài của các điều kiện đã trích xuất. Giá trị 0,886 được tính từ ba kết quả đại diện của P02, P33 và P35.

Đối với huyền phù, TB đều bài của toàn bộ điều kiện là 3,123 log₁₀ CFU, trong khi trung bình cấp bài đạt 4,124 log₁₀ CFU. Ngoài sự khác biệt về cách chọn giá trị, tập điều kiện huyền phù có 10 bài, còn tập đại diện huyền phù có 9 bài. P05 đóng góp điều kiện huyền phù nhưng được xếp vào nhóm vỏ trứng khi chọn kết quả đại diện cấp bài.

Do đó, việc báo cáo trung bình phải đi kèm đơn vị phân tích, quy tắc tổng hợp và số nghiên cứu đóng góp.

#### 4.2.3. Thiếu đại diện của thực phẩm protein động vật

Cả ba nghiên cứu trên nền protein động vật, gồm P02, P33 và P35, đều thiếu thông tin pH cần thiết cho mô hình đa biến.

| Chỉ tiêu | Kết quả |
|---|---:|
| Số bài protein động vật trong tập đại diện | 3 |
| Số bài thiếu pH | 3/3 (100%) |
| Số bài protein động vật trong Tobit | 0/16 |
| Số bài protein động vật trong OLS | 0/14 |

Đây là hạn chế quan trọng về khả năng ngoại suy. Hệ số `is_solid_offsite` trong mô hình Tobit được ước lượng từ những nghiên cứu thực phẩm rắn còn đủ biến giải thích. Tập dữ liệu này thiếu hoàn toàn đại diện của nhóm protein động vật.

**Không được ngoại suy kết quả Tobit sang thịt hoặc cá chưa đo pH.** Ngay cả khi có thêm thông tin pH, việc áp dụng cho nhóm thực phẩm này vẫn cần được kiểm định trên dữ liệu đại diện độc lập.

Việc sử dụng giá trị pH trung bình của nhóm thực vật để thay thế cho nhóm động vật có thể tạo ra một quan hệ thống kê phụ thuộc mạnh vào giả định ngoại suy.

### 4.3. Loại đối chứng — `control_type`

| Đối chứng | Điều kiện | Số bài đóng góp | TB theo điều kiện | TB đều bài | Số bài đại diện | TB cấp bài | Đạt 3-log cấp bài |
|---|---:|---:|---:|---:|---:|---:|---:|
| PBS | 1 | 1 | 3,000 | 3,000 | 1 | 3,000 | 1/1 |
| Không xử lý | 24 | 10 | 2,555 | 2,449 | 8 | 2,774 | 3/8 |
| Nước đối chứng | 89 | 12 | 1,446 | 2,027 | 12 | 2,732 | 7/12 |
| Nước đối chứng, thiếu mức nền ban đầu | 6 | 1 | 2,083 | 2,083 | 1 | 3,130 | 1/1 |

Mức giảm vi sinh phụ thuộc vào mốc so sánh. Đối chứng không xử lý và đối chứng nước có thể phản ánh những thành phần hiệu quả khác nhau. Việc gộp hai loại đối chứng mà không xem xét thiết kế ban đầu làm tăng nguy cơ diễn giải sai chênh lệch giữa các nghiên cứu.

P14 là nghiên cứu duy nhất sử dụng đối chứng PBS trong tập đại diện. P28 là trường hợp duy nhất thuộc nhóm đối chứng nước thiếu thông tin mức nền ban đầu. Kết quả của hai nhóm này chỉ có ý nghĩa mô tả từng trường hợp.

### 4.4. Tình trạng công bố — `is_preprint`

| Tình trạng | Số bài | Số bài LOD | Trung bình cấp bài | Trung vị | Đạt 3-log |
|---|---:|---:|---:|---:|---:|
| Không được đánh dấu preprint | 21 | 2 | 2,624 | 3,000 | 11/21 (52,38%) |
| Preprint (P04) | 1 | 0 | 6,000 | 6,000 | 1/1 (100,00%) |

P04 có mức giảm xấp xỉ 6,00 log₁₀ CFU và là preprint duy nhất trong tập đại diện. Giá trị này nằm ở đầu trên của phân bố.

Khi loại P04, tập còn lại gồm 21 nghiên cứu, với tỷ lệ đạt 3-log bằng 52,38%. Tập đầy đủ ghi nhận 12/22 nghiên cứu đạt ngưỡng, tương ứng 54,55%.

Một preprint đơn lẻ chưa đủ để kiểm định sự khác biệt có hệ thống theo tình trạng công bố. Tình trạng này cần được ghi nhận khi đánh giá độ chắc chắn của nguồn và thực hiện các phân tích độ nhạy.

## 5. Dữ liệu thiếu và nguy cơ thiên lệch chọn mẫu

Trong 22 nghiên cứu có kết quả đại diện, 16 nghiên cứu đủ điều kiện đưa vào Tobit. Sáu nghiên cứu còn lại chiếm 27,27% tập ban đầu. OLS sử dụng 14 nghiên cứu sau khi loại thêm hai quan sát kiểm duyệt phải.

Việc thiếu pH tập trung ở toàn bộ nhóm protein động vật cho thấy tính đầy đủ của dữ liệu có liên quan đến đặc điểm nghiên cứu quan sát được. Phân tích trường hợp đầy đủ vì vậy làm thay đổi thành phần các nhóm nền.

Ba cơ chế thiếu dữ liệu cần được phân biệt.

| Cơ chế | Ý nghĩa đối với nghiên cứu |
|---|---|
| MCAR | Xác suất thiếu độc lập với dữ liệu quan sát và chưa quan sát. Mẫu thiếu tập trung theo nhóm nền làm giảm tính thuyết phục của giả định này. |
| MAR | Xác suất thiếu có thể được giải thích bằng các biến đã quan sát sau khi điều kiện hóa thích hợp. Đây là giả định có thể xem xét trong phân tích bổ sung. |
| MNAR | Xác suất thiếu vẫn phụ thuộc vào giá trị chưa quan sát hoặc yếu tố chưa được ghi nhận sau khi điều kiện hóa. Khả năng này chưa thể loại trừ. |

Dữ liệu hiện có không đủ để xác nhận MAR. Theo Sterne và cộng sự (2009), việc áp dụng nội suy đa lần đòi hỏi mô hình nội suy phù hợp với cơ chế thiếu giả định và cấu trúc dữ liệu.

Trong trường hợp toàn bộ một phân nhóm đều thiếu cùng một biến, nội suy có thể phụ thuộc mạnh vào thông tin vay mượn từ các nhóm khác. Cần trình bày rõ giả định này và đánh giá độ nhạy trước khi mở rộng suy luận.

## 6. Xu hướng theo năm công bố và số điều kiện

Tương quan hạng Spearman được sử dụng để khảo sát mối liên hệ giữa độ lớn tuyệt đối của mức giảm vi sinh đại diện và hai đặc điểm nghiên cứu. Giá trị p hoán vị được ưu tiên khi diễn giải do cỡ mẫu nhỏ.

| Tập phân tích | Biến khảo sát | n | Spearman ρ | p tiệm cận | p hoán vị |
|---|---|---:|---:|---:|---:|
| Toàn bộ giá trị đại diện, sử dụng cận dưới khi cần | Năm công bố | 22 | −0,072 | 0,7513 | 0,7472 |
| Toàn bộ giá trị đại diện, sử dụng cận dưới khi cần | Số điều kiện | 22 | 0,335 | 0,1272 | 0,1300 |
| Chỉ các bài không kiểm duyệt | Năm công bố | 20 | −0,047 | 0,8442 | 0,8366 |
| Chỉ các bài không kiểm duyệt | Số điều kiện | 20 | 0,354 | 0,1252 | 0,1302 |

Tương quan với năm công bố gần 0 ở cả hai tập phân tích. Chưa ghi nhận bằng chứng rõ về xu hướng tăng hoặc giảm đơn điệu của độ lớn hiệu quả theo thời gian.

Tương quan với số điều kiện có chiều dương, với ρ khoảng 0,34–0,35. Giá trị p hoán vị xấp xỉ 0,13 cho thấy dữ liệu chưa đủ để xác lập mối liên hệ này.

Số điều kiện phản ánh mức độ chi tiết của thiết kế và báo cáo thí nghiệm. Đại lượng này không tương đương với cỡ mẫu sinh học hoặc độ chính xác của ước lượng hiệu quả. Các phân tích trên chưa đủ để loại trừ thiên lệch công bố, thiên lệch lựa chọn kết quả hoặc hiệu ứng nghiên cứu nhỏ.

## 7. Công bằng trong dự báo và an toàn triển khai

### 7.1. Chênh lệch hiệu năng giữa nhóm

Ở điểm cắt xác suất 0,50, độ nhạy của mô hình Tobit đạt 100% trên nhóm huyền phù hoặc xử lý tại chỗ, trong khi bằng 0% trên nhóm thực phẩm rắn. Hai trường hợp đạt ngưỡng trên nền rắn, P28 và P30, đều bị phân loại âm tính giả.

Ở cả hai điểm cắt 0,50 và 0,70, P11 là dương tính giả. Việc tăng điểm cắt làm tăng số âm tính giả mà chưa loại bỏ dương tính giả quan sát được.

Brier score của Tobit là 0,2003, cao hơn mức 0,1918 của mô hình tham chiếu chỉ dùng nhóm nền. Kết quả này đặt ra giới hạn rõ ràng đối với việc sử dụng mô hình như một công cụ ra quyết định cá thể hóa theo điều kiện thí nghiệm.

### 7.2. Cơ chế giám sát của con người

Nghiên cứu áp dụng nguyên tắc con người chịu trách nhiệm đối với mọi quyết định chuyên môn (*human-in-the-loop*).

| Hoạt động | Phạm vi sử dụng kết quả | Trách nhiệm chuyên môn |
|---|---|---|
| Tổng hợp tài liệu | Mô tả xu hướng và nhận diện khoảng trống dữ liệu. | Người nghiên cứu đối chiếu nguồn và quy tắc trích xuất. |
| Phân tích thống kê | Ước lượng mối liên hệ, báo cáo KTC và phân tích độ nhạy. | Người phân tích xác nhận giả định và giới hạn suy luận. |
| Thiết kế nghiên cứu tiếp theo | Hình thành câu hỏi nghiên cứu, lựa chọn biến cần đo và xác định nhu cầu dữ liệu. | Nhóm chuyên môn xem xét tính khả thi và yêu cầu an toàn. |
| Đánh giá sản phẩm thực tế | Chỉ sử dụng kết quả tổng hợp làm thông tin tham khảo. | Đơn vị kiểm nghiệm và người có thẩm quyền chịu trách nhiệm xác nhận chất lượng. |
| Phê duyệt xuất lô | Không sử dụng dự báo Tobit thay thế kiểm nghiệm vi sinh trực tiếp. | Quyết định dựa trên bằng chứng kiểm nghiệm và quy trình quản lý an toàn thực phẩm. |

### 7.3. Điều kiện xem xét mở rộng ứng dụng

Trước khi xem xét một ứng dụng dự báo thực tế, cần có dữ liệu độc lập đại diện cho quần thể đích, đủ số trường hợp đạt và dưới ngưỡng trong từng nhóm nền, cùng đánh giá hiệu chuẩn và chi phí của từng loại sai số.

Việc lựa chọn điểm cắt phải gắn với mục đích sử dụng, mức rủi ro chấp nhận được và tiêu chí chuyên môn được xác định trước. Hai điểm cắt trong nghiên cứu hiện tại chỉ phục vụ phân tích sai số.

## 8. Kết luận đánh giá đạo đức

Dự án sử dụng dữ liệu tổng hợp đã công bố, có rủi ro thấp về quyền riêng tư cá nhân. Những vấn đề đạo đức quan trọng nhất liên quan đến khả năng đại diện của dữ liệu, nguy cơ lặp giả, thiếu pH có hệ thống và việc sử dụng sai mục đích kết quả dự báo.

Phạm vi sử dụng phù hợp hiện nay là phân tích thứ cấp, đánh giá bằng chứng và hỗ trợ xây dựng giả thuyết nghiên cứu. Mọi quyết định liên quan trực tiếp đến an toàn sản phẩm phải duy trì sự giám sát của chuyên gia và kiểm nghiệm vi sinh trực tiếp.

## 9. Tài liệu tham khảo

1. Sterne J. A. C. và cộng sự (2009). Multiple imputation for missing data in epidemiological and clinical research: potential and pitfalls. *BMJ*, 338, b2393. DOI: [10.1136/bmj.b2393](https://doi.org/10.1136/bmj.b2393).
2. Geroldinger A. và cộng sự (2023). *Diagnostic and Prognostic Research*. DOI: [10.1186/s41512-023-00146-0](https://doi.org/10.1186/s41512-023-00146-0).
