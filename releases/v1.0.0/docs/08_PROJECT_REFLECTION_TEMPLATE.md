# 08. Tổng kết quá trình thực hiện và bài học nghiên cứu

**Đề tài:** Phân tích hiệu quả giảm vi sinh của nước hoạt hóa plasma (PAW) trên các nhóm nền khác nhau.

**Sinh viên thực hiện:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537) | **Giảng viên hướng dẫn:** TS. Trần Anh Vũ

## 1. Nhìn lại mục tiêu nghiên cứu

Đề tài xuất phát từ câu hỏi liệu hiệu quả giảm vi sinh của PAW có khác nhau giữa nhóm huyền phù hoặc xử lý tại chỗ và nhóm thực phẩm rắn sử dụng PAW tạo ngoài mẫu hay không. Quá trình thực hiện cho thấy chất lượng của phép so sánh phụ thuộc chặt chẽ vào cách xác định đơn vị phân tích, lựa chọn đối chứng và xử lý các giới hạn của số liệu công bố.

Từ 40 PDF được đối chiếu, dự án xây dựng tập dữ liệu gồm 120 điều kiện và 22 kết quả đại diện cấp nghiên cứu. Số quan sát giảm còn 20 khi phân tích liên tục không kiểm duyệt, 16 khi ước lượng Tobit và 14 khi thực hiện OLS với đầy đủ biến giải thích.

Sự thay đổi cỡ mẫu qua từng bước giúp nhận diện giới hạn của mỗi kết luận. Một kết quả thống kê có thể phù hợp với tập dữ liệu đã chọn nhưng chưa đủ khả năng đại diện cho toàn bộ các nền thực phẩm cần quan tâm.

## 2. Bài học từ quá trình đối chiếu tài liệu gốc

### 2.1. P02 và tám ô số liệu in trùng

Trong quá trình rà soát P02, tám ô số liệu in trùng được phát hiện khi đối chiếu cấu trúc bảng với các điều kiện thí nghiệm tương ứng. Nếu mỗi ô được chấp nhận như một phép đo độc lập, nghiên cứu này sẽ nhận trọng số quá lớn trong phân tích tổng hợp.

Việc xử lý yêu cầu kiểm tra đồng thời tiêu đề hàng, tiêu đề cột, nhóm đối chứng và ý nghĩa của từng giá trị. Hai con số giống nhau có thể xuất phát từ hai phép đo riêng biệt, trong khi một giá trị xuất hiện ở nhiều vị trí cũng có thể chỉ phản ánh cách trình bày của bài báo.

Sau khi rà soát, tập dữ liệu phân tích ghi nhận 36 điều kiện của P02. Kết quả đại diện cấp bài là 0,1789 log₁₀ CFU.

Bài học rút ra là quá trình nhận diện trùng lặp phải dựa trên nguồn gốc và ngữ cảnh của phép đo. Thao tác xóa các dòng có cùng giá trị số một cách tự động có thể làm mất dữ liệu hợp lệ.

### 2.2. P08 và thời gian tiếp xúc 20 phút

Việc đọc lại P08 giúp xác nhận mốc 20 phút trong điều kiện được trích xuất. Sai khác giữa thời gian tạo PAW, thời gian tiếp xúc và thời điểm đo có thể dẫn đến mã hóa sai biến `contact_time_min`.

Vấn đề này đặc biệt quan trọng trong mô hình đa biến có cỡ mẫu nhỏ. Một giá trị thời gian bị gán sai có thể làm thay đổi hệ số hồi quy và dự báo ngoài mẫu.

Quy trình trích xuất cần ghi rõ đại lượng thời gian mà tác giả mô tả, đơn vị gốc và vị trí bằng chứng trong bài báo. Việc chuyển đổi đơn vị chỉ được thực hiện sau khi xác định đúng ý nghĩa của biến.

### 2.3. P23 và mâu thuẫn thông tin pH

P23 cho thấy các phần khác nhau của cùng một công bố có thể cung cấp thông tin pH thiếu nhất quán. Trong trường hợp này, tự lựa chọn một giá trị thuận lợi cho phân tích có thể tạo ra độ chính xác giả tạo.

Mâu thuẫn được ghi nhận như một vấn đề về khả năng xác minh nguồn. P23 không xuất hiện trong tập 22 kết quả đại diện của phân tích chính. Việc diễn giải nguyên nhân loại bài cần căn cứ đầy đủ vào hồ sơ sàng lọc của dự án.

