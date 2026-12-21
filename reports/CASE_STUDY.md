# NGHIÊN CỨU TÌNH HUỐNG GIÁO DỤC
# Từ bằng chứng thực nghiệm đến quyết định an toàn sinh học – Trường hợp nước hoạt hóa plasma (PAW)

**Học phần:** Phương pháp thống kê và dữ liệu y sinh  
**Tác giả dự án:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537)  
**Phân loại:** Case Study Conversion – Mục 4.3 của Sổ tay Hướng dẫn  
**Dữ liệu:** 22 nghiên cứu, 120 điều kiện thực nghiệm được công bố  
**Môi trường thực hành:** Python, pandas, NumPy, SciPy

---

## Mục tiêu học tập

Sau khi hoàn thành nghiên cứu tình huống, sinh viên có thể:

1. Xác định đúng đơn vị phân tích và nhận diện hiện tượng lặp giả (pseudoreplication).
2. Phân biệt dữ liệu kiểm duyệt do giới hạn phát hiện (LOD) với dữ liệu khuyết và giá trị bằng 0.
3. Đánh giá cơ chế dữ liệu khuyết và giới hạn khả năng ngoại suy của mô hình.
4. Thực hiện kiểm định Welch, Mann–Whitney, Fisher và ước lượng khoảng tin cậy bằng Bootstrap.
5. Phân biệt ý nghĩa thống kê của hệ số hồi quy với năng lực dự báo ngoài mẫu.
6. Đánh giá hậu quả của sai phân loại trong bối cảnh an toàn sinh học và giải thích vai trò của con người trong quá trình ra quyết định.

## Tài liệu và dữ liệu đối chiếu

| Tài liệu | Mục đích sử dụng |
|---|---|
| Sổ tay Hướng dẫn, Mục 4.3 | Cấu trúc nghiên cứu tình huống giáo dục |
| `DATA_DICTIONARY.md` | Định nghĩa biến, đơn vị đo, quy ước mã hóa và dữ liệu khuyết |
| `data/processed/paw_study_level.csv` | Phân tích thống kê cấp nghiên cứu |
| `data/processed/paw_master_dataset.csv` | Kiểm toán dữ liệu cấp điều kiện thực nghiệm |
| `scripts/run_extended_biomed_stats.py` | Tái lập các phân tích thống kê mở rộng |
| `biomed_stats_v2.json` | Đáp án số học và kết quả đối chiếu |

**Quy ước trình bày.** Văn bản sử dụng dấu phẩy thập phân. Mã Python sử dụng dấu chấm thập phân. KTC 95% là khoảng tin cậy 95%. Các kiểm định được diễn giải ở mức ý nghĩa hai phía α = 0,05, trừ khi có chỉ dẫn khác.

---

# 1. Bối cảnh bài toán (Case Background & Biosafety Dilemma)

## 1.1. Nghịch lý thực nghiệm của PAW

Nước hoạt hóa plasma (Plasma-Activated Water, PAW) được nghiên cứu trong lĩnh vực kiểm soát vi sinh và an toàn thực phẩm.

Khi tổng hợp các công bố khoa học, nhóm nghiên cứu nhận thấy một nghịch lý. Nhiều kết quả trên huyền phù vi sinh vật hoặc trong bối cảnh xử lý tại chỗ ghi nhận mức giảm khoảng 3–6 log. Trong khi đó, một số kết quả trên thực phẩm rắn chỉ đạt từ −0,01 đến 1,60 log.

Sự khác biệt này đặt ra câu hỏi về khả năng chuyển giao bằng chứng giữa các bối cảnh thực nghiệm.

> Nếu một phương pháp cho kết quả tốt trong môi trường nghiên cứu, liệu bằng chứng hiện có đã đủ để dự báo hiệu quả trên một nền thực phẩm khác?

Mức giảm logarit được biểu diễn bằng:

$$
R=\log_{10}\left(\frac{N_{\mathrm{ref}}}{N_{\mathrm{after}}}\right)
$$

Trong đó:

- $N_{\mathrm{ref}}$ là số lượng vi sinh vật ở điều kiện tham chiếu.
- $N_{\mathrm{after}}$ là số lượng vi sinh vật được ghi nhận sau xử lý.
- $R$ là mức giảm trên thang logarit cơ số 10.

| Mức giảm | Tỷ lệ giảm tương ứng |
|---:|---:|
| 0 log | 0% |
| 1 log | 90% |
| 2 log | 99% |
| 3 log | 99,9% |
| 6 log | 99,9999% |

Giá trị âm có thể xuất hiện khi số lượng ghi nhận sau xử lý cao hơn mức tham chiếu. Cần xem xét sai số đo và biến thiên thực nghiệm trước khi diễn giải về mặt sinh học.

Các khoảng 3–6 log và −0,01–1,60 log minh họa cho nghịch lý ban đầu. Phạm vi quan sát của toàn bộ dữ liệu rộng hơn.

### Bằng chứng mô tả cấp nghiên cứu

| Phân tầng | Số nghiên cứu | Trung bình (log) | Trung vị (log) | Min–Max (log) | Đạt ≥3 log |
|---|---:|---:|---:|---:|---:|
| Huyền phù | 9 | 4,1244 | 4,0000 | 0,80–6,00 | 8/9 |
| Vỏ trứng, tại chỗ | 2 | 3,6650 | 3,6650 | 3,63–3,70 | 2/2 |
| Thực phẩm thực vật | 8 | 1,7500 | 1,3850 | 0,84–3,46 | 2/8 |
| Thực phẩm protein động vật | 3 | 0,8863 | 0,1789 | −0,01–2,49 | 0/3 |

Các thống kê mô tả trên sử dụng giá trị được ghi nhận, bao gồm cận dưới đối với quan sát bị kiểm duyệt. Hai nghiên cứu thuộc nhóm huyền phù có dữ liệu LOD.

Nguồn đối chiếu: `subgroups_study_stratum`.

## 1.2. Tình huống ra quyết định

Một nhóm đánh giá bằng chứng được giao nhiệm vụ xem xét khả năng sử dụng mô hình thống kê để dự báo liệu một nghiên cứu mới có đạt mức giảm tối thiểu 3 log hay không.

Nhóm phải giải quyết ba vấn đề:

- Mức độ độc lập của các quan sát trong bộ dữ liệu.
- Độ tin cậy của kết quả khi có dữ liệu kiểm duyệt và dữ liệu khuyết.
- Hậu quả của việc dự báo sai trong quyết định liên quan đến an toàn sinh học.

Trong nghiên cứu tình huống này, ≥3 log là ngưỡng phân tích nhị phân được quy ước trong dự án. Việc xác nhận an toàn thực tế còn phụ thuộc vào tiêu chuẩn áp dụng và bằng chứng thẩm định tương ứng.

## 1.3. Ba bẫy phương pháp thống kê

### Bẫy 1 – Lặp giả từ 36 ô dữ liệu của P02

Nghiên cứu P02 đóng góp 36 điều kiện thực nghiệm. Các điều kiện cùng xuất phát từ một nghiên cứu có thể chia sẻ thiết kế, thiết bị, phương pháp đo và nguồn sai số.

Nếu coi 36 điều kiện này là 36 nghiên cứu độc lập, sinh viên có thể:

- Gán trọng số quá lớn cho P02.
- Đánh giá thấp sai số chuẩn khi các quan sát tương quan dương.
- Thu được khoảng tin cậy quá hẹp.
- Đánh giá quá cao mức độ chắc chắn của bằng chứng.

Đơn vị phân tích chính của bài tập là **nghiên cứu**, với một bản ghi đại diện cho mỗi nghiên cứu.

### Bẫy 2 – Gán `ND = 0` cho P15 và P21

`ND` (Not Detected) cho biết kết quả nằm dưới giới hạn phát hiện của phép đo. Giá trị thực vẫn chưa được xác định chính xác.

Nếu:

$$
N_{\mathrm{after}}<LOD
$$

thì:

$$
R>\log_{10}\left(\frac{N_{\mathrm{ref}}}{LOD}\right)
$$

Vì vậy, mức giảm log có một cận dưới xác định và được xem là **dữ liệu kiểm duyệt phải** (right-censored data).

Hai cách thay thế sai thường gặp là:

- Gán số lượng còn lại bằng 0, khiến phép tính logarit mất ý nghĩa hữu hạn.
- Gán mức giảm log bằng 0, làm đảo ngược ý nghĩa của kết quả ND.

Cần bảo toàn cận dưới và trạng thái kiểm duyệt của P15, P21.

### Bẫy 3 – Đồng nhất độ khớp trong mẫu với khả năng dự báo

Mô hình Tobit cho hệ số `is_solid_offsite` có ý nghĩa thống kê với $p=0,0032$. Tuy nhiên, kết quả đánh giá chéo cho thấy:

| Chỉ tiêu | Trong mẫu | LOOCV |
|---|---:|---:|
| R² | 0,2910 | −0,4716 |
| RMSE | 1,2087 | 1,7413 |
| MAE | 1,0499 | 1,4656 |

Một hệ số có ý nghĩa thống kê vẫn có thể xuất hiện trong mô hình dự báo ngoài mẫu kém.

Đây là tình huống điển hình để phân biệt **suy luận thống kê** với **dự báo thống kê**.

---

# 2. Mô tả Bộ dữ liệu Mẫu Công khai (Public Sample Dataset)

## 2.1. Nguồn gốc dữ liệu

Bộ dữ liệu được tổng hợp từ các công bố khoa học truy cập mở (Open Access, OA) được nhận diện thông qua OpenAlex.

Dữ liệu gồm 22 nghiên cứu với tổng cộng 120 điều kiện thực nghiệm được trích xuất và chuẩn hóa.

Đây là dữ liệu thứ cấp từ nhiều công bố. Sự khác biệt giữa các nghiên cứu có thể phản ánh cả đặc điểm sinh học, thiết kế nghiên cứu và phương pháp đo lường.

## 2.2. Cấu trúc hai cấp dữ liệu

| Đặc điểm | `paw_master_dataset.csv` | `paw_study_level.csv` |
|---|---|---|
| Số dòng | 120 | 22 |
| Đơn vị quan sát | Điều kiện thực nghiệm | Nghiên cứu |
| Số nghiên cứu | 22 | 22 |
| Mã nghiên cứu | Có thể lặp | Duy nhất |
| Mục đích chính | Kiểm toán, khảo sát độ nhạy | Suy luận thống kê chính |
| Nguy cơ lặp giả | Cao nếu bỏ qua cấu trúc cụm | Giảm nhờ chuẩn hóa cấp nghiên cứu |

