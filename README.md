# Bài thực hành — Mã đề A07

Bài làm hoàn chỉnh cho cả 3 phần của đề A07 (kiểm tra & làm sạch dữ liệu báo cáo doanh thu, tính thanh toán phiên bản v1, nâng cấp lên phiên bản v2 với `eligible`, kèm bộ kiểm thử tự động).

---

## 1. Cấu trúc thư mục

| File | Mô tả |
|---|---|
| `orders.csv` | Dữ liệu đơn hàng đầu vào (50 dòng dữ liệu, header dòng 1) |
| `report.txt` | Báo cáo nháp cần kiểm tra và phản biện |
| `clean.py` | Script Bài 1 (dùng `pandas`) làm sạch `orders.csv` và xuất 3 file kết quả |
| `clean.csv` | Kết quả Bài 1: các đơn hợp lệ (`order_id, customer_id, revenue_vnd`) |
| `excluded.csv` | Kết quả Bài 1: các dòng bị loại (`row, order_id, reason`) |
| `summary.json` | Kết quả Bài 1: tổng số đơn hợp lệ, tổng doanh thu VND và doanh thu theo khách hàng |
| `starter.py` | Mã nguồn **v1** (Bài 2) — tính thanh toán theo `subtotal` |
| `v2.py` | Mã nguồn **v2** (Bài 3) — tính ưu đãi theo `eligible`, miễn ship & tổng theo `subtotal` |
| `sample_v1.json` | Dữ liệu mẫu đầu vào cho v1 |
| `sample_v2.json` | Dữ liệu mẫu đầu vào cho v2 |
| `test_clean.py` | Bộ kiểm thử đối chiếu độc lập (pure Python `csv`) cho kết quả Bài 1 |
| `test_payment.py` | Bộ kiểm thử tự động (`unittest`) cho v1, v2 và tính tương thích ngược (`eligible == subtotal`) |
| `requirements.txt` | Thư viện ngoài (`pandas`, chỉ cần khi chạy lại `clean.py`) |
| `README.md` | Tài liệu hướng dẫn chạy, phân tích Bài 1, thay đổi v1 → v2 và kết quả kiểm chứng |

---

## 2. Hướng dẫn chạy

### Yêu cầu môi trường
- Python 3 (đã kiểm thử với `python3`).
- Cài `pandas` nếu muốn chạy lại `clean.py` (v1, v2 và toàn bộ bộ test `unittest` chỉ dùng thư viện chuẩn Python):
  ```bash
  pip install -r requirements.txt
  ```

### Chạy Bài 1
```bash
python3 clean.py
```
Sinh ra `clean.csv`, `excluded.csv`, `summary.json`.

### Chạy Bài 2 — Phiên bản v1 (`starter.py`)
Đọc từ file JSON hoặc từ `stdin`:
```bash
python3 starter.py sample_v1.json
python3 starter.py < sample_v1.json
```

### Chạy Bài 3 — Phiên bản v2 (`v2.py`)
Đọc từ file JSON hoặc từ `stdin`:
```bash
python3 v2.py sample_v2.json
python3 v2.py < sample_v2.json
```

### Chạy toàn bộ bộ kiểm thử tự động
```bash
python3 -m unittest discover -v
```
Hoặc chạy riêng từng file:
```bash
python3 -m unittest -v test_clean.py
python3 -m unittest -v test_payment.py
```

---

## 3. Bài 1 — Kiểm tra & sửa báo cáo doanh thu

### 3.1. Tổng hợp kết quả sau làm sạch
Từ **50** dòng dữ liệu trong `orders.csv`:
- **Số đơn hợp lệ (`valid_orders`)**: **20** đơn (giữ nguyên đơn `O030` ở dòng 17 với `amount = 0` VND; quy đổi đơn `O006` ở dòng 9 từ `27 USD` → `27 × 24,700 = 666,900 VND`).
- **Số dòng bị loại**: **30** dòng, phân bổ theo đúng thứ tự ưu tiên `DUPLICATE → STATUS → MISSING_AMOUNT → NEGATIVE_AMOUNT → CURRENCY`:
  - `DUPLICATE`: **5** dòng (các dòng `32, 34, 42, 45, 51` — trong đó dòng `42` mã `O012` vừa trùng vừa thiếu `amount`, được gán `DUPLICATE` theo thứ tự ưu tiên).
  - `STATUS`: **22** dòng (`PENDING`: 8, `CANCELLED`: 7, `REFUNDED`: 7).
  - `MISSING_AMOUNT`: **1** dòng (dòng `25` mã `O012`).
  - `NEGATIVE_AMOUNT`: **1** dòng (dòng `46` mã `O018`, `amount = -100`).
  - `CURRENCY`: **1** dòng (dòng `39` mã `O024`, tiền tệ `EUR`).