Bài học là một ô dữ liệu chưa xác định có thể phản ánh trung thực chất lượng nguồn tốt hơn một giá trị được suy đoán để hoàn thiện bảng dữ liệu.

## 3. Bài học về đơn vị phân tích và lặp giả

Ba nghiên cứu P02, P05 và P10 đóng góp lần lượt 36, 12 và 27 điều kiện. Tổng cộng, ba bài chiếm 75/120 điều kiện, tương ứng 62,50% dữ liệu cấp điều kiện.

| Nghiên cứu | Số điều kiện | Tỷ trọng trên 120 điều kiện | Kết quả đại diện (log₁₀ CFU) |
|---|---:|---:|---:|
| P02 | 36 | 30,00% | 0,1789 |
| P05 | 12 | 10,00% | 3,63 |
| P10 | 27 | 22,50% | 3,70 |
| Tổng | 75 | 62,50% | — |

Nếu toàn bộ các điều kiện được xem là quan sát độc lập, một số ít công bố có thể chi phối kết quả và làm sai lệch ước lượng độ bất định. Các điều kiện cùng bài thường chia sẻ thiết bị, phương pháp đo, nhóm đối chứng hoặc quy trình thực nghiệm.

Giải pháp của dự án là phân biệt rõ phân tích mô tả toàn bộ điều kiện với phân tích suy luận cấp nghiên cứu. Trung bình đều bài được sử dụng bổ sung để khảo sát ảnh hưởng của trọng số.

Ví dụ, trên nền protein động vật, trung bình theo điều kiện là 0,297 log₁₀ CFU, trong khi trung bình đều bài đạt 0,908 log₁₀ CFU. Chênh lệch này phản ánh trực tiếp ảnh hưởng của việc P02 đóng góp 36 trong tổng số 38 điều kiện thuộc phân nhóm.

Việc chọn một kết quả đại diện cho mỗi bài giúp giảm lặp giả nhưng cũng làm mất một phần biến thiên nội bài. Trong các nghiên cứu tiếp theo, mô hình phân cấp có thể được xem xét khi có đủ số nghiên cứu độc lập và thông tin về cấu trúc phụ thuộc.

## 4. Bài học về giới hạn phát hiện và dữ liệu kiểm duyệt

Một khó khăn quan trọng là cách xử lý các kết quả được báo cáo dưới giới hạn phát hiện (LOD) hoặc dưới dạng không phát hiện (ND).

Khi số lượng vi sinh sau xử lý thấp hơn giới hạn phát hiện, mức giảm vi sinh chỉ có thể được xác định đến một cận dưới. Trên thang đo mức giảm, đây là hiện tượng kiểm duyệt phải.

Việc gán ND bằng 0 tạo ra vấn đề khi tính logarit và có thể làm sai lệch mức giảm. Việc sử dụng cận dưới như một giá trị chính xác trong mọi phép phân tích cũng làm mất thông tin về sự bất định của phép đo.

Dự án phân biệt ba cách sử dụng dữ liệu.

| Mục đích | Cách xử lý |
|---|---|
| Mô tả phân bố | Báo cáo cận dưới và giữ cờ kiểm duyệt. |
| So sánh liên tục không kiểm duyệt | Sử dụng 20 nghiên cứu có kết quả không bị kiểm duyệt phải. |
| Hồi quy đa biến Tobit | Giữ hai quan sát kiểm duyệt trong tập 16 nghiên cứu và sử dụng đóng góp xác suất phù hợp trong hàm hợp lý. |
| Phân loại 3-log | Xác định nhãn đạt khi cận dưới đã bằng hoặc vượt ngưỡng. |

P15 và P21 có cận dưới lần lượt là 4,0 và 6,0 log₁₀ CFU. Hai nghiên cứu này cung cấp thông tin chắc chắn về việc đạt ngưỡng 3-log, dù mức giảm chính xác chưa được xác định.

Bài học phương pháp là kiểm duyệt và cắt cụt có cơ chế quan sát khác nhau. Một nghiên cứu có giá trị bị kiểm duyệt vẫn cung cấp thông tin và có thể đóng góp vào quá trình ước lượng nếu mô hình biểu diễn đúng cơ chế đo lường.