### Phân bố dữ liệu theo phân tầng

| Phân tầng | Số dòng cấp điều kiện | Số dòng cấp nghiên cứu |
|---|---:|---:|
| `Planktonic_suspension` | 30 | 9 |
| `Food_eggshell_insitu` | 31 | 2 |
| `Food_produce_plant` | 21 | 8 |
| `Food_animal_protein` | 38 | 3 |
| **Tổng** | **120** | **22** |

Một nghiên cứu có thể đóng góp điều kiện thuộc nhiều phân tầng. Chẳng hạn, P05 xuất hiện ở cả phân tầng huyền phù và vỏ trứng trong dữ liệu cấp điều kiện.

## 2.3. Hai nhóm so sánh chính

| Ký hiệu | Nhóm | Thành phần | Số nghiên cứu |
|---|---|---|---:|
| G1 | `Planktonic_or_Insitu` | Huyền phù và xử lý tại chỗ | 11 |
| G2 | `Solid_Food_Offsite` | Thực phẩm rắn, xử lý ngoài vị trí | 11 |

Chiều so sánh trong phân tích liên tục được quy ước là G1 trừ G2.

Trong mô hình hồi quy, biến `is_solid_offsite` nhận giá trị 1 cho G2 và 0 cho G1. Do đó, hệ số hồi quy của biến này có chiều so sánh ngược với chênh lệch trung bình G1 trừ G2.

## 2.4. Hướng dẫn đọc `DATA_DICTIONARY.md`

Trước khi viết mã, sinh viên cần đối chiếu tên cột thực tế với từ điển dữ liệu.

| Biến hoặc khái niệm | Nội dung cần kiểm tra | Vai trò phân tích |
|---|---|---|
| Mã nghiên cứu | Mã Pxx và tính duy nhất | Xác định đơn vị phân tích |
| Mức giảm log | Thang log₁₀, giá trị chính xác hoặc cận dưới | Biến kết quả liên tục |
| Nhóm bối cảnh | Quy tắc phân loại G1 và G2 | Biến phân nhóm |
| `is_solid_offsite` | Quy ước mã hóa 0/1 | Biến giải thích |
| `ph` | Giá trị được báo cáo và ký hiệu khuyết | Biến giải thích |
| `contact_time_min` | Đơn vị phút | Biến giải thích |
| `activation_time_min` | Đơn vị phút và trạng thái khuyết | Kiểm toán dữ liệu |
| Trạng thái LOD | Cận dưới và cờ kiểm duyệt | Phân tích Tobit |
| `n_conditions` | Số điều kiện của mỗi nghiên cứu | Kiểm tra ảnh hưởng cấu trúc dữ liệu |
| Nhãn ≥3 log | Quy tắc phân loại và trường hợp biên | Phân tích nhị phân |

Phân biệt ba trạng thái dữ liệu sau:

| Trạng thái | Ý nghĩa thống kê |
|---|---|
| `0` | Giá trị bằng 0 được ghi nhận hợp lệ |
| `NA` hoặc ô khuyết | Giá trị chưa biết hoặc chưa được báo cáo |
| `ND` | Kết quả dưới giới hạn phát hiện |

## 2.5. Các điểm kiểm toán dữ liệu thực tế

### P02 – Mất cân bằng số điều kiện

P02 đóng góp 36 trong tổng số 38 điều kiện thuộc nhóm protein động vật.

| Cách tổng hợp nhóm protein động vật | Trung bình (log) |
|---|---:|
| Gộp trực tiếp 38 điều kiện | 0,297105 |
| Trung bình các điều kiện trong từng nghiên cứu rồi cho ba nghiên cứu trọng số bằng nhau | 0,908241 |
| Sử dụng ba bản ghi đại diện cấp nghiên cứu | 0,886300 |

Ba giá trị khác nhau vì chúng tương ứng với ba quy tắc tổng hợp và trọng số khác nhau. Sinh viên cần xác định đại lượng đích trước khi tính trung bình.

### P08 – Kiểm tra cấu trúc nhiều nhóm vi sinh vật

P08 xuất hiện trong cả hai nhóm `Gram_negative` và `Gram_positive` ở dữ liệu cấp điều kiện.

Khi chuyển sang dữ liệu cấp nghiên cứu, P08 đóng góp một bản ghi thuộc phân tầng `Planktonic_suspension`.

Cần kiểm tra tính nhất quán của mã nghiên cứu và quy tắc lựa chọn bản ghi đại diện. Trong phân tích dự báo, P08 cũng là một trường hợp âm tính giả khi sử dụng ngưỡng xác suất 0,70.

### P23 – Kiểm tra dấu vết lựa chọn nghiên cứu

P23 không xuất hiện trong danh sách mã nghiên cứu của các phân tầng được báo cáo trong JSON.

Sinh viên cần đối chiếu danh mục bài báo và nhật ký sàng lọc của dự án để xác định trạng thái của mã này. Khoảng trống trong dãy mã Pxx chưa đủ để suy ra nguyên nhân loại trừ hoặc lỗi trích xuất.

### P15 và P21 – Kiểm tra dữ liệu LOD

Hai nghiên cứu này có kết quả kiểm duyệt phải ở cấp nghiên cứu. Cần giữ nguyên thông tin cận dưới khi phân tích.

| Cấp dữ liệu | Số quan sát LOD |
|---|---:|
| Điều kiện thực nghiệm | 4 |
| Nghiên cứu | 2 |

### Dữ liệu khuyết `ph` ở nhóm protein động vật

Sáu nghiên cứu thiếu `ph`:

`P02`, `P04`, `P20`, `P24`, `P33`, `P35`.

Trong đó, cả ba nghiên cứu thuộc nhóm protein động vật đều thiếu `ph`.

| Nhóm | Thiếu `ph` | Tổng số | Tỷ lệ khuyết |
|---|---:|---:|---:|
| Protein động vật | 3 | 3 | 100% |
| Các nghiên cứu còn lại | 3 | 19 | 15,79% |
| Toàn bộ | 6 | 22 | 27,27% |

Đây là giới hạn quan trọng khi ngoại suy mô hình đa biến sang thịt hoặc cá.

## 2.6. Sơ đồ xác định cỡ mẫu phân tích

```text
120 điều kiện thực nghiệm
            │
            └── 22 nghiên cứu đại diện
                 │
                 ├── 22 nghiên cứu phân tích ngưỡng ≥3 log
                 │      G1 = 11, G2 = 11
                 │
                 ├── 20 nghiên cứu có kết quả chính xác
                 │      G1 = 9, G2 = 11
                 │      Loại hai quan sát LOD khỏi phép so sánh này
                 │
                 └── 16 nghiên cứu đủ biến cho mô hình đa biến
                        │
                        ├── 14 kết quả chính xác
                        └──  2 kết quả kiểm duyệt phải
```

Mỗi phân tích có tập quan sát phù hợp với đại lượng cần ước lượng. Khi báo cáo kết quả, phải ghi rõ mẫu số tương ứng.

---

# 3. Năm câu hỏi thảo luận chuyên sâu (Discussion Questions)

## D1. Đơn vị phân tích và phòng chống lặp giả

Một sinh viên sử dụng toàn bộ 120 dòng trong `paw_master_dataset.csv` để thực hiện kiểm định hai mẫu độc lập. Sinh viên lập luận rằng số lượng quan sát lớn hơn sẽ làm tăng sức mạnh thống kê.

1. Đơn vị phân tích phù hợp với câu hỏi so sánh bằng chứng giữa các nghiên cứu là gì?
2. Vì sao 36 điều kiện của P02 có thể làm sai lệch kết quả?
3. So sánh trung bình nhóm protein động vật theo ba quy tắc tổng hợp ở Mục 2.5.
4. Trên 20 nghiên cứu có kết quả chính xác, hãy sử dụng Welch t-test, Mann–Whitney U và Bootstrap để đánh giá sự khác biệt giữa G1 và G2.
5. Nếu cần khai thác cả 120 điều kiện, phương pháp nào có thể bảo toàn cấu trúc phụ thuộc trong từng nghiên cứu?

**Sản phẩm yêu cầu:** Bảng thống kê mô tả, chênh lệch trung bình, KTC 95%, kích thước hiệu ứng và diễn giải về đơn vị phân tích.

## D2. Dữ liệu kiểm duyệt phải và lựa chọn Log-Rank hay Tobit

Trong quá trình làm sạch dữ liệu, một sinh viên thay toàn bộ kết quả ND của P15 và P21 bằng 0.

1. Giải thích vì sao cách xử lý này sai trên thang số lượng vi sinh vật và trên thang mức giảm log.
2. Chứng minh rằng kết quả dưới LOD tạo ra kiểm duyệt phải đối với mức giảm log.
3. So sánh mục tiêu phân tích của kiểm định Log-Rank và hồi quy Tobit.
4. Giải thích vì sao hai nghiên cứu LOD vẫn có thể tham gia phân tích nhị phân ≥3 log nếu cận dưới đã xác định được trạng thái đạt ngưỡng.
5. Thực hiện kiểm định Fisher trên 22 nghiên cứu và đánh giá độ nhạy khi đổi phân loại trường hợp biên P14.

**Sản phẩm yêu cầu:** Giải thích cơ chế kiểm duyệt, bảng 2×2, kết quả Fisher và nguyên tắc lựa chọn mô hình.

## D3. Cơ chế dữ liệu khuyết và giới hạn ngoại suy

Sáu trong 22 nghiên cứu thiếu `ph`. Cả ba nghiên cứu trên nhóm protein động vật đều nằm trong số này.

1. Phân biệt MCAR, MAR và MNAR trong bối cảnh dữ liệu y sinh.
2. Kiểm tra mối liên hệ giữa trạng thái khuyết `ph` và hai nhóm G1, G2 bằng Fisher exact test.
3. So sánh phân bố mức giảm log giữa nhóm thiếu và nhóm có `ph` bằng kiểm định hoán vị Mann–Whitney.
4. Giá trị p lớn có đủ để kết luận dữ liệu khuyết hoàn toàn ngẫu nhiên hay không?
5. Mô hình xây dựng từ 16 nghiên cứu đầy đủ biến có thể được ngoại suy trực tiếp sang thịt và cá hay không?
6. Đề xuất cách báo cáo và phân tích độ nhạy phù hợp.

