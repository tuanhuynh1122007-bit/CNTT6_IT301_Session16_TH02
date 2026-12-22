# Phân tích và thiết kế: lô thuốc Pharmacity

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn `"1"`–`"5"` (`str`, tự `strip()`) | Điều hướng đúng chức năng; `"5"` -> `Còn <n> lô trong kho. Tạm biệt!` rồi thoát | Nhập ngoài `"1"`–`"5"` (`"7"`) -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (không dừng) |
| `1. Xem lô theo hạn dùng` | Không cần nhập thêm | Danh sách các lô dạng `<MÃ> \| <Tên thuốc> \| <YYYY-MM-DD>` xếp theo hạn tăng dần, cùng hạn theo mã tăng dần (**Bẫy 3**), giữ nguyên `lots` gốc | **Bẫy 4 (kho trống):** in `Kho trống`; **Bẫy 5:** `3.001` lô gần xếp xong chạy `< 1s` |
| `2. Nhập lô mới` | `Mã lô` (`str`, viết hoa & `strip()`), `Tên thuốc` (`str`), `Hạn dùng` (`str`, `YYYY-MM-DD`) | Thêm `[mã, tên, hạn]` vào cuối `lots`, in `Đã nhập lô <MÃ>` | **Bẫy 1 (ngày sai):** `2027-1-10`, `10/01/2027`, tháng `00`/`13`, ngày `32`, năm `2019`, chữ, rỗng -> `Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ`; **Bẫy 2 (trùng/rỗng):** `l02` trùng `L02` -> `Lỗi: Mã lô đã có: <MÃ>`; mã trống -> `Lỗi: Mã lô không được để trống`; tên trống -> `Lỗi: Tên thuốc không được để trống` (lỗi không đổi kho) |
| `3. Xuất lô hết hạn trước` | Không cần nhập thêm | Xóa và trả lô có `(hạn, mã)` nhỏ nhất, in `Xuất lô <MÃ> (<Tên thuốc>, hạn <YYYY-MM-DD>)` | **Bẫy 3:** cùng hạn thì xuất mã nhỏ hơn trước; **Bẫy 4:** kho trống -> `Lỗi: Kho trống` |
| `4. Lô đã hết hạn tính đến ngày` | Ngày kiểm tra (`str`, `YYYY-MM-DD`) | In các lô có `hạn < today` theo thứ tự hạn tăng dần (`show_lots`) | **Bẫy 1:** ngày sai -> `Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ`; **Bẫy 4 (ranh giới):** lô có `hạn == today` chưa tính là hết hạn; không có lô hết hạn -> `Không có lô hết hạn` |

## 2. Luồng chương trình

```text
KHỞI TẠO lots = make_lots()   # 4 lô L01..L04 theo thứ tự nhập kho

LẶP VÔ HẠN:
    HIỂN THỊ show_menu()
    ĐỌC choice = input().strip()   # EOFError -> THOÁT

    THỬ:
        - "1": ordered = sort_by_expiry(lots)
               Nếu có lô -> show_lots(ordered); ngược lại -> IN "Kho trống"
        - "2": ĐỌC code, drug, date_text -> lot_code = add_lot(lots, code, drug, date_text)
               IN f"Đã nhập lô {lot_code}"
        - "3": lot = next_to_sell(lots)
               IN f"Xuất lô {lot[0]} ({lot[1]}, hạn {lot[2]})"
        - "4": ĐỌC today_text -> rows = expired(lots, today_text)
               Nếu có lô -> show_lots(rows); ngược lại -> IN "Không có lô hết hạn"
        - "5": IN f"Còn {len(lots)} lô trong kho. Tạm biệt!" rồi THOÁT
        - Khác: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    NẾU ValueError err:
        IN f"Lỗi: {err}"
```

## 3. So sánh ngày dạng chuỗi

