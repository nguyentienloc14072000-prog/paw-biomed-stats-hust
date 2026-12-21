# KẾ HOẠCH BẢO ĐẢM KHẢ NĂNG TÁI LẬP NGHIÊN CỨU

**Sinh viên thực hiện:** Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537) | **Giảng viên hướng dẫn:** TS. Trần Anh Vũ

**Phiên bản mục tiêu:** `v1.0.0`  
**Môi trường phân tích:** Python 3.12  
**Hạt giống ngẫu nhiên:** `RANDOM_SEED = 42`

## 1. Mục tiêu và phạm vi

Kế hoạch này quy định cách quản lý phiên bản, tổ chức dữ liệu, thiết lập môi trường tính toán và thực thi các phân tích thống kê. Mục tiêu là tái lập 100% kết quả định lượng thuộc phạm vi công bố từ cùng một phiên bản dữ liệu, mã nguồn và môi trường phần mềm.

Một lần tái lập đạt yêu cầu khi toàn bộ quy trình thực thi thành công, các tập phân tích có đúng số quan sát và các chỉ tiêu thống kê khớp với kết quả tham chiếu theo quy tắc nghiệm thu tại Mục 7.

## 2. Kiến trúc kho lưu trữ GitHub

### 2.1. Cấu trúc bảy thư mục

Kho lưu trữ được tổ chức theo cấu trúc quy ước sau.

```text
project-root/
├── data/
│   ├── raw/
│   ├── processed/
│   └── DATA_DICTIONARY.md
├── scripts/
│   ├── run_statistical_analysis.py
│   └── run_extended_biomed_stats.py
├── notebooks/
│   ├── 01*.ipynb
│   ├── 02*.ipynb
│   └── 03*.ipynb
├── results/
├── figures/
├── docs/
├── references/
├── README.md
├── requirements.txt
└── .gitignore
```

| Thư mục | Chức năng | Quy tắc quản lý |
|---|---|---|
| `data/` | Dữ liệu nguồn, dữ liệu đã xử lý và từ điển dữ liệu | Bảo toàn dữ liệu nguồn, ghi nhận mọi phép biến đổi |
| `scripts/` | Mã thực thi phân tích thống kê | Quản lý phiên bản, sử dụng đường dẫn tương đối |
| `notebooks/` | Diễn giải quy trình, kiểm tra và trình bày kết quả | Thực thi tuần tự từ kernel mới |
| `results/` | Bảng thống kê, hệ số hồi quy và kết quả mô phỏng | Sinh tự động từ mã phân tích |
| `figures/` | Biểu đồ và hình minh họa định lượng | Truy xuất được dữ liệu và mã tạo hình |
| `docs/` | Đề cương, kế hoạch phân tích và tài liệu tái lập | Đồng bộ với phiên bản nghiên cứu |
| `references/` | Danh mục tài liệu tham khảo và thông tin truy xuất nguồn | Liên kết tài liệu với mã nghiên cứu tương ứng |

Tệp `README.md` mô tả mục tiêu nghiên cứu, cấu trúc kho lưu trữ, yêu cầu phần mềm, thứ tự thực thi và tiêu chí nghiệm thu. Tệp `requirements.txt` lưu phiên bản các gói phụ thuộc. Tệp `.gitignore` loại trừ `.venv/`, `__pycache__/`, `.ipynb_checkpoints/` và các tệp tạm của hệ điều hành.

### 2.2. Quy ước quản lý nhánh

| Nhánh | Mục đích |
|---|---|
| `main` | Lưu phiên bản nghiên cứu đã nghiệm thu |
| `develop` | Tích hợp các thay đổi đang được kiểm tra |
| `feature/<issue-id>-<slug>` | Phát triển chức năng hoặc phương pháp phân tích |
| `fix/<issue-id>-<slug>` | Sửa lỗi dữ liệu, mã nguồn hoặc phép tính |
| `docs/<issue-id>-<slug>` | Cập nhật tài liệu nghiên cứu |
| `release/v1.0.0` | Chuẩn bị phiên bản bàn giao chính thức |

Mỗi thay đổi được thực hiện trên một nhánh gắn với Issue tương ứng. Thông điệp commit phản ánh nội dung thay đổi và mã Issue, theo mẫu `type(scope): description (#issue-id)`.

