# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem bưu gửi trong kho** | Không cần nhập thêm | Từng dòng `<vị trí>. <số hiệu>` đánh số từ `0`, theo thứ tự tăng dần | Kho trống in `Kho đang trống.` |
| **2. Nhận bưu gửi** (`Tracker.add`) | Chuỗi số hiệu (`str`, không phân biệt hoa thường, cho phép khoảng trắng hai đầu) | Chèn đúng chỗ vào `codes`, thêm vào `code_set`, in `Đã nhận <số hiệu> ở vị trí <i>` (từ 0) | Sai dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`; trùng số hiệu: `Lỗi: Số hiệu đã có: <số hiệu>`; số hiệu nhỏ nhất/lớn nhất vào vị trí `0` hoặc `len(codes)`; khi lỗi hai cấu trúc không đổi |
| **3. Phát xong bưu gửi** (`Tracker.deliver`) | Chuỗi số hiệu (`str`) | Bỏ khỏi cả `codes` và `code_set`, in `Đã phát <số hiệu>` | Sai dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`; không có trong kho (kể cả lớn hơn mọi số hiệu hoặc kho rỗng): `Lỗi: Không có số hiệu: <số hiệu>` |
| **4. Kiểm tra hàng loạt** (`Tracker.batch`) | Nhiều số hiệu cách nhau bởi dấu phẩy hoặc khoảng trắng (`str`) | In `Có <k>/<n> số hiệu trong kho`; nếu có số hiệu thiếu in thêm `Không có: <mã1>, <mã2>, ...` (giữ thứ tự nhập, tra bằng `has_list`) | Chuỗi rỗng hoặc chỉ có dấu phẩy/khoảng trắng: `Lỗi: Chưa nhập số hiệu nào`; chỉ cần một mã sai dạng thì cả lượt báo `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN` |
| **5. Đo so sánh list và set** (`benchmark`) | Không cần nhập thêm | Bảng 3 dòng `n = 100.000, 200.000, 400.000` với 20.000 lần tra: thời gian `list nhị phân (ms)`, `set (ms)` và bộ nhớ `list (KB)`, `set (KB)` | Không làm thay đổi dữ liệu kho hiện tại |
| **6. Thoát / Menu chính** | Lựa chọn `1..6` (`str`) | Chọn `6`: in `Kho còn <n> bưu gửi. Tạm biệt!` và kết thúc | Chọn ngoài `1..6`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và lặp lại menu |

## 2. Luồng chương trình

1. Khởi tạo `tracker = Tracker(make_codes())`: `codes` lưu list đã xếp tăng dần, `code_set` lưu tập hợp cùng nội dung.
2. Lặp vô hạn cho đến khi chọn `6` (hoặc gặp `EOFError`):
   - Gọi `show_menu()` và đọc `choice`.
   - **`"1"`:** duyệt `enumerate(tracker.codes)` in `<vị trí>. <số hiệu>` (kho rỗng in thông báo trống).
   - **`"2"`:** đọc `Số hiệu`, gọi `tracker.add(...)`, in `Đã nhận <số hiệu> ở vị trí <pos>`.
   - **`"3"`:** đọc `Số hiệu`, gọi `tracker.deliver(...)`, in `Đã phát <số hiệu>`.
   - **`"4"`:** đọc `Các số hiệu`, gọi `tracker.batch(...)`, in `Có <k>/<n> số hiệu trong kho` và dòng `Không có: ...` nếu danh sách thiếu không rỗng.
   - **`"5"`:** gọi `benchmark()`, in tiêu đề và 3 dòng kết quả đo.
   - **`"6"`:** in `Kho còn <len(tracker.codes)> bưu gửi. Tạm biệt!` và dừng.
   - **Khác:** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.
   - Mọi `ValueError` ở các chức năng 2, 3, 4 đều được bắt và in `Lỗi: <thông báo>`, chương trình không bao giờ dừng vì lỗi nhập liệu.

