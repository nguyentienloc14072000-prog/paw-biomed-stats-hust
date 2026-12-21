# TỔNG QUAN TÀI LIỆU VÀ MA TRẬN BẰNG CHỨNG KHOA HỌC

## 1. Thông tin đề tài

**Tên đề tài:** Đánh giá hiệu quả bất hoạt vi sinh vật của nước hoạt hóa plasma (Plasma-Activated Water – PAW) trên các nền mẫu thực phẩm rắn.

**Sinh viên thực hiện:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537) | **Giảng viên hướng dẫn:** TS. Trần Anh Vũ

### 1.1. Mục tiêu tổng quan

Tổng hợp và đánh giá bằng chứng thực nghiệm về hiệu quả bất hoạt vi sinh vật của nước hoạt hóa plasma (PAW), tập trung vào sự biến thiên của mức giảm mật độ vi sinh vật giữa các nền mẫu, phương thức xử lý và nhóm đối chứng. Tổng quan đặc biệt chú trọng khả năng chuyển giao kết quả từ mô hình huyền phù lỏng sang thực phẩm rắn trong điều kiện ứng dụng thực tế.

### 1.2. Câu hỏi nghiên cứu

- Hiệu quả bất hoạt vi sinh vật được báo cáo trong các nghiên cứu PAW biến thiên như thế nào giữa huyền phù lỏng, vỏ trứng và thực phẩm rắn?
- Đặc điểm nền mẫu và phương thức triển khai PAW ảnh hưởng như thế nào đến khả năng so sánh kết quả giữa các công bố?
- Việc lựa chọn nhóm đối chứng và cách biểu diễn mức giảm mật độ vi sinh vật tác động như thế nào đến diễn giải bằng chứng?

### 1.3. Phạm vi tổng quan

Đơn vị phân tích là một công bố thực nghiệm độc lập. Chỉ tiêu tổng hợp chính là mức giảm mật độ vi sinh vật trên thang logarit cơ số 10 (log₁₀ CFU), gắn với nền mẫu, đối tượng khảo sát, phương thức xử lý và nhóm đối chứng tương ứng. Mỗi công bố đóng góp một giá trị đại diện vào ma trận nhằm hạn chế việc một nghiên cứu có nhiều nghiệm thức chi phối kết quả tổng hợp.

## 2. Chiến lược tìm kiếm và sàng lọc tài liệu

### 2.1. Nguồn dữ liệu và thiết kế tìm kiếm

Tài liệu được thu thập từ cơ sở dữ liệu OpenAlex, giới hạn trong các công bố truy cập mở (Open Access – OA) để bảo đảm khả năng tiếp cận và đối chiếu toàn văn PDF. Quá trình tìm kiếm được triển khai thành hai đợt bổ sung cho nhau.

| Đợt tìm kiếm | Phạm vi | Mã định danh | Số công bố |
|---|---|---|---:|
| Đợt 1 | PAW tổng quát, hiệu quả kháng vi sinh vật và các mô hình thực nghiệm liên quan | P01–P26 | 26 |
| Đợt 2 | Ứng dụng PAW trên thực phẩm rắn, tập trung vào thực phẩm giàu đạm và nông sản | P27–P40 | 14 |
| **Tổng cộng** | **Tập tài liệu đưa vào thẩm định** | **P01–P40** | **40** |

Đợt thứ nhất cung cấp cơ sở để nhận diện các dạng thiết kế thực nghiệm và chỉ tiêu đánh giá thường gặp. Đợt thứ hai mở rộng phạm vi sang những nền mẫu có cấu trúc bề mặt và thành phần hữu cơ phức tạp, qua đó tăng mức độ phù hợp của tập bằng chứng với câu hỏi nghiên cứu.

### 2.2. Từ khóa và biểu thức tìm kiếm Boolean

Các từ khóa được tổ chức thành ba nhóm khái niệm gồm công nghệ PAW, hiệu quả vi sinh và nền mẫu thực phẩm. Toán tử `OR` liên kết các thuật ngữ đồng nghĩa trong cùng một nhóm, trong khi `AND` kết hợp các nhóm khái niệm. Các biểu thức dưới đây mô tả logic tìm kiếm của từng đợt.

**Đợt 1 — Nước hoạt hóa plasma và hiệu quả kháng vi sinh vật**

```text
("plasma-activated water" OR "plasma activated water"
 OR "plasma-treated water" OR "plasma activated liquid")
AND
("antimicrobial" OR "microbial inactivation"
 OR "bacterial reduction" OR "disinfection"
 OR "decontamination")
```