### 2.3. Issue và Kanban

Mỗi Issue cần ghi rõ mục tiêu, phạm vi thay đổi, dữ liệu liên quan, tiêu chí hoàn thành và phương pháp kiểm chứng. Các lỗi thống kê phải kèm kết quả kỳ vọng, kết quả quan sát được và điều kiện tái hiện.

GitHub Projects sử dụng năm trạng thái Kanban.

| Trạng thái | Điều kiện chuyển tiếp |
|---|---|
| `Backlog` | Đã ghi nhận yêu cầu |
| `To do` | Đã xác định phạm vi và tiêu chí nghiệm thu |
| `In progress` | Đang thực hiện trên nhánh tương ứng |
| `In review` | Đã mở Pull Request và cung cấp bằng chứng kiểm tra |
| `Done` | Đã hoàn tất rà soát, tích hợp và kiểm chứng |

### 2.4. Pull Request và kiểm soát thay đổi

Mỗi Pull Request (PR) cần liên kết với Issue, mô tả thay đổi, liệt kê các tệp chịu ảnh hưởng và cung cấp kết quả kiểm tra trước khi tích hợp.

Đối với thay đổi liên quan đến phân tích thống kê, PR phải ghi nhận:

- Số nghiên cứu và số quan sát trước, sau thay đổi.
- Thay đổi về định nghĩa biến, tiêu chí lựa chọn hoặc xử lý kiểm duyệt.
- Chênh lệch về ước lượng, khoảng tin cậy và giá trị *p*.
- Kết quả thực thi lại các phân tích chịu ảnh hưởng.
- Lý do và thời điểm điều chỉnh kế hoạch phân tích, nếu có.

### 2.5. Phát hành phiên bản `v1.0.0`

Phiên bản `v1.0.0` được xác lập sau khi hoàn thành nghiệm thu trên môi trường sạch. Hồ sơ phát hành gồm mã commit, phiên bản Python, danh sách thư viện, dữ liệu được phép phân phối, tài liệu phương pháp, kết quả tham chiếu và mã kiểm tra SHA-256 của các tệp đầu vào.

Mọi thay đổi sau khi phát hành được ghi nhận trong lịch sử phiên bản để bảo đảm khả năng truy xuất kết quả tại từng thời điểm.

## 3. Môi trường tính toán và khả năng tái lập

### 3.1. Cấu hình môi trường

| Thành phần | Cấu hình tham chiếu |
|---|---|
| Hệ điều hành | Windows |
| Trình lệnh | PowerShell |
| Python | 3.12 |
| Môi trường ảo | `.venv` |
| Trình thông dịch | `.\.venv\Scripts\python.exe` |
| Danh sách phụ thuộc | `requirements.txt` |
| Thực thi notebook | `nbclient` qua `scripts/build_and_run_notebooks.py` |
| Kernel | `python3` |

### 3.2. Khởi tạo môi trường Python 3.12

Chạy các lệnh sau trong PowerShell tại thư mục gốc của dự án.

```powershell
$ErrorActionPreference = 'Stop'

py -3.12 -m venv .venv
if ($LASTEXITCODE -ne 0) {
    throw 'Khởi tạo môi trường Python thất bại.'
}

.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
if ($LASTEXITCODE -ne 0) {
    throw 'Cài đặt thư viện thất bại.'
}

.\.venv\Scripts\python.exe -m pip check
if ($LASTEXITCODE -ne 0) {
    throw 'Phát hiện phụ thuộc không tương thích.'
}
```

Kiểm tra trình thông dịch, thư viện và kernel.

```powershell
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable); print(sys.version)"
.\.venv\Scripts\python.exe -m pip freeze --all
.\.venv\Scripts\python.exe -c "import nbformat, nbclient, ipykernel; from jupyter_client.kernelspec import KernelSpecManager; print(KernelSpecManager().get_kernel_spec('python3').argv)"
if ($LASTEXITCODE -ne 0) {
    throw 'Kiểm tra môi trường notebook thất bại.'
}
```

Đối chiếu phiên bản Python và danh sách thư viện với hồ sơ phát hành. Các lệnh gọi trực tiếp trình thông dịch trong `.venv` nên có thể chạy độc lập với trạng thái kích hoạt môi trường ảo.