**Sản phẩm yêu cầu:** Bảng dữ liệu khuyết, diễn giải cơ chế khuyết và đánh giá phạm vi áp dụng của mô hình.

## D4. Ý nghĩa thống kê và khả năng dự báo ngoài mẫu

Mô hình Tobit cho hệ số `is_solid_offsite` với $p=0,0032$. Tuy nhiên, R² LOOCV bằng −0,472. Brier score của mô hình đa biến là 0,2003, trong khi mô hình chỉ sử dụng nhóm bối cảnh đạt 0,1918.

1. Giải thích ý nghĩa của giả thuyết được kiểm định bởi giá trị p của hệ số Tobit.
2. Vì sao R² ngoài mẫu có thể âm?
3. So sánh Tobit và OLS theo RMSE, MAE và R².
4. So sánh Brier score của mô hình đa biến với hai mô hình tham chiếu.
5. Đánh giá khả năng phân biệt và hiệu chuẩn xác suất của mô hình.
6. Với 16 nghiên cứu và ba biến giải thích, mức độ chắc chắn của kết luận đa biến là bao nhiêu?

**Sản phẩm yêu cầu:** Bảng so sánh trong mẫu và ngoài mẫu, kèm kết luận riêng cho suy luận và dự báo.

## D5. Rủi ro an toàn sinh học và Human-in-the-loop

Quy ước lớp dương là nghiên cứu đạt mức giảm ≥3 log. Hệ thống dự báo phân loại một nghiên cứu là dương tính khi xác suất dự báo đạt hoặc vượt ngưỡng lựa chọn.

1. Lập ma trận nhầm lẫn tại hai ngưỡng 0,50 và 0,70.
2. Xác định mã nghiên cứu thuộc nhóm dương tính giả (FP) và âm tính giả (FN).
3. Trong bối cảnh sử dụng dự báo để hỗ trợ đánh giá an toàn, sai số nào có thể gây hậu quả nghiêm trọng hơn?
4. Tăng ngưỡng từ 0,50 lên 0,70 có loại bỏ được FP trong dữ liệu này hay không?
5. Phân tích hiệu năng riêng của nhóm thực phẩm rắn.
6. Thiết kế nguyên tắc Human-in-the-loop để kiểm soát rủi ro khi sử dụng kết quả dự báo.

**Sản phẩm yêu cầu:** Hai ma trận nhầm lẫn, bảng chỉ số phân loại và quy trình ra quyết định có giám sát của con người.

---

# 4. Hướng dẫn giải chi tiết bằng mã nguồn Python và đáp án kiểm chứng (Verified Python Solution Guide)

## 4.0. Chuẩn bị dữ liệu

Chạy các đoạn mã theo thứ tự từ thư mục gốc của dự án. Các thư viện cần thiết gồm `pandas`, `numpy` và `scipy`.

Đoạn mã dưới đây nhận diện cột mã nghiên cứu theo định dạng Pxx và cột mức giảm log theo tên cột. Nếu có nhiều cột phù hợp, nhập tên chính xác theo `DATA_DICTIONARY.md`.

Quy tắc phân nhóm và danh sách LOD được cố định theo bộ dữ liệu đối chiếu 22 nghiên cứu của bài tập.

```python
from pathlib import Path
from itertools import combinations
from math import comb
import re

import numpy as np
import pandas as pd
from scipy import stats

DATA = Path("data/processed")


def read_paw(filename):
    frame = pd.read_csv(DATA / filename, encoding="utf-8-sig")
    candidates = [
        col for col in frame.columns
        if frame[col].astype("string").str.strip()
        .str.fullmatch(r"P\d+", na=False).all()
    ]
    if len(candidates) == 1:
        id_col = candidates[0]
    else:
        print(frame.columns.tolist())
        id_col = input("Tên cột mã nghiên cứu: ").strip()

    frame.index = frame[id_col].astype(str).str.strip()
    return frame


study = read_paw("paw_study_level.csv")

assert len(study) == 22
assert study.index.is_unique

candidates = [
    col for col in study.columns
    if re.search(r"log.*red|red.*log", col, re.I)
]

if len(candidates) == 1:
    outcome = candidates[0]
else:
    print(study.columns.tolist())
    outcome = input("Tên cột mức giảm log hoặc cận dưới: ").strip()

values = study[outcome].astype("string").str.strip()
values = values.str.replace(r"^(?:>=?|≥|≈|~)\s*", "", regex=True)

study["R"] = pd.to_numeric(values, errors="raise")
assert study["R"].notna().all()

G1_IDS = set("P01 P04 P05 P08 P10 P11 P14 P15 P20 P21 P26".split())
G2_IDS = set("P02 P06 P24 P27 P28 P29 P30 P33 P35 P37 P38".split())
LOD_IDS = {"P15", "P21"}

assert set(study.index) == G1_IDS | G2_IDS
assert G1_IDS.isdisjoint(G2_IDS)

study["group"] = np.where(study.index.isin(G1_IDS), "G1", "G2")
study["censored"] = study.index.isin(LOD_IDS)

print(study.groupby("group")["censored"].agg(["size", "sum"]))
```

Kết quả cần đối chiếu:

| Nhóm | Tổng số | Kiểm duyệt phải | Kết quả chính xác |
|---|---:|---:|---:|
| G1 | 11 | 2 | 9 |
| G2 | 11 | 0 | 11 |
| **Tổng** | **22** | **2** | **20** |

Cột `R` phải chứa giá trị số hoặc cận dưới đã chuẩn hóa. Nếu dữ liệu gốc chỉ chứa ký hiệu ND, cần tìm cột cận dưới tương ứng trong từ điển dữ liệu trước khi tiếp tục.

---

## 4.1. Đáp án D1 – Lặp giả và so sánh hai nhóm

### Bước 1. Kiểm toán số điều kiện

```python
master = read_paw("paw_master_dataset.csv")

assert len(master) == 120
assert master.index.nunique() == 22
assert (master.index == "P02").sum() == 36

print(master.index.value_counts().head())
print("Số nghiên cứu:", master.index.nunique())
```

P02 chiếm:

$$
\frac{36}{120}=30\%
$$

Trong riêng nhóm protein động vật:

$$
\frac{36}{38}=94,74\%
$$

Do đó, phép tính trung bình trực tiếp trên các điều kiện trong nhóm protein động vật chịu ảnh hưởng rất lớn từ P02.

### Bước 2. Tạo tập dữ liệu liên tục gồm 20 nghiên cứu

```python
exact = study.loc[~study["censored"]].copy()

g1 = exact.loc[exact["group"] == "G1", "R"].to_numpy()
g2 = exact.loc[exact["group"] == "G2", "R"].to_numpy()

assert (len(g1), len(g2)) == (9, 11)

print(exact.groupby("group")["R"].agg(
    ["count", "mean", "median", "std"]
))
```

### Bước 3. Welch t-test và KTC 95%

Giả thuyết kiểm định:

$$
H_0:\mu_1-\mu_2=0
$$

$$
H_1:\mu_1-\mu_2\ne0
$$

Welch t-test cho phép phương sai của hai nhóm khác nhau.

```python
welch = stats.ttest_ind(g1, g2, equal_var=False)

diff = g1.mean() - g2.mean()
v1 = g1.var(ddof=1) / len(g1)
v2 = g2.var(ddof=1) / len(g2)
se = np.sqrt(v1 + v2)

df = (v1 + v2)**2 / (
    v1**2 / (len(g1) - 1) + v2**2 / (len(g2) - 1)
)

margin = stats.t.ppf(0.975, df) * se

print("Welch t:", welch.statistic)
print("p:", welch.pvalue)
print("df:", df)
print("Chênh lệch:", diff)
print("KTC 95%:", (diff - margin, diff + margin))
```

### Bước 4. Mann–Whitney U và kích thước hiệu ứng

Kiểm định Mann–Whitney sử dụng thứ hạng của các quan sát. Khi hình dạng phân bố của hai nhóm khác nhau, cần thận trọng khi diễn giải kết quả như một kiểm định chênh lệch trung vị.

```python
mw = stats.mannwhitneyu(g1, g2, alternative="two-sided")

n1, n2 = len(g1), len(g2)
pooled_sd = np.sqrt(
    ((n1 - 1) * g1.var(ddof=1) + (n2 - 1) * g2.var(ddof=1))
    / (n1 + n2 - 2)
)

cohen_d = diff / pooled_sd
rank_biserial = 2 * mw.statistic / (n1 * n2) - 1

print("U:", mw.statistic)
print("Mann–Whitney p:", mw.pvalue)
print("Cohen's d:", cohen_d)
print("Rank-biserial r:", rank_biserial)
```

Có thể tính p hoán vị chính xác bằng cách liệt kê mọi cách phân nhóm và giữ nguyên các thứ hạng đồng hạng.

```python
def exact_rank_p(a, b):
    ranks = stats.rankdata(np.concatenate([a, b]))
    n = len(a)
    center = n * (len(ranks) + 1) / 2
    observed = abs(ranks[:n].sum() - center)

    extreme = sum(
        abs(sum(subset) - center) >= observed
        for subset in combinations(ranks, n)
    )
    return extreme / comb(len(ranks), n)


print("p hoán vị chính xác:", exact_rank_p(g1, g2))
```

### Bước 5. Bootstrap KTC 95%

Mỗi lần lặp lấy mẫu có hoàn lại ở cấp nghiên cứu, riêng trong từng nhóm.

```python
rng = np.random.default_rng(42)
B = 10_000

boot1 = rng.choice(g1, size=(B, len(g1)), replace=True)
boot2 = rng.choice(g2, size=(B, len(g2)), replace=True)

boot_diff = boot1.mean(axis=1) - boot2.mean(axis=1)
boot_median = (
    np.median(boot1, axis=1) - np.median(boot2, axis=1)
)

print("KTC Bootstrap trung bình:",
      np.quantile(boot_diff, [0.025, 0.975]))
print("KTC Bootstrap trung vị:",
      np.quantile(boot_median, [0.025, 0.975]))
```

Seed 42 được đặt cho bài thực hành nhằm bảo đảm khả năng lặp lại đoạn mã minh họa. Các cận Bootstrap có thể dao động theo seed và quy trình lấy mẫu. Bảng dưới đây sử dụng trực tiếp kết quả chuẩn trong JSON.

### Đáp án số học D1