**Đợt 2 — Ứng dụng PAW trên thực phẩm rắn**

```text
("plasma-activated water" OR "plasma activated water"
 OR "plasma-treated water")
AND
("food" OR "meat" OR "chicken" OR "fish" OR "shrimp"
 OR "fillet" OR "fresh produce" OR "vegetables"
 OR "fruit" OR "sprouts" OR "strawberry" OR "lettuce")
AND
("microbial reduction" OR "decontamination"
 OR "food safety" OR "washing" OR "preservation")
```

Bộ lọc truy cập mở được áp dụng cho cả hai đợt. Mỗi tài liệu được gán một mã định danh duy nhất và liên kết với DOI để duy trì khả năng truy xuất trong suốt quá trình sàng lọc, trích xuất và kiểm toán dữ liệu.

### 2.3. Quy trình sàng lọc bốn bước

| Bước | Nội dung thẩm định | Tiêu chí quyết định |
|---|---|---|
| 1. Kiểm tra hồ sơ thư mục | Đối chiếu tiêu đề, tác giả, năm công bố, DOI và khả năng truy cập toàn văn | Xác định đúng công bố, kiểm soát trùng lặp và bảo đảm nguồn tài liệu có thể kiểm chứng |
| 2. Sàng lọc mức độ liên quan | Đọc tiêu đề và tóm tắt, xác định vai trò của PAW trong thiết kế nghiên cứu | Ưu tiên nghiên cứu thực nghiệm có đánh giá hiệu quả vi sinh liên quan trực tiếp đến câu hỏi tổng quan |
| 3. Thẩm định toàn văn | Kiểm tra thiết kế, nền mẫu, nhóm đối chứng, chỉ tiêu đánh giá và khả năng phân biệt hiệu quả của PAW | Xác định tính phù hợp và khả năng diễn giải độc lập của kết quả được báo cáo |
| 4. Kiểm toán và phân loại bằng chứng | Đối chiếu số liệu giữa văn bản, bảng, hình và chú thích, đánh giá tính nhất quán và khả năng truy xuất | Phân loại công bố vào ma trận định lượng, nhóm tài liệu nền hoặc nhóm loại khỏi tổng quan |

Một công bố được đưa vào ma trận định lượng khi có đủ thông tin để xác định giá trị đại diện, nền mẫu và cơ sở so sánh. Các tài liệu có giá trị giải thích cơ chế hoặc hỗ trợ thảo luận nhưng chưa đáp ứng điều kiện tổng hợp định lượng được lưu riêng trong nhóm tài liệu nền.

## 3. Quy trình sử dụng AI có kiểm soát và xác minh toàn văn

### 3.1. Phân định trách nhiệm giữa AI và người nghiên cứu

Trí tuệ nhân tạo (AI) được sử dụng để hỗ trợ tổ chức thông tin, nhận diện các trường dữ liệu cần trích xuất, chuẩn hóa thuật ngữ và phát hiện những điểm có khả năng thiếu nhất quán giữa các phần của công bố. Người nghiên cứu chịu trách nhiệm xác nhận số liệu, lựa chọn giá trị đại diện và quyết định tư cách đưa từng tài liệu vào tập bằng chứng.

Quy trình kiểm soát được xây dựng trên nguyên tắc mọi nhận định định lượng đều phải truy xuất được về nguồn sơ cấp. Kết quả do AI đề xuất được xem là dữ liệu sơ bộ cho đến khi hoàn tất đối chiếu với toàn văn PDF.

### 3.2. Xác minh thủ công 100% toàn văn PDF

Theo hồ sơ kiểm toán, toàn bộ **40/40 công bố (100%)** đã được kiểm tra thủ công trên bản PDF toàn văn. Phạm vi xác minh bao gồm thông tin thư mục, phương pháp nghiên cứu, số liệu trong bảng và hình, chú thích, đơn vị đo, nhóm đối chứng và cách diễn giải kết quả của tác giả.

Quá trình đối chiếu tập trung vào bốn nguồn sai lệch thường gặp khi trích xuất bằng AI.

- Nhầm lẫn giữa các đại lượng có cùng đơn vị nhưng khác ý nghĩa thực nghiệm.
- Gán số liệu của một nghiệm thức hoặc nhóm đối chứng cho nghiệm thức khác.
- Đọc sai cấu trúc bảng, đặc biệt đối với các ô lặp, ô gộp hoặc tiêu đề nhiều tầng.
- Chuyển các giá trị xấp xỉ hoặc giới hạn đo thành số liệu chính xác tuyệt đối.