### 3.3. Kiểm soát tính ngẫu nhiên

Sử dụng thống nhất hạt giống ngẫu nhiên `42` theo mã nguồn tham chiếu.

```python
import random
import numpy as np

RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
rng = np.random.default_rng(RANDOM_SEED)
```

Ghi nhận bộ sinh số ngẫu nhiên, thứ tự lấy mẫu, số lần lặp, điều kiện loại mẫu và số lần lặp hợp lệ.

| Thủ tục | Quy mô tham chiếu |
|---|---:|
| Monte Carlo cho kiểm định Fisher | 10.000 lần mô phỏng |
| Bootstrap hệ số nhóm Tobit | 10.000 mẫu hợp lệ trên 10.003 lần thử |
| Bootstrap hệ số nhóm OLS | 10.000 mẫu hợp lệ trên 10.000 lần thử |
| Leave-one-study-out (LOSO) | 16 vòng |

Ba mẫu bootstrap Tobit bị loại do ma trận thiết kế của các quan sát chưa kiểm duyệt thiếu hạng. Nhật ký thực thi phải ghi nhận nguyên nhân loại mẫu.

## 4. Quản trị dữ liệu và từ điển biến

### 4.1. Từ điển dữ liệu

Định nghĩa biến, kiểu dữ liệu, đơn vị đo, mã hóa nhóm và quy tắc xử lý giá trị thiếu được quản lý tại [data/DATA_DICTIONARY.md](../data/DATA_DICTIONARY.md).

| Tệp dữ liệu | Số cột |
|---|---:|
| `paw_master_dataset.csv` | 43 |
| `paw_study_level.csv` | 14 |
| `papers_catalog.csv` | 26 |
| **Tổng số trường trên ba bảng** | **83** |

Mỗi trường dữ liệu cần có tên biến, định nghĩa, kiểu dữ liệu, đơn vị, miền giá trị hợp lệ, quy ước giá trị thiếu, nguồn trích xuất và công thức dẫn xuất nếu có.

### 4.2. Kiểm tra tính toàn vẹn

1. Đối chiếu SHA-256 của dữ liệu đầu vào với hồ sơ phát hành.
2. Kiểm tra số cột, tên trường, kiểu dữ liệu và đơn vị đo theo từ điển dữ liệu.
3. Kiểm tra khóa định danh nghiên cứu, khóa ghép và bản ghi trùng lặp.
4. Phân biệt giá trị thiếu, giá trị bằng 0, giá trị âm hợp lệ và quan sát kiểm duyệt.
5. Xác nhận mỗi nghiên cứu đóng góp một giá trị đại diện trong từng phân tích liên nghiên cứu.
6. Lưu danh sách nghiên cứu được đưa vào hoặc loại khỏi từng tập phân tích cùng lý do tương ứng.

Kiểm tra SHA-256 bằng PowerShell.

```powershell
Get-ChildItem -Path .\data -File -Recurse |
    Sort-Object FullName |
    Get-FileHash -Algorithm SHA256
```

### 4.3. Đối chiếu quần thể phân tích

| Tập phân tích | Cỡ mẫu tham chiếu | Thành phần |
|---|---:|---|
| So sánh liên tục chính | 20 | 9 và 11 nghiên cứu |
| Phân tích nhị phân | 22 | 11 và 11 nghiên cứu |
| Phân tích thay thế tại giới hạn phát hiện | 22 | 11 và 11 nghiên cứu |
| Hồi quy Tobit | 16 | 14 quan sát đầy đủ và 2 quan sát kiểm duyệt |
| Hồi quy OLS | 14 | 14 quan sát chưa kiểm duyệt |
| Phân tích LOSO | 16 vòng | 15 nghiên cứu trong mỗi lần ước lượng lại |

## 5. Quy trình thực thi tuần tự

### 5.1. Thứ tự bắt buộc

| Bước | Chương trình | Nội dung |
|---:|---|---|
| 1 | `scripts/run_statistical_analysis.py` | Thống kê mô tả và kiểm định cơ sở |
| 2 | `scripts/run_extended_biomed_stats.py` | Khoảng tin cậy, mô hình đa biến, lực kiểm định và phân tích mở rộng |
| 3 | `scripts/build_and_run_notebooks.py` | Tạo và thực thi tuần tự ba notebook bằng `nbclient`, kernel `python3` |
| 4 | Đối chiếu đầu ra | Kiểm tra JSON, hình hiệu chuẩn và kết quả thống kê |

