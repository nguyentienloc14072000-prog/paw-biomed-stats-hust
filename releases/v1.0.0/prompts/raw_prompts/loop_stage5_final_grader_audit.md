# BÁO CÁO CHẤM ĐỒ ÁN ĐỘC LẬP

**Học phần:** Phương pháp Thống kê và Nền tảng Khoa học Dữ liệu Y sinh  
**Đề tài:** Phân tích thứ cấp hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW)  
**Phiên bản đánh giá:** v1.0.0  
**Chế độ chấm:** Strict Grader — đối chiếu đúng 5 tiêu chí trọng số.

| Kết quả tổng quan | Đánh giá |
|---|---:|
| Checklist tự động | 10/10 PASS |
| CRITICAL | 1 |
| MAJOR | 3 |
| MINOR | 5 |
| **Điểm dự kiến** | **8,30/10** |
| **Xếp loại** | **ĐẠT** |
| **Trạng thái** | **NEEDS_FIX** |

Bài có nền tảng phương pháp tốt và mức độ hoàn thiện cao. Tuy nhiên, bằng chứng được cung cấp cho thấy một mâu thuẫn trực tiếp trong hồ sơ phát hành, đủ để người chấm nghiêm khắc bác bỏ tuyên bố hoàn thành 100% quy trình tái lập.

Tôi chấm dựa hoàn toàn trên bằng chứng trong đề bài. Những nội dung chưa có toàn văn để đối chiếu được ghi nhận riêng là điểm cần xác minh, tránh quy kết thành lỗi thực tế.

---

# 1. Câu hỏi lâm sàng & Kiểm toán dữ liệu — 15%

**Điểm dự kiến: 9,2/10 — Xuất sắc**

### Bằng chứng đạt điểm cao

- Khung PECO, mục tiêu, giả thuyết và các bên liên quan được tổ chức thành hồ sơ riêng.
- Truy xuất được quy mô từ 40 tài liệu nguồn đến 22 nghiên cứu và 120 điều kiện thực nghiệm.
- Phân biệt rõ đơn vị nghiên cứu và đơn vị điều kiện, hạn chế nguy cơ lặp giả (*pseudoreplication*).
- Data Dictionary bao phủ đủ 83 vị trí cột thuộc ba bảng CSV (14 + 43 + 26).
- Xác minh 22 DOI nghiên cứu và 3 DOI phương pháp.
- Nhận diện dữ liệu thiếu có cấu trúc, đặc biệt pH thiếu ở 6/22 nghiên cứu và toàn bộ 3/3 nghiên cứu thuộc tầng đạm động vật.

### Phát hiện

**[MINOR-01] Tên đề tài chưa thống nhất giữa các tài liệu.**

| Tài liệu | Cách gọi |
|---|---|
| Claim Register | Phân tích thứ cấp hiệu quả giảm vi sinh vật của nước hoạt hóa plasma (PAW) trên các nhóm nền khác nhau |
| Release Notes | Đánh giá hiệu quả bất hoạt vi khuẩn của nước hoạt hóa bằng plasma (PAW) trong an toàn thực phẩm |

Hai cách gọi khác nhau cả về phạm vi đối tượng vi sinh vật và trọng tâm nghiên cứu. Cần thống nhất tên chính thức trên bìa Word, slide đầu, README, Claim Register và Release Notes.

### Điểm hội đồng sẽ chất vấn

Nhóm G1 kết hợp huyền phù và xử lý tại chỗ, trong khi G2 kết hợp thực phẩm rắn và PAW tạo ngoài hệ. Thiết kế này khiến nền mẫu và chế độ xử lý đồng biến.

README đã nhận diện giới hạn tại mục 5.3. Đây là điểm cộng. Tuy nhiên, toàn bộ kết luận cần giữ phạm vi **liên hệ giữa hai nhóm điều kiện nghiên cứu**, tránh quy kết tác động nhân quả riêng của nền mẫu.

---

# 2. Kế hoạch & Phân tích Thống kê — SAP — 25%

**Điểm dự kiến: 8,4/10 — Đạt**

### Bằng chứng đạt điểm cao

SAP có dung lượng 51.747 byte, đi kèm hệ thống phân tích tương đối sâu so với một đồ án học phần.