Các trường thông tin chưa đủ căn cứ được giữ ở trạng thái chưa xác định. Những mâu thuẫn nội tại của công bố được ghi nhận để đánh giá mức độ phù hợp của tài liệu với mục tiêu tổng hợp.

### 3.3. Các trường hợp sai lệch điển hình được phát hiện

| Mã bài | Phát hiện qua kiểm toán toàn văn | Quyết định xử lý |
|---|---|---|
| **P02 — Royintarat (2020)** | Phát hiện tám ô số liệu in trùng trong bảng kết quả, có nguy cơ làm sai lệch giá trị tổng hợp nếu được tính như các quan sát độc lập | Loại các ô in trùng khỏi phép tổng hợp, sử dụng chín ô hợp lệ thuộc thiết kế L9 trên mô cơ gà. Giá trị trung bình đại diện được xác định là 0,1789 log₁₀ CFU |
| **P08 — Rotondo (2025)** | Đối chiếu trang 16 của toàn văn xác nhận thời gian tiếp xúc là 20 phút. Thông tin này cần được phân biệt với thời gian hoạt hóa nước | Hiệu chỉnh trường thời gian tiếp xúc trong hồ sơ trích xuất và giữ giá trị đại diện 5,1 log₁₀ CFU theo đúng ngữ cảnh của công bố |
| **P23 — Ki (2020)** | Phát hiện mâu thuẫn nội tại giữa các thông tin về pH được trình bày trong công bố | Ghi nhận sự bất nhất, giữ tài liệu phục vụ thảo luận nền và tách khỏi ma trận định lượng |

Ba trường hợp trên cho thấy độ chính xác của dữ liệu tổng hợp phụ thuộc đồng thời vào khả năng đọc cấu trúc tài liệu, phân biệt ý nghĩa của các biến thực nghiệm và nhận diện những bất nhất ngay trong nguồn sơ cấp.

### 3.4. Kết quả sàng lọc và phân loại tài liệu

Sau khi thẩm định toàn văn và kiểm toán dữ liệu, 22 công bố đáp ứng tiêu chí tổng hợp định lượng, ba công bố được giữ làm tài liệu nền và 15 công bố bị loại.

| Nguồn tài liệu | Đưa vào ma trận | Giữ làm tài liệu nền | Loại | Tổng số |
|---|---:|---:|---:|---:|
| Đợt 1 (P01–P26) | 14 | 3 | 9 | 26 |
| Đợt 2 (P27–P40) | 8 | 0 | 6 | 14 |
| **Tổng cộng** | **22** | **3** | **15** | **40** |
| **Tỷ lệ** | **55,0%** | **7,5%** | **37,5%** | **100%** |

Ba công bố P03, P13 và P23 được lưu giữ với trạng thái `KEEP` để hỗ trợ xây dựng cơ sở lý thuyết và thảo luận. Mười lăm công bố mang trạng thái `DROP` được loại sau quá trình thẩm định. Cả hai nhóm đều được lưu trong nhật ký sàng lọc nhằm bảo đảm tính minh bạch của quá trình lựa chọn bằng chứng.

**Bảng 1. Danh mục 18 công bố bị loại hoặc được tách riêng làm tài liệu nền**

