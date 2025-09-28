# Hướng dẫn cài đặt Subtitle Manager với Selenium

## 📋 Yêu cầu hệ thống

- Python 3.7 trở lên
- Google Chrome browser
- Kết nối internet (để tải ChromeDriver)

## 🚀 Cài đặt

### 1. Cài đặt thư viện Python

```bash
pip install -r requirements.txt
```

Hoặc cài đặt thủ công:

```bash
pip install selenium>=4.15.0
pip install webdriver-manager>=4.0.0
```

### 2. Cài đặt Google Chrome

- Tải và cài đặt Google Chrome từ: https://www.google.com/chrome/
- WebDriverManager sẽ tự động tải ChromeDriver phù hợp

## 🎯 Cách sử dụng

### 1. Chạy chương trình

```bash
python subtitle_manager.py
```

### 2. Sử dụng tính năng tự động hóa

1. **Chọn thư mục** chứa file subtitle
2. **Nhập URL** trang web cần tự động hóa vào ô "URL trang web"
3. **Nhấn "Test URL"** để kiểm tra kết nối
4. **Chọn file** subtitle cần xử lý
5. **Nhấn "Xử lý file đã chọn"** để:
   - Mở trang web
   - Tự động upload file
   - Thực hiện các action khác

## ⚙️ Tùy chỉnh tự động hóa

### Sửa đổi file `subtitle_manager.py`:

```python
def automate_actions(self, selected_files):
    """Thực hiện các action tự động hóa trên trang web"""
    try:
        # Đợi trang web load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Tùy chỉnh các action theo trang web cụ thể:
        
        # 1. Tìm input file và upload
        upload_input = self.driver.find_element(By.XPATH, "//input[@type='file']")
        upload_input.send_keys(selected_files[0])
        
        # 2. Tìm và click nút submit
        submit_btn = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_btn.click()
        
        # 3. Thêm các action khác...
        
    except Exception as e:
        print(f"Lỗi: {str(e)}")
```

## 🔧 Các selector phổ biến

### Tìm element theo:
- **ID**: `By.ID, "element-id"`
- **Class**: `By.CLASS_NAME, "class-name"`
- **XPath**: `By.XPATH, "//div[@class='example']"`
- **CSS Selector**: `By.CSS_SELECTOR, ".example"`

### Ví dụ selector:
```python
# Tìm nút upload
upload_btn = driver.find_element(By.XPATH, "//input[@type='file']")

# Tìm nút submit
submit_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Submit')]")

# Tìm textbox
textbox = driver.find_element(By.ID, "username")
```

## 🐛 Xử lý lỗi thường gặp

### 1. Lỗi ChromeDriver
```
ChromeDriverManager().install() failed
```
**Giải pháp**: Kiểm tra kết nối internet và cài đặt Chrome

### 2. Lỗi element không tìm thấy
```
NoSuchElementException
```
**Giải pháp**: Kiểm tra lại selector và thêm wait time

### 3. Lỗi timeout
```
TimeoutException
```
**Giải pháp**: Tăng thời gian chờ hoặc kiểm tra kết nối

## 📝 Ghi chú

- Chương trình sẽ mở browser để thực hiện tự động hóa
- Có thể bỏ comment `--headless` để chạy ẩn browser
- Tùy chỉnh `automate_actions()` theo trang web cụ thể
- Luôn test URL trước khi xử lý file