| Đại lượng | Ước lượng | KTC 95% giải tích | KTC 95% Bootstrap |
|---|---:|---|---|
| Trung bình G1 | 3,827778 | [2,674188; 4,981368] | [2,861111; 4,703361] |
| Trung bình G2 | 1,514445 | [0,768011; 2,260880] | [0,908079; 2,158227] |
| Chênh lệch trung bình | 2,313332 | [1,025858; 3,600806] | [1,158768; 3,413645] |
| Chênh lệch trung vị | 2,440000 | [0,961057; 3,918943] | [1,210000; 4,000000] |
| Cohen's d | 1,781145 | [0,710454; 2,817236] | [0,829017; 3,761869] |
| Rank-biserial r | 0,757576 | [0,389638; 1,000000] | [0,333333; 1,000000] |

KTC giải tích của chênh lệch trung bình sử dụng Welch. KTC giải tích của chênh lệch trung vị trong bảng sử dụng xấp xỉ Gaussian. KTC theo thống kê thứ tự có hiệu chỉnh Bonferroni cho chênh lệch trung vị là [−2,33; 5,8211].

Các kết quả suy ra từ thống kê đối chiếu:

- Welch $t\approx3,842330$.
- Bậc tự do Welch $df\approx14,457998$.
- Mann–Whitney $U_1=87$ và $U_2=12$.

JSON đối chiếu không liệt kê trực tiếp p của hai kiểm định liên tục. Sinh viên sử dụng kết quả Python và ghi rõ phương pháp tính p của Mann–Whitney.

### Diễn giải

Trong 20 nghiên cứu có kết quả chính xác, G1 có mức giảm trung bình cao hơn G2 khoảng 2,31 log. KTC 95% Welch của chênh lệch nằm hoàn toàn phía trên 0.

Cohen's d bằng 1,781 và rank-biserial r bằng 0,758 cho thấy sự khác biệt lớn trong mẫu quan sát.

Việc loại P15 và P21 giới hạn kết luận ở tập nghiên cứu có kết quả chính xác. Phân tích Tobit ở D2 và D4 bổ sung thông tin từ hai quan sát kiểm duyệt khi các biến giải thích đầy đủ.

Nếu khai thác cả 120 điều kiện, có thể sử dụng mô hình đa mức với hiệu ứng ngẫu nhiên theo nghiên cứu, phương sai chuẩn cụm hoặc Bootstrap theo cụm. Cần lưu ý số cụm độc lập chỉ bằng 22.

**Nguồn đối chiếu:** `continuous_ci95`, `power.welch_approx`, `subgroups_all_conditions_stratum`.

---

## 4.2. Đáp án D2 – LOD, Log-Rank, Tobit và Fisher

### Bước 1. Xác định cơ chế kiểm duyệt

Khi mức giảm thực $R_i^*$ vượt cận dưới $L_i$, dữ liệu quan sát có thể biểu diễn bằng:

$$
R_i=\min(R_i^*,L_i)
$$

Với bản ghi kiểm duyệt, thông tin quan sát được là:

$$
R_i^*\ge L_i
$$

Kiểm duyệt (censoring) giữ lại bản ghi và thông tin về giới hạn. Cắt cụt mẫu (truncation) có nghĩa là một số quan sát không xuất hiện trong mẫu do cơ chế lựa chọn.

P15 và P21 thuộc trường hợp kiểm duyệt phải trên thang mức giảm log.

### Bước 2. So sánh Log-Rank và Tobit

| Tiêu chí | Log-Rank | Tobit kiểm duyệt phải |
|---|---|---|
| Mục tiêu | So sánh phân bố giữa các nhóm | Ước lượng mối liên hệ có điều chỉnh |
| Loại phương pháp | Phi tham số | Tham số |
| Đại lượng quan tâm | Hàm $S(r)=P(R>r)$ | Trung bình có điều kiện của biến tiềm ẩn |
| Xử lý LOD | Sử dụng tập nguy cơ và trạng thái kiểm duyệt | Sử dụng xác suất vượt cận dưới |
| Điều chỉnh đồng biến | Hạn chế trong kiểm định cơ bản | Có thể đưa nhiều đồng biến vào mô hình |
| Giả định quan trọng | Kiểm duyệt độc lập có điều kiện phù hợp | Dạng mô hình, phân bố sai số và cơ chế kiểm duyệt phù hợp |

Log-Rank phù hợp khi câu hỏi tập trung vào sự khác biệt phân bố giữa các nhóm. Tobit phù hợp khi cần ước lượng hệ số hồi quy sau khi điều chỉnh các biến giải thích.

Ở đây, trục phân tích sống còn là mức giảm log, không phải thời gian sống của vi sinh vật.

### Bước 3. Mô hình Tobit

Mô hình được xét:

$$
R_i^*=\beta_0+\beta_1ph_i+
\beta_2contact\_time\_min_i+
\beta_3is\_solid\_offsite_i+\varepsilon_i
$$

với:

$$
\varepsilon_i\sim N(0,\sigma^2)
$$

Đặt $\mu_i=X_i\beta$. Đóng góp vào log-likelihood được xác định theo trạng thái quan sát:

$$
\ell_i=
\begin{cases}
\log\left[\frac{1}{\sigma}\phi\left(\frac{R_i-\mu_i}{\sigma}\right)\right],
& \text{quan sát chính xác}\\[6pt]
\log\left[1-\Phi\left(\frac{L_i-\mu_i}{\sigma}\right)\right],
& \text{kiểm duyệt phải}
\end{cases}
$$

Trong đó $\phi$ và $\Phi$ lần lượt là hàm mật độ và hàm phân phối tích lũy chuẩn tắc.

### Bước 4. Kiểm định Fisher cho ngưỡng 3 log

Nếu một quan sát kiểm duyệt có cận dưới ≥3 log, trạng thái đạt ngưỡng đã được xác định. Nếu cận dưới nhỏ hơn 3 log, cần xem trạng thái đạt ngưỡng là chưa xác định.

```python
assert (study.loc[study["censored"], "R"] >= 3).all()

study["pass3"] = (study["R"] >= 3).astype(int)


def fisher_table(frame):
    table = pd.crosstab(frame["group"], frame["pass3"])
    table = table.reindex(
        index=["G1", "G2"], columns=[1, 0], fill_value=0
    )
    odds_ratio, p = stats.fisher_exact(
        table.to_numpy(), alternative="two-sided"
    )
    return table, odds_ratio, p


table, odds_ratio, p = fisher_table(study)
print(table)
print("OR:", odds_ratio)
print("Fisher p:", p)
```

### Đáp án số học D2

| Nhóm | Đạt ≥3 log | Dưới 3 log | Tổng | Tỷ lệ đạt |
|---|---:|---:|---:|---:|
| G1 | 10 | 1 | 11 | 90,91% |
| G2 | 2 | 9 | 11 | 18,18% |
| **Tổng** | **12** | **10** | **22** | **54,55%** |

| Chỉ tiêu | Kết quả |
|---|---:|
| Fisher exact p, hai phía | 0,0019052155275065493 |
| Chênh lệch tỷ lệ đạt | 0,727273 |
| KTC 95% Newcombe của chênh lệch | [0,315965; 0,877586] |
| Odds ratio đạt ngưỡng | 45,000000 |
| KTC 95% log-Wald của OR | [3,465457; 584,338545] |
| OR ước lượng hợp lý cực đại có điều kiện | 33,976823 |
| KTC 95% chính xác có điều kiện | [2,661696; 2159,937696] |

Odds đạt ngưỡng của G1 bằng 45 lần odds của G2 trong bảng quan sát. Khoảng tin cậy rất rộng phản ánh độ bất định lớn do số lượng nghiên cứu nhỏ.

KTC 95% Wilson của từng tỷ lệ:

- G1: [0,622642; 0,983768].
- G2: [0,051368; 0,476981].

### Bước 5. Phân tích độ nhạy P14

P14 là trường hợp biên khoảng 3,0 log với đối chứng PBS. Phân tích chính xếp P14 vào nhóm đạt. Phân tích độ nhạy chuyển P14 sang nhóm chưa đạt.

```python
sensitivity = study.copy()
sensitivity.loc["P14", "pass3"] = 0

table_p14, or_p14, p_p14 = fisher_table(sensitivity)
print(table_p14)
print("Fisher p sau đổi nhãn P14:", p_p14)
```

| Kịch bản | G1 đạt/chưa đạt | G2 đạt/chưa đạt | Fisher p |
|---|---|---|---:|
| P14 đạt | 10/1 | 2/9 | 0,001905 |
| P14 chưa đạt | 9/2 | 2/9 | 0,008922 |

Giá trị p chính xác của kịch bản thứ hai là 0,008922192358724868.

Cả hai kịch bản đều cho bằng chứng về sự khác biệt tỷ lệ đạt giữa hai nhóm ở mức ý nghĩa 0,05. Độ mạnh của bằng chứng thay đổi theo cách phân loại trường hợp biên.

**Nguồn đối chiếu:** `binary_ci95`, `binary_ci95.p14_boundary_sensitivity_n22`.

---

## 4.3. Đáp án D3 – Phân tích dữ liệu khuyết

### Bước 1. Phân biệt MCAR, MAR và MNAR

| Cơ chế | Định nghĩa | Ví dụ diễn giải trong nghiên cứu tình huống |
|---|---|---|
| MCAR | Xác suất khuyết độc lập với cả dữ liệu quan sát và dữ liệu chưa quan sát | Mất thông tin ngẫu nhiên trong quá trình lưu trữ |
| MAR | Sau khi điều kiện hóa theo các biến quan sát, xác suất khuyết độc lập với giá trị chưa quan sát | Việc báo cáo pH phụ thuộc vào loại nghiên cứu đã biết |
| MNAR | Xác suất khuyết vẫn phụ thuộc vào chính giá trị chưa quan sát sau khi đã điều chỉnh các biến quan sát | Khả năng báo cáo pH phụ thuộc vào giá trị pH thực tế chưa được công bố |

Đây là các giả thuyết về cơ chế phát sinh dữ liệu khuyết. Việc phân biệt MAR và MNAR thường cần thêm thông tin ngoài tập dữ liệu quan sát.

### Bước 2. Kiểm tra dữ liệu khuyết `ph`

```python
study["ph_numeric"] = pd.to_numeric(study["ph"], errors="coerce")
study["missing_ph"] = study["ph_numeric"].isna()

missing_ids = set(study.index[study["missing_ph"]])
expected = {"P02", "P04", "P20", "P24", "P33", "P35"}
assert missing_ids == expected

missing_table = pd.crosstab(
    study["group"], study["missing_ph"]
).reindex(index=["G1", "G2"], columns=[True, False])

print(missing_table)
print("Fisher p:", stats.fisher_exact(missing_table.to_numpy())[1])
```