| Mã bài | Tác giả / Năm | DOI | Trạng thái & Lý do loại / Tách nền |
|---|---|---|---|
| P03 | Xu (2020) | https://doi.org/10.3390/microorganisms8071091 | `KEEP` (tài liệu nền) — Nghiên cứu mô chuột và vết thương da; tách khỏi ma trận định lượng chính để giữ tính đồng nhất nền thực phẩm/huyền phù chuẩn |
| P07 | Prez (2019) | https://doi.org/10.1371/journal.pone.0217788 | `DROP` — Chỉ số bảo vệ cây theo %; thử trực tiếp *Xanthomonas vesicatoria* âm tính định tính, thiếu cặp đếm CFU định lượng |
| P09 | imekov (2020) | https://doi.org/10.3390/w12092357 | `DROP` — Chỉ đo khả năng giữ nước, độ ẩm và pH đất; thiếu số đếm vi sinh sống đối chứng và xử lý |
| P12 | Jireov (2022) | https://doi.org/10.3390/plants11111471 | `DROP` — Chỉ nêu nồng độ gây nhiễm ban đầu, thiếu số thu hồi đối chứng và PAW tương ứng theo cùng loài/thời điểm |
| P13 | Terebun (2021) | https://doi.org/10.3390/app11136164 | `KEEP` (tài liệu nền) — Đếm tổng khuẩn lạc nấm bề mặt hạt sau 7 ngày nảy mầm, thiếu phương sai từng lô và mật độ tức thời |
| P16 | Charoux (2020) | https://doi.org/10.1038/s41598-020-74504-z | `DROP` — Kết quả chính là tổ hợp siêu âm truyền qua không khí (AA + PAW); thiếu đủ số liệu tách nhánh PAW đơn thuần |
| P17 | Zhou (2019) | https://doi.org/10.1007/s00253-019-10106-8 | `DROP` — Thử nghiệm bất hoạt virus phục vụ vaccine Newcastle (đo hiệu giá miễn dịch), ngoài phạm vi khử khuẩn thực phẩm |
| P18 | Dysjaland (2022) | https://doi.org/10.3390/molecules27238356 | `DROP` — Kết quả kháng khuẩn thuộc dung dịch màng alginate + rong biển có PAW, thiếu nhánh nước PAW đơn thuần |
| P19 | Wang (2021) | https://doi.org/10.3390/biophysica1030022 | `DROP` — Đo liền vết thương, cytokine và VEGF ở mô hình y sinh; không có số đếm CFU riêng của thử nghiệm hiện tại |
| P22 | Rathore (2023) | https://doi.org/10.1007/s11090-023-10356-5 | `DROP` — Bản preprint chỉ biểu diễn % ức chế trên cột không in trị số CFU/g so với đối chứng nước cùng ngày |
| P23 | Ki (2020) | https://doi.org/10.3390/app10186378 | `KEEP` (tài liệu nền) — Tồn tại mâu thuẫn nội tại về pH PAW (3,10 so với 3,24) giữa các phần trong tài liệu nguồn |
| P25 | Sharmin (2021) | https://doi.org/10.3390/nano11092306 | `DROP` — Thử nghiệm nanocomposite alginate–bạc với nhiều nồng độ AgNO₃; thiếu nhánh PAW đơn không có bạc và alginate |
| P31 | Locatelli (2025) | https://doi.org/10.3390/agronomy15010209 | `DROP` — Chỉ đo sinh trưởng cây giống vườn ươm (chiều cao, đường kính gốc, SPAD), không có số liệu vi sinh |
| P32 | Vichiansan (2023) | https://doi.org/10.1007/s11947-023-03282-z | `DROP` — Preprint trùng nhóm tác giả/dữ liệu với P35 trên tôm thẻ, không tách rõ mức giảm log Ngày 0 theo bảng sạch |
| P34 | Hu (2025) | https://doi.org/10.3390/foods14132216 | `DROP` — Thử nghiệm trên dâu tây chỉ chạy nhánh phối hợp 1% axit tannic + PAW, thiếu số liệu PAW đơn trên dâu tây |
| P36 | GroePeclum (2023) | https://doi.org/10.3390/foods12051113 | `DROP` — PAW đệm hóa chất TRIS giữ nhân tạo tại pH = 7,3 ± 0,2, không tương thích PAW không đệm |
| P39 | Savi (2024) | https://doi.org/10.1007/s10340-024-01791-0 | `DROP` — Đánh giá quần thể nhện đỏ *Tetranychus urticae* trên cây cà chua, ngoài phạm vi khử nhiễm vi sinh thực phẩm |
| P40 | Moonsub (2024) | https://doi.org/10.3390/pr12030567 | `DROP` — Tổ hợp MNB + UV + US + PAW trên thịt gà; Hình 6 không ghi nhãn số cho nhánh PAW đơn thuần |

## 4. Ma trận bằng chứng của 22 nghiên cứu độc lập

### 4.1. Nguyên tắc chuẩn hóa và lựa chọn giá trị đại diện

Ma trận bằng chứng gồm 22 công bố độc lập, mỗi công bố tương ứng với một hàng dữ liệu. Các trường thông tin bao gồm mã bài, tác giả, năm công bố, DOI, thiết kế nghiên cứu, nền mẫu, đối tượng vi sinh, mức giảm đại diện và giới hạn diễn giải.

Mức giảm mật độ vi sinh vật được biểu diễn dưới dạng chênh lệch logarit giữa nhóm đối chứng và nhóm xử lý tương ứng.

$$
\Delta \log_{10} N = \log_{10}(N_{\mathrm{đối\ chứng}}) - \log_{10}(N_{\mathrm{xử\ lý}})
$$

Trong đó, hai đại lượng mật độ phải có cùng đơn vị và cùng cơ sở quy chiếu trong phạm vi phép so sánh. Giá trị dương biểu thị mật độ vi sinh vật ở nhóm xử lý thấp hơn nhóm đối chứng. Giá trị âm được bảo lưu để phản ánh đầy đủ chiều hướng quan sát thực nghiệm.