Thứ tự notebook trong bước 3 gồm:

1. `notebooks/01_data_audit_and_cleaning.ipynb`
2. `notebooks/02_eda_and_power.ipynb`
3. `notebooks/03_inference_tobit_and_model_eval.ipynb`

Mỗi bước chỉ được thực hiện sau khi bước trước hoàn thành thành công.

### 5.2. Lệnh thực thi toàn bộ quy trình

Chạy tại thư mục gốc sau khi hoàn thành Mục 3 và Mục 4.

```powershell
$ErrorActionPreference = 'Stop'

.\.venv\Scripts\python.exe .\scripts\run_statistical_analysis.py
if ($LASTEXITCODE -ne 0) {
    throw 'Phân tích thống kê cơ sở thất bại.'
}

.\.venv\Scripts\python.exe .\scripts\run_extended_biomed_stats.py
if ($LASTEXITCODE -ne 0) {
    throw 'Phân tích thống kê mở rộng thất bại.'
}

.\.venv\Scripts\python.exe .\scripts\build_and_run_notebooks.py
if ($LASTEXITCODE -ne 0) {
    throw 'Tạo hoặc thực thi notebook thất bại.'
}
```

### 5.3. Kiểm tra đầu ra

| Tệp | Nội dung |
|---|---|
| `output/biomed_stats_v2.json` | Kết quả thống kê y sinh mở rộng |
| `data/processed/biomed_stats_v2.json` | Bản sao kết quả thống kê |
| `output/figures/fig8_calibration_risk_v2.png` | Hình hiệu chuẩn nguy cơ |

Kiểm tra sự tồn tại và kích thước của các tệp đầu ra.

```powershell
$ErrorActionPreference = 'Stop'

$expectedFiles = @(
    '.\output\biomed_stats_v2.json'
    '.\data\processed\biomed_stats_v2.json'
    '.\output\figures\fig8_calibration_risk_v2.png'
)

foreach ($file in $expectedFiles) {
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
        throw "Thiếu tệp đầu ra: $file"
    }
    if ((Get-Item -LiteralPath $file).Length -eq 0) {
        throw "Tệp đầu ra rỗng: $file"
    }
}
```

Đối chiếu các giá trị thống kê với Mục 6. Kết quả kiểm duyệt Vòng 2B ghi nhận ba notebook thực thi thành công trên toàn bộ 24 ô, `errors = 0`.

### 5.4. Ghi nhận phiên bản sau khi đẩy lên GitHub

Sau khi dự án được đẩy lên GitHub, có thể chạy riêng các lệnh sau trong thư mục làm việc Git để ghi nhận mã commit và trạng thái thay đổi.

```powershell
git rev-parse HEAD
git status --short
```

Đây là bước tùy chọn phục vụ truy xuất phiên bản phát hành.


## 6. Kết quả tham chiếu

### 6.1. Phân tích hai nhóm

| Chỉ tiêu | Giá trị tham chiếu |
|---|---:|
| Trung bình nhóm `Planktonic_or_Insitu` | 3,827778 |
| Trung bình nhóm `Solid_Food_Offsite` | 1,514445 |
| Chênh lệch trung bình | 2,313332 |
| Welch *t* | 3,842330 |
| Bậc tự do Welch | 14,457998 |
| *p* Welch | 0,00169983 |
| Cohen’s *d* | 1,781145 |
| Mann–Whitney *U* | 87,000000 |
| *p* Mann–Whitney | 0,00493836 |
| Hệ số tương quan nhị phân thứ hạng | 0,757576 |
| KTC 95% Welch của chênh lệch trung bình | [1,025858; 3,600806] |
| KTC 95% bootstrap của chênh lệch trung bình | [1,158768; 3,413645] |

### 6.2. Phân tích biến nhị phân