Bảng đối chiếu:

| Nhóm | Thiếu `ph` | Có `ph` | Tổng |
|---|---:|---:|---:|
| G1 | 2 | 9 | 11 |
| G2 | 4 | 7 | 11 |
| **Tổng** | **6** | **16** | **22** |

### Bước 3. So sánh mức giảm log theo trạng thái khuyết

```python
a = study.loc[study["missing_ph"], "R"].to_numpy()
b = study.loc[~study["missing_ph"], "R"].to_numpy()

print("Trung vị nhóm thiếu:", np.median(a))
print("Trung vị nhóm có:", np.median(b))
print("Mann–Whitney hoán vị:", exact_rank_p(a, b))
```

Phép kiểm tra mô tả này sử dụng đủ 22 giá trị ghi nhận, gồm các cận dưới LOD. Cần lưu ý giới hạn đó khi diễn giải thứ hạng.

### Đáp án số học D3

| Chỉ tiêu | `ph` | `activation_time_min` |
|---|---:|---:|
| Số nghiên cứu khuyết | 6 | 3 |
| Tỷ lệ khuyết | 27,27% | 13,64% |
| Trung vị mức giảm ở nhóm khuyết | 1,875 | 3,13 |
| Trung vị mức giảm ở nhóm có báo cáo | 3,175 | 3,00 |
| Fisher p | 0,635117 | 1,000000 |
| Mann–Whitney p hoán vị chính xác | 0,482021 | 0,637013 |

Giá trị đối chiếu đầy đủ:

- `ph.fisher_p` = 0,6351172047766476.
- `ph.mann_whitney_p_exact_permutation` = 0,4820205594199402.
- `activation_time_min.fisher_p` = 1,0.
- `activation_time_min.mann_whitney_p_exact_permutation` = 0,637012987012987.

Ba nghiên cứu thiếu `activation_time_min` là P11, P28 và P30.

### Bước 4. Kiểm tra khả năng ngoại suy

```python
animal_ids = {"P02", "P33", "P35"}
animal = study.loc[sorted(animal_ids)]

print(animal[["R", "ph", "missing_ph"]])
assert animal["missing_ph"].all()

complete = study.loc[~study["missing_ph"]].copy()
print("Số nghiên cứu có pH:", len(complete))
print("Số nghiên cứu protein động vật còn lại:",
      complete.index.isin(animal_ids).sum())
```

Kết quả cần thu được:

- Số nghiên cứu có `ph`: 16.
- Số nghiên cứu protein động vật trong tập có `ph`: 0.
- Số nghiên cứu protein động vật bị loại khi phân tích complete-case: 3/3.

### Diễn giải

Fisher p = 0,6351 và Mann–Whitney p = 0,4820 cho thấy dữ liệu hiện có chưa cung cấp đủ bằng chứng để bác bỏ các giả thuyết tương ứng.

Hai kết quả này chưa chứng minh cơ chế MCAR. Với 22 nghiên cứu, các kiểm định có thể thiếu khả năng phát hiện khác biệt. Việc cả ba nghiên cứu protein động vật cùng thiếu `ph` cho thấy một khoảng trống dữ liệu có ý nghĩa thực tiễn.

Mô hình complete-case thiếu hoàn toàn đại diện của nhóm protein động vật. Khả năng dự báo cho thịt và cá vì thế chưa được đánh giá trực tiếp.

### Hướng xử lý phù hợp

1. Báo cáo tỷ lệ khuyết theo từng phân tầng, kèm danh sách nghiên cứu bị loại.
2. Trình bày song song kết quả trên 22 nghiên cứu và kết quả complete-case trên 16 nghiên cứu.
3. Đánh giá độ nhạy bằng mô hình giảm biến, sử dụng các biến được báo cáo đầy đủ hơn.
4. Nếu áp dụng multiple imputation, công bố giả định MAR và đánh giá mức độ phụ thuộc vào giả định đó.
5. Xem xét phân tích độ nhạy MNAR khi có cơ sở nghi ngờ cơ chế báo cáo chọn lọc.
6. Giới hạn kết luận dự báo trong phạm vi dữ liệu đã được đại diện và thẩm định.

Ở phân tầng thiếu `ph` hoàn toàn, phương pháp điền khuyết phải dựa nhiều vào giả định ngoại suy từ các phân tầng khác.

**Nguồn đối chiếu:** `missingness_tests_22`, `subgroups_study_stratum.Food_animal_protein`.

---

## 4.4. Đáp án D4 – Suy luận thống kê và dự báo LOOCV

### Bước 1. Tái lập phân tích mở rộng

Sử dụng script chính thức của dự án để tái lập quy trình Tobit, OLS, Bootstrap và đánh giá chéo.

```python
import subprocess
import sys

subprocess.run(
    [sys.executable, "scripts/run_extended_biomed_stats.py"],
    check=True
)
```

Đọc kết quả JSON sau khi script hoàn tất.

```python
import json

result_path = Path("data/processed/biomed_stats_v2.json")
if not result_path.exists():
    paths = [p for p in Path(".").rglob("biomed_stats_v2.json") if "releases" not in p.parts]
    result_path = paths[0]

with result_path.open(encoding="utf-8-sig") as f:
    results = json.load(f)

print(pd.DataFrame(results["models"]["tobit"]["coefficients"]).T)
print(pd.DataFrame({"in_sample": results["models"]["tobit"]["in_sample"], "loocv": results["models"]["tobit"]["loocv"]}).T)
print(pd.DataFrame({"in_sample": results["models"]["ols"]["in_sample"], "loocv": results["models"]["ols"]["loocv"]}).T)
```

### Bước 2. Đọc hệ số hồi quy Tobit

Mô hình Tobit sử dụng 16 nghiên cứu có đủ biến giải thích, gồm 14 quan sát chính xác và hai quan sát kiểm duyệt phải.

| Biến | Hệ số β | SE | Wald z | p | KTC 95% Wald |
|---|---:|---:|---:|---:|---|
| Intercept | 5,042572 | 1,956949 | 2,576752 | 0,009973 | [1,207022; 8,878122] |
| `ph` | −0,555342 | 0,627531 | −0,884963 | 0,376177 | [−1,785281; 0,674597] |
| `contact_time_min` | 0,026928 | 0,018861 | 1,427756 | 0,153362 | [−0,010038; 0,063895] |
| `is_solid_offsite` | −1,998420 | 0,678548 | −2,945143 | 0,003228 | [−3,328349; −0,668491] |

Đối với `is_solid_offsite`:

$$
H_0:\beta_3=0
$$

$$
H_1:\beta_3\ne0
$$

Giá trị p chính xác là 0,0032280574075403243.

Sau khi điều chỉnh theo các biến trong mô hình, nhóm thực phẩm rắn có mức giảm log tiềm ẩn trung bình thấp hơn khoảng 1,998 log so với nhóm tham chiếu.

Đây là mối liên hệ có điều chỉnh trong dữ liệu quan sát. Diễn giải nhân quả cần thêm các giả định về thiết kế và yếu tố gây nhiễu.

Kết quả Bootstrap của hệ số `is_solid_offsite`:

| Chỉ tiêu | Giá trị |
|---|---:|
| KTC 95% Bootstrap | [−3,441454; −0,611733] |
| Số lần lặp hợp lệ | 10.000 |
| Số lần thử | 10.003 |
| Số lần bị loại do thiếu hạng | 3 |

### Bước 3. Phân tích độ nhạy bằng OLS

OLS sử dụng 14 quan sát có kết quả chính xác và đầy đủ biến giải thích.

| Chỉ tiêu của `is_solid_offsite` | Giá trị |
|---|---:|
| Hệ số OLS | −1,720471 |
| p thông thường | 0,048480 |
| SE hiệu chỉnh HC3 | 0,732509 |
| p hiệu chỉnh HC3 | 0,040728 |
| KTC 95% HC3 | [−3,352602; −0,088340] |
| KTC 95% Bootstrap | [−3,177162; −0,174800] |

Cả Tobit và OLS đều ghi nhận hệ số âm cho nhóm thực phẩm rắn. Độ lớn hệ số và mức độ bất định thay đổi theo cách sử dụng thông tin kiểm duyệt và giả định mô hình.

### Bước 4. Đánh giá LOOCV

Leave-One-Out Cross-Validation (LOOCV) lần lượt giữ lại một nghiên cứu để đánh giá và sử dụng các nghiên cứu còn lại để huấn luyện mô hình.

Tại mỗi vòng lặp, toàn bộ bước ước lượng phụ thuộc vào dữ liệu phải được thực hiện trên tập huấn luyện. Nghiên cứu được giữ lại chỉ được sử dụng để đánh giá dự báo của vòng đó.

Với bài toán hồi quy:

$$
RMSE=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat y_i)^2}
$$

$$
MAE=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat y_i|
$$

$$
R^2_{CV}=1-\frac{\sum_{i=1}^{n}(y_i-\hat y_i^{(-i)})^2}
{\sum_{i=1}^{n}(y_i-\bar y)^2}
$$

Trong đó $\hat y_i^{(-i)}$ là dự báo cho nghiên cứu thứ $i$ từ mô hình đã loại nghiên cứu đó khỏi tập huấn luyện.

### Đáp án số học D4 – Hiệu năng hồi quy

Các chỉ số liên tục được đánh giá trên 14 nghiên cứu có giá trị kết quả chính xác.

| Mô hình | Đánh giá | n | RMSE | MAE | R² |
|---|---|---:|---:|---:|---:|
| Tobit | Trong mẫu | 14 | 1,208696 | 1,049935 | 0,290973 |
| Tobit | LOOCV | 14 | 1,741337 | 1,465582 | −0,471615 |
| OLS | Trong mẫu | 14 | 1,138478 | 0,969155 | 0,370961 |
| OLS | LOOCV | 14 | 1,596042 | 1,387272 | −0,236281 |

R² LOOCV của Tobit bằng −0,47161493322098336.

Theo công thức trên, tổng bình phương sai số dự báo ngoài mẫu của Tobit bằng khoảng 1,472 lần tổng bình phương độ lệch quanh trung bình quan sát.

OLS có RMSE và MAE ngoài mẫu thấp hơn Tobit trong bộ dữ liệu này. Tuy nhiên, cả hai mô hình đều có R² LOOCV âm.