```mermaid
flowchart TD
    S["Khởi tạo Tracker(make_codes())"] --> M["In menu & đọc lựa chọn (1-6)"]
    M -- "1" --> C1["In danh sách 0..n-1"] --> M
    M -- "2" --> C2["add(input) -> Đã nhận ... ở vị trí i"] --> M
    M -- "3" --> C3["deliver(input) -> Đã phát ..."] --> M
    M -- "4" --> C4["batch(input) -> Có k/n + Không có (nếu có)"] --> M
    M -- "5" --> C5["benchmark() -> In bảng đo ms & KB"] --> M
    M -- "6" --> END["In 'Kho còn n bưu gửi. Tạm biệt!' & dừng"]
    M -- "Khác" --> ME["In 'Lựa chọn không hợp lệ...'"] --> M
    C2 -- "ValueError" --> ERR["In 'Lỗi: ...'"] --> M
    C3 -- "ValueError" --> ERR
    C4 -- "ValueError" --> ERR
```

## 3. has_list và deliver: giải thuật, chạy tay

### Giải thuật `has_list(code)`
1. **B1:** Tính `pos = bisect_left(self.codes, code)` — vị trí đầu tiên có phần tử `>= code` (có thể bằng `len(self.codes)` nếu `code` lớn hơn mọi phần tử hoặc list rỗng).
2. **B2:** Kiểm tra đồng thời hai điều kiện `pos < len(self.codes) and self.codes[pos] == code` (kiểm tra biên trước để tránh `IndexError`, rồi mới so sánh phần tử tại `pos`). Trả `True` nếu đúng, `False` nếu sai.

### Giải thuật `deliver(text)`
1. **B1:** Chuẩn hóa và kiểm tra định dạng `code = check_code(text)` (sai dạng thì báo `ValueError`).
2. **B2:** Tính `pos = bisect_left(self.codes, code)`.
3. **B3:** Nếu `pos == len(self.codes)` hoặc `self.codes[pos] != code` → không có trong kho → báo `ValueError(f"Không có số hiệu: {code}")`, không sửa cả hai cấu trúc.
4. **B4:** Xóa phần tử tại đúng vị trí `pos` bằng `self.codes.pop(pos)` và xóa khỏi `self.code_set.remove(code)` để hai cấu trúc luôn khớp. Trả về `code`.

### Chạy tay trên dữ liệu mẫu 8 phần tử
`codes = ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN", "EE100200457VN", "EE100200493VN", "EE100200520VN"]` (`len = 8`, chỉ số `0..7`):

- **Trường hợp 1 — Số hiệu có trong kho (`"EE100200457VN"`):**
  - `bisect_left`:
    - `lo = 0, hi = 8` → `mid = 4`, `codes[4] = "EE100200410VN" < "EE100200457VN"` → `lo = 5`.
    - `lo = 5, hi = 8` → `mid = 6`, `codes[6] = "EE100200493VN" >= "EE100200457VN"` → `hi = 6`.
    - `lo = 5, hi = 6` → `mid = 5`, `codes[5] = "EE100200457VN" >= "EE100200457VN"` → `hi = 5`.
    - Dừng: `pos = 5`.
  - `has_list`: `5 < 8` (đúng) và `codes[5] == "EE100200457VN"` (đúng) → trả **`True`**.
  - `deliver`: `pop(5)` bỏ `"EE100200457VN"` khỏi `codes` (còn 7 phần tử), `code_set.remove("EE100200457VN")` → hai cấu trúc khớp, trả `"EE100200457VN"`.

- **Trường hợp 2 — Số hiệu lớn hơn mọi số hiệu (`"EE100200999VN"`):**
  - `bisect_left`:
    - `lo = 0, hi = 8` → `mid = 4`, `codes[4] < target` → `lo = 5`.
    - `lo = 5, hi = 8` → `mid = 6`, `codes[6] < target` → `lo = 7`.
    - `lo = 7, hi = 8` → `mid = 7`, `codes[7] = "EE100200520VN" < target` → `lo = 8`.
    - Dừng: `pos = 8 == len(codes)`.
  - `has_list`: `8 < 8` là `False` → dừng ngắn mạch (không truy cập `codes[8]`, không `IndexError`), trả **`False`**.
  - `deliver`: `pos == len(codes)` là `True` → báo `ValueError("Không có số hiệu: EE100200999VN")`, kho không thay đổi.

