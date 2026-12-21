# Hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW) trên thực phẩm rắn và môi trường lỏng: Phân tích thống kê thứ cấp 22 nghiên cứu thực nghiệm

**Học phần:** Phương pháp thống kê và dữ liệu y sinh — Đại học Bách khoa Hà Nội (2026) · **Phiên bản `v1.0.0`**  
**Sinh viên thực hiện:** Phạm Trường Giang (`202414495`), Nguyễn Tiến Lộc (`202414537`)  
**Giảng viên hướng dẫn:** TS. Trần Anh Vũ, TS. Hoàng Quang Huy

Dự án tổng hợp bằng chứng từ 22 nghiên cứu độc lập (sàng lọc từ 40 bài báo OpenAlex, 120 điều kiện thực nghiệm) nhằm đánh giá hiệu quả khử khuẩn của nước hoạt hóa plasma (*Plasma-Activated Water*, PAW) giữa môi trường lỏng/rửa tại chỗ và thực phẩm rắn dùng PAW tạo sẵn, khả năng khái quát hóa ngoài mẫu của mô hình thống kê và rủi ro phân loại trong an toàn thực phẩm.

[Báo cáo khoa học (IEEE Word)](reports/Bao_Cao_IEEE_PAW_HUST.docx) · [Slide thuyết trình (PDF 11 trang)](reports/slides_PAW_HUST_final.pdf) · [Slide Canva](https://canva.link/fbjc4ya9am2c2dt) · [Poster A1](reports/poster_PAW_A1_HUST.pdf) · [Bảng phân tích 40 tài liệu (Excel)](reports/phan_tich_40_tai_lieu_PAW.xlsx) · [Nghiên cứu tình huống](reports/CASE_STUDY.md) · [Từ điển dữ liệu](data/DATA_DICTIONARY.md) · [Sổ đăng ký luận điểm](claims/CLAIM_REGISTER.md)

## 1. Mục tiêu dự án (Objectives)

### 1.1. Bài toán nghiên cứu

Các nghiên cứu về PAW ghi nhận mức giảm mật độ vi khuẩn khác nhau giữa các nền mẫu và chế độ xử lý. Sự khác biệt này đặt ra câu hỏi về khả năng chuyển giao bằng chứng từ các hệ thực nghiệm sang thực phẩm rắn, đặc biệt đối với *Escherichia coli*, *Salmonella* spp. và *Staphylococcus aureus*.

Dự án xem xét mức độ khác biệt giữa các nhóm nghiên cứu, ảnh hưởng của dữ liệu thiếu và giới hạn phát hiện, đồng thời đánh giá độ tin cậy của dự báo trên nghiên cứu chưa được đưa vào quá trình xây dựng mô hình.

### 1.2. Câu hỏi nghiên cứu theo khung PECO

| Thành phần | Định nghĩa trong dự án |
|---|---|
| **P — Population** | 22 nghiên cứu với 120 điều kiện thực nghiệm về bất hoạt vi sinh vật bằng PAW, trọng tâm là vi khuẩn gây bệnh (*E. coli*, *Salmonella* spp., *S. aureus*, *X. campestris*), kèm 1 bài TVC trên cá (`P33`) và 1 bài bào tử nấm *A. flavus* (`P26`, được kiểm chứng qua phân tích độ nhạy loại trừ P26). |
| **E — Exposure** | Nhóm nghiên cứu trên thực phẩm rắn sử dụng PAW tạo sẵn. |
| **C — Comparator** | Nhóm nghiên cứu trên huyền phù hoặc sử dụng chế độ rửa tại chỗ. |
| **O — Outcomes** | Mức giảm mật độ vi khuẩn tính bằng log₁₀ CFU và trạng thái đạt ngưỡng giảm ≥ 3,0 log₁₀. |

**Câu hỏi chính:** Hiệu quả bất hoạt vi khuẩn được báo cáo có khác biệt giữa hai nhóm PECO hay không, và mô hình thống kê dự báo mức giảm cũng như khả năng đạt ngưỡng 3,0 log₁₀ chính xác đến đâu trên nghiên cứu ngoài mẫu?

Ngưỡng 3,0 log₁₀ là tiêu chí phân tích của dự án. Việc xác nhận an toàn thực phẩm cần thêm bằng chứng phù hợp với từng bối cảnh ứng dụng.

### 1.3. Ba mục tiêu cụ thể

| Mục tiêu | Nội dung | Phương pháp đánh giá |
|---|---|---|
| **MT1 — So sánh hai nhóm (`log₁₀` + ngưỡng `≥ 3,0 log₁₀`, bảo toàn LOD)** | Định lượng khác biệt giữa hai nhóm PECO về mức giảm và tỷ lệ đạt ngưỡng, đánh giá công suất thống kê và kiểm tra độ nhạy (gồm loại trừ bài nấm `P26`). | Kiểm định Welch, Mann–Whitney, kiểm định chính xác Fisher, phân tích giới hạn phát hiện (LOD) và công suất thống kê (*power*). |
| **MT2 — Hồi quy điều chỉnh Tobit/OLS (pH & thời gian) + yếu tố nội bài** | Ước lượng mối liên hệ của nhóm nền với mức giảm sau điều chỉnh đồng biến, bảo toàn dữ liệu kiểm duyệt phải và phân tích biến thiên nội bài (`P02`, `P05`, `P10`). | Hồi quy Tobit MLE (N = 16), đối chiếu OLS-HC3 (N = 14) và mô hình/kiểm định ghép cặp nội bài (`P02`, `P05`, `P10`). |
| **MT3 — Dự báo ngoài mẫu LOOCV, hiệu chuẩn xác suất và rủi ro FP/FN** | Đánh giá khả năng khái quát hóa ngoài mẫu, độ phân biệt/hiệu chuẩn xác suất ngưỡng 3 log₁₀ và hậu quả phân loại sai trong an toàn thực phẩm. | Kiểm định chéo bỏ từng nghiên cứu (LOOCV: RMSE, MAE, R² kèm KTC 95%), AUROC, AUPRC, Brier score (KTC 95%), Wilson KTC 95% và phân tích FP/FN. |

Đơn vị suy luận chính là **nghiên cứu**. Một nghiên cứu có thể đóng góp nhiều điều kiện thực nghiệm, do đó 120 điều kiện có cấu trúc phụ thuộc nội nghiên cứu.

Xem [Câu hỏi nghiên cứu](docs/01_CLINICAL_QUESTION_TEMPLATE.md) và [Kế hoạch phân tích thống kê](docs/05_STATISTICAL_ANALYSIS_PLAN.md).

## 2. Mô tả dữ liệu (Dataset Description)

### 2.1. Nguồn gốc và phạm vi

Dữ liệu được tổng hợp thứ cấp từ các công bố truy cập mở được nhận diện qua OpenAlex trong giai đoạn **2016–2026**.

| Giai đoạn | Quy mô | Sản phẩm dữ liệu |
|---|---:|---|
| Lập danh mục công bố | 40 bài | Danh mục tài liệu phục vụ sàng lọc |
| Sàng lọc và lựa chọn | 22 bài | Bộ dữ liệu cấp nghiên cứu |
| Trích xuất và chuẩn hóa | 120 điều kiện | Bộ dữ liệu cấp điều kiện thực nghiệm |

Tài liệu nguồn được lưu riêng trong thư mục gốc `00_sources/` ở chế độ chỉ đọc để bảo toàn bản gốc và phục vụ đối chiếu. Siêu dữ liệu nguồn của dự án được lưu tại [raw_metadata.json](data/raw/raw_metadata.json).

### 2.2. Các bảng dữ liệu

Kích thước bảng được trình bày theo thứ tự số dòng dữ liệu × số cột, không tính dòng tiêu đề.

| Tệp | Kích thước | Đơn vị quan sát và vai trò |
|---|---:|---|
| [papers_catalog.csv](data/processed/papers_catalog.csv) | 40 × 26 | Một công bố trên mỗi dòng, phục vụ truy xuất nguồn và kiểm tra quá trình sàng lọc. |
| [paw_study_level.csv](data/processed/paw_study_level.csv) | 22 × 14 | Một nghiên cứu trên mỗi dòng, phục vụ suy luận thống kê và đánh giá mô hình cấp bài. |
| [paw_master_dataset.csv](data/processed/paw_master_dataset.csv) | 120 × 43 | Một điều kiện thực nghiệm trên mỗi dòng, phục vụ kiểm toán, mô tả và đối chiếu dữ liệu chi tiết. |

Các định nghĩa biến, đơn vị đo và quy ước dữ liệu được trình bày trong [DATA_DICTIONARY.md](data/DATA_DICTIONARY.md). Kết quả thống kê tổng hợp được lưu ở định dạng máy đọc được trong [biomed_stats_v2.json](data/processed/biomed_stats_v2.json).

### 2.3. Dữ liệu thiếu và chất lượng dữ liệu

| Chỉ tiêu kiểm toán | Kết quả | Ý nghĩa đối với phân tích |
|---|---:|---|
| Thiếu biến `ph` trên toàn bộ nghiên cứu | 6/22 (27,3%) | Còn 16 nghiên cứu có thông tin pH. |
| Thiếu `ph` trong tầng đạm động vật | 3/3 (100%) | Tầng này thiếu hoàn toàn thông tin pH, hạn chế khả năng đại diện của mô hình có biến pH. |
| Thiếu `ph` theo hai nhóm PECO | 2/11 so với 4/11 | Kiểm định chính xác Fisher cho p = 0,6351. |
| Thiếu thông tin nồng độ RONS | 45,0%–85,8% | Hạn chế khả năng đánh giá đồng thời các biến hóa học. |

Kiểm định Fisher chưa cung cấp đủ bằng chứng về sự khác biệt tỷ lệ thiếu pH giữa hai nhóm PECO. Kết quả này vẫn tương thích với tình trạng thiếu tập trung theo nền mẫu, đặc biệt ở tầng đạm động vật.

Dữ liệu hiện có chưa cho phép phân biệt đáng tin cậy giữa cơ chế thiếu ngẫu nhiên có điều kiện (*Missing At Random*, MAR) và cơ chế thiếu phụ thuộc vào giá trị chưa quan sát (*Missing Not At Random*, MNAR).

Xem [Biên bản kiểm toán dữ liệu](docs/02_DATA_AUDIT_TEMPLATE.md) và [Tổng quan tài liệu](docs/03_LITERATURE_REVIEW_TEMPLATE.md).

### 2.4. Bản quyền và cấp phép

Dự án sử dụng dữ liệu tổng hợp thứ cấp từ các công bố truy cập mở (OA), bao gồm các công bố được cấp phép Creative Commons Attribution (CC BY).

- **Tài liệu nguồn:** Quyền tác giả và điều kiện tái sử dụng thuộc về từng công bố, theo giấy phép tương ứng. Khi sử dụng lại nội dung CC BY, cần ghi công tác giả, dẫn nguồn, dẫn giấy phép và nêu các thay đổi nếu có.
- **Dữ liệu tổng hợp:** Khi trích dẫn hoặc tái sử dụng, cần ghi nhận dự án và duy trì khả năng truy xuất đến các công bố gốc trong danh mục tài liệu.
- **Mã nguồn và tài liệu học thuật:** Đây là sản phẩm của nhóm thực hiện dự án phục vụ học tập, nghiên cứu và kiểm chứng kết quả. Việc phân phối lại tuân theo điều khoản cấp phép của chủ sở hữu từng sản phẩm.

Thông tin về trách nhiệm nghiên cứu và việc sử dụng AI được trình bày trong [Đánh giá đạo đức](docs/07_ETHICAL_REVIEW_TEMPLATE.md) và [Tuyên bố sử dụng AI](docs/AI_USAGE_DECLARATION.md).

## 3. Quy trình làm việc (Workflow)

### 3.1. Cấu trúc kho lưu trữ

Bảy thư mục chuẩn của học phần được tổ chức theo chức năng sau.

```text
PPTK/
├── docs/                 Hồ sơ nghiên cứu, SAP và kế hoạch tái lập
├── data/                 Dữ liệu và từ điển biến
│   ├── raw/              Siêu dữ liệu nguồn
│   ├── processed/        Các bảng CSV và kết quả thống kê JSON
│   └── DATA_DICTIONARY.md
├── notebooks/            Ba notebook phân tích có thể thực thi lại
├── prompts/              Lưu trữ nhật ký và lịch sử prompt (`raw_prompts/`)
├── claims/               Sổ đăng ký luận điểm dạng Markdown và CSV
├── reports/              Báo cáo IEEE, slide thuyết trình, poster A1, bảng 40 tài liệu và Case Study
│   ├── figures/          Hình và biểu đồ phân tích (300 DPI)
│   ├── Bao_Cao_IEEE_PAW_HUST.docx        Báo cáo khoa học định dạng IEEE 2 cột (bản chốt)
│   ├── slides_PAW_HUST_final.pdf         Bài thuyết trình 11 slide mẫu HUST (bản chốt)
│   ├── poster_PAW_A1_HUST.pdf            Poster học thuật khổ A1 dọc
│   ├── phan_tich_40_tai_lieu_PAW.xlsx    Bảng phân tích đầy đủ 40 tài liệu sàng lọc
│   └── CASE_STUDY.md                     Nghiên cứu tình huống giáo dục có mã chạy lại
└── releases/             Gói phát hành đóng băng `v1.0.0` và mã kiểm tra SHA-256
```

Các thành phần hỗ trợ tại thư mục gốc gồm `scripts/` chứa mã thực thi, `requirements.txt` khai báo môi trường Python và `00_sources/` lưu tài liệu nguồn chỉ đọc.

### 3.2. Luồng phân tích và kiểm chứng

```mermaid
flowchart TD
    A[OpenAlex OA · 40 công bố] --> B[Sàng lọc · 22 nghiên cứu]
    B --> C[Trích xuất · 120 điều kiện]
    C --> D[Kiểm toán và chuẩn hóa dữ liệu]
    D --> E[Kế hoạch phân tích thống kê · SAP]
    E --> F[MT1 · So sánh nhóm, LOD và power]
    E --> G[MT2 · Tobit MLE và OLS-HC3]
    F --> H[biomed_stats_v2.json]
    G --> H
    H --> I[MT3 · LOOCV, hiệu chuẩn và rủi ro]
    I --> J[Claim Register · CLM-01 đến CLM-20]
    J --> K[Báo cáo, slide và nghiên cứu tình huống]
    K --> L[Release v1.0.0 và kiểm tra SHA-256]
```

| Bước | Công việc | Hồ sơ hoặc bằng chứng |
|---|---|---|
| 1 | Xác định PECO, phạm vi và tiêu chí lựa chọn nghiên cứu. | [Câu hỏi nghiên cứu](docs/01_CLINICAL_QUESTION_TEMPLATE.md), [Tổng quan tài liệu](docs/03_LITERATURE_REVIEW_TEMPLATE.md) |
| 2 | Kiểm tra cấu trúc bảng, tính nhất quán, dữ liệu thiếu và giới hạn phát hiện. | [Kiểm toán dữ liệu](docs/02_DATA_AUDIT_TEMPLATE.md), [Từ điển biến](data/DATA_DICTIONARY.md) |
| 3 | Xác định môi trường, trình tự thực thi và phương pháp phân tích. | [Kế hoạch tái lập](docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md), [SAP](docs/05_STATISTICAL_ANALYSIS_PLAN.md) |
| 4 | Thực hiện thống kê mô tả, kiểm định, phân tích công suất và hồi quy. | [Kết quả thống kê](data/processed/biomed_stats_v2.json), [Notebooks](notebooks/) |
| 5 | Đánh giá dự báo ngoài mẫu, hiệu chuẩn xác suất và rủi ro phân loại sai. | [Đánh giá mô hình](docs/06_MODEL_EVALUATION_TEMPLATE.md), [CASE_STUDY.md](reports/CASE_STUDY.md) |
| 6 | Đối chiếu các luận điểm với bằng chứng định lượng và giới hạn diễn giải. | [CLAIM_REGISTER.md](claims/CLAIM_REGISTER.md), [claim_register.csv](claims/claim_register.csv) |
| 7 | Rà soát đạo đức, tổng kết quá trình và chuẩn bị phiên bản phát hành. | [Đánh giá đạo đức](docs/07_ETHICAL_REVIEW_TEMPLATE.md), [Phản tư dự án](docs/08_PROJECT_REFLECTION_TEMPLATE.md) |

### 3.3. Quản lý công việc trên GitHub

| Công cụ | Cách sử dụng |
|---|---|
| **Issues** | Ghi nhận nhiệm vụ, vấn đề dữ liệu, quyết định phương pháp và tiêu chí nghiệm thu. |
| **Projects / Kanban** | Theo dõi tiến độ qua các trạng thái `To do` → `In progress` → `In review` → `Done`. |
| **Pull Requests** | Liên kết thay đổi với Issue tương ứng, thực hiện review mã nguồn, dữ liệu, kết quả và nội dung báo cáo trước khi hợp nhất. |
| **Releases** | Gắn phiên bản, xác định tập sản phẩm đóng băng, ghi nhận thay đổi và cung cấp mã kiểm tra SHA-256. |

### 3.4. Truy xuất luận điểm khoa học

Sổ đăng ký gồm **20 luận điểm**, từ `CLM-01` đến `CLM-20`, là đầu mối đối chiếu giữa nội dung báo cáo, dữ liệu và kết quả thống kê.

Khi rà soát một kết luận, xác định mã `CLM` tương ứng, truy về bằng chứng trong bảng dữ liệu hoặc tệp JSON, sau đó đối chiếu cỡ mẫu, phương pháp, giá trị ước lượng và phạm vi diễn giải trong báo cáo.

- [Bản Markdown phục vụ đọc và phản biện](claims/CLAIM_REGISTER.md)
- [Bản CSV phục vụ kiểm tra có cấu trúc](claims/claim_register.csv)

## 4. Hướng dẫn cài đặt & Thực thi (Setup Instructions)

### 4.1. Môi trường tham chiếu

| Thành phần | Cấu hình |
|---|---|
| Hệ điều hành | Windows |
| Trình dòng lệnh | Windows PowerShell |
| Thư mục dự án | Thư mục gốc kho lưu trữ (`.`) |
| Phiên bản Python | Python 3.12 |
| Môi trường ảo | `.venv` tại thư mục gốc dự án |
| Danh sách phụ thuộc | [requirements.txt](requirements.txt) |
| Thực thi notebook | `nbclient==0.11.0`, `nbformat==5.11.1` |
| Nhân Python | `ipykernel==7.4.0` |
| Hạt giống ngẫu nhiên | `seed = 42` |

Các lệnh dưới đây được thực hiện từ thư mục gốc của dự án (sau khi clone kho lưu trữ về máy). Sử dụng cùng bộ dữ liệu đầu vào và giữ `seed = 42` cho các bước có yếu tố ngẫu nhiên.

### 4.2. Khởi tạo môi trường

Mở Windows PowerShell tại thư mục gốc của kho lưu trữ và kiểm tra phiên bản Python.

```powershell
# Đảm bảo đang đứng tại thư mục gốc của kho lưu trữ
python --version
```

Đầu ra cần hiển thị Python 3.12.x. Khi thiết lập dự án lần đầu, tạo môi trường ảo và cài đặt các thư viện đã khai báo.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Nếu môi trường `.venv` đã được thiết lập, kích hoạt lại trong mỗi phiên PowerShell mới.

```powershell
.\.venv\Scripts\Activate.ps1
```

Kiểm tra trình thông dịch và tính nhất quán của các thư viện.

```powershell
(Get-Command python).Source
python --version
python -m pip check
```

Đường dẫn trình thông dịch dự kiến là `.\.venv\Scripts\python.exe` trong thư mục gốc dự án.

### 4.3. Kiểm tra dữ liệu đầu vào

Kiểm tra kích thước ba bảng trước khi chạy phân tích.

```powershell
$tables = @(
    '.\data\processed\papers_catalog.csv'
    '.\data\processed\paw_study_level.csv'
    '.\data\processed\paw_master_dataset.csv'
)

foreach ($table in $tables) {
    $rows = @(Import-Csv -LiteralPath $table -Encoding UTF8)
    [PSCustomObject]@{
        File    = Split-Path $table -Leaf
        Rows    = $rows.Count
        Columns = @($rows[0].PSObject.Properties).Count
    }
}
```

Kích thước tham chiếu lần lượt là `40 × 26`, `22 × 14` và `120 × 43`. Nếu có sai lệch, đối chiếu phiên bản dữ liệu với hồ sơ kiểm toán trước khi tiếp tục.

### 4.4. Chạy toàn bộ quy trình phân tích thống kê từ máy sạch

Chạy tuần tự hai script thống kê. Script `run_statistical_analysis.py` tạo `output/stats_results.json` và `output/figures/*`; script `run_extended_biomed_stats.py` tự động gọi bước 1 nếu chưa có `stats_results.json`, sinh `output/biomed_stats_v2.json` và đồng bộ bản giống hệt sang `data/processed/biomed_stats_v2.json`.

```powershell
python .\scripts\run_statistical_analysis.py
python .\scripts\run_extended_biomed_stats.py
```

Có thể kiểm tra khả năng đọc tệp JSON bằng PowerShell.

```powershell
Get-Content '.\data\processed\biomed_stats_v2.json' -Raw -Encoding UTF8 |
    ConvertFrom-Json |
    Out-Null
```

### 4.5. Tái thực thi ba notebook và kiểm tra danh mục nộp bài

```powershell
python .\scripts\build_and_run_notebooks.py
python .\scripts\verify_submission_checklist.py
```

Script sử dụng `nbclient` để xây dựng và thực thi các notebook theo quy trình của dự án.

| Thứ tự | Notebook | Nội dung |
|---:|---|---|
| 1 | [01_data_audit_and_cleaning.ipynb](notebooks/01_data_audit_and_cleaning.ipynb) | Kiểm toán dữ liệu, làm sạch và kiểm tra tính nhất quán. |
| 2 | [02_eda_and_power.ipynb](notebooks/02_eda_and_power.ipynb) | Phân tích dữ liệu khám phá và công suất thống kê. |
| 3 | [03_inference_tobit_and_model_eval.ipynb](notebooks/03_inference_tobit_and_model_eval.ipynb) | Suy luận, hồi quy Tobit, phân tích độ nhạy và đánh giá mô hình. |

Sau khi hoàn tất, kiểm tra trạng thái thực thi của các ô mã và đối chiếu bảng kết quả với `biomed_stats_v2.json`.

### 4.6. Các sản phẩm báo cáo, thuyết trình và poster bản chốt

- **Báo cáo khoa học (IEEE 2 cột, 5 trang):** [reports/Bao_Cao_IEEE_PAW_HUST.docx](reports/Bao_Cao_IEEE_PAW_HUST.docx)
- **Bài thuyết trình (11 slide, mẫu HUST):** [reports/slides_PAW_HUST_final.pdf](reports/slides_PAW_HUST_final.pdf) (bản thiết kế trực tuyến: [Canva](https://canva.link/fbjc4ya9am2c2dt))
- **Poster học thuật khổ A1:** [reports/poster_PAW_A1_HUST.pdf](reports/poster_PAW_A1_HUST.pdf) (có thể xuất lại bằng `python .\scripts\build_academic_poster_hust.py`)
- **Bảng phân tích 40 tài liệu tham khảo:** [reports/phan_tich_40_tai_lieu_PAW.xlsx](reports/phan_tich_40_tai_lieu_PAW.xlsx)
- **Kiểm tra toàn bộ 10 hạng mục nộp bài:**

```powershell
python .\scripts\verify_submission_checklist.py
```

### 4.7. Đối chiếu kết quả tái lập

Các mốc sau được sử dụng để kiểm tra tính nhất quán của kết quả với phiên bản v1.0.0.

| Nội dung kiểm tra | Giá trị tham chiếu |
|---|---:|
| Số công bố trong danh mục | 40 |
| Số nghiên cứu được đưa vào tổng hợp | 22 |
| Số điều kiện thực nghiệm | 120 |
| Số nghiên cứu thiếu `ph` | 6/22 |
| Fisher về tỷ lệ thiếu `ph` giữa hai nhóm | p = 0,6351 |
| Cỡ mẫu Tobit MLE | 16 |
| Cỡ mẫu OLS-HC3 | 14 |
| R² ngoài mẫu theo LOOCV | −0,472 |
| Điểm Brier của mô hình | 0,2003 |
| Điểm Brier của mô hình tham chiếu phân nhóm | 0,1918 |
| Phân loại trong tầng thực phẩm rắn | TP = 0, FN = 2 |
| Số luận điểm trong Claim Register | 20 |

Đối chiếu kết quả số ở cùng độ chính xác làm tròn. Kiểm tra trực quan báo cáo Word, bài thuyết trình và các hình trong `reports/figures/` để phát hiện sai lệch về số liệu, nhãn, bố cục hoặc phông chữ.

Để kiểm tra tính toàn vẹn của bản phát hành, thực hiện đối chiếu SHA-256 theo [releases/v1.0.0/RELEASE_NOTES_v1.0.0.md](releases/v1.0.0/RELEASE_NOTES_v1.0.0.md) trước khi chạy lại các script có thể ghi đè sản phẩm đóng băng.

Tệp Word và PowerPoint được tạo lại có thể mang siêu dữ liệu hoặc dấu thời gian khác. Việc đánh giá khả năng tái lập khoa học cần căn cứ vào dữ liệu, kết quả thống kê và nội dung báo cáo.

## 5. Giới hạn của nghiên cứu (Limitations)

### 5.1. Cỡ mẫu và độ chính xác của ước lượng

Tổng hợp cấp bài gồm 22 nghiên cứu. Cỡ mẫu giảm xuống 16 trong mô hình Tobit và 14 trong phân tích OLS-HC3. Số quan sát hạn chế làm tăng độ bất định của hệ số hồi quy, giảm công suất phát hiện khác biệt và khiến kết quả nhạy với các nghiên cứu có ảnh hưởng lớn.

Hai mô hình sử dụng các tập quan sát có kích thước khác nhau. Khi đối chiếu hệ số, cần xem xét đồng thời ảnh hưởng của phương pháp ước lượng và thành phần mẫu.

### 5.2. Dữ liệu thiếu có cấu trúc

Biến pH thiếu ở 6/22 nghiên cứu, bao gồm toàn bộ 3/3 nghiên cứu thuộc tầng đạm động vật. Các mô hình giữ biến pH vì vậy có phạm vi đại diện hạn chế đối với tầng này.

Giá trị p = 0,6351 của kiểm định Fisher giữa hai nhóm PECO chưa đủ để xác định cơ chế thiếu dữ liệu. Khả năng phân biệt MAR và MNAR còn hạn chế với thông tin hiện có.

### 5.3. Đồng biến giữa nền mẫu và chế độ xử lý

Nền mẫu và chế độ xử lý cùng thay đổi trong cấu trúc so sánh PECO. Mức độ chồng lấp giữa các tổ hợp nền mẫu và chế độ xử lý còn hạn chế, gây khó khăn cho việc tách riêng đóng góp của từng yếu tố.

Các khác biệt quan sát được cần được diễn giải dưới dạng mối liên hệ giữa các nhóm nghiên cứu. Việc suy luận tác động nhân quả độc lập của từng yếu tố vượt quá khả năng nhận diện của bộ dữ liệu hiện tại.

### 5.4. Thiếu thông tin hóa học và giới hạn đo lường

Tỷ lệ thiếu nồng độ các dạng oxy và nitơ hoạt tính (*Reactive Oxygen and Nitrogen Species*, RONS) dao động từ 45,0% đến 85,8% tùy biến. Mức thiếu này hạn chế khả năng đánh giá cơ chế và kiểm soát nhiễu liên quan đến thành phần hóa học.

Giới hạn phát hiện của phép đo còn tạo ra các quan sát bị kiểm duyệt. Kết quả Tobit phụ thuộc vào giả định phân phối và cách biểu diễn giới hạn kiểm duyệt, cần được xem xét cùng phân tích độ nhạy OLS-HC3.

### 5.5. Khả năng khái quát hóa ngoài mẫu

| Chỉ số | Kết quả | Diễn giải |
|---|---:|---|
| R² ngoài mẫu theo LOOCV | −0,472 | Sai số dự báo lớn so với mốc tham chiếu dùng để tính R². |
| Điểm Brier của mô hình | 0,2003 | Sai số dự báo xác suất cao hơn mô hình tham chiếu phân nhóm. |
| Điểm Brier tham chiếu phân nhóm | 0,1918 | Điểm Brier thấp hơn biểu thị dự báo xác suất chính xác hơn. |
| Chênh lệch Brier | +0,0085 | Mô hình hiện tại kém hơn mốc tham chiếu theo tiêu chí này. |
| Tầng thực phẩm rắn | TP = 0, FN = 2 | Mô hình bỏ sót cả hai trường hợp thực tế đạt ngưỡng trong tầng được đánh giá. |

Các chỉ số AUROC và AUPRC cần được đọc cùng kết quả hiệu chuẩn, điểm Brier và ma trận nhầm lẫn theo tầng. Cỡ mẫu nhỏ khiến các ước lượng hiệu năng có độ bất định lớn, đặc biệt ở các phân nhóm có ít trường hợp đạt ngưỡng.

### 5.6. Rủi ro quyết định và yêu cầu giám sát của con người

Trong bài toán phân loại, trạng thái dương tính được định nghĩa là mức giảm đạt ≥ 3,0 log₁₀.

| Loại sai số | Diễn giải | Rủi ro khi sử dụng kết quả |
|---|---|---|
| **FP — Dương tính giả** | Dự báo đạt ngưỡng trong khi giá trị quan sát thấp hơn ngưỡng. | Đánh giá quá cao hiệu quả và tạo cảm giác an toàn sai lệch. |
| **FN — Âm tính giả** | Dự báo dưới ngưỡng trong khi giá trị quan sát đạt ngưỡng. | Bỏ sót trường hợp có hiệu quả theo tiêu chí nghiên cứu. |

**Hệ thống hỗ trợ quyết định (CDSS) cần áp dụng nguyên tắc Human-in-the-loop.** Chuyên gia có trách nhiệm xem xét dữ liệu đầu vào, mức độ tương đồng với quần thể nghiên cứu, độ bất định của dự báo và bằng chứng kiểm chứng độc lập trước khi đưa ra quyết định.

Với R² ngoài mẫu âm, điểm Brier kém hơn mô hình tham chiếu và hai trường hợp bị bỏ sót ở tầng thực phẩm rắn, bằng chứng hiện tại chỉ hỗ trợ sử dụng mô hình cho mục đích nghiên cứu và đánh giá phương pháp. Việc sử dụng trong quyết định an toàn thực phẩm đòi hỏi thẩm định độc lập trên dữ liệu phù hợp với bối cảnh đích.

Xem [Nghiên cứu tình huống](reports/CASE_STUDY.md), [Đánh giá mô hình](docs/06_MODEL_EVALUATION_TEMPLATE.md) và [Đánh giá đạo đức](docs/07_ETHICAL_REVIEW_TEMPLATE.md).