### Bước 5. Đánh giá dự báo nhị phân bằng Brier score

Brier score đo sai số bình phương trung bình giữa xác suất dự báo và nhãn thực tế:

$$
BS=\frac{1}{n}\sum_{i=1}^{n}(p_i-y_i)^2
$$

Trong đó $y_i\in\{0,1\}$ và $p_i\in[0,1]$. Brier score càng thấp thì sai số xác suất càng nhỏ.

```python
classification = results["classification"]

for key in [
    "n", "hits", "auroc", "average_precision",
    "brier", "brier_loo_prevalence", "brier_loo_matrix_only"
]:
    print(key, classification[key])

print("Chênh lệch Brier:",
      classification["brier"]
      - classification["brier_loo_matrix_only"])
```

| Mô hình | Brier score LOOCV |
|---|---:|
| Chỉ sử dụng tỷ lệ đạt trong tập huấn luyện | 0,266667 |
| Mô hình đa biến | 0,200282 |
| Chỉ sử dụng nhóm bối cảnh | 0,191840 |

Chênh lệch giữa mô hình đa biến và mô hình chỉ sử dụng nhóm bối cảnh:

$$
0,20028210759062956-0,1918402777777778
\approx0,008442
$$

Mô hình đa biến cải thiện Brier score so với mô hình chỉ sử dụng tỷ lệ đạt chung. Mô hình chỉ sử dụng nhóm bối cảnh có Brier score thấp nhất trong ba phương án được đánh giá.

Chưa có bằng chứng từ kết quả LOOCV cho thấy việc bổ sung `ph` và `contact_time_min` cải thiện độ chính xác xác suất so với mô hình chỉ sử dụng nhóm bối cảnh.

### Bước 6. Đánh giá khả năng phân biệt và hiệu chuẩn xác suất

```python
cal = classification["calibration"]

for key in [
    "mean_predicted", "observed_rate", "gap",
    "intercept", "intercept_ci95",
    "slope", "slope_ci95"
]:
    print(key, cal[key])

print("AUROC CI95:", classification["auroc_bootstrap_ci95"])
print("AUPRC:", classification["auprc_trapezoid"])
```

| Chỉ số | Kết quả đối chiếu |
|---|---:|
| Số nghiên cứu | 16 |
| Số nghiên cứu đạt ngưỡng | 10 |
| AUROC | 0,733333 |
| Bootstrap 95% CI của AUROC | [0,416667; 1,000000] |
| AUPRC theo quy tắc hình thang | 0,781084 |
| Average Precision | 0,803001 |
| Xác suất dự báo trung bình | 0,511538 |
| Tỷ lệ đạt quan sát | 0,625000 |
| Chênh lệch dự báo − quan sát | −0,113462 |
| Calibration intercept | 0,609623 |
| 95% CI của intercept | [−0,557667; 1,776913] |
| Calibration slope | 0,592835 |
| 95% CI của slope | [−0,182800; 1,368469] |

AUROC bằng 0,7333 cho thấy mô hình có khả năng phân biệt nhất định trên các dự báo ngoài mẫu. Khoảng tin cậy rộng và bao gồm 0,5, vì vậy độ chính xác của ước lượng còn hạn chế.

Khoảng tin cậy AUROC được tính bằng bootstrap phân tầng trên các dự báo ngoài mẫu đã cố định. Phương pháp này phản ánh bất định có điều kiện trên các mô hình đã khớp, chưa bao quát toàn bộ biến thiên do huấn luyện lại mô hình.

Xác suất dự báo trung bình thấp hơn tỷ lệ đạt quan sát khoảng 11,35 điểm phần trăm. Hệ số hiệu chuẩn ước lượng bằng 0,592835 gợi ý xác suất dự báo có thể phân tán quá mức. Khoảng tin cậy của hệ số này vẫn bao gồm giá trị lý tưởng bằng 1.

#### Kiểm tra hiệu chuẩn theo khoảng xác suất

```python
import pandas as pd

calibration_table = pd.DataFrame(cal["bins"])

print(calibration_table[
    ["low", "high", "n", "hits", "predicted", "observed"]
].to_string(index=False))
```

| Khoảng xác suất | n | Số đạt | Xác suất TB dự báo | Tỷ lệ đạt quan sát |
|---|---:|---:|---:|---:|
| 0,00–0,25 | 5 | 2 | 0,138420 | 0,400000 |
| 0,25–0,50 | 2 | 0 | 0,352634 | 0,000000 |
| 0,50–0,75 | 4 | 4 | 0,632080 | 1,000000 |
| 0,75–1,00 | 5 | 4 | 0,851782 | 0,800000 |

Mỗi khoảng chỉ chứa từ 2 đến 5 nghiên cứu. Các tỷ lệ quan sát vì vậy rất nhạy với từng nghiên cứu riêng lẻ.

### Bước 7. Phân tích độ nhạy đối với trường hợp biên P14

P14 có mức giảm xấp xỉ 3,0 log với đối chứng PBS. Việc phân loại nghiên cứu này ảnh hưởng trực tiếp đến nhãn nhị phân.

```python
p14_binary = results["binary"][
    "p14_boundary_sensitivity_n22"
]
p14_model = classification["p14_boundary_sensitivity"]

print(p14_binary)
print(p14_model)
```

| Chỉ số | P14 được xếp đạt | P14 được xếp chưa đạt |
|---|---:|---:|
| Fisher exact p, N = 22 | 0,001905 | 0,008922 |
| Số nghiên cứu đạt, N = 16 | 10 | 9 |
| AUROC LOOCV | 0,733333 | 0,650794 |
| Brier score LOOCV | 0,200282 | 0,237872 |

Kết quả Fisher vẫn có ý nghĩa thống kê ở mức 0,05 trong cả hai cách mã hóa. Trong khi đó, khả năng phân biệt giảm và sai số xác suất tăng khi thay đổi nhãn P14.

Phân tích độ nhạy cho thấy kết luận về sự khác biệt giữa hai nhóm tương đối ổn định trước cách mã hóa này, còn các chỉ số dự báo phụ thuộc đáng kể vào một quan sát biên.

### Đáp án D4

Sinh viên cần phân biệt ba câu hỏi thống kê.

| Câu hỏi | Đại lượng trả lời | Kết luận từ dữ liệu |
|---|---|---|
| Bối cảnh có liên hệ với mức giảm log sau hiệu chỉnh các biến đã xét hay không? | Tobit Wald p = 0,003228 | Có bằng chứng về mối liên hệ trong mô hình đã khớp |
| Mô hình dự báo mức giảm log của nghiên cứu được giữ lại tốt đến đâu? | R² LOOCV = −0,471615 | Sai số dự báo lớn so với mốc trung bình quan sát |
| Các biến bổ sung có cải thiện dự báo xác suất đạt ngưỡng hay không? | Brier = 0,200282 so với 0,191840 | Mô hình chỉ sử dụng bối cảnh có sai số xác suất thấp hơn |

Giá trị p nhỏ và R² LOOCV âm hoàn toàn có thể đồng thời xuất hiện. Kiểm định Wald đánh giá giả thuyết về một hệ số dưới các giả định của mô hình. LOOCV đánh giá sai số khi dự báo nghiên cứu được giữ ngoài tập huấn luyện.

Với 16 nghiên cứu đủ biến và 3 hệ số góc, trung bình chỉ có 5,33 nghiên cứu trên mỗi hệ số góc. Số nghiên cứu dùng để đánh giá sai số liên tục còn 14 sau khi loại các quan sát bị kiểm duyệt khỏi phép chấm điểm.

Cỡ mẫu nhỏ, dữ liệu khuyết, sự khác biệt giữa các nghiên cứu và bất định của các hệ số đều có thể góp phần làm giảm khả năng khái quát hóa.

**Kết luận cần đạt:** Dữ liệu hỗ trợ nhận định về mối liên hệ thống kê giữa bối cảnh và kết quả quan sát. Khả năng dự báo cho nghiên cứu mới vẫn cần được kiểm định độc lập.

---

## 4.6. Lời giải D5 — Sai số phân loại và trách nhiệm ra quyết định

### Bước 1. Xác định lớp dương

Trong bài tập này, lớp dương được định nghĩa là nghiên cứu có mức giảm được phân loại đạt ngưỡng 3 log.

| Nhãn | Dự báo | Quan sát | Ý nghĩa |
|---|---|---|---|
| TP — True Positive | Đạt | Đạt | Phân loại đúng trường hợp đạt |
| FP — False Positive | Đạt | Chưa đạt | Đánh giá quá cao kết quả |
| TN — True Negative | Chưa đạt | Chưa đạt | Phân loại đúng trường hợp chưa đạt |
| FN — False Negative | Chưa đạt | Đạt | Bỏ sót trường hợp đạt |

Việc quy định rõ lớp dương đặc biệt quan trọng trong các bài toán y sinh. Khi đảo định nghĩa lớp dương, ý nghĩa của FP, FN, độ nhạy và độ đặc hiệu cũng thay đổi.

### Bước 2. Đọc ma trận nhầm lẫn từ kết quả LOOCV

```python
thresholds = classification["thresholds"]

for key, row in thresholds.items():
    print(f"\nNgưỡng xác suất {key}")
    print("TP, FP, TN, FN:",
          row["tp"], row["fp"], row["tn"], row["fn"])
    print("FP IDs:", row["fp_ids"])
    print("FN IDs:", row["fn_ids"])
```

#### Ngưỡng xác suất 0,50

| Quan sát thực tế | Dự báo đạt | Dự báo chưa đạt | Tổng |
|---|---:|---:|---:|
| Đạt | 8 TP | 2 FN | 10 |
| Chưa đạt | 1 FP | 5 TN | 6 |
| Tổng | 9 | 7 | 16 |

- FP gồm `P11`.
- FN gồm `P28`, `P30`.

#### Ngưỡng xác suất 0,70

| Quan sát thực tế | Dự báo đạt | Dự báo chưa đạt | Tổng |
|---|---:|---:|---:|
| Đạt | 5 TP | 5 FN | 10 |
| Chưa đạt | 1 FP | 5 TN | 6 |
| Tổng | 6 | 10 | 16 |

- FP gồm `P11`.
- FN gồm `P05`, `P08`, `P10`, `P28`, `P30`.

### Bước 3. Tính lại các chỉ số phân loại

Độ nhạy (*Sensitivity*)

$$
\mathrm{Sensitivity}=\frac{TP}{TP+FN}
$$

