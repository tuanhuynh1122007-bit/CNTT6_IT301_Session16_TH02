"""Quản lý lô thuốc theo hạn dùng ở nhà thuốc Pharmacity: hết hạn trước, xuất trước."""


def make_lots():
    """Có sẵn. Dữ liệu mẫu: list các lô [mã lô, tên thuốc, hạn dùng YYYY-MM-DD] theo thứ tự nhập kho."""
    return [["L01", "Paracetamol 500mg", "2027-03-15"], ["L02", "Vitamin C", "2026-11-30"],
            ["L03", "Oresol", "2027-01-10"], ["L04", "Siro ho", "2026-08-05"]]


def check_date(text):
    """Ngày dạng YYYY-MM-DD, năm 2020-2040, tháng 01-12, ngày 01-31; trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    raw = text.strip() if isinstance(text, str) else ""
    if (
        len(raw) != 10
        or raw[4] != "-"
        or raw[7] != "-"
        or not (raw[:4].isascii() and raw[:4].isdigit())
        or not (raw[5:7].isascii() and raw[5:7].isdigit())
        or not (raw[8:].isascii() and raw[8:].isdigit())
    ):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")

    year = int(raw[:4])
    month = int(raw[5:7])
    day = int(raw[8:])
    if not (2020 <= year <= 2040 and 1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    return raw


def add_lot(lots, code, drug, date_text):
    """Nhập lô mới vào cuối; mã lô viết hoa, không trùng; trả mã lô."""
    lot_code = code.strip().upper() if isinstance(code, str) else ""
    if not lot_code:
        raise ValueError("Mã lô không được để trống")
    if any(lot[0] == lot_code for lot in lots):
        raise ValueError(f"Mã lô đã có: {lot_code}")

    drug_name = drug.strip() if isinstance(drug, str) else ""
    if not drug_name:
        raise ValueError("Tên thuốc không được để trống")

    expiry_date = check_date(date_text)
    lots.append([lot_code, drug_name, expiry_date])
    return lot_code


def sort_by_expiry(lots):
    """List MỚI các lô xếp hạn dùng tăng dần, cùng hạn thì theo mã lô; Insertion sort, không sửa lots."""
    copied = [lot[:] for lot in lots]
    for i in range(1, len(copied)):
        current_lot = copied[i]
        current_key = (current_lot[2], current_lot[0])
        j = i - 1
        # So sánh (hạn dùng, mã lô) để chèn đúng vào đoạn đã xếp bên trái
        while j >= 0 and (copied[j][2], copied[j][0]) > current_key:
            copied[j + 1] = copied[j]
            j -= 1
        copied[j + 1] = current_lot
    return copied


def next_to_sell(lots):
    """Lấy ra lô có hạn dùng sớm nhất (cùng hạn: mã nhỏ hơn) để bán trước; trả lô đó."""
    if not lots:
        raise ValueError("Kho trống")

    best_idx = 0
    for i in range(1, len(lots)):
        if (lots[i][2], lots[i][0]) < (lots[best_idx][2], lots[best_idx][0]):
            best_idx = i
    return lots.pop(best_idx)


def expired(lots, today_text):
    """Các lô có hạn dùng TRƯỚC ngày today, xếp theo hạn dùng."""
    today = check_date(today_text)
    expired_lots = [lot for lot in lots if lot[2] < today]
    return sort_by_expiry(expired_lots)