| Phương pháp | Nhận xét của hội đồng |
|---|---|
| Welch | Phù hợp về nguyên tắc khi so sánh trung bình với phương sai khác nhau |
| Fisher exact | Phù hợp với bảng tần số nhỏ |
| OLS-HC3 | Có xử lý nguy cơ phương sai thay đổi |
| Tobit MLE | Có xem xét dữ liệu bị kiểm duyệt phải |
| LOSO | Có đánh giá độ nhạy theo từng nghiên cứu |
| LOOCV | Có đánh giá dự báo ngoài mẫu nội bộ |
| Phân tích LOD | Nhận diện giới hạn đo lường |
| Phân tích công suất | Có xem xét hạn chế cỡ mẫu |

Việc phân biệt N = 22, 20, 16 và 14 theo mục đích phân tích là một ưu điểm đáng kể.

### Phát hiện

**[MAJOR-01] Release Notes chưa báo cáo kết quả chính của mục tiêu 1.**

Mục 3.2 của bài báo xác định MT1 là so sánh hiệu quả khử khuẩn giữa hai nhóm. Trong khi đó, Release Notes trình bày tỷ lệ thiếu pH, phép Fisher 2/11 so với 4/11 và danh sách phương pháp.

Giá trị p = 0,6351 phù hợp với phép Fisher hai phía cho bảng tần số nêu trên. Vấn đề nằm ở nội dung kết quả được lựa chọn để công bố.

Release Notes cần bổ sung các ước lượng thực tế từ JSON đã kiểm chứng.

- Chênh lệch trung bình G1 − G2 và KTC 95%.
- Kết quả Welch tương ứng.
- Chênh lệch tỷ lệ đạt ngưỡng 3-log và KTC thích hợp.
- Kết quả Fisher cho biến kết cục đạt ngưỡng.

Cách trình bày hiện tại có thể khiến người đọc hiểu nhầm p = 0,6351 là kết quả kiểm định hiệu quả khử khuẩn.

**[MINOR-02] Release Notes chưa công bố hệ số hồi quy quan trọng của MT2.**

Thông tin Tobit N = 16 và OLS-HC3 N = 14 mới mô tả đặc tả phân tích. Nên bổ sung hệ số `is_solid_offsite`, KTC 95% và hướng liên hệ để người đọc kiểm tra kết luận ngay tại bản phát hành.

### Những điểm chưa đủ bằng chứng để cấp điểm tối đa

| Vấn đề | Điều cần đối chiếu trong SAP hoặc mã nguồn |
|---|---|
| Tobit với N = 16 | Hội tụ, giả định phân phối, độ ổn định của ước lượng |
| OLS-HC3 với N = 14 | Điểm ảnh hưởng mạnh, leverage và độ nhạy hệ số |
| Dữ liệu kiểm duyệt | Xử lý trường hợp cận dưới chưa đủ xác định trạng thái đạt 3-log |
| Nhiều phép kiểm định | Phân biệt phân tích chính, phân tích phụ và thăm dò |
| Dữ liệu thiếu | Ảnh hưởng của việc loại 6 nghiên cứu thiếu pH đến tính đại diện |

Chưa có căn cứ kết luận các bước này bị bỏ sót. Hội đồng cần xem nội dung thực tế trước khi cấp điểm 9,5–10.

---

# 3. Đánh giá Mô hình & Diễn giải Lâm sàng — 20%

**Điểm dự kiến: 8,5/10 — Đạt**

### Bằng chứng đạt điểm cao

Đây là phần thể hiện sự trung thực khoa học rõ nhất của đồ án.

| Chỉ số | Kết quả | Đánh giá |
|---|---:|---|
| LOOCV R² | −0,472 | Hiệu năng dự báo hồi quy thấp |
| Brier mô hình | 0,2003 | Kém mức tham chiếu được báo cáo |
| Brier tham chiếu | 0,1918 | Sai số xác suất thấp hơn |
| Chênh lệch Brier | +0,0085 | Chưa chứng minh lợi ích dự báo của mô hình |
| TP tầng thực phẩm rắn | 0 | Không nhận diện đúng ca đạt ngưỡng trong tầng này |
| FN tầng thực phẩm rắn | 2 | Bỏ sót hai ca đạt ngưỡng |