Việc chuẩn hóa dữ liệu tuân theo các nguyên tắc sau.

- **Bảo toàn nhóm đối chứng.** Phân biệt đối chứng chưa xử lý (`vs_untreated`), đối chứng nước (`vs_water_control`) và đối chứng dung dịch đệm phosphate (`vs_pbs_control`). Trường hợp thiếu số liệu nền của đối chứng nước được ghi dấu riêng.
- **Bảo toàn độ chính xác.** Giữ nguyên ký hiệu xấp xỉ (≈), giới hạn dưới (≥) và vượt ngưỡng (>). Các giá trị bị kiểm duyệt phải được diễn giải theo giới hạn quan sát tương ứng.
- **Bảo toàn ngữ cảnh thực nghiệm.** Ghi nhận riêng PAW mới tạo, PAW đã lưu trữ và phương thức rửa tại chỗ để phục vụ phân tích theo thiết kế.
- **Kiểm soát tính độc lập.** Mỗi công bố đóng góp một giá trị đại diện có căn cứ lựa chọn và ghi chú giới hạn, qua đó giảm nguy cơ tính lặp các nghiệm thức thuộc cùng một nghiên cứu.

### 4.2. Phân tầng theo thiết kế và nền mẫu

Tập bằng chứng được phân thành hai nhóm chính theo đặc điểm triển khai PAW và môi trường tiếp xúc với vi sinh vật.

| Nhóm phân tích | Nền mẫu | Số nghiên cứu | Tỷ lệ trên tổng số |
|---|---|---:|---:|
| `Planktonic_or_Insitu` | Huyền phù vi sinh vật | 9 | 40,9% |
| `Planktonic_or_Insitu` | Vỏ trứng xử lý tại chỗ | 2 | 9,1% |
| `Solid_Food_Offsite` | Thực phẩm giàu đạm có nguồn gốc động vật | 3 | 13,6% |
| `Solid_Food_Offsite` | Nông sản và thực phẩm có nguồn gốc thực vật | 8 | 36,4% |
| **Tổng cộng** | | **22** | **100%** |

Hai nhóm phân tích chính đều gồm 11 nghiên cứu. Trong nhóm thứ nhất, huyền phù lỏng và vỏ trứng tiếp tục được nhận diện thành hai phân nhóm riêng do khác biệt về môi trường tiếp xúc và phương thức triển khai. Nhóm thứ hai tập trung vào các nền thực phẩm rắn được xử lý bằng PAW tạo trước, có liên quan trực tiếp đến phạm vi ứng dụng của đề tài.

### 4.3. Ma trận bằng chứng đã kiểm toán

**Bảng 2. Đặc điểm thiết kế, cỡ mẫu, phương pháp thống kê gốc và mức giảm mật độ vi sinh vật đại diện của 22 nghiên cứu độc lập**