- **Tổng doanh thu hợp lệ (`revenue_vnd`)**: **8,956,900 VND** (so với báo cáo nháp **19,680,154 VND**, đang bị phóng đại thêm **10,723,254 VND**).

Doanh thu theo khách hàng (`revenue_by_customer`):

| Khách hàng | Số đơn hợp lệ | Doanh thu (VND) |
|---|---:|---:|
| `C02` | 4 | 2,790,000 |
| `C01` | 3 | 1,890,000 |
| `C07` | 3 | 1,236,900 |
| `C05` | 2 | 1,180,000 |
| `C03` | 4 | 1,000,000 |
| `C04` | 2 | 640,000 |
| `C06` | 2 | 220,000 |
| **Tổng** | **20** | **8,956,900** |

### 3.2. Các sai sót trong `report.txt`
`report.txt` ghi: *"số dòng = 50; doanh thu = 19,680,154 VND (cộng trực tiếp cột amount). Kết luận: khách hàng có doanh thu cao nhất là khách hàng có lợi nhuận cao nhất; nên cấp toàn bộ ngân sách ưu đãi cho khách hàng đó."*

Báo cáo nháp mắc đồng thời cả lỗi xử lý dữ liệu và lỗi suy luận kinh doanh:
1. **Không lọc trạng thái đơn hàng:** cộng cả 22 đơn `PENDING`, `CANCELLED`, `REFUNDED` (chưa hoàn tất hoặc đã hoàn/hủy) vào doanh thu.
2. **Không khử trùng lặp `order_id`:** đếm cả 5 bản sao trùng lặp (`O006`, `O030`, `O012`, `O001`, `O002`), làm phồng số đơn và doanh thu.
3. **Không xử lý tiền tệ và tỷ giá:** cộng thẳng `27` (USD) và `200` (EUR) như thể đơn vị là VND; vừa sai quy đổi ngoại tệ (`27 USD` phải là `666,900 VND`), vừa tính cả đơn `EUR` không được hỗ trợ.
4. **Không kiểm tra số âm và dữ liệu thiếu:** cộng cả đơn `amount = -100` (`O018`) và bỏ qua việc kiểm toán các dòng thiếu giá trị (`O012`).
5. **Nhầm lẫn số dòng thô với số đơn hợp lệ:** 50 là tổng số dòng CSV, trong khi chỉ có 20 đơn hợp lệ thực thu.
6. **Kết luận kinh doanh sai lệch:** đồng nhất doanh thu gộp với lợi nhuận và dồn 100% ngân sách ưu đãi vào 1 khách hàng mà không có dữ liệu chi phí hay hiệu quả tăng thêm.

### 3.3. Khách hàng có doanh thu cao nhất
- Khách hàng có doanh thu cao nhất là **`C02`** với **2,790,000 VND** (4 đơn hợp lệ: `O043`, `O008`, `O036`, `O001`, chiếm **31.15%** tổng doanh thu hợp lệ).
- Lưu ý thêm: ngoài 4 đơn hợp lệ và 1 bản sao trùng (`O001` ở dòng 45), `C02` còn có 3 đơn chưa thành công (`PENDING`, `REFUNDED`, `CANCELLED`).

