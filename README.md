# Quản lý File Subtitle

Chương trình Python với giao diện đồ họa để quản lý và xử lý file subtitle.

## Tính năng

- **Chọn thư mục**: Duyệt và chọn thư mục chứa file subtitle
- **Lọc file**: Dropdown để lọc theo các loại file subtitle (SRT, SUB, ASS/SSA, VTT, TTML)
- **Hiển thị bảng**: Bảng hiển thị danh sách file với thông tin chi tiết
- **Checkbox**: Chọn từng file riêng lẻ hoặc chọn tất cả
- **Thông tin file**: Hiển thị tên file, trạng thái, kích thước, ngày sửa đổi
- **Thống kê**: Xem thống kê số lượng file đã chọn

## Cách sử dụng

1. Chạy chương trình:
```bash
python subtitle_manager.py
```

2. Nhấn "Chọn thư mục" để chọn thư mục chứa file subtitle

3. Sử dụng dropdown để lọc theo loại file (mặc định: "Tất cả")

4. Sử dụng checkbox để chọn file cần xử lý

5. Nhấn "Chọn tất cả" để chọn/bỏ chọn tất cả file

6. Nhấn "Thống kê" để xem thống kê file

7. Nhấn "Xử lý file đã chọn" để xem danh sách file đã chọn

## Các loại file subtitle được hỗ trợ

- **SRT**: SubRip Subtitle (.srt)
- **SUB**: MicroDVD Subtitle (.sub)
- **ASS/SSA**: Advanced SubStation Alpha (.ass, .ssa)
- **VTT**: WebVTT (.vtt)
- **TTML**: Timed Text Markup Language (.ttml, .dfxp)

## Yêu cầu hệ thống

- Python 3.6 trở lên
- Thư viện tkinter (có sẵn trong Python)
- Hệ điều hành: Windows, macOS, Linux