| Chỉ tiêu | Giá trị tham chiếu |
|---|---:|
| Số nghiên cứu đạt ngưỡng ở nhóm 1 | 10/11 |
| Số nghiên cứu đạt ngưỡng ở nhóm 2 | 2/11 |
| Fisher exact, hai phía | 0,00190522 |
| Chênh lệch tỷ lệ | 0,727273 |
| KTC 95% Newcombe | [0,315965; 0,877586] |
| OR theo tích chéo | 45,000000 |
| OR ước lượng hợp lý cực đại có điều kiện | 33,976823 |
| KTC 95% chính xác có điều kiện của OR | [2,661696; 2159,937696] |
| *p* Fisher khi phân loại P14 dưới ngưỡng | 0,00892219 |

### 6.3. Hồi quy đa biến

| Chỉ tiêu | Tobit MLE | OLS HC3 |
|---|---:|---:|
| Cỡ mẫu | 16 | 14 |
| Số quan sát kiểm duyệt | 2 | 0 |
| Hệ số chặn | 5,042572 | 4,529391 |
| Hệ số `ph` | −0,555342 | −0,394811 |
| Hệ số `contact_time_min` | 0,026928 | 0,007769 |
| Hệ số `is_solid_offsite` | −1,998420 | −1,720471 |
| *p* của `is_solid_offsite` | 0,00322806 | 0,04072815 |
| KTC 95% của `is_solid_offsite` | [−3,328349; −0,668491] | [−3,352602; −0,088340] |
| KTC 95% bootstrap của `is_solid_offsite` | [−3,441454; −0,611733] | [−3,177162; −0,174800] |
| Số mẫu bootstrap hợp lệ | 10.000 | 10.000 |

Các đại lượng bổ sung dùng để đối chiếu gồm log-likelihood Tobit bằng −24,564047, tham số tỷ lệ σ bằng 1,246666, *p* của kiểm định tỷ số hợp lý bằng 0,011689 và R² trong mẫu của OLS bằng 0,370961.

### 6.4. Cỡ mẫu và lực kiểm định

| Chỉ tiêu | Giá trị tham chiếu |
|---|---:|
| Mức ý nghĩa hai phía | 0,05 |
| Lực kiểm định mục tiêu | 80% |
| Lực kiểm định Welch xấp xỉ | 94,70% |
| Lực kiểm định với phương sai gộp | 96,28% |
| Lực kiểm định Fisher theo Monte Carlo | 93,61% |
| Số lần bác bỏ giả thuyết không trong mô phỏng Fisher | 9.361/10.000 |
| MDES chuẩn hóa theo Welch | 1,393422 |
| MDES theo đơn vị log₁₀ | 1,809761 |

### 6.5. Phân tích độ nhạy

Đối chiếu đồng thời cỡ mẫu, chiều chênh lệch, kích thước hiệu ứng và giá trị *p* của sáu kịch bản tại Phụ lục A trong [Kế hoạch phân tích thống kê](05_STATISTICAL_ANALYSIS_PLAN.md).

Đối với phân tích loại lần lượt từng nghiên cứu (*leave-one-study-out*, LOSO), lưu kết quả của cả 16 vòng, bao gồm mã nghiên cứu bị loại, trạng thái hội tụ, hệ số hồi quy, sai số chuẩn và khoảng tin cậy.

## 7. Tiêu chí nghiệm thu khả năng tái lập

### 7.1. Kiểm tra tính toàn vẹn

| Hạng mục | Tiêu chí nghiệm thu |
|---|---|
| Phiên bản mã nguồn | Trùng mã commit của bản phát hành `v1.0.0` |
| Dữ liệu đầu vào | Trùng mã kiểm tra SHA-256 của phiên bản tham chiếu |
| Cấu trúc dữ liệu | Ba bảng có lần lượt 43, 14 và 26 cột, phù hợp với từ điển dữ liệu |
| Môi trường | Python 3.12 và các phiên bản thư viện đã khóa trong `requirements.txt` |
| Hạt giống ngẫu nhiên | `RANDOM_SEED = 42` |
| Trình tự thực thi | Hai chương trình Python và ba notebook hoàn thành đúng thứ tự |
| Định danh nghiên cứu | Khớp danh sách nghiên cứu của từng tập phân tích |
| Kết quả thống kê | Khớp các giá trị tham chiếu theo quy tắc sai số tại mục 7.2 |
| Đầu ra | Đầy đủ bảng, hình, nhật ký và notebook đã thực thi |

### 7.2. Quy tắc so sánh kết quả