- **Vì sao `YYYY-MM-DD` so sánh như chuỗi (lexicographical) luôn đúng thứ tự thời gian?**
  - Các thành phần được đặt theo đúng trọng số **giảm dần từ trái sang phải**: **Năm (4 chữ số) -> Tháng (2 chữ số có `0` đệm) -> Ngày (2 chữ số có `0` đệm)**. Khi so hai chuỗi cùng độ dài 10 ký tự từ trái sang phải, ký tự đầu tiên khác nhau luôn rơi vào hàng có đơn vị thời gian lớn nhất (năm trước, rồi tới tháng, rồi tới ngày), nên thứ tự từ điển trùng khớp 100% với thứ tự thời gian.
- **Vì sao `DD/MM/YYYY` bị sai khi so như chuỗi?**
  - Vì đặt **Ngày** lên trước **Tháng** và **Năm**, dẫn tới so sánh ngày trước rồi mới xét năm/tháng.
  - **Ví dụ:** giữa `"01/12/2026"` (ngày 01 tháng 12 năm 2026) và `"15/03/2026"` (ngày 15 tháng 03 năm 2026), thực tế `15/03/2026` hết hạn trước gần 9 tháng; nhưng so theo chuỗi thấy `'0' < '1'` ở ký tự đầu nên `"01/12/2026" < "15/03/2026"` — chọn nhầm lô còn hạn lâu ra bán trước! Trong khi ở chuẩn `YYYY-MM-DD`: `"2026-03-15" < "2026-12-01"`, hoàn toàn chính xác.

## 4. Insertion sort: giải thuật, lưu đồ, số phép so sánh

### Giải thuật `sort_by_expiry(lots)` từng bước
1. Tạo bản sao độc lập `copied = [lot[:] for lot in lots]` để không làm thay đổi danh sách nhập kho ban đầu.
2. Duyệt `i` từ `1` đến `len(copied) - 1`:
   - Giữ `current_lot = copied[i]` và khóa so sánh `current_key = (current_lot[2], current_lot[0])` (`(hạn dùng, mã lô)`).
   - Đặt `j = i - 1`.
   - Trong khi `j >= 0` và `(copied[j][2], copied[j][0]) > current_key`: dịch `copied[j + 1] = copied[j]` và giảm `j -= 1`.
   - Chèn `copied[j + 1] = current_lot`.
3. Trả về `copied`.

### Lưu đồ thuật toán Insertion sort

```mermaid
flowchart TD
    A["Bắt đầu: copy lots -> copied, i = 1"] --> B{"i < n?"}
    B -- Không --> Z["Trả về copied"]
    B -- Có --> C["Lưu current_lot = copied[i], j = i - 1"]
    C --> D{"j >= 0 và key(copied[j]) > key(current_lot)?"}
    D -- Có --> E["copied[j + 1] = copied[j]; j = j - 1"]
    E --> D
    D -- Không --> F["copied[j + 1] = current_lot; i = i + 1"]
    F --> B
```

### Số phép so sánh khóa theo 3 trường hợp ($n$ lô)

| Trường hợp | Số phép so sánh khóa | Giải thích |
|---|---|---|
| **Danh sách đã xếp** | **`n - 1`** ($O(n)$) | Mỗi lượt `i = 1..n-1` chỉ so sánh đúng `1` lần với `copied[i - 1]` rồi dừng vòng `while` ngay. |
| **Gần xếp xong (Bẫy 5: 3.000 lô theo hạn + 1 lô lệch ở cuối)** | **Cỡ `2n` (`~6.000` phép)** ($O(n)$) | `3.000` lô đầu (trong đoạn `i = 1..2999`) chỉ mất `1` phép so/lượt (`2.999` phép); riêng lô lệch cuối cùng (`2026-01-01`) so sánh lùi qua ~`3.000` lô để về vị trí đầu. Tổng chỉ khoảng `~6.000` phép so sánh nên xong trong vài mili-giây (`< 1s`). |
| **Danh sách xếp ngược** | **`n(n - 1) / 2`** ($O(n^2)$) | Ở mỗi lượt `i`, phần tử mới nhỏ hơn toàn bộ `i` phần tử đứng trước nên phải so sánh hết `1 + 2 + ... + (n - 1)` lần. |
