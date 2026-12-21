# KHAI BÁO SỬ DỤNG TRÍ TUỆ NHÂN TẠO TRONG NGHIÊN CỨU

**Sinh viên thực hiện:** Phạm Trường Giang, Nguyễn Tiến Lộc  
**Mã số sinh viên:** 202414495, 202414537  
**Giảng viên hướng dẫn:** TS. Trần Anh Vũ

## 1. Phạm vi sử dụng trí tuệ nhân tạo

Trong quá trình thực hiện dự án phân tích thứ cấp hiệu quả giảm vi sinh vật của nước hoạt hóa plasma (PAW), sinh viên đã sử dụng các công cụ trí tuệ nhân tạo (AI) ở **mức độ cao và sâu** trên hầu hết công đoạn kỹ thuật và biên tập tài liệu — phù hợp với nhật ký prompt gốc lưu tại `prompts/raw_prompts/`. Cụ thể, AI đã trực tiếp tạo các bản nháp ban đầu cho: (1) mã nguồn Python phân tích và notebook tái lập, (2) tám biểu mẫu học thuật (`01–08`), (3) bản thảo toàn văn bài báo IMRaD, (4) tình huống giảng dạy `CASE_STUDY.md`, (5) kịch bản dựng slide thuyết trình HUST, và (6) các vòng phản biện/tự chấm giả lập theo rubric.

Sinh viên trực tiếp nắm quyền sở hữu học thuật và thực hiện kiểm chứng độc lập toàn bộ đầu ra của AI trước khi chốt bản nộp, cụ thể:
- **Kiểm toán sơ cấp 40/40 công bố PDF gốc:** Xác minh từng DOI qua Crossref, kiểm tra số liệu bảng/hình gốc — phát hiện 8 ô in trùng ở `P02`, hiệu chỉnh thời gian tiếp xúc `20 phút` từ trang 16 của `P08`, xác nhận số lần lặp gốc ở `P08` (tr. 17) và `P15` (tr. 5), và tách `P23` do mâu thuẫn pH nội tại.
- **Quyết định thiết kế thống kê:** Ấn định đơn vị suy luận 1 bài = 1 đại diện nhằm chống giả lặp (*pseudoreplication*), bảo toàn kiểm duyệt phải cho `P15` và `P21` bằng Tobit MLE, và đối chiếu toàn bộ số liệu CSV/JSON.
- **Sửa sai sót kỹ thuật của AI:** Phát hiện và hiệu chỉnh trực tiếp các lỗi do bản nháp AI tạo ra, bao gồm từ khóa thực phẩm ghi nhầm vào cột vi sinh vật ở `docs/03` (`P27–P38`), nhận định sai về việc không định lượng được đóng góp sai số LOOCV của `P11` và `P26`, và lỗ hổng tái lập/lệch mã băm sau khi chạy lại notebook.

| Công cụ | Phiên bản hoặc cấu hình | Vai trò thực tế và phạm vi tạo nháp của AI | Cơ chế kiểm chứng độc lập của sinh viên |
|---|---|---|---|
| Antigravity | Môi trường tác nhân lập trình của dự án | Điều phối quy trình, tạo bản nháp mã Python/notebook/DOCX/PPTX, tổng hợp biểu mẫu, chạy kiểm tra tái lập và phản biện đối chiếu | Chạy lại mã trên bản sao sạch, đối chiếu trực tiếp CSV/JSON với PDF gốc và kiểm tra bằng mắt các bảng biểu, hình vẽ |
| Codex | `gpt-6.3-astra`, reasoning `xhigh` | Đề xuất mô hình thống kê, tạo nháp bài báo khoa học IMRaD, Case Study, 8 biểu mẫu và chấm phản biện giả lập theo rubric | Đối chiếu lại từng công bố gốc, kiểm chứng lại mọi lập luận và kết quả Python (như kiểm tra lại lỗi `P11`/`P26` và loại trừ `P26`) |
| Python | Môi trường ảo `.venv` của dự án | Thực thi thuật toán thống kê, tính khoảng tin cậy, bootstrap, kiểm định hoán vị và đánh giá chéo | Kiểm tra đầu vào CSV, đối chiếu `baseline_checks` và xác nhận tính nhất quán giữa bảng và JSON |

Python được liệt kê để làm rõ vai trò của môi trường tính toán trong quy trình kiểm chứng. Các giá trị thống kê trong báo cáo được lấy từ kết quả thực thi mã.