| Mã bài | Tác giả / Năm | DOI chính xác | Thiết kế & Nền mẫu | Vi sinh vật đích | Cỡ mẫu (ĐK trích / lặp gốc) | Phương pháp thống kê gốc (theo PDF) | Mức giảm đại diện (`log10 CFU`) | Ghi chú lựa chọn & Giới hạn |
|---|---|---|---|---|---|---|---:|---|
| P01 | Shen (2016) | https://doi.org/10.1038/srep28505 | Planktonic_suspension (`Planktonic_or_Insitu`) | *S. aureus* (đại diện) | 3 ĐK (n ≥ 3 đợt độc lập) | One-way ANOVA + SNK (p ≤ 0,05), paired t-test, Pearson (SPSS 17.0) | ≈ 5 | Fresh PAW (20 min act, 20 min contact), S. aureus (vs_untreated; off_site_fresh) |
| P02 | Royintarat (2020) | https://doi.org/10.1038/s41598-020-58199-w | Food_animal_protein — thịt & da gà (`Solid_Food_Offsite`) | *E. coli* K12 (đại diện); *S. aureus* ATCC 12600 | 36 ĐK (L9 n = 3; cảm quan n = 10) | One-way ANOVA + Tukey (p = 0,05), Taguchi L9/L4 & DFA (Minitab 16) | 0.1789 | Mean of 9 clean L9 muscle E. coli PAW cells (chicken meat) (vs_water_control; off_site_fresh) |
| P04 | Wang (2024) | https://doi.org/10.1016/j.watres.2024.122541 | Planktonic_suspension (`Planktonic_or_Insitu`) | *E. coli* (đại diện); MRSA (*S. aureus*) | 2 ĐK (lặp 3 lần) | Mô tả Mean ± SD; PDF không báo cáo mục kiểm định suy luận riêng | ≈ 6 | Off-site fresh PAW (3 min act, 3 min contact), E. coli [arXiv preprint] (vs_untreated; off_site_fresh) |
| P05 | Lin (2019) | https://doi.org/10.3390/foods8100520 | Food_eggshell_insitu — vỏ trứng gà (`Planktonic_or_Insitu`) | *Salmonella* Enteritidis ATCC 13076 | 12 ĐK (n = 6; lặp 3 × ≥ 2 đợt) | One-way ANOVA + Duncan (p < 0,05) (SPSS v12.0) | 3.63 | On-site eggshell PAW washing 60s (vs sterile water 60s = 3.63 log) (vs_water_control; in_situ_washing) |
| P06 | Vaka (2019) | https://doi.org/10.3390/foods8120692 | Food_produce_plant — rau chân vịt non (`Solid_Food_Offsite`) | Tổng vi khuẩn hiếu khí (*Total aerobic bacteria*) | 1 ĐK (lặp 3 lần) | Two-way & One-way ANOVA + Tukey HSD (SPSS v25) | ≈ 1 | Off-site PAW rinse on baby spinach (~1.0 log) (vs_untreated; off_site_stored) |
| P08 | Rotondo (2025) | https://doi.org/10.1038/s41598-025-88369-7 | Planktonic_suspension (`Planktonic_or_Insitu`) | *Xanthomonas campestris* pv. *vesicatoria* (đại diện); *Bacillus amyloliquefaciens* (bài gốc cũng khảo sát nấm *B. cinerea*) | 5 ĐK (n ≥ 3 lặp × 2 đợt độc lập; ANOVA vi khuẩn 16 mẫu) | Kolmogorov–Smirnov, Levene, One-way ANOVA (CRD) + Tukey HSD (p = 0,05), Pearson (OriginPro 2023), PCA (RStudio) | 5.1 | Surface DBD PAW 1 min act / 20 min contact (p.16), X. campestris (5.1 log vs water) (vs_water_control; off_site_fresh) |
| P10 | Lin (2020) | https://doi.org/10.3390/foods9101491 | Food_eggshell_insitu — vỏ trứng gà (`Planktonic_or_Insitu`) | *Salmonella* Enteritidis ATCC 13076 | 27 ĐK (n = 6; lặp 3 × 2 đợt) | One-way ANOVA + Duncan (p < 0,05) (IBM SPSS v22.0) | 3.7 | 2-jet on-site eggshell PAW 60s 1000 mL 6 slm (vs sterile water = 3.70 log) (vs_water_control; in_situ_washing) |
| P11 | Mentheour (2022) | https://doi.org/10.3389/fphy.2022.895813 | Planktonic_suspension (`Planktonic_or_Insitu`) | *E. coli* ATCC 25922 | 2 ĐK (n = 6 & n = 8; 3 × 2 đợt) | One-way ANOVA, báo cáo Median/Mean/IQR | 0.8 | Open-air TS-ES pure PAW 10 min contact, E. coli (0.8 log vs water) (vs_water_control; off_site_fresh) |
| P14 | Lee (2022) | https://doi.org/10.1038/s41598-022-10009-1 | Planktonic_suspension (`Planktonic_or_Insitu`) | 5 chủng vi khuẩn (*S. aureus*, *E. coli*, *S.* Typhimurium, *P. aeruginosa*, *B. cereus*) | 1 ĐK tóm tắt 5 chủng (n = 3) | Mean ± SD; kiểm định t hai mẫu (two-sample t-test, p < 0,05) | ≈ 3 | Microwave PAW 5 min contact across 5 bacterial strains (3.0 log vs PBS) (vs_pbs_control; off_site_fresh) |
| P15 | Miranda (2023) | https://doi.org/10.3390/w15234045 | Planktonic_suspension (`Planktonic_or_Insitu`) | *E. coli* ATCC 10799 (đại diện); *S. aureus* ATCC 6538; *Candida albicans* SC 5314 | 3 ĐK (n = 9; lặp 3 × 3 đợt độc lập) | Paired t-test (vi khuẩn); Mann–Whitney U (C. albicans) (GraphPad Prism v8.0) | ≥ 4 | Coaxial DBD optimal PAW 10 min, E. coli (99.99% right-censored >=4.0 log) (vs_untreated; off_site_fresh) |
| P20 | Tsoukou (2021) | https://doi.org/10.3390/app11031178 | Planktonic_suspension (`Planktonic_or_Insitu`) | *E. coli* (đại diện); *S. aureus* | 2 ĐK (n = 3 đợt độc lập) | One-way/Two-way ANOVA + Bonferroni (α = 0,05) (GraphPad Prism) | ≈ 4 | Glow discharge PAW 15 min act / 15 min contact, E. coli (~4.0 log vs water) (vs_water_control; off_site_fresh) |
| P21 | Simon (2021) | https://doi.org/10.1007/s11090-021-10221-3 | Planktonic_suspension (`Planktonic_or_Insitu`) | *E. coli* BW25113 & *S. aureus* | 2 ĐK (lặp 3 lần qua các ngày) | Mô tả Mean ± SD; PDF không báo cáo mục kiểm định suy luận riêng | > 6 | Surface DBD UK potable water 20 min, E. coli & S. aureus (>6.0 log right-censored vs filtered water) (vs_water_control; off_site_fresh) |
| P24 | Zhai (2019) | https://doi.org/10.3390/app9204223 | Food_produce_plant — váng đậu mỏng (`Solid_Food_Offsite`) | Tổng vi khuẩn hiếu khí (*Total aerobic bacteria*, đại diện); tổng nấm men & nấm mốc | 2 ĐK (n = 3 lặp) | ANOVA (p < 0,05), Mean ± SD | ≈ 1.26 | Off-site PAW90 30 min on thin bean curd sheets (1.26 log CFU/g vs untreated) (vs_untreated; off_site_fresh) |
| P26 | Yao (2023) | https://doi.org/10.3390/foods12132490 | Planktonic_suspension (`Planktonic_or_Insitu`) | Bào tử nấm *Aspergillus flavus* | 2 ĐK (lặp 3 lần) | ANOVA + SNK (p < 0,05) (SPSS v22.0) | 3.22 | Fresh CAP jet PAW 2 min act / 60 min contact, A. flavus spores (3.22 log vs water) (vs_water_control; off_site_fresh) |
| P27 | Joe (2026) | https://doi.org/10.13050/foodengprog.260008 | Food_produce_plant — rau mầm củ cải (`Solid_Food_Offsite`) | Vi khuẩn hiếu khí ưa ấm bản địa (*Indigenous mesophilic aerobic bacteria*) | 1 ĐK (n = 6; 3 mẫu × 2 đợt) | ANOVA + Tukey multiple range test | 1.2 | Off-site DBD PAW 10 min on radish sprouts (1.20 log net vs DW) (vs_water_control; off_site_fresh) |
| P28 | Bakla (2025) | https://doi.org/10.29329/ijiaar.2025.1321.1 | Food_produce_plant — dâu tây (`Solid_Food_Offsite`) | *E. coli* ATCC 25922 (đại diện); vi khuẩn ưa lạnh bản địa; *Botrytis cinerea*; tổng nấm mốc & nấm men | 8 ĐK (lặp 3 lần/độc lập) | Shapiro–Wilk (p > 0,05), One-way ANOVA + Tukey (p < 0,05), paired t-test (SPSS 17.0) | 3.13 | Authors' p.12 optimal 15 min GAD PAW1 on E. coli strawberries vs matched sterile water p.5 (3.13 log) (vs_water_control_unreported_baseline; off_site_fresh) |
| P29 | Yoon (2026) | https://doi.org/10.13050/foodengprog.260009 | Food_produce_plant — giá đỗ xanh (`Solid_Food_Offsite`) | Vi khuẩn hiếu khí bản địa (*Indigenous aerobic bacteria*) | 4 ĐK (3 đợt × 4–5 mẫu; n = 5) | One-way ANOVA + Tukey (α = 0,05) (IBM SPSS v29.0.0) | 1.6 | Off-site pilot DBD PAW 30 min on mung bean sprouts (1.60 log CFU/g) (vs_untreated; off_site_fresh) |
| P30 | Evran (2024) | https://doi.org/10.1007/s11947-024-03355-7 | Food_produce_plant — rau xà lách (`Solid_Food_Offsite`) | *Salmonella* Typhimurium ATCC BAA-190 | 2 ĐK (n = 3 thí nghiệm độc lập) | One-way ANOVA + Fisher's LSD (p < 0,05) (Minitab 17.1.1) | 3.46 | Off-site plasma-jet PAW 10 min on lettuce, S. Typhimurium (3.46 log; p.5 SDW 0-reduction self-control) (vs_water_control; off_site_fresh) |
| P33 | Du (2024) | https://doi.org/10.3390/coatings14101306 | Food_animal_protein — phi lê cá chép (`Solid_Food_Offsite`) | Tổng vi khuẩn hiếu khí sống — TVC (*Total viable count*) | 1 ĐK (n = 3 lặp) | One-way ANOVA + Duncan (p < 0,05) (SPSS v23.0) | -0.01 | Off-site PAW120 8 min on carp fillets, Day 0 TVC (-0.01 log CFU/g vs SDW) (vs_water_control; off_site_fresh) |
| P35 | Phanumong (2022) | https://doi.org/10.14416/j.kmutnb.2022.09.003 | Food_animal_protein — tôm thẻ trắng (`Solid_Food_Offsite`) | Tổng vi sinh vật (*Total microorganisms* / TVC) | 1 ĐK (lặp 3 lần; H₂O₂ 17 lượt 2²+5) | Tối ưu H₂O₂: ANOVA/hồi quy & RSM (Minitab 18, α = 0,05); tôm: Mean ± SD 3 lặp | 2.49 | Off-site Ar/O2 jet PAW 10 min on whiteleg shrimp (2.49 log CFU/g vs initial untreated control p.2/p.8) (vs_untreated; off_site_fresh) |
| P37 | Dhungana (2025) | https://doi.org/10.3126/arj.v6i1.87533 | Food_produce_plant — dâu tây (`Solid_Food_Offsite`) | Tổng vi khuẩn trên dâu tây (*Total bacteria*) | 1 ĐK (n = 3 đĩa lặp) | Mô tả Mean ± SD/thanh sai số; PDF không báo cáo kiểm định suy luận riêng | 1.51 | Off-site AC-GAD PAW 2 min on strawberries (1.510 log10 vs DW) (vs_water_control; off_site_fresh) |
| P38 | Aihaiti (2023) | https://doi.org/10.3390/foods12122285 | Food_produce_plant — khoai tây cắt tươi (`Solid_Food_Offsite`) | Tổng vi khuẩn hiếu khí ưa ấm (*Aerobic mesophilic counts*) | 2 ĐK (n = 3 lặp) | One-way ANOVA + Duncan (p < 0,05) (SPSS v20) | 0.84 | Off-site 200 Hz DBD PAW 2 min on fresh-cut potato (0.84 log CFU/g) (vs_untreated; off_site_fresh) |