## 5. Bài học về lựa chọn mô hình và kiểm chứng ngoài mẫu

### 5.1. Ý nghĩa của hệ số hồi quy

Kết quả so sánh liên tục cho thấy mức giảm trung bình của nhóm huyền phù hoặc xử lý tại chỗ cao hơn nhóm thực phẩm rắn khoảng 2,313 log₁₀ CFU, với KTC 95% Welch từ 1,026 đến 3,601 và p = 0,0017.

Sau khi điều chỉnh pH và thời gian tiếp xúc, hệ số nhóm thực phẩm rắn bằng −1,720 trong OLS và −1,998 trong Tobit. Hai phương pháp đều cho thấy mối liên hệ âm giữa nhóm nền rắn xử lý ngoài mẫu và mức giảm vi sinh.

Tuy nhiên, biến nhóm nền đồng thời phản ánh nhiều khác biệt về thiết kế xử lý. Việc điều chỉnh hai biến đồng hành chưa đủ để tách riêng tác động nhân quả của từng thành phần.

### 5.2. Phát hiện R² ngoài mẫu âm

| Mô hình | R² trong mẫu | R² LOOCV | RMSE LOOCV | MAE LOOCV |
|---|---:|---:|---:|---:|
| OLS | 0,371 | −0,236 | 1,596 | 1,387 |
| Tobit | 0,291 | −0,472 | 1,741 | 1,466 |

Một trong những kết quả có ảnh hưởng lớn nhất đến cách diễn giải đề tài là R² ngoài mẫu âm ở cả hai mô hình, dù hệ số nhóm nền có ý nghĩa thống kê trong phân tích điều chỉnh.

Kết quả này khiến việc đánh giá mô hình phải dựa trên đúng mục đích sử dụng. Hệ số hồi quy và khoảng tin cậy phục vụ câu hỏi suy luận. Sai số ngoài mẫu, hiệu chuẩn và phân tích sai số phân loại phục vụ câu hỏi dự báo.

Trong phạm vi MT2, Tobit có giá trị vì tận dụng được thông tin kiểm duyệt và cho phép ước lượng mối liên hệ đã điều chỉnh. Việc đánh giá LOOCV cho thấy giới hạn khi chuyển từ mục tiêu này sang dự báo một nghiên cứu mới.

### 5.3. Giá trị của mô hình tham chiếu đơn giản

Ban đầu, AUROC bằng 0,733 có thể tạo ấn tượng rằng mô hình đã phân biệt tương đối tốt khả năng đạt 3-log. Tuy nhiên, ba kết quả bổ sung đã thay đổi cách đánh giá.

- KTC 95% bootstrap của AUROC rất rộng, từ 0,417 đến 1,000.
- Brier score của Tobit bằng 0,2003, cao hơn mức 0,1918 khi chỉ sử dụng nhóm nền.
- Trên nhóm thực phẩm rắn, cả hai trường hợp đạt ngưỡng đều bị dự báo âm tính giả.

Việc thiết lập
 một mô hình tham chiếu đơn giản giúp xác định phần giá trị dự báo tăng thêm khi đưa pH và thời gian tiếp xúc vào mô hình. Trong tập dữ liệu hiện tại, các biến này chưa cải thiện điểm Brier so với phương án chỉ sử dụng nhóm nền.

Bài học rút ra là độ phức tạp của mô hình cần được đánh giá thông qua giá trị gia tăng ngoài mẫu, đồng thời cân nhắc chi phí thu thập các biến đầu vào và hậu quả của từng loại sai số.

## 6. Bài học về tính đại diện và khả năng khái quát hóa

### 6.1. Dữ liệu thiếu có thể làm thay đổi quần thể nghiên cứu

Việc giới hạn phân tích hồi quy ở các nghiên cứu có đủ biến đồng hành đã làm giảm cỡ mẫu từ 22 xuống 16 bài. Đáng chú ý, cả ba nghiên cứu trên nền thực phẩm giàu protein động vật (P02, P33 và P35) đều thiếu thông tin pH.

Hệ quả là nhóm thực phẩm này hoàn toàn vắng mặt trong tập dữ liệu dùng để ước lượng Tobit. Đây là hạn chế về tính đại diện có ảnh hưởng trực tiếp đến phạm vi diễn giải của MT2.