## 3. Quy trình kiểm chứng dữ liệu và kết quả

### 3.1. Đối chiếu toàn bộ tài liệu nguồn

Quy trình kiểm chứng của dự án bao phủ 40/40 tài liệu PDF gốc, tương ứng 100% tập tài liệu được rà soát. Các nội dung cần đối chiếu gồm mã nghiên cứu, bảng hoặc hình chứa dữ liệu, đối tượng khảo sát, nhóm đối chứng, thời gian tiếp xúc, pH, đơn vị đo, kết quả giảm vi sinh vật và thông tin về giới hạn phát hiện.

Quá trình rà soát tập trung vào những trường hợp có nguy cơ làm thay đổi kết quả định lượng, đặc biệt là dữ liệu in trùng, giá trị đọc xấp xỉ từ hình, thông tin mâu thuẫn giữa các phần của công bố và kết quả dưới giới hạn phát hiện.

Tỷ lệ kiểm tra 100% phản ánh phạm vi tài liệu đã được đối chiếu. Độ chính xác của từng phép đo vẫn phụ thuộc vào chất lượng báo cáo của nghiên cứu gốc.

### 3.2. Kiểm chứng cấu trúc dữ liệu

| Nội dung kiểm tra | Quy tắc áp dụng | Kết quả hoặc bằng chứng đối chiếu |
|---|---|---|
| Phân biệt đơn vị phân tích | Tách điều kiện thực nghiệm khỏi kết quả chính cấp nghiên cứu | 120 điều kiện thuộc 22 nghiên cứu trong dữ liệu mô tả |
| Kiểm soát lặp giả | Mỗi nghiên cứu đóng góp một kết quả chính trong phân tích liên nghiên cứu | 22 kết quả chính cho phân tích nhị phân |
| Xử lý giới hạn phát hiện | Giữ thông tin kiểm duyệt và cận dưới của mức giảm | Hai kết quả chính bị kiểm duyệt phải, P15 và P21 |
| Phân tích liên tục | Phân biệt kết quả quan sát được với kết quả chỉ biết cận dưới | 20 nghiên cứu không bị kiểm duyệt trong so sánh liên tục |
| Hồi quy đa biến | Kiểm tra sự đầy đủ của các biến giải thích trước khi ước lượng | OLS gồm 14 nghiên cứu, Tobit gồm 16 nghiên cứu |
| Đánh giá dự báo | Tách kết quả trong mẫu khỏi dự báo khi loại từng nghiên cứu | Chỉ số hồi quy ngoài mẫu trên 14 kết quả không bị kiểm duyệt và phân loại trên 16 nghiên cứu |
| Phân tích độ nhạy | Kiểm tra ảnh hưởng của cách định nghĩa kết quả và trường hợp sát ngưỡng | Phân tích P14 trên cả tập 22 nghiên cứu và tập LOOCV gồm 16 nghiên cứu |

### 3.3. Kiểm chứng bằng mã tính toán

Các phép tính được kiểm tra bằng cách đối chiếu kết quả giữa mã phân tích và kết quả tham chiếu trên những đại lượng dùng chung.

| Đại lượng | Kết quả kiểm tra | Diễn giải |
|---|---:|---|
| Thống kê dùng chung | `shared_statistics_agree = true` | Các đại lượng được đối chiếu đạt điều kiện nhất quán của chương trình kiểm tra |
| Hệ số nền rắn OLS | −1,7204711863 | Trùng với hệ số tham chiếu ở độ chính xác được lưu |
| Sai khác tuyệt đối lớn nhất của hệ số OLS khi loại từng nghiên cứu | 2,73 × 10⁻¹⁴ | Sai khác ở mức làm tròn số thực |
| Hệ số nền rắn Tobit | −1,9984198855 | Gần với giá trị tham chiếu −1,9984199055 |
| Sai khác tuyệt đối lớn nhất của hệ số Tobit khi loại từng nghiên cứu | 2,90 × 10⁻⁷ | Sai khác nhỏ giữa các lần tối ưu số |
| Bootstrap OLS | 10.000/10.000 mẫu hợp lệ | Đủ số mẫu hợp lệ theo thiết kế |
| Bootstrap Tobit | 10.000/10.003 mẫu hợp lệ | Ba mẫu bị loại do ma trận thiết kế của phần không kiểm duyệt thiếu hạng |