*Ghi chú:* Mỗi giá trị đại diện gắn với một phép so sánh cụ thể được mô tả trong cột ghi chú lựa chọn và giới hạn. Đối tượng vi sinh được khảo sát trong toàn bộ công bố có thể rộng hơn đối tượng tương ứng với giá trị đại diện. Các ký hiệu ≈, ≥ và > được bảo lưu theo hồ sơ kiểm toán.

### 4.4. Tổng hợp xu hướng phương pháp và nền mẫu

Trong 22 công bố, các nghiên cứu sử dụng huyền phù lỏng thường ghi nhận mức giảm mật độ vi sinh vật lớn hơn các nghiên cứu trên thực phẩm rắn. Chín nghiên cứu huyền phù có giá trị đại diện dao động từ 0,8 đến trên 6 log₁₀ CFU, trong khi hai nghiên cứu rửa vỏ trứng tại chỗ (P05, P10) ghi nhận mức giảm tương đối gần nhau, lần lượt là 3,63 và 3,70 log₁₀ CFU so với đối chứng nước. Trên thực phẩm rắn giàu đạm, ba công bố khảo sát thịt gà, phi lê cá và tôm ghi nhận các giá trị từ −0,01 đến 2,49 log₁₀ CFU. Tám nghiên cứu trên nông sản và thực phẩm có nguồn gốc thực vật cho thấy mức biến thiên từ 0,84 đến 3,46 log₁₀ CFU. Sự phân bố này gợi ý rằng đặc điểm bề mặt, thành phần hữu cơ của nền mẫu và khả năng tiếp xúc giữa PAW với vi sinh vật là những yếu tố cần xem xét khi đánh giá khả năng chuyển giao kết quả từ mô hình lỏng sang thực phẩm thực tế. Tuy nhiên, sự khác biệt về nhóm đối chứng, đối tượng vi sinh, phương thức tạo PAW và cách lựa chọn giá trị đại diện giới hạn khả năng quy kết chênh lệch quan sát được cho riêng nền mẫu. Vì vậy, tổng quan sử dụng phương pháp tổng hợp mô tả có phân tầng, ưu tiên các phép so sánh có cùng cơ sở đối chứng và điều kiện diễn giải tương đồng.