Độ đặc hiệu (*Specificity*)

$$
\mathrm{Specificity}=\frac{TN}{TN+FP}
$$

Giá trị dự báo dương (*Positive Predictive Value*)

$$
\mathrm{PPV}=\frac{TP}{TP+FP}
$$

Giá trị dự báo âm (*Negative Predictive Value*)

$$
\mathrm{NPV}=\frac{TN}{TN+FN}
$$

Điểm F1

$$
F_1=\frac{2TP}{2TP+FP+FN}
$$

```python
from math import isclose


def safe_ratio(numerator, denominator):
    if denominator == 0:
        return None
    return numerator / denominator


def classification_metrics(row):
    tp, fp, tn, fn = (
        row[key] for key in ("tp", "fp", "tn", "fn")
    )

    return {
        "sensitivity": safe_ratio(tp, tp + fn),
        "specificity": safe_ratio(tn, tn + fp),
        "ppv": safe_ratio(tp, tp + fp),
        "npv": safe_ratio(tn, tn + fn),
        "f1": safe_ratio(2 * tp, 2 * tp + fp + fn),
    }


for cutoff, row in thresholds.items():
    metrics = classification_metrics(row)

    assert sum(row[k] for k in ("tp", "fp", "tn", "fn")) == row["n"]

    for name, value in metrics.items():
        expected = row[name]
        if expected is None:
            assert value is None
        else:
            assert isclose(value, expected, abs_tol=1e-12)

    print(cutoff, metrics)
```

#### Đáp án số học

| Chỉ số | Ngưỡng 0,50 | Ngưỡng 0,70 |
|---|---:|---:|
| TP | 8 | 5 |
| FP | 1 | 1 |
| TN | 5 | 5 |
| FN | 2 | 5 |
| Sensitivity | 0,800000 | 0,500000 |
| Specificity | 0,833333 | 0,833333 |
| PPV | 0,888889 | 0,833333 |
| NPV | 0,714286 | 0,500000 |
| F1 | 0,842105 | 0,625000 |

Khi tăng ngưỡng từ 0,50 lên 0,70, số FP vẫn bằng 1 và số FN tăng từ 2 lên 5. Độ nhạy giảm 30 điểm phần trăm, trong khi độ đặc hiệu giữ ở mức 83,33%.

Trên bộ dữ liệu này, tăng ngưỡng chưa đem lại lợi ích quan sát được về giảm số trường hợp dương tính giả.

### Bước 4. Kiểm tra sai số theo từng bối cảnh

Đánh giá toàn bộ mẫu có thể che khuất sự khác biệt về hiệu năng giữa các nhóm.

```python
rows = []

for cutoff, result in thresholds.items():
    for group, values in result["by_matrix"].items():
        rows.append({
            "cutoff": cutoff,
            "group": group,
            "n": values["n"],
            "tp": values["tp"],
            "fp": values["fp"],
            "tn": values["tn"],
            "fn": values["fn"],
            "sensitivity": values["sensitivity"],
            "specificity": values["specificity"],
        })

print(pd.DataFrame(rows).to_string(index=False))
```

| Ngưỡng | Bối cảnh | n | TP | FP | TN | FN | Độ nhạy | Độ đặc hiệu |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0,50 | Huyền phù hoặc tại chỗ | 9 | 8 | 1 | 0 | 0 | 1,000 | 0,000 |
| 0,50 | Thực phẩm rắn ngoài vị trí hoạt hóa | 7 | 0 | 0 | 5 | 2 | 0,000 | 1,000 |
| 0,70 | Huyền phù hoặc tại chỗ | 9 | 5 | 1 | 0 | 3 | 0,625 | 0,000 |
| 0,70 | Thực phẩm rắn ngoài vị trí hoạt hóa | 7 | 0 | 0 | 5 | 2 | 0,000 | 1,000 |

Tại ngưỡng 0,50, mô hình phân loại toàn bộ 9 nghiên cứu thuộc nhóm huyền phù hoặc tại chỗ là đạt và toàn bộ 7 nghiên cứu thực phẩm rắn là chưa đạt.

Kết quả này phù hợp với trường `matches_matrix_only_at_half = true` trong JSON. Các nhãn dự báo trùng với mô hình chỉ sử dụng bối cảnh tại ngưỡng 0,50.

Hai nghiên cứu thực phẩm rắn đạt ngưỡng quan sát, `P28` và `P30`, đều bị phân loại sai ở cả hai ngưỡng xác suất.

Đối với các phân nhóm có mẫu số bằng 0, chỉ số tương ứng không xác định. Chẳng hạn, PPV của nhóm thực phẩm rắn tại ngưỡng 0,50 không xác định vì mô hình không dự báo trường hợp dương tính nào. Giá trị `null` trong JSON cần được giữ nguyên khi báo cáo.

### Bước 5. Đánh giá hậu quả của FP và FN

| Loại sai số | Hậu quả nếu sử dụng dự báo để ra quyết định | Vấn đề cần thảo luận |
|---|---|---|
| FP | Có thể tạo cảm giác an toàn sai lệch và dẫn đến chấp nhận một kết quả chưa đáp ứng tiêu chí | Trách nhiệm xác nhận bằng chứng trước khi đưa ra kết luận an toàn |
| FN | Có thể khiến một phương án có kết quả đạt bị loại khỏi quá trình xem xét | Chi phí cơ hội, nguồn lực đánh giá và nguy cơ bỏ sót bằng chứng |

Trong bối cảnh an toàn sinh học, hậu quả của FP có thể nghiêm trọng nếu một dự báo dương tính được sử dụng để xác nhận mức độ an toàn.

Có thể biểu diễn tổng tổn thất phân loại quan sát bằng hàm chi phí đơn giản

$$
L=C_{FP}\times FP+C_{FN}\times FN
$$

Trong đó $C_{FP}$ và $C_{FN}$ là chi phí tương ứng của một trường hợp phân loại sai.

Với hai ngưỡng đang xét

$$
L_{0,50}=C_{FP}+2C_{FN}
$$

$$
L_{0,70}=C_{FP}+5C_{FN}
$$

Suy ra

$$
L_{0,70}-L_{0,50}=3C_{FN}
$$

Nếu $C_{FN}>0$ và chi phí mỗi loại sai số được giả định cố định, ngưỡng 0,70 có tổng tổn thất quan sát cao hơn ngưỡng 0,50 trên 16 nghiên cứu này.

Bộ dữ liệu chưa cung cấp giá trị thực tế của hai hệ số chi phí. Kết quả trên là phép so sánh đại số giữa hai ma trận nhầm lẫn, chưa đủ để xác lập ngưỡng quyết định tối ưu cho ứng dụng thực tế.

### Bước 6. Áp dụng nguyên tắc Human-in-the-loop

*Human-in-the-loop* là cơ chế duy trì trách nhiệm đánh giá và quyết định của con người trong quá trình sử dụng mô hình.

| Giai đoạn | Vai trò của mô hình | Trách nhiệm của người đánh giá |
|---|---|---|
| Kiểm tra dữ liệu | Tổng hợp thông tin và đánh dấu dữ liệu bất thường | Đối chiếu nguồn, đơn vị đo, LOD và dữ liệu khuyết |
| Phân tích | Cung cấp ước lượng và dự báo | Xem xét giả định, khoảng tin cậy và phạm vi áp dụng |
| Đánh giá sai số | Báo cáo FP, FN và hiệu năng theo nhóm | Đánh giá hậu quả của từng loại sai số |
| Xem xét kết luận | Cung cấp bằng chứng định lượng hỗ trợ | Thẩm định bằng chứng độc lập và chịu trách nhiệm về quyết định cuối cùng |

Ngưỡng 3 log trong nghiên cứu tình huống là tiêu chí phân loại phục vụ phân tích thống kê. Việc xác nhận an toàn thực phẩm còn phụ thuộc vào tiêu chuẩn chuyên ngành, mục đích sử dụng và bằng chứng thẩm định tương ứng.

Đặc biệt, cả ba nghiên cứu thực phẩm có nguồn gốc động vật đều thiếu `ph`. Mô hình đa biến sử dụng các trường hợp đầy đủ dữ liệu vì vậy chưa được đánh giá trực tiếp trên phân nhóm này.

### Đáp án D5

Tại ngưỡng 0,50, mô hình tạo ra 1 FP (`P11`) và 2 FN (`P28`, `P30`). Khi tăng ngưỡng lên 0,70, trường hợp FP vẫn là `P11`, còn số FN tăng lên 5.

Độ nhạy chung bằng 80% tại ngưỡng 0,50 che khuất độ nhạy bằng 0% trong nhóm thực phẩm rắn. Việc đánh giá theo phân nhóm là cần thiết để nhận diện giới hạn này.

**Kết luận cần đạt:** Mô hình hiện tại phù hợp với mục đích minh họa phương pháp thống kê và hỗ trợ xem xét bằng chứng. Quyết định liên quan đến an toàn sinh học cần có người có chuyên môn thẩm định, đặc biệt đối với các trường hợp ngoài phạm vi dữ liệu huấn luyện.

---

## 4.7. Bảng đáp án tổng hợp và tiêu chí tự kiểm tra

| Câu hỏi | Kết quả định lượng bắt buộc | Năng lực cần thể hiện |
|---|---|---|
| D1 | 22 nghiên cứu, 120 điều kiện, 36 ô P02. Phân tích liên tục gồm 9 và 11 nghiên cứu. Chênh lệch trung bình 2,313332 log | Xác định đơn vị phân tích, nhận diện lặp giả và giải thích ảnh hưởng của trọng số |
| D2 | P15 và P21 bị kiểm duyệt phải. Fisher p = 0,001905. Tobit β của `is_solid_offsite` = −1,998420 | Phân biệt giá trị chính xác với cận dưới, giải thích vai trò của Log-Rank và Tobit |
| D3 | Thiếu `ph` ở 6/22 nghiên cứu và 3/3 nghiên cứu thực phẩm nguồn gốc động vật. Fisher p = 0,635117. Mann–Whitney hoán vị p = 0,482021 | Phân biệt MCAR, MAR và MNAR, nhận diện giới hạn ngoại suy |
| D4 | Tobit Wald p = 0,003228. R² trong mẫu = 0,290973. R² LOOCV = −0,471615. Brier = 0,200282 so với 0,191840 | Phân biệt suy luận, dự báo, khả năng phân biệt và hiệu chuẩn |
| D5 | Ngưỡng 0,50 có 8 TP, 1 FP, 5 TN, 2 FN. Ngưỡng 0,70 có 5 TP, 1 FP, 5 TN, 5 FN | Phân tích hậu quả sai số và xác định trách nhiệm của người ra quyết định |