Nguồn đối chiếu trong kết quả JSON gồm `baseline_checks`, `models.ols.coefficients.is_solid_offsite` và `models.tobit.coefficients.is_solid_offsite`. Toàn bộ nhật ký và prompt nguyên văn đã loại đường dẫn máy được lưu tại `prompts/raw_prompts/`.

Sự nhất quán số học giúp phát hiện lỗi triển khai và sai khác giữa các phiên bản phân tích. Tính phù hợp của mô hình vẫn cần được đánh giá thông qua giả định thống kê, cấu trúc dữ liệu và mục tiêu nghiên cứu.

## 4. Những sai sót đã phát hiện và khắc phục

Trong các vòng làm việc có sự hỗ trợ của AI, một số đề xuất hoặc kết quả trung gian cần được sửa sau khi đối chiếu tài liệu và thực thi mã. Bảng dưới đây ghi nhận những vấn đề có ảnh hưởng trực tiếp đến khả năng truy xuất, tính đúng đắn của dữ liệu hoặc diễn giải khoa học.

| Mã | Sai sót hoặc vấn đề phát hiện | Cách phát hiện | Biện pháp khắc phục | Ảnh hưởng khoa học hoặc kỹ thuật |
|---|---|---|---|---|
| AI-01 | Liên kết trung gian của `consensus.app` xuất hiện trong quá trình tổng hợp tài liệu và bị chặn khi truy cập | Kiểm tra khả năng truy xuất nguồn trích dẫn | Thay liên kết trung gian bằng DOI của công bố gốc đã kiểm chứng | Cải thiện khả năng truy xuất và kiểm tra độc lập tài liệu tham khảo |
| AI-02 | Tám ô dữ liệu in trùng trong P02 có nguy cơ được trích xuất như các quan sát riêng biệt | Đối chiếu cấu trúc bảng và nội dung PDF gốc | Nhận diện phần in trùng và hiệu chỉnh dữ liệu trích xuất | Hạn chế đếm lặp và việc tăng trọng số ngoài ý muốn của P02 |
| AI-03 | Thời gian liên quan đến điều kiện được lựa chọn trong P08 cần hiệu chỉnh về 20 phút | Đọc lại nội dung phương pháp và kết quả của công bố | Cập nhật trường thời gian theo nguồn gốc và kiểm tra lại dữ liệu phân tích | Hạn chế sai số ở biến giải thích thời gian tiếp xúc |
| AI-04 | Thông tin pH trong P23 có sự mâu thuẫn giữa các phần của tài liệu | So sánh các vị trí báo cáo pH trong PDF | Ghi nhận mâu thuẫn và tránh sử dụng giá trị chưa được xác nhận như một phép đo chắc chắn | Hạn chế sai lệch do lựa chọn tùy ý giá trị đầu vào |
| AI-05 | Cách diễn giải ban đầu có nguy cơ đồng nhất kết quả không phát hiện được với giá trị bằng 0 | Rà soát quy tắc xử lý `ND` và LOD | Giữ thông tin giới hạn phát hiện và biểu diễn mức giảm bằng cận dưới khi thích hợp | Tránh tạo ra độ chính xác giả và sai lệch ở phần đuôi phân phối |
| AI-06 | Các điều kiện trong cùng một bài có nguy cơ được xem như các nghiên cứu độc lập | Phản biện cấu trúc dữ liệu và số điều kiện của P02, P05, P10 | Tách phân tích mô tả cấp điều kiện khỏi suy luận cấp nghiên cứu | Hạn chế lặp giả và việc thu hẹp sai số chuẩn một cách giả tạo |
| AI-07 | Lỗi liên quan đến `TemporaryDirectory` và `.replace()` khi tệp còn bị khóa quyền trên Windows | Thực thi mã và kiểm tra lỗi thao tác tệp | Loại bỏ cách xử lý tệp tạm gây xung đột quyền truy cập và điều chỉnh quy trình ghi kết quả | Cải thiện khả năng tái thực thi trên môi trường Windows |
| AI-08 | Việc diễn giải hệ số hồi quy có ý nghĩa thống kê có nguy cơ dẫn đến đánh giá quá cao khả năng dự báo | Đối chiếu kết quả trong mẫu với LOOCV | Báo cáo riêng hiệu năng ngoài mẫu, bao gồm $R^2$ âm của cả hai mô hình | Phân biệt mục tiêu suy luận MT2 với mục tiêu dự báo |
| AI-09 | AUROC có nguy cơ được sử dụng làm bằng chứng duy nhất cho giá trị ứng dụng | Bổ sung đánh giá hiệu chuẩn, Brier, mô hình tham chiếu và sai số theo nhóm nền | Báo cáo đồng thời khả năng phân biệt, hiệu chuẩn, FP, FN và độ nhạy P14 | Hạn chế kết luận vượt quá bằng chứng về khả năng phân loại |
| AI-10 | Lỗi đường dẫn cứng trên máy cục bộ và phụ thuộc tệp trung gian `output/stats_results.json` khi chạy trên máy sạch | Thử nghiệm tái lập từ đầu trên bản sao sạch của kho dữ liệu | Chuyển sang đường dẫn tương đối theo gốc kho và tự động tái sinh `stats_results.json` khi thiếu | Đảm bảo 3/3 notebook và 22/22 đoạn mã Case Study chạy 100% trên máy sạch |
| AI-11 | 9/20 nhận định trong Claim Register và 8 khóa JSON trong Case Study trỏ sai tên khóa (`models_loocv`), thiếu KTC 95% cho LOOCV/Brier/Wilson | Kiểm toán tự động khóa JSON trên `biomed_stats_v2.json` | Sửa đúng đường dẫn `models.*`, loại 5 dòng tổng kết sai cột CSV, bổ sung bootstrap/Wilson 95% CI và `p26_bacteria_only_sensitivity` | 100% nhận định khoa học và mã minh họa truy xuất đúng số liệu tính toán |
| AI-12 | Mâu thuẫn thuật ngữ SAP giữa `docs/05` và Slide 10, chưa thống nhất MT3 giữa báo cáo và slide | Rà soát chéo toàn bộ báo cáo, biểu mẫu và bài thuyết trình | Phân tách khung chuẩn hóa với độ nhạy sau kiểm toán, thống nhất MT1–MT3 và cập nhật đầy đủ Bảng 1–2 của `docs/03` từ 22 PDF | Loại bỏ mâu thuẫn tài liệu và củng cố tính minh bạch học thuật |
| AI-13 | Bảng 2 `docs/03` còn ghi tên thực phẩm (`P27–P38`) ở cột vi sinh vật; `docs/06` cho rằng chưa định lượng được sai số `P11`/`P26`; thiếu KTC 95% cho AUPRC/AP/F1; Check 10 lệch hash `.ipynb` sau khi chạy lại notebook | Rà soát phản hồi chấm bài cập nhật và đối chiếu trực tiếp PDF gốc (`P08`, `P15`), CSV `species` và phần dư LOOCV | Sửa cột vi sinh vật `P01–P38` và cỡ mẫu lặp `P08`/`P15`; tính `loocv_error_contributions` (`P11+P26 = 58,92%` SSE Tobit) và KTC 95% bootstrap cho AUPRC/AP/F1; chuẩn hóa so sánh nội dung `.ipynb` khi chạy lại trên máy sạch | Loại bỏ toàn bộ sai sót định lượng, minh bạch hóa SAP và phạm vi dùng AI, đảm bảo kiểm tra tái lập đạt 10/10 trước và sau khi chạy notebook |