Tác giả công khai kết quả bất lợi, đưa hiệu chuẩn vào Slide 16 và giới hạn khả năng ứng dụng CDSS. Hội đồng đánh giá cao lựa chọn này.

### Phát hiện

**[MAJOR-02] Bằng chứng rủi ro phân loại trong Release Notes chưa đủ để diễn giải nguy cơ quyết định an toàn thực phẩm.**

Theo quy ước lớp dương là đạt mức giảm ≥ 3-log, dữ liệu TP = 0 và FN = 2 cho phép tính độ nhạy quan sát được bằng 0/2 = 0%.

Tuy nhiên, quyết định chấp nhận nhầm một trường hợp chưa đạt hiệu quả cần được đánh giá thông qua **false positive (FP)**.

| Sai số | Ý nghĩa khi lớp dương là đạt 3-log |
|---|---|
| FN | Dự báo chưa đạt dù thực tế đạt ngưỡng |
| FP | Dự báo đạt dù thực tế chưa đạt ngưỡng |

Release Notes cần bổ sung FP, TN, mẫu số từng tầng và chiều định nghĩa lớp dương. Nếu Word và Slide 16 đã trình bày đầy đủ, chỉ cần đồng bộ phần tóm tắt phát hành.

**[MINOR-03] Đánh số đề mục bị trùng trong `06_MODEL_EVALUATION_TEMPLATE.md`.**

Hai đề mục cùng mang số 3.

- `3. Đánh giá hồi quy ngoài mẫu`
- `3. Phân biệt giá trị suy luận và giá trị dự báo`

Đây là lỗi biên tập xác nhận được trực tiếp.

### Câu hỏi kỹ thuật hội đồng có thể dùng để bắt lỗi

1. Baseline phân nhóm của Brier có được tính lại hoàn toàn trong từng fold huấn luyện hay không?
2. Tiền xử lý, lựa chọn biến và hiệu chuẩn xác suất có sử dụng thông tin của nghiên cứu đang được giữ lại hay không?
3. Với 16 nghiên cứu, đường hiệu chuẩn có được diễn giải ở mức thăm dò và kèm mức độ bất định hay không?
4. Ngưỡng 3-log có được duy trì nhất quán như tiêu chí phân tích nghiên cứu trên toàn bộ sản phẩm hay không?

Claim Register đã diễn giải đúng giới hạn của ngưỡng 3-log và yêu cầu kiểm nghiệm vi sinh theo sản phẩm. Đây là bằng chứng tích cực về trách nhiệm diễn giải.

---

# 4. Tính Tái lập & Kiến trúc GitHub 7 thư mục — 20%

**Điểm dự kiến: 6,6/10 — Đạt, sát ngưỡng dưới**

### Bằng chứng đạt điểm cao

- Đủ 7 thư mục theo checklist.
- README có đủ 5 phần bắt buộc và hướng dẫn thực thi theo trình tự.
- Ba notebook đã thực thi với 0 lỗi.
- Có `requirements.txt`, Python 3.12 và seed 42.
- Word đối chiếu khớp 28/28 chỉ số JSON.
- DOCX và PPTX vượt qua kiểm tra cấu trúc được báo cáo.
- Có manifest SHA-256 và kết quả kiểm tra 10 mục thành công.

### Phát hiện nghiêm trọng nhất

**[CRITICAL-01] Tiêu chí nghiệm thu SHA-256 trong Release Notes mâu thuẫn trực tiếp với MANIFEST_SHA256.txt.**

Đây là lỗi có bằng chứng xác định, đủ để yêu cầu sửa trước khi nộp.

| Thành phần | Số lượng |
|---|---:|
| Sản phẩm chính được Release Notes liệt kê | 6 |
| Hồ sơ học thuật được Release Notes liệt kê | 8 |
| Tổng sản phẩm bắt buộc theo chính Release Notes | **14** |
| Tệp bổ sung được tuyên bố đóng băng | 4 |
| Tổng số mục dự kiến theo toàn bộ tuyên bố | **18** |
| Tổng số mục thực tế trong manifest | **10** |
| Hồ sơ học thuật thiếu khỏi manifest | **8** |

Cả tám tài liệu `docs/01...08` đều vắng mặt trong manifest được cung cấp.

Điều này trực tiếp mâu thuẫn với câu nghiệm thu:

> Đủ 14 sản phẩm, mỗi tệp có đúng một mục đối chiếu và toàn bộ 64 ký tự thập lục phân của từng mã SHA-256 trùng khớp với manifest.

Kết quả `sha_entries=10, sha_ok=True` xác nhận các mục được kiểm tra đã khớp mã băm. Tính đầy đủ của danh mục 14 sản phẩm vẫn chưa đạt.

**Đánh giá bộ kiểm tra tự động:** `CHECKLIST_ALL_PASS: True` đang tạo ra kết luận hoàn thành quá rộng so với phạm vi bằng chứng SHA-256 thực tế.

### Phát hiện tiếp theo

**[MAJOR-03] Ba quy ước đường dẫn đang thiếu nhất quán.**

| Nguồn | Đường dẫn báo cáo Word |
|---|---|
| Liên kết trong Release Notes | `reports/research_paper_final.docx` |
| PowerShell chạy từ gốc dự án | `reports\research_paper_final.docx` |
| Manifest | `research_paper_final.docx` |

Do Release Notes nằm trong `releases/v1.0.0/`, liên kết Markdown hiện tại sẽ được phân giải thành:

```text
releases/v1.0.0/reports/research_paper_final.docx
```

Trong khi manifest mô tả đường dẫn dạng phẳng:

```text
releases/v1.0.0/research_paper_final.docx
```

Cùng vấn đề xuất hiện với `data/`, `claims/` và `docs/`.

Chưa có danh sách cây thư mục vật lý đầy đủ để khẳng định mọi liên kết đều hỏng. Tuy nhiên, sự bất nhất giữa quy ước liên kết, lệnh kiểm tra và manifest đã được xác nhận.

### Phương án khắc phục đủ điều kiện nghiệm thu

Nên giữ cấu trúc tương đối của dự án ngay trong bản đóng băng.

```text
releases/v1.0.0/
├── RELEASE_NOTES_v1.0.0.md
├── MANIFEST_SHA256.txt
├── README.md
├── requirements.txt
├── reports/
│   ├── research_paper_final.docx
│   ├── presentation_HUST_final_Lato.pptx
│   └── CASE_STUDY.md
├── data/
│   ├── DATA_DICTIONARY.md
│   └── processed/
│       └── biomed_stats_v2.json
├── claims/
│   ├── CLAIM_REGISTER.md
│   └── claim_register.csv
└── docs/
    └── 01...08 (8 tài liệu)
```

Sau đó cập nhật trình kiểm tra để bắt buộc đồng thời các điều kiện sau.

- Đủ 18 mục theo danh mục phát hành đã tuyên bố, không tính chính manifest.
- Không thiếu hoặc trùng đường dẫn.
- Mỗi đường dẫn được phân giải từ thư mục bản phát hành.
- Tất cả mã SHA-256 khớp tệp thực tế.
- Tất cả liên kết nội bộ của Release Notes truy cập được.
- Tệp đóng băng khớp với phiên bản nguồn được chọn để phát hành.

**[MINOR-04] Hướng dẫn xác minh phụ thuộc đường dẫn tuyệt đối của máy tác giả.**

Lệnh `Set-Location '.'` làm giảm tính di động khi giảng viên clone dự án sang thư mục khác. Nên hướng dẫn chạy từ thư mục gốc của bản clone và sử dụng đường dẫn tương đối.

Ngoài ra, Prompt Log ghi `output/biomed_stats_v2.json`, còn Release Notes ghi `data/processed/biomed_stats_v2.json`. Cần xác định rõ đâu là đầu ra chuẩn hoặc giải thích quan hệ sao chép giữa hai vị trí. Chưa có bằng chứng hai tệp khác số liệu.

---

# 5. Đạo đức, Claim Register & Minh bạch AI — 20%

**Điểm dự kiến: 9,0/10 — Xuất sắc**

### Bằng chứng đạt điểm cao