### 3.4. Có thể xác định lợi nhuận và phân bổ ngân sách ưu đãi không? Cần thêm dữ liệu gì?
- **Không thể xác định lợi nhuận:** Dữ liệu hiện tại chỉ có doanh thu gộp (`amount`, `currency`) mà hoàn toàn thiếu phía chi phí. Doanh thu cao nhất không đồng nghĩa lợi nhuận cao nhất (ví dụ khách hàng mua toàn nhóm hàng biên lợi nhuận thấp, phát sinh nhiều hoàn trả/hủy đơn, hoặc chi phí giao nhận cao có thể cho lợi nhuận ròng thấp hơn khách khác).
- **Không thể quyết định dồn toàn bộ ngân sách ưu đãi cho `C02`:** Dồn 100% ngân sách cho một khách hàng làm tăng rủi ro tập trung và dễ lãng phí nếu khách đó vốn đã mua tự nhiên (incrementality thấp, không cần khuyến mãi vẫn mua), trong khi bỏ qua các phân khúc có tiềm năng tăng trưởng hoặc biên lợi nhuận cao hơn (`C01`, `C07`, `C05`...).
- **Dữ liệu cần bổ sung thêm:**
  1. **Giá vốn hàng bán (COGS) / biên lợi nhuận theo SKU hoặc danh mục sản phẩm** của từng đơn.
  2. **Chi phí vận hành đơn hàng:** phí vận chuyển thực tế công ty chịu, phí thanh toán/COD, chi phí xử lý hoàn hàng (`REFUNDED`) và hủy đơn (`CANCELLED`).
  3. **Chi phí khuyến mãi lịch sử:** mã giảm giá, chiết khấu, freeship đã áp dụng trên từng đơn để tính doanh thu thuần & lợi nhuận đóng góp (Contribution Margin).
  4. **Dữ liệu hành vi theo thời gian:** ngày đặt hàng, tần suất mua (Frequency), lần mua gần nhất (Recency), giá trị vòng đời khách hàng (CLV) và tỷ lệ giữ chân (Retention).
  5. **Dữ liệu thử nghiệm độ nhạy ưu đãi (A/B test / uplift):** mức tăng đơn hàng/doanh thu biên trên mỗi đồng ưu đãi theo từng nhóm khách hàng.

### 3.5. Cách đối chiếu kết quả Bài 1
1. **Bảo toàn số dòng:** `len(clean.csv) + len(excluded.csv) == 20 + 30 == 50` (khớp đúng 50 dòng dữ liệu trong `orders.csv`).
2. **Bảo toàn tổng doanh thu:** `sum(clean.csv["revenue_vnd"]) == summary["revenue_vnd"] == sum(summary["revenue_by_customer"].values()) == 8,956,900`.
3. **Đối chiếu ngược về số trong `report.txt`:** cộng thô toàn bộ các giá trị `amount` khác rỗng trong `orders.csv` ra đúng `19,680,154` (khớp `report.txt`), chứng minh nguyên nhân sai lệch nằm đúng ở việc cộng trực tiếp cột `amount`.
4. **Kiểm tra chéo độc lập (Independent Cross-Check):** `test_clean.py` viết hoàn toàn bằng thư viện chuẩn `csv` (không dùng `pandas`), tự tính lại từ đầu `orders.csv` và kiểm tra khớp 100% từng dòng của `clean.csv`, `excluded.csv` và từng giá trị trong `summary.json`.

---

## 4. Bài 2 (v1) & Bài 3 (v2) — Chương trình tính thanh toán

### 4.1. Phiên bản v1 (`starter.py`)
- Kiểm tra `subtotal` và `shipping` đều phải có kiểu `int` chuẩn (`type(v) is int`, loại bỏ `bool`, `float`, `str`, `None`) và nằm trong `[0, 1_000_000_000]`; bỏ qua trường dư.
- Nếu một phần tử sai, chỉ trả `{"id": id, "error": "INVALID_INPUT"}` và tiếp tục xử lý các phần tử còn lại của mảng JSON.
- Quy tắc tính:
  - `automatic_discount = min(subtotal // 10, 100_000)` nếu `subtotal > 540_000`, ngược lại `0`.
  - `voucher_discount = 0`.
  - `shipping = 0` nếu `subtotal >= 1_110_000` (xét trên `subtotal` trước giảm), ngược lại giữ nguyên `shipping`.
  - `total = subtotal - automatic_discount - voucher_discount + shipping`.

### 4.2. Phần đã thay đổi từ v1 (`starter.py`) sang v2 (`v2.py`)
1. **Bổ sung trường đầu vào `eligible` và ràng buộc hợp lệ:**
   - Yêu cầu `eligible` có `type(eligible) is int` và `0 <= eligible <= subtotal` (và trong `[0, 1_000_000_000]`). Nếu thiếu hoặc vi phạm → trả `{"id": id, "error": "INVALID_INPUT"}`.
2. **Chuyển điều kiện và mức giảm tự động sang `eligible`:**
   - `automatic_discount = min(eligible // 10, 100_000) if eligible > 540_000 else 0`.
3. **Giữ nguyên phần tính miễn phí giao hàng & tổng thanh toán theo `subtotal` đầy đủ:**
   - `final_shipping = 0 if subtotal >= 1_110_000 else shipping`
   - `total = subtotal - automatic_discount - voucher_discount + final_shipping`