Các vấn đề xuất phát từ nội dung công bố gốc, chẳng hạn dữ liệu in trùng hoặc thông tin pH mâu thuẫn, được phân biệt với sai sót do AI trích xuất và diễn giải. Việc ghi nhận cả hai nhóm giúp xác định đầy đủ nguồn bất định trong quá trình xây dựng dữ liệu.

## 5. Các quyết định phương pháp do sinh viên chịu trách nhiệm

Sau quá trình đối chiếu và phản biện, các quyết định sau được sử dụng trong báo cáo.

1. **Đơn vị suy luận.** Sử dụng kết quả chính cấp nghiên cứu trong các so sánh liên nghiên cứu và hồi quy đa biến. Các điều kiện thực nghiệm được khai thác riêng cho mục đích mô tả và phân tích nội bài.
2. **Dữ liệu dưới giới hạn phát hiện.** Giữ thông tin kiểm duyệt phải trên thang mức giảm log₁₀ CFU. Các kết quả chỉ biết cận dưới được xử lý theo phạm vi thông tin quan sát được.
3. **Dữ liệu thiếu.** Công khai sự thiếu hụt pH theo nhóm nền và giới hạn khả năng đại diện của tập phân tích đầy đủ biến. Giả định MAR được xem xét như một giả định cần đánh giá.
4. **Suy luận thống kê.** Báo cáo đồng thời ước lượng điểm, kích thước hiệu ứng, khoảng tin cậy và các phân tích độ nhạy phù hợp.
5. **Đánh giá mô hình.** Phân biệt hệ số liên hệ có điều chỉnh với hiệu năng dự báo ngoài mẫu. Báo cáo các kết quả bất lợi cho mô hình cùng với những kết quả có ý nghĩa thống kê.
6. **An toàn thực phẩm.** Giới hạn phạm vi sử dụng kết quả ở phân tích thứ cấp và hỗ trợ xây dựng giả thuyết nghiên cứu. Quyết định phê duyệt xuất lô thuộc trách nhiệm của người có thẩm quyền dựa trên kiểm nghiệm vi sinh trực tiếp và các tiêu chuẩn áp dụng.