- Có hồ sơ đạo đức độc lập, đánh giá quyền riêng tư, thiên kiến phân nhóm, dữ liệu thiếu và khả năng khái quát hóa.
- Claim Register có 20 tuyên bố, kết quả kiểm tra ghi nhận `unlinked=0`.
- Quy định rõ hướng chênh lệch G1 − G2 và chiều hệ số hồi quy G2 so với G1.
- Phân biệt dữ liệu mô tả, suy luận có điều kiện, phân tích độ nhạy và dự báo thăm dò.
- Có AI Usage Declaration và sáu tệp nhật ký, gồm một mục lục và năm giai đoạn.
- Có ghi nhận sai sót, hoạt động kiểm chứng và phạm vi quyết định phương pháp thuộc trách nhiệm sinh viên.
- Kết quả quét được cung cấp không phát hiện mẫu thông tin bí mật.

### Phát hiện

**[MINOR-05] Văn phong Prompt Log có dấu hiệu thiên về nhật ký điều phối AI hơn nhật ký nghiên cứu của sinh viên.**

Một số cụm từ dễ khiến giảng viên đặt câu hỏi về quyền chủ động học thuật:

- “kiến trúc sư/người nghiên cứu”;
- “Antigravity điều phối + kiểm chứng”;
- “mô hình lập luận chính”;
- `model_reasoning_effort=xhigh`;
- “qua từng vòng phản biện”.

Nên giữ nguyên nhật ký gốc để bảo đảm khả năng truy xuất, đồng thời chỉnh phần giới thiệu bằng ngôn ngữ học thuật và mô tả chính xác công việc thực tế của sinh viên.

Tên mô hình `gpt-6.3-astra` và cấu hình khai báo cần khớp nhật ký phiên thực tế. Bằng chứng hiện tại chưa cho phép xác minh độc lập thông tin này.

### Vấn đề định danh tác giả

Claim Register vẫn chứa:

```text
<Họ và tên sinh viên>
<MSSV>
<Giảng viên hướng dẫn: ...>
```

Prompt Log xác nhận đây là chủ đích ẩn danh. Vì vậy, tôi không tính đây là lỗi hiện tại. Nếu quy định nộp bài yêu cầu định danh, bản dành cho giảng viên cần được điền đầy đủ trước khi nộp.

---

# 6. Kiểm toán tính nhất quán Word – Slide – Notebook – Claim Register

| Hạng mục đối chiếu | Kết quả | Nhận xét |
|---|---|---|
| Word ↔ JSON | ✅ PASS | 28/28 chỉ số khớp |
| Case Study ↔ JSON | ✅ PASS | Bảng đáp án khớp |
| Notebook thực thi | ✅ PASS | 3/3, không lỗi |
| Cú pháp Case Study | ✅ PASS | 22 khối mã qua `ast.parse` |
| Slide ↔ hình phân tích | ✅ PASS | Xác nhận Slide 16 và 18 |
| Slide ↔ Claim Register | ✅ PASS một phần | Slide 22 có CLM-01–20 |
| Claim Register ↔ bằng chứng | ✅ PASS | 20/20 có liên kết theo checklist |
| Tên đề tài giữa các tài liệu | ⚠️ Lệch | Hai cách gọi đã xác nhận |
| Câu chữ kết luận giữa bốn sản phẩm | ⚠️ Chưa xác minh | Thiếu toàn văn tương ứng |
| Chiều dấu hệ số giữa các sản phẩm | ⚠️ Chưa xác minh | Claim Register đã quy định đúng |
| Release Notes ↔ Manifest | ❌ FAIL | Thiếu tám hồ sơ và lệch quy ước đường dẫn |

Điểm cần lưu ý là `ast.parse` kiểm tra cú pháp Python. Việc 22 khối mã Case Study chạy thành công từ môi trường sạch vẫn cần bằng chứng thực thi riêng.

Tương tự, việc Slide 22 ghi đủ mã CLM-01–20 chưa xác nhận từng nhận định trên các slide trước đó khớp hoàn toàn về số liệu, chiều so sánh và mức độ chắc chắn.

### Các câu kết luận cần rà soát đặc biệt

| Cách diễn đạt dễ bị phản biện | Cách diễn đạt phù hợp bằng chứng |
|---|---|
| Nền mẫu gây giảm hiệu quả PAW | Hai nhóm điều kiện nghiên cứu có sự khác biệt về hiệu quả quan sát được, với giới hạn do đồng biến giữa nền mẫu và chế độ xử lý. |
| Mô hình có khả năng dự báo ứng dụng | Hiệu năng LOOCV còn hạn chế, với R² âm và Brier cao hơn mức tham chiếu phân nhóm. |
| Mô hình bảo đảm an toàn thực phẩm | Khả năng hỗ trợ quyết định cần được thẩm định độc lập trên dữ liệu phù hợp. |
| Không có khác biệt về tỷ lệ thiếu pH | Kiểm định Fisher chưa cung cấp đủ bằng chứng về khác biệt tỷ lệ thiếu pH giữa hai nhóm. |
| 120 mẫu độc lập | 120 điều kiện thực nghiệm thuộc 22 nghiên cứu độc lập. |

