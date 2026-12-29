"""Chương trình menu dòng lệnh tra bưu gửi VNPost. Chạy: python main.py"""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    tracker = Tracker(make_codes())

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except EOFError:
            break

        if choice == "1":
            if not tracker.codes:
                print("Kho đang trống.")
            else:
                for idx, code in enumerate(tracker.codes):
                    print(f"{idx}. {code}")
        elif choice == "2":
            try:
                code, pos = tracker.add(input("Số hiệu: "))
                print(f"Đã nhận {code} ở vị trí {pos}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            try:
                code = tracker.deliver(input("Số hiệu: "))
                print(f"Đã phát {code}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            try:
                found, missing = tracker.batch(input("Các số hiệu: "))
                total = len(found) + len(missing)
                print(f"Có {len(found)}/{total} số hiệu trong kho")
                if missing:
                    print("Không có: " + ", ".join(missing))
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "5":
            print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
            for n, list_ms, set_ms, list_kb, set_kb in benchmark():
                print(f"{n} | {list_ms:.1f} | {set_ms:.1f} | {list_kb} | {set_kb}")
        elif choice == "6":
            print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