## 6. Kiểm chứng tài liệu tham khảo

Các nguồn phương pháp luận được truy xuất bằng DOI gốc để người đọc có thể kiểm tra trực tiếp công bố khoa học.

| Tài liệu | Nội dung sử dụng | DOI |
|---|---|---|
| Geroldinger et al. (2023) | Giới hạn và thiên lệch có thể phát sinh khi đánh giá hiệu năng dự báo bằng LOOCV | [10.1186/s41512-023-00146-0](https://doi.org/10.1186/s41512-023-00146-0) |
| Newcombe (1998) | Ước lượng khoảng tin cậy cho chênh lệch giữa hai tỷ lệ độc lập | [10.1002/(SICI)1097-0258(19980430)17:8&lt;873::AID-SIM779&gt;3.0.CO;2-I](https://doi.org/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C873%3A%3AAID-SIM779%3E3.0.CO%3B2-I) |
| Sterne et al. (2009) | Giả định về cơ chế thiếu dữ liệu, khả năng áp dụng và giới hạn của bù dữ liệu đa lần | [10.1136/bmj.b2393](https://doi.org/10.1136/bmj.b2393) |

## 7. Quyền riêng tư và trách nhiệm sử dụng dữ liệu

Dữ liệu nghiên cứu được tổng hợp từ các công bố khoa học mở ở cấp nhóm và cấp điều kiện thực nghiệm. Tập dữ liệu phân tích không chứa thông tin sức khỏe cá nhân có thể định danh (PHI) hoặc thông tin nhận dạng cá nhân (PII) của đối tượng nghiên cứu.

Mã nguồn của dự án không chứa khóa API. Thông tin định danh của sinh viên và giảng viên được sử dụng theo mẫu khai báo của báo cáo.

## 8. Giới hạn của quá trình kiểm chứng có hỗ trợ AI

Các công cụ AI có thể cùng đưa ra một nhận định sai khi dựa trên cùng nguồn dữ liệu chưa chính xác hoặc cùng một giả định phương pháp. Vì vậy, sự đồng thuận giữa các công cụ chỉ được sử dụng như một bước rà soát bổ sung.

Việc đối chiếu tài liệu gốc, kiểm tra mã tính toán và đánh giá tính hợp lý của kết quả là cơ sở để chấp nhận hoặc bác bỏ từng đề xuất. Những giới hạn còn tồn tại của dự án gồm cỡ mẫu nhỏ, tính không đồng nhất giữa các nghiên cứu, kết quả đọc xấp xỉ, dữ liệu bị kiểm duyệt và sự thiếu đại diện của một số nhóm nền trong mô hình đa biến.

## 9. Cam kết học thuật

Tôi xác nhận đã khai báo phạm vi sử dụng AI trong quá trình thực hiện nghiên cứu. Tôi chịu trách nhiệm về dữ liệu được lựa chọn, phương pháp phân tích, tính chính xác của nội dung trình bày và các kết luận khoa học trong báo cáo.

Tôi cam kết duy trì khả năng truy xuất từ các tuyên bố khoa học đến tài liệu nguồn và kết quả tính toán, công khai những sai sót đã phát hiện, trình bày đầy đủ các giới hạn của nghiên cứu và tuân thủ quy định về liêm chính học thuật của cơ sở đào tạo.

**Sinh viên thực hiện:** Phạm Trường Giang, Nguyễn Tiến Lộc  
**Mã số sinh viên:** 202414495, 202414537  
**Giảng viên hướng dẫn:** TS. Trần Anh Vũ  
**Ngày xác nhận:** ……/……/…………  
**Chữ ký sinh viên:** ........................................................