## 4. Số đo và Big-O

Phiên bản Python, máy đo: **Python 3.14.7**, **Windows 11 (`Windows-11-10.0.26300-SP0`)**, 20.000 truy vấn ngẫu nhiên mỗi mốc `n` (`random.Random(20)`).

| `n` | `list` nhị phân (ms) | `set` (ms) | `list` (KB) | `set` (KB) |
|---:|---:|---:|---:|---:|
| `100000` | `11.7` | `3.0` | `781` | `4096` |
| `200000` | `15.3` | `3.0` | `1562` | `8192` |
| `400000` | `18.7` | `2.7` | `3125` | `16384` |

*(Lưu ý: `sys.getsizeof` đo kích thước vùng chứa `list`/`set`, chưa tính bản thân các chuỗi số hiệu dùng chung giữa hai cấu trúc.)*

### Bảng độ phức tạp Big-O ($n$ là số bưu gửi trong kho)

| Thao tác | `list` xếp sẵn + `bisect` | `set` (bảng băm) | Ghi chú |
|---|---|---|---|
| **Tra cứu** (`has_list` / `has_set`) | $O(\log n)$ | $O(1)$ trung bình | Khi $n$ tăng 4 lần, `list` tăng nhẹ (`11.7 → 18.7 ms`), `set` gần như không đổi (`~3.0 ms`). |
| **Nhận bưu gửi** (`add`) | $O(n)$ | $O(1)$ trung bình | `bisect_left` mất $O(\log n)$, nhưng `list.insert(pos, ...)` phải dịch phần tử phía sau nên mất $O(n)$. |
| **Phát xong** (`deliver`) | $O(n)$ | $O(1)$ trung bình | `list.pop(pos)` phải dồn các phần tử phía sau sang trái mất $O(n)$. |
| **Bộ nhớ vùng chứa** | $O(n)$ (nhỏ, ~8 byte/phần tử) | $O(n)$ (lớn hơn ~5 lần) | `set` giữ tải bảng băm thấp và phình theo lũy thừa 2 nên tốn `4–16 MB` so với `0.8–3.1 MB` của `list`. |

## 5. Chọn list hay set

- **Khi nào nên chọn `list` xếp sẵn (dù tra chậm hơn `set`):**
  1. **Cần hiển thị hoặc xuất danh sách theo thứ tự** (ví dụ in sổ kiểm kho tăng dần theo số hiệu mà không phải `sorted(code_set)` tốn $O(n \log n)$ mỗi lần).
  2. **Cần truy vấn theo khoảng hoặc láng giềng** như tìm số hiệu kế tiếp/liền trước, lọc mọi bưu gửi trong một dải mã `EE100200300VN..EE100200400VN` (bảng băm `set` không hỗ trợ tìm kiếm theo thứ tự).
  3. **Môi trường thiếu RAM hoặc dữ liệu tĩnh** (chủ yếu đọc, ít thêm/xóa): vùng chứa `list` tiết kiệm hơn ~5 lần bộ nhớ so với `set`.

- **Đề xuất cho bưu cục VNPost:**
  - **Kho vận hành chính (nhận – phát – quét kiểm tra liên tục hàng trăm nghìn bưu gửi/ngày):** nên chọn **`set`** (hoặc `dict` ánh xạ số hiệu → thông tin bưu gửi) vì cả 3 thao tác nóng nhất (`nhận`, `phát xong`, `tra cứu`) đều là $O(1)$ trung bình, tránh hoàn toàn chi phí dời mảng $O(n)$ của `list.insert`/`list.pop` khi nhận và phát liên tục; đánh đổi ~13 MB RAM thêm cho 400.000 bưu gửi là rất nhỏ trên máy chủ hiện đại.
  - Chỉ khi cần in báo cáo kiểm kho theo thứ tự định kỳ cuối ca mới sắp xếp một lần (`sorted(code_set)`), hoặc dùng `list` xếp sẵn cho bản chụp tĩnh (snapshot) dùng để tra cứu theo dải số hiệu trên thiết bị cầm tay RAM thấp.