4. **Kiểm tra không làm hỏng hành vi cũ:**
   - Trong `test_payment.py`, test `test_backward_compatibility_when_eligible_equals_subtotal` kiểm tra trên toàn bộ lưới giá trị biên hợp lệ (`0, 1, 539999, 540000, 540001, 600000, 1000000, 1109999, 1110000, 1500000, 1000000000` × các mức `shipping`) và các trường hợp lỗi đầu vào để xác nhận `v2.solve({**x, "eligible": x["subtotal"]}) == v1.solve(x)`.

---

## 5. Kết quả chạy thực tế

### `python3 starter.py sample_v1.json`
```json
[{"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000}, {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001}, {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 569999}]
```

### `python3 v2.py sample_v2.json`
```json
[{"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000}, {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001}, {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 569999}]
```

### `python3 -m unittest discover -v`
```text
test_clean_excluded_and_summary_match_independent_rules (test_clean.TestTask1Outputs.test_clean_excluded_and_summary_match_independent_rules) ... ok
test_invalid_inputs_and_extra_fields_batch (test_payment.TestPaymentV1.test_invalid_inputs_and_extra_fields_batch) ... ok
test_sample_v1_file_and_stdin (test_payment.TestPaymentV1.test_sample_v1_file_and_stdin) ... ok
test_thresholds_rounding_and_cap (test_payment.TestPaymentV1.test_thresholds_rounding_and_cap) ... ok
test_backward_compatibility_when_eligible_equals_subtotal (test_payment.TestPaymentV2.test_backward_compatibility_when_eligible_equals_subtotal) ... ok
test_eligible_discount_and_full_subtotal_shipping (test_payment.TestPaymentV2.test_eligible_discount_and_full_subtotal_shipping) ... ok
test_invalid_eligible_and_mixed_batch (test_payment.TestPaymentV2.test_invalid_eligible_and_mixed_batch) ... ok
test_sample_v2_file_and_stdin (test_payment.TestPaymentV2.test_sample_v2_file_and_stdin) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.104s

OK
```

---

## 6. Giả định & giới hạn

- **Bài 1 (`clean.py`):**
  - File `orders.csv` mã hóa UTF-8, dòng 1 là header, các bản sao cùng `order_id` giống hệt nhau theo đúng mô tả đề bài nên giữ dòng đầu tiên.
  - Giả định mọi giá trị `amount` khác rỗng trong `orders.csv` là chuỗi số nguyên (thực tế đã kiểm tra toàn bộ 50 dòng); nếu mở rộng cho dữ liệu bẩn chứa số thập phân hoặc ký tự lạ ở cột `amount`, cần bổ sung bước kiểm tra chuỗi số nguyên trước khi gọi `.astype(int)`.
- **Bài 2 & 3 (`starter.py`, `v2.py`):**
  - Đọc toàn bộ mảng JSON vào bộ nhớ (`json.load`); nếu xử lý batch hàng triệu phần tử nên chuyển sang streaming JSON.
  - Phép tính giảm 10% làm tròn xuống dùng chia nguyên `// 10` để tránh sai số dấu phẩy động (`float`).
  - Giá trị `id` trong input được giữ nguyên sang output; các trường dư được bỏ qua; không kiểm tra trùng `id` giữa các phần tử trong cùng một mảng đầu vào.

---

## 7. Cách sử dụng AI & cách kiểm tra kết quả

- **Cách sử dụng AI:** Sử dụng trợ lý AI để rà soát yêu cầu & các trường hợp biên (thứ tự ưu tiên lọc `DUPLICATE` trước `MISSING_AMOUNT`, giữ giá trị `0`, tránh bẫy `bool` là lớp con của `int` trong Python), review bug trong `clean.py` và `starter.py`, hỗ trợ viết `v2.py`, bộ test `unittest` và cấu trúc `README.md`. Toàn bộ logic, số liệu và đầu ra đều được tự kiểm tra và chạy xác nhận trực tiếp.
- **Cách kiểm tra kết quả:**
  - Bài 1: đối chiếu bảo toàn số dòng (`20 + 30 = 50`), đối chiếu tổng thô `19,680,154` với `report.txt`, và viết `test_clean.py` bằng `csv` thuần chạy độc lập với `pandas` để xác minh khớp 100% `clean.csv`, `excluded.csv`, `summary.json`.
  - Bài 2 & 3: kiểm thử qua CLI (`file` và `stdin`) trên `sample_v1.json`, `sample_v2.json` cùng các ca biên (ngưỡng `540,000`, `1,110,000`, trần `100,000`, `1,000,000,000`), kiểu dữ liệu sai (`bool`, `float`, `str`, `None`, thiếu trường), và kiểm tra tương thích ngược `eligible == subtotal` giữa `v2` và `v1`.