Ngay cả khi giả định dữ liệu thiếu ngẫu nhiên có điều kiện (MAR) được sử dụng trong một phân tích bổ sung, mức độ thiếu thông tin tập trung theo nhóm nền vẫn đặt ra khó khăn đối với việc nhận diện phân bố pH ở nhóm động vật.

Vì vậy, các kết quả hồi quy hiện tại chưa đủ cơ sở để ngoại suy sang thịt và thủy sản chưa đo pH.

### 6.2. Trung bình phụ thuộc vào đơn vị phân tích

| Nhóm nền | Trung bình trên toàn bộ điều kiện | Trung bình đều bài từ các điều kiện | Trung bình kết quả chính cấp bài |
|---|---:|---:|---:|
| Thực phẩm giàu protein động vật | 0,297 | 0,908 | 0,886 |
| Vỏ trứng xử lý tại chỗ | 2,441 | 3,135 | 3,665 |
| Rau quả và thực phẩm thực vật | 1,591 | 1,436 | 1,750 |
| Huyền phù vi sinh vật | 2,837 | 3,123 | 4,124 |

*Đơn vị: log₁₀ CFU. Các giá trị chịu kiểm duyệt được biểu diễn bằng cận dưới trong thống kê mô tả.*

Sự khác biệt giữa ba cột phản ánh ba đại lượng nghiên cứu riêng biệt. Trung bình trên toàn bộ điều kiện chịu ảnh hưởng của số điều kiện mà mỗi bài công bố. Trung bình đều bài khắc phục sự mất cân đối về trọng số bằng cách tính trung bình nội bài trước khi tổng hợp. Trung bình kết quả chính cấp bài phụ thuộc vào quy tắc lựa chọn kết quả đại diện.

Trường hợp P02 minh họa rõ ảnh hưởng của trọng số. Nghiên cứu này đóng góp 36 trong tổng số 38 điều kiện thuộc nhóm thực phẩm giàu protein động vật. Nếu coi mỗi điều kiện có trọng số ngang nhau, kết quả tổng hợp của nhóm gần như bị chi phối bởi một công bố.

Bài học phương pháp luận là phải xác định đại lượng cần ước lượng trước khi lựa chọn cách tổng hợp dữ liệu và trình bày rõ mẫu số của từng kết quả.

## 7. Định hướng phát triển tiếp theo

### 7.1. Hoàn thiện cơ sở dữ liệu nghiên cứu

Ưu tiên tiếp theo là mở rộng cơ sở dữ liệu theo hướng giảm sự mất cân đối giữa các nhóm nền và cải thiện khả năng truy xuất nguồn gốc.

| Hạn chế hiện tại | Hướng phát triển | Tiêu chí đánh giá |
|---|---|---|
| Thiếu pH ở toàn bộ nhóm protein động vật | Bổ sung các công bố có thông tin hóa lý đầy đủ và xác minh dữ liệu còn thiếu từ nguồn gốc | Có đại diện thực phẩm động vật trong tập phân tích đa biến |
| Khác biệt về đối chứng giữa các nghiên cứu | Chuẩn hóa cách mã hóa nhóm đối chứng nước, PBS và không xử lý | Mỗi kết quả có đối chứng tham chiếu xác định được |
| Thiếu thông tin về giới hạn phát hiện | Trích xuất riêng LOD, đơn vị đo và chiều kiểm duyệt | Phân biệt được giá trị quan sát, giá trị xấp xỉ và cận dưới |
| Số điều kiện giữa các bài mất cân đối | Duy trì cấu trúc dữ liệu phân cấp theo bài và điều kiện | Truy xuất được đóng góp của từng nghiên cứu vào kết quả tổng hợp |
| Thiếu dữ liệu xác nhận độc lập | Bổ sung tập nghiên cứu ngoài mẫu theo tiêu chí xác định trước | Đánh giá được sai số dự báo và hiệu chuẩn trên dữ liệu độc lập |

### 7.2. Phát triển mô hình thống kê

Khi số nghiên cứu độc lập tăng lên, có thể xem xét mô hình phân cấp để khai thác thông tin ở cấp điều kiện trong khi vẫn tính đến tương quan nội bài. Cấu trúc này đặc biệt phù hợp với các nghiên cứu như P02, P05 và P10, nơi nhiều điều kiện được báo cáo trong cùng một công bố.

Ba hướng phát triển cần được ưu tiên:

1. **Mô hình hóa dữ liệu chịu kiểm duyệt.** Duy trì thông tin về giới hạn phát hiện trong hàm hợp lý và đánh giá độ nhạy đối với giả định phân phối của sai số.
2. **Phân tích cơ chế thiếu dữ liệu.** Khảo sát mối liên hệ giữa khả năng báo cáo pH với nền thực phẩm, năm công bố và đặc điểm nghiên cứu. Chỉ xem xét bù dữ liệu khi có đủ thông tin hỗ trợ giả định về cơ chế thiếu.
3. **Xác nhận khả năng dự báo.** Phân chia dữ liệu theo nghiên cứu, so sánh với mô hình tham chiếu đơn giản và đánh giá đồng thời sai số liên tục, khả năng phân biệt, hiệu chuẩn và sai số theo nhóm nền.

Với quy mô hiện tại, việc tăng số biến giải thích có thể làm tăng phương sai ước lượng. Tập Tobit chỉ gồm 16 nghiên cứu cho ba hệ số góc, tương ứng 5,33 nghiên cứu trên mỗi biến giải thích. Vì vậy, ưu tiên trước mắt là bổ sung dữ liệu độc lập và cải thiện chất lượng đo lường.

### 7.3. Định hướng nghiên cứu PAW trên thực phẩm động vật

Khoảng trống bằng chứng đáng chú ý nhất nằm ở nhóm thực phẩm giàu protein động vật. Cả ba nghiên cứu P02, P33 và P35 đều thiếu thông tin pH cần thiết cho phân tích đa biến. Đồng thời, không có kết quả chính nào trong ba nghiên cứu này đạt mức giảm 3,0 log₁₀ CFU.

Một hướng nghiên cứu tiếp theo là đánh giá khả năng ứng dụng nước hoạt hóa plasma (plasma-activated water, PAW) tại chỗ với cấu hình hai đầu phun trực tiếp trên nền thịt và thủy sản. Đây là giả thuyết kỹ
 thuật cần được kiểm chứng bằng thực nghiệm độc lập. Dữ liệu hiện có chưa cho phép kết luận về hiệu quả của cấu hình này trên từng loại thực phẩm.

Nghiên cứu tiếp theo cần chuẩn hóa đối chứng nước để phân biệt phần thay đổi do tác động rửa cơ học với phần thay đổi liên quan đến PAW. Việc định lượng các dạng oxy và nitơ hoạt tính (reactive oxygen and nitrogen species, RONS) cùng với pH sẽ giúp mô tả đầy đủ hơn đặc tính hóa học của PAW và hỗ trợ diễn giải sự khác biệt giữa các nghiên cứu.

Các tiêu chí đánh giá cần bao gồm hiệu quả vi sinh, chất lượng thực phẩm, độ ổn định của kết quả giữa các lô độc lập và độ bất định của phép đo. Việc đánh giá an toàn phải do đơn vị chuyên môn có đủ năng lực thực hiện.

## 8. Kết luận phản tư

Bài học quan trọng nhất của dự án là chất lượng suy luận phụ thuộc trực tiếp vào cách xác định đơn vị phân tích, truy xuất dữ liệu gốc và biểu diễn độ bất định. Những sai khác tưởng như nhỏ trong quá trình đọc bảng, lựa chọn đối chứng hoặc xử lý giới hạn phát hiện có thể làm thay đổi kết quả phân tích và phạm vi diễn giải.

Sau khi điều chỉnh pH và thời gian tiếp xúc, hệ số của nhóm thực phẩm rắn xử lý bằng PAW tạo ngoài hệ vẫn mang dấu âm trong cả OLS và Tobit. Tuy nhiên, kết quả LOOCV cho thấy cả hai mô hình đều có $R^2$ ngoài mẫu âm. Sự khác biệt này giúp làm rõ giới hạn giữa suy luận thống kê và dự báo trên nghiên cứu mới.

Giá trị thực tiễn của dự án nằm ở việc xác định những khác biệt cần được giải thích, những nhóm còn thiếu bằng chứng và những giả thuyết cần kiểm chứng tiếp theo. Việc công khai các kết quả bất lợi cho mô hình, bao gồm sai số dự báo, hạn chế hiệu chuẩn và thiên lệch theo nhóm nền, là một phần thiết yếu của tính trung thực khoa học.
