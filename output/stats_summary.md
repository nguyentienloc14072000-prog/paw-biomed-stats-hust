# Tóm tắt Kết quả Thống kê Mở rộng (22 nghiên cứu, 120 điều kiện sạch)

- **Kho mô hình hóa:** 22 nghiên cứu độc lập (`120` dòng điều kiện sạch), gồm `N = 20` nghiên cứu liên tục không bị chặn LOD (`9` Huyền phù/Tại chỗ vs `11` Thực phẩm rắn off-site) và `2` nghiên cứu bị chặn phải LOD (`P15`, `P21`); 7 biểu đồ 300 DPI chuẩn dấu phẩy thập phân tại `output/figures/`.

## 1. Thống kê mô tả
- **Chính không bị chặn (N=20):** Mean = 2.555, SD = 1.730, Median = 2.745 (IQR = 2.498), Min–Max = -0.010–6.000, Shapiro p = 0.4000
- **Loại preprint P04 (N=19):** Mean = 2.374, SD = 1.570, Median = 2.490, IQR = 2.445, Shapiro p = 0.2957
- **Gộp cận dưới LOD (N=22):** Mean = 2.778, SD = 1.822, Median = 3.065 (IQR = 2.710), Shapiro p = 0.2862
- **Thực phẩm rắn off-site (n=11):** Mean = 1.514, SD = 1.111, Median = 1.260 (IQR = 1.125)

## 2. Kiểm định 2 nhóm & Phân tích sống còn bị chặn phải (Log-Rank, Peto–Prentice, Tobit)
- **Chính không bị chặn (N=20: n=9 vs n=11):** 3.828 ± 1.501 vs 1.514 ± 1.111; Welch t = 3.842 (p = 0.0017), MW U = 87.0 (p = 0.0049), d = 1.78, r = 0.76.
- **Độ nhạy loại P04 (N=19):** Welch p = 0.0037, MW p = 0.0068.
- **Độ nhạy đổi đại diện 4 bài (N=20):** 3.661 vs 1.409; Welch p = 0.0027, MW p = 0.0049.
- **Độ nhạy đổi đại diện 6 bài (P02/P08/P10/P28/P30/P38, N=20):** 3.683 vs 1.523; Welch p = 0.0046, MW p = 0.0078.
- **Độ nhạy chỉ xét đối chứng nước/PBS (7 vs 6 gồm P28):** Welch p = 0.0444, MW p = 0.0513, Fisher p = 0.1026.
- **Độ nhạy đối chứng nước/PBS tách số đếm nghiêm ngặt (7 vs 5 loại P28):** 3.350 vs 1.268; Welch p = 0.0292, MW p = 0.0480, Fisher p = 0.0720.
- **Độ nhạy cận dưới LOD (N=22):** Welch p = 2.59e-04, MW p = 0.0016.
- **Kiểm định dữ liệu bị chặn (N=22):** Log-Rank χ² = 14.90 (p = 1.13e-04), Peto–Prentice χ² = 10.17 (p = 0.0014), Tobit 2-nhóm LR χ² = 15.25 (p = 9.44e-05).
- **Nội bài ghép cặp:** P02 Gram Wilcoxon p = 1.94e-04; P02 Matrix Wilcoxon p = 7.63e-06; P10 Jets Wilcoxon p = 0.0049.

## 3. Kiểm định >= 3 nhóm
- **Cấp nghiên cứu 3 tầng (N=20: 7 vs 2 vs 11):** Kruskal–Wallis H = 8.168, p = 0.0168, ε² = 0.363 (N=22: H = 10.164, p = 0.0062).
- **P05 Bảng 2 ANOVA:** F(3, 20) = 244.61, p = 6.32e-16 (n=3: F(3, 8) = 122.30, p = 5.06e-07).
- **P10 Balanced 2-Way Blocked ANOVA:** jets × volume F(3, 14) = 27.78, p = 3.74e-06.

## 4. Hồi quy Đa biến Cấp Nghiên cứu (Mở khóa) & Nội bài
- **OLS cấp nghiên cứu độc lập (N=14, 7 cụm rắn, df=10):** R² = 0.371, adj_R² = 0.182, F = 1.97 (p = 0.1832), max_leverage = 0.746, Shapiro p = 0.4733, BP p = 0.7481.
- **LOSO cho OLS (7 rắn & 14 toàn kho):** β_solid 7-rắn [-2.014, -1.590]; 14 toàn kho [-2.079, -1.406], min rank = 4.
- **Tobit MLE đa biến cấp nghiên cứu (N=16, gồm P08, P15, P21):** LR χ² = 11.01 (p = 0.0117), σ = 1.247.
- **LOSO cho Tobit MLE (7 rắn & 16 toàn kho):** β_solid 7-rắn [-2.331, -1.809] (max Wald p = 0.0148); 16 toàn kho [-2.331, -1.787] (max Wald p = 0.0148, min Hessian eig = 0.111).

## 5. Bảng chéo (Fisher's Exact & Chi-square)
- **Cấp nghiên cứu (N=22):** [[1, 10], [9, 2]], Fisher p = 0.0019, V = 0.730 (N=20: Fisher p = 0.0055; alt 4 bài: 0.0045; alt 6 bài: 0.0216; nước/PBS 7v6: 0.1026; nước/PBS 7v5: 0.0720).
- **Cấp điều kiện thăm dò (N=117):** [[34, 24], [56, 3]], χ² = 21.70 (p = 3.18e-06), Fisher p = 2.04e-06.