Đây là danh sách câu chữ cần đối chiếu, chưa có căn cứ khẳng định bản Word hoặc PPTX đang chứa các câu sai ở cột trái.

---

# 7. Danh sách khắc phục trước khi nộp

| Ưu tiên | Mã | Công việc | Mức độ |
|---:|---|---|---|
| 1 | C-01 | Bổ sung tám hồ sơ, tạo lại manifest và kiểm tra tính đầy đủ | CRITICAL |
| 2 | M-03 | Đồng bộ cấu trúc thư mục, liên kết Markdown và đường dẫn kiểm tra hash | MAJOR |
| 3 | M-01 | Bổ sung kết quả định lượng chính của MT1 vào Release Notes | MAJOR |
| 4 | M-02 | Bổ sung FP, TN và diễn giải rủi ro quyết định | MAJOR |
| 5 | m-01 | Thống nhất tên đề tài | MINOR |
| 6 | m-02 | Bổ sung hệ số hồi quy và KTC của MT2 | MINOR |
| 7 | m-03 | Sửa đánh số đề mục trùng trong tài liệu 06 | MINOR |
| 8 | m-04 | Chuẩn hóa đường dẫn thực thi và đầu ra JSON | MINOR |
| 9 | m-05 | Chỉnh văn phong giới thiệu nhật ký AI | MINOR |

Sau khi hoàn tất các thay đổi, cần tạo lại SHA-256 lần cuối vì mọi chỉnh sửa tài liệu được đóng băng đều có thể làm thay đổi mã băm.

---

# 8. Bảng chấm điểm chính thức theo Grading Rubric

| STT | Tiêu chí | Trọng số | Điểm /10 | Điểm quy đổi |
|---:|---|---:|---:|---:|
| 1 | Câu hỏi lâm sàng & Kiểm toán dữ liệu | 15% | 9,2 | 1,38 |
| 2 | Kế hoạch & Phân tích Thống kê — SAP | 25% | 8,4 | 2,10 |
| 3 | Đánh giá Mô hình & Diễn giải Lâm sàng | 20% | 8,5 | 1,70 |
| 4 | Tính Tái lập & Kiến trúc GitHub 7 thư mục | 20% | 6,6 | 1,32 |
| 5 | Đạo đức, Claim Register & Minh bạch AI | 20% | 9,0 | 1,80 |
| | **TỔNG CỘNG** | **100%** | | **8,30** |

## Nhận xét cuối cùng của hội đồng

Đồ án thể hiện năng lực phân tích thống kê tốt, đặc biệt trong xử lý dữ liệu kiểm duyệt, nhận diện nguy cơ lặp giả, đánh giá dự báo ngoài mẫu và công khai giới hạn của mô hình. Hai tiêu chí về kiểm toán dữ liệu và minh bạch nghiên cứu đạt mức xuất sắc theo bằng chứng hiện có.

Điểm yếu lớn nhất nằm ở tính toàn vẹn của bản phát hành. Một giảng viên chỉ cần đối chiếu danh mục 14 sản phẩm với manifest 10 mục là có thể phát hiện mâu thuẫn mà không cần chạy bất kỳ notebook nào.

**Khả năng đạt mức 9,0–9,5/10 sau khắc phục là khả thi**, với điều kiện đóng được các lỗi phát hành và xác minh đầy đủ những điểm phương pháp, diễn giải còn thiếu bằng chứng.

```text
STRICT_RUBRIC_SCORE: 8.30/10
CLASSIFICATION: ĐẠT
CRITICAL_FINDINGS: 1
MAJOR_FINDINGS: 3
MINOR_FINDINGS: 5
CHECKLIST_ALL_PASS: TRUE
RELEASE_ACCEPTANCE: FAILED

FINAL_VERDICT: NEEDS_FIX
```