### Kiểm tra tự động các kết quả trọng tâm

Đoạn mã dưới đây đối chiếu các trường trọng tâm trong `biomed_stats_v2.json` với đáp án chuẩn. Sinh viên chạy sau bước nạp biến `results`.

```python
from math import isclose


def check_number(actual, expected):
    assert isclose(
        actual,
        expected,
        rel_tol=1e-10,
        abs_tol=1e-12,
    ), (actual, expected)


# D1 — Đơn vị phân tích và chênh lệch trung bình
continuous = results["continuous"]
power = results["power"]

assert (power["n1"], power["n2"]) == (9, 11)
check_number(
    continuous["mean_difference"]["estimate"],
    2.3133323232323235,
)

# D2 — Kết cục nhị phân và mô hình kiểm duyệt
binary = results["binary"]
tobit = results["models"]["tobit"]["coefficients"]["is_solid_offsite"]

assert binary["observed"] == [[10, 1], [2, 9]]
check_number(binary["fisher_p"], 0.0019052155275065493)
check_number(tobit["beta"], -1.9984198854926838)
check_number(tobit["p"], 0.0032280574075403243)

# D3 — Dữ liệu pH khuyết
missing = results["missingness"]["tests"]["all_lower_bounds"]["ph"]

assert set(missing["missing_ids"]) == {
    "P02", "P04", "P20", "P24", "P33", "P35"
}

check_number(missing["fisher_p"], 0.6351172047766476)
check_number(
    missing["mann_whitney_p_exact_permutation"],
    0.4820205594199402,
)

animal = results["subgroups"]["study_lower_bounds"]["matrix_stratum"][
    "Food_animal_protein"
]

assert animal["n_studies"] == 3
assert set(animal["study_ids"]).issubset(missing["missing_ids"])

# D4 — Dự báo ngoài mẫu
prediction = results["models"]["tobit"]
classification = results["classification"]

check_number(prediction["in_sample"]["r2"], 0.2909729502880992)
check_number(prediction["loocv"]["r2"], -0.47161493322098336)
check_number(classification["brier"], 0.20028210759062956)
check_number(
    classification["brier_loo_matrix_only"],
    0.1918402777777778,
)

# D5 — Ma trận nhầm lẫn
expected_counts = {
    "0.50": (8, 1, 5, 2),
    "0.70": (5, 1, 5, 5),
}

for cutoff, expected in expected_counts.items():
    row = classification["thresholds"][cutoff]
    observed = tuple(row[k] for k in ("tp", "fp", "tn", "fn"))
    assert observed == expected

print("Các trường kết quả D1–D5 khớp đáp án đối chiếu.")
```

Các phép kiểm tra này xác nhận tính nhất quán giữa tệp kết quả và đáp án số học. Việc tái lập độc lập từ CSV còn yêu cầu chạy quy trình phân tích và đối chiếu cách lựa chọn quan sát, mã hóa biến, xử lý kiểm duyệt và cấu hình bootstrap.

### Những lỗi diễn giải cần tự phát hiện

| Phát biểu cần sửa | Diễn giải chính xác |
|---|---|
| “Có 120 mẫu độc lập.” | Có 120 điều kiện được trích xuất từ 22 nghiên cứu. |
| “P02 cung cấp 36 nghiên cứu độc lập.” | P02 đóng góp 36 ô dữ liệu thuộc cùng một nghiên cứu. |
| “ND có nghĩa là số lượng bằng 0.” | ND cho biết kết quả nằm dưới giới hạn phát hiện của phép đo. |
| “Mức giảm tại LOD là giá trị chính xác.” | Mức giảm suy ra từ LOD là cận dưới khi số lượng sau xử lý nằm dưới giới hạn phát hiện. |
| “Kiểm định dữ liệu khuyết có p > 0,05 nên dữ liệu chắc chắn MCAR.” | Kiểm định chưa phát hiện khác biệt có ý nghĩa thống kê theo tiêu chí được xét. Cơ chế khuyết vẫn cần được đánh giá bằng kiến thức về quá trình thu thập dữ liệu. |
| “p = 0,0032 chứng minh mô hình dự báo tốt.” | Giá trị p đánh giá giả thuyết về hệ số. Hiệu năng dự báo cần được đánh giá ngoài mẫu. |
| “R² âm là lỗi lập trình.” | R² ngoài mẫu có thể âm khi tổng bình phương sai số dự báo vượt tổng bình phương độ lệch quanh trung bình tham chiếu. |
| “Tăng ngưỡng luôn làm giảm FP.” | Trong dữ liệu này, số FP bằng 1 ở cả hai ngưỡng được khảo sát. |
| “Đạt 3 log đồng nghĩa với an toàn thực phẩm.” | Đạt 3 log là nhãn phân tích của nghiên cứu tình huống. Kết luận an toàn cần tiêu chí và bằng chứng thẩm định phù hợp. |

---

## Tài liệu đối chiếu

### A. Tài liệu và dữ liệu của dự án

| Tài liệu | Nội dung cần đối chiếu |
|---|---|
| Sổ tay Hướng dẫn, mục 4.3 — *Case Study Conversion* | Cấu trúc nghiên cứu tình huống, câu hỏi thảo luận và hướng dẫn giải |
| `DATA_DICTIONARY.md` | Định nghĩa biến, đơn vị đo, mã hóa dữ liệu khuyết, giới hạn phát hiện và quy tắc lựa chọn quan sát |
| `data/processed/paw_study_level.csv` | Bộ dữ liệu cấp nghiên cứu dùng cho phân tích chính |
| `data/processed/paw_master_dataset.csv` | Bộ dữ liệu cấp điều kiện dùng để kiểm toán nguồn và đánh giá ảnh hưởng của lặp giả |
| `scripts/run_extended_biomed_stats.py` | Quy trình tính toán thống kê mở rộng và đánh giá dự báo |
| `biomed_stats_v2.json` | Kết quả số học chuẩn dùng để đối chiếu D1–D5 |
| Các công bố truy cập mở được lập chỉ mục qua OpenAlex | Nguồn gốc dữ liệu và thông tin cần kiểm tra lại khi gặp trường hợp bất thường |

### B. Bản đồ truy xuất kết quả trong JSON

| Nội dung | Khóa JSON |
|---|---|
| Dữ liệu khuyết | `missingness_tests_22` |
| Trung bình, trung vị, kích thước hiệu ứng và khoảng tin cậy | `continuous_ci95` |
| Bảng 2 × 2, Fisher, OR và chênh lệch tỷ lệ | `binary_ci95` |
| Công suất kiểm định và quy mô mô hình | `power` |
| Hệ số hồi quy Tobit | `tobit_coefficients` |
| Hiệu năng Tobit | `tobit_in_sample_vs_loocv` |
| Hệ số OLS và sai số chuẩn HC3 | `ols_coefficients` |
| Hiệu năng OLS | `ols_in_sample_vs_loocv` |
| Phân loại, Brier, AUROC và hiệu chuẩn | `classification_and_calibration` |
| Phân nhóm cấp nghiên cứu | `subgroups_study_stratum` |
| Phân nhóm cấp điều kiện theo bối cảnh | `subgroups_all_conditions_stratum` |
| Phân nhóm cấp điều kiện theo nhóm vi sinh vật | `subgroups_all_conditions_organism` |
| Tương quan với năm công bố và số điều kiện | `bias_spearman` |

| Phân tích bổ trợ đối chiếu (`biomed_stats_v2.json`) | Giá trị chuẩn |
|---|---|
| Hiệu chuẩn mô hình (calibration) | Hệ số chặn (*intercept*) = 0,610; hệ số góc (*slope*) = 0,593. |
| Phân tích độ nhạy khi quy P14 là thất bại (`P14-as-fail`) | AUROC = 0,6508; Brier = 0,2379. |
| Tương quan Spearman với giá trị tuyệt đối của mức giảm log₁₀ (abs(log_red)) | Năm công bố: ρ = −0,072, *p* = 0,747; số điều kiện: ρ = 0,335, *p* = 0,130. |

### C. Quy ước sử dụng đáp án

- Các bảng trình bày số thập phân theo quy ước tiếng Việt và làm tròn để thuận tiện cho việc đọc.
- Mã Python sử dụng dấu chấm thập phân và giữ độ chính xác của các giá trị JSON khi đối chiếu.
- Mọi kết quả thống kê phải đi kèm đơn vị phân tích và số quan sát thực sự tham gia phép tính.
- Các khoảng tin cậy bootstrap cần được đối chiếu cùng phương pháp lấy mẫu lại, số lần lặp và cấu hình sinh số ngẫu nhiên của chương trình gốc.
- Những đại lượng chưa được báo cáo trong JSON cần được tính lại từ dữ liệu nguồn trước khi ghi nhận là kết quả đã kiểm chứng.

---

## Kết luận học tập

Nghiên cứu tình huống PAW minh họa mối liên hệ giữa chất lượng dữ liệu, lựa chọn phương pháp thống kê và trách nhiệm diễn giải kết quả trong khoa học dữ liệu y sinh.

Từ 120 điều kiện thuộc 22 nghiên cứu, số quan sát sử dụng được thay đổi theo từng câu hỏi phân tích. Hai nghiên cứu có kết quả bị kiểm duyệt, sáu nghiên cứu thiếu `ph` và toàn bộ ba nghiên cứu thực phẩm có nguồn gốc động vật đều thiếu biến này.

Sự khác biệt giữa hai bối cảnh được thể hiện qua chênh lệch trung bình 2,3133 log và kiểm định Fisher với p = 0,001905. Mô hình Tobit cũng ghi nhận hệ số bối cảnh bằng −1,9984 log với p = 0,003228. Tuy nhiên, R² LOOCV bằng −0,4716 và Brier score của mô hình đa biến cao hơn mô hình chỉ sử dụng bối cảnh.

Sinh viên hoàn thành nghiên cứu tình huống khi có thể giải thích đồng thời các kết quả trên, xác định giới hạn của bằng chứng và trình bày được hậu quả của một quyết định dựa trên dự báo sai.


---

*Tài liệu học tập môn Phương pháp thống kê và dữ liệu y sinh.*  
*Tác giả dự án: Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537)*  
*Nguồn kết quả đối chiếu: `biomed_stats_v2.json`.*