Các biến đếm, mã nghiên cứu, nhãn phân nhóm, bảng tần số và trạng thái kiểm duyệt phải trùng khớp tuyệt đối.

Đối với kết quả số thực, so sánh trên giá trị chưa làm tròn theo điều kiện

$$
|x_{\mathrm{run}}-x_{\mathrm{ref}}|\leq 10^{-8}+10^{-6}|x_{\mathrm{ref}}|.
$$

Các ngưỡng trên là tiêu chí nghiệm thu quy định cho quy trình tái lập. Khi đối chiếu trực tiếp với bảng đã làm tròn trong tài liệu, sử dụng độ chính xác tương ứng với số chữ số được trình bày.

Đối với bootstrap và Monte Carlo, kiểm tra thêm thuật toán sinh số ngẫu nhiên, thứ tự lấy mẫu, số lần thử và số mẫu hợp lệ. Hồi quy Tobit có 10.000 mẫu bootstrap hợp lệ sau 10.003 lần thử, trong đó ba mẫu bị loại do ma trận thiết kế của các quan sát không bị kiểm duyệt thiếu hạng.

Mục tiêu tái lập 100% được xác định bằng tỷ lệ tiêu chí nghiệm thu đạt yêu cầu

$$
R=\frac{N_{\mathrm{đạt}}}{N_{\mathrm{áp\ dụng}}}\times100\%.
$$

Chỉ xác nhận khả năng tái lập đầy đủ khi tất cả tiêu chí áp dụng đều đạt và có bằng chứng đối chiếu.

### 7.3. Xử lý sai lệch

Khi phát hiện sai lệch, thực hiện tuần tự các bước sau.

1. Kiểm tra mã commit, mã SHA-256 và phiên bản dữ liệu.
2. Đối chiếu phiên bản Python, thư viện, hệ điều hành và bộ sinh số ngẫu nhiên.
3. Kiểm tra số quan sát, điều kiện lọc, quy tắc chọn đại diện và mã hóa kiểm duyệt.
4. Xác định bước đầu tiên phát sinh sai lệch trong chuỗi thực thi.
5. Tạo GitHub Issue kèm nhật ký, giá trị kỳ vọng và giá trị thực tế.
6. Sau khi hiệu chỉnh, thực thi lại toàn bộ quy trình trong môi trường sạch và lưu bằng chứng nghiệm thu.

## 8. Hồ sơ tái lập và phát hành

Mỗi lần nghiệm thu cần lưu các thông tin sau.

| Trường thông tin | Nội dung ghi nhận |
|---|---|
| Phiên bản phát hành | `v1.0.0` |
| Mã commit | SHA đầy đủ của commit được kiểm tra |
| Thời điểm thực thi | Ngày, giờ và múi giờ |
| Nền tảng | Hệ điều hành và kiến trúc bộ xử lý |
| Môi trường Python | Phiên bản đầy đủ của Python 3.12 và danh sách thư viện |
| Dữ liệu | Tên tệp, kích thước và SHA-256 |
| Cấu hình ngẫu nhiên | Hạt giống, bộ sinh số và số lần lặp |
| Nhật ký thực thi | Lệnh, mã thoát, cảnh báo và trạng thái hội tụ |
| Đối chiếu kết quả | Giá trị tham chiếu, giá trị tái lập và sai lệch |
| Kết luận nghiệm thu | Số tiêu chí đạt trên tổng số tiêu chí áp dụng |

Bản phát hành `v1.0.0` được lập sau khi hoàn tất rà soát Pull Request, kiểm tra tính toàn vẹn dữ liệu và nghiệm thu quy trình trên môi trường sạch. Ghi nhận mọi thay đổi tiếp theo bằng phiên bản mới và nhật ký thay đổi tương ứng.

## 9. Tài liệu liên quan

- [Từ điển dữ liệu](../data/DATA_DICTIONARY.md)
- [Kế hoạch phân tích thống kê](05_STATISTICAL_ANALYSIS_PLAN.md)
- [Danh mục thư viện Python](../requirements.txt)
- [Chương trình phân tích thống kê cơ sở](../scripts/run_statistical_analysis.py)
- [Chương trình phân tích thống kê mở rộng](../scripts/run_extended_biomed_stats.py)
- [Danh mục notebook](../notebooks/)
