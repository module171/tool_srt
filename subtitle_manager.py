import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import glob
from pathlib import Path
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait,Select
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

class SubtitleManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Quản lý File Subtitle")
        self.root.geometry("1000x600")
        
        # Biến lưu trữ
        self.current_folder = ""
        self.subtitle_files = []
        self.filtered_files = []
        self.file_vars = {}  # Lưu trữ trạng thái checkbox của từng file
        self.web_url = ""  # URL trang web để tự động hóa
        self.driver = None  # WebDriver instance
        
        # Các loại file subtitle phổ biến
        self.subtitle_extensions = {
            "Tất cả": ["*.srt", "*.sub", "*.ass", "*.ssa", "*.vtt", "*.ttml", "*.dfxp"],
            "SRT": ["*.srt"],
            "SUB": ["*.sub"],
            "ASS/SSA": ["*.ass", "*.ssa"],
            "VTT": ["*.vtt"],
            "TTML": ["*.ttml", "*.dfxp"]
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame chính
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Cấu hình grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Chọn thư mục
        ttk.Label(main_frame, text="Thư mục chứa subtitle:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        folder_frame = ttk.Frame(main_frame)
        folder_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 5))
        folder_frame.columnconfigure(0, weight=1)
        
        self.folder_var = tk.StringVar()
        self.folder_entry = ttk.Entry(folder_frame, textvariable=self.folder_var, state="readonly")
        self.folder_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(folder_frame, text="Chọn thư mục", command=self.select_folder).grid(row=0, column=1)
        
        # Dropdown lọc file
        filter_frame = ttk.Frame(main_frame)
        filter_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(filter_frame, text="Lọc theo loại file:").grid(row=0, column=0, padx=(0, 5))
        
        self.filter_var = tk.StringVar(value="Tất cả")
        self.filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, 
                                       values=list(self.subtitle_extensions.keys()),
                                       state="readonly", width=15)
        self.filter_combo.grid(row=0, column=1, padx=(0, 10))
        self.filter_combo.bind("<<ComboboxSelected>>", self.filter_files)
        
        # Nút refresh
        ttk.Button(filter_frame, text="Làm mới", command=self.refresh_files).grid(row=0, column=2)
        
        # Ô nhập URL trang web
        url_frame = ttk.Frame(main_frame)
        url_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        url_frame.columnconfigure(1, weight=1)
        
        ttk.Label(url_frame, text="URL trang web:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        self.url_var = tk.StringVar(value="https://translatesubtitles.co/index.php")
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, width=50)
        self.url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(url_frame, text="Test URL", command=self.test_url).grid(row=0, column=2)
        
        # Frame chọn thư mục download
        download_frame = ttk.Frame(main_frame)
        download_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        download_frame.columnconfigure(1, weight=1)
        
        ttk.Label(download_frame, text="Thư mục download:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        self.download_folder_var = tk.StringVar()
        self.download_folder_entry = ttk.Entry(download_frame, textvariable=self.download_folder_var, state="readonly", width=50)
        self.download_folder_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(download_frame, text="Chọn thư mục", command=self.select_download_folder).grid(row=0, column=2)
        
        # Bảng hiển thị file
        self.setup_table(main_frame)
        
    def setup_table(self, parent):
        # Frame chứa bảng
        table_frame = ttk.Frame(parent)
        table_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Tạo Treeview
        columns = ("select", "filename", "status", "size", "modified")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Cấu hình cột
        self.tree.heading("select", text="Chọn")
        self.tree.heading("filename", text="Tên file")
        self.tree.heading("status", text="Trạng thái")
        self.tree.heading("size", text="Kích thước")
        self.tree.heading("modified", text="Ngày sửa")
        
        self.tree.column("select", width=60, anchor="center")
        self.tree.column("filename", width=300, anchor="w")
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("size", width=100, anchor="e")
        self.tree.column("modified", width=150, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Bind click event để toggle checkbox
        self.tree.bind("<Button-1>", self.on_item_click)
        
        # Frame chứa các nút điều khiển
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        # Nút check all
        self.check_all_var = tk.BooleanVar()
        self.check_all_cb = ttk.Checkbutton(control_frame, text="Chọn tất cả", 
                                          variable=self.check_all_var,
                                          command=self.toggle_check_all)
        self.check_all_cb.grid(row=0, column=0, padx=(0, 20))
        
        # Nút thống kê
        ttk.Button(control_frame, text="Thống kê", command=self.show_statistics).grid(row=0, column=1, padx=(0, 10))
        
        # Nút xử lý file đã chọn
        ttk.Button(control_frame, text="Xử lý file đã chọn", command=self.process_selected_files).grid(row=0, column=2)
        
        # Nút đóng trình duyệt
        ttk.Button(control_frame, text="Đóng trình duyệt", command=self.close_browser_safely).grid(row=0, column=3, padx=(10, 0))
        
        # Label hiển thị trạng thái tổng thể
        self.status_label = ttk.Label(control_frame, text="Sẵn sàng", foreground="green")
        self.status_label.grid(row=1, column=0, columnspan=4, pady=(5, 0))
        
    def select_folder(self):
        """Chọn thư mục chứa file subtitle"""
        folder = filedialog.askdirectory(title="Chọn thư mục chứa file subtitle")
        if folder:
            self.current_folder = folder
            self.folder_var.set(folder)
            # Tự động set thư mục download mặc định
            if not self.download_folder_var.get():
                self.download_folder_var.set(folder)
            self.scan_subtitle_files()
    
    def select_download_folder(self):
        """Chọn thư mục lưu file download"""
        folder = filedialog.askdirectory(title="Chọn thư mục lưu file download")
        if folder:
            self.download_folder_var.set(folder)
            
    def scan_subtitle_files(self):
        """Quét tìm file subtitle trong thư mục"""
        if not self.current_folder:
            return
            
        self.subtitle_files = []
        all_extensions = []
        
        # Lấy tất cả extension từ dictionary
        for ext_list in self.subtitle_extensions.values():
            all_extensions.extend(ext_list)
            
        print(f"Đang quét thư mục: {self.current_folder}")  # Debug
        print(f"Các extension tìm kiếm: {all_extensions}")  # Debug
        
        # Tìm tất cả file subtitle
        for ext in all_extensions:
            pattern = os.path.join(self.current_folder, ext)
            files = glob.glob(pattern, recursive=True)
            print(f"Tìm thấy {len(files)} file với pattern {pattern}")  # Debug
            self.subtitle_files.extend(files)
            
        # Loại bỏ trùng lặp
        self.subtitle_files = list(set(self.subtitle_files))
        self.subtitle_files.sort()
        
        print(f"Tổng cộng tìm thấy {len(self.subtitle_files)} file subtitle")  # Debug
        for i, file in enumerate(self.subtitle_files):
            print(f"  {i+1}. {os.path.basename(file)}")  # Debug
        
        # Lọc file theo dropdown
        self.filter_files()
        
    def filter_files(self, event=None):
        """Lọc file theo loại được chọn"""
        filter_type = self.filter_var.get()
        extensions = self.subtitle_extensions.get(filter_type, [])
        
        if filter_type == "Tất cả":
            self.filtered_files = self.subtitle_files.copy()
        else:
            self.filtered_files = []
            for file_path in self.subtitle_files:
                file_ext = os.path.splitext(file_path)[1].lower()
                for ext in extensions:
                    if file_ext == ext.replace("*", ""):
                        self.filtered_files.append(file_path)
                        break
                        
        self.update_table()
        
    def update_table(self):
        """Cập nhật bảng hiển thị"""
        # Xóa tất cả items cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.file_vars = {}
        
        print(f"Đang hiển thị {len(self.filtered_files)} file")  # Debug
        
        for i, file_path in enumerate(self.filtered_files):
            try:
                # Lấy thông tin file
                filename = os.path.basename(file_path)
                file_size = os.path.getsize(file_path)
                modified_time = os.path.getmtime(file_path)
                
                # Định dạng kích thước
                if file_size < 1024:
                    size_str = f"{file_size} B"
                elif file_size < 1024 * 1024:
                    size_str = f"{file_size / 1024:.1f} KB"
                else:
                    size_str = f"{file_size / (1024 * 1024):.1f} MB"
                    
                # Định dạng thời gian
                import datetime
                modified_str = datetime.datetime.fromtimestamp(modified_time).strftime("%d/%m/%Y %H:%M")
                
                # Trạng thái file
                status = "Tốt" if os.path.exists(file_path) else "Lỗi"
                
                # Tạo checkbox variable
                var = tk.BooleanVar()
                self.file_vars[file_path] = var
                
                # Thêm item vào tree với checkbox đơn giản
                item = self.tree.insert("", "end", values=("☐", filename, status, size_str, modified_str))
                
                # Lưu trữ item ID để có thể cập nhật checkbox sau
                self.tree.set(item, "select", "☐")
                
                print(f"Đã thêm file {i+1}: {filename}")  # Debug
                
            except Exception as e:
                print(f"Lỗi khi thêm file {file_path}: {e}")  # Debug
                continue
                
    def on_item_click(self, event):
        """Xử lý khi click vào item trong tree"""
        # Lấy item được click
        item = self.tree.identify_row(event.y)
        if not item:
            return
            
        # Lấy region được click (cột nào)
        region = self.tree.identify_region(event.x, event.y)
        
        # Chỉ xử lý khi click vào cột đầu tiên (checkbox) hoặc toàn bộ row
        if region == "cell" or region == "tree":
            column = self.tree.identify_column(event.x)
            if column == "#1":  # Cột checkbox
                self.toggle_item_checkbox(item)
                
    def toggle_item_checkbox(self, item):
        """Toggle checkbox của một item cụ thể"""
        # Lấy thông tin item
        values = self.tree.item(item, "values")
        if not values:
            return
            
        filename = values[1]  # Tên file ở cột thứ 2
        
        # Tìm file path tương ứng
        file_path = None
        for path in self.file_vars.keys():
            if os.path.basename(path) == filename:
                file_path = path
                break
                
        if file_path and file_path in self.file_vars:
            var = self.file_vars[file_path]
            # Toggle trạng thái
            var.set(not var.get())
            
            # Cập nhật hiển thị
            if var.get():
                self.tree.set(item, "select", "☑")
            else:
                self.tree.set(item, "select", "☐")
            
    def toggle_check_all(self):
        """Chọn/bỏ chọn tất cả file"""
        check_all = self.check_all_var.get()
        for var in self.file_vars.values():
            var.set(check_all)
        
        # Cập nhật hiển thị checkbox trong bảng
        for item in self.tree.get_children():
            if check_all:
                self.tree.set(item, "select", "☑")
            else:
                self.tree.set(item, "select", "☐")
            
    def refresh_files(self):
        """Làm mới danh sách file"""
        if self.current_folder:
            self.scan_subtitle_files()
        else:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn thư mục trước!")
            
    def show_statistics(self):
        """Hiển thị thống kê file"""
        total_files = len(self.filtered_files)
        selected_files = sum(1 for var in self.file_vars.values() if var.get())
        
        stats = f"""Thống kê:
Tổng số file: {total_files}
File đã chọn: {selected_files}
File chưa chọn: {total_files - selected_files}"""
        
        messagebox.showinfo("Thống kê", stats)
        
    def test_url(self):
        """Test URL trang web"""
        url = self.url_var.get().strip()
        if not url:
            # Sử dụng URL mặc định cho dịch subtitle
            url = "https://translatesubtitles.co/index.php"
            self.url_var.set(url)
            
        try:
            # Khởi tạo WebDriver
            self.init_webdriver()
            if self.driver:
                self.driver.get(url)
                messagebox.showinfo("Thành công", f"Đã mở trang web: {url}")
                self.driver.quit()
                self.driver = None
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở trang web: {str(e)}")
            if self.driver:
                self.driver.quit()
                self.driver = None
                
    def init_webdriver(self):
        """Khởi tạo WebDriver với cấu hình download"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            # chrome_options.add_argument("--headless")  # Bỏ comment để chạy ẩn
            
            # Cấu hình thư mục download
            download_folder = self.download_folder_var.get().strip()
            if not download_folder:
                # Sử dụng thư mục hiện tại nếu không chọn
                download_folder = self.current_folder if self.current_folder else os.getcwd()
            
            # Tạo thư mục download nếu chưa tồn tại
            os.makedirs(download_folder, exist_ok=True)
            
            # Cấu hình Chrome preferences cho download
            prefs = {
                "download.default_directory": download_folder,
                "download.prompt_for_download": False,
                "download.directory_upgrade": True,
                "safebrowsing.enabled": True,
                "safebrowsing.disable_download_protection": True,
                "profile.default_content_settings.popups": 0,
                "profile.default_content_setting_values.notifications": 2,
                "profile.managed_default_content_settings.images": 1,
                "profile.content_settings.exceptions.automatic_downloads.*.setting": 1,
                "profile.default_content_setting_values.automatic_downloads": 1,
                "download.extensions_to_open": "",
                "download.open_pdf_in_system_reader": False
            }
            chrome_options.add_experimental_option("prefs", prefs)
            
            # Thêm các argument để tắt dialog download
            chrome_options.add_argument("--disable-popup-blocking")
            chrome_options.add_argument("--disable-notifications")
            chrome_options.add_argument("--disable-download-notification")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-images")
            chrome_options.add_argument("--disable-javascript")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--no-first-run")
            chrome_options.add_argument("--no-default-browser-check")
            chrome_options.add_argument("--disable-default-apps")
            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-features=TranslateUI")
            chrome_options.add_argument("--disable-ipc-flooding-protection")
            
            # Cấu hình download behavior
            chrome_options.add_experimental_option("useAutomationExtension", False)
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            print(f"Đã cấu hình download vào thư mục: {download_folder}")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            return True
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể khởi tạo WebDriver: {str(e)}")
            return False
            
    def process_selected_files(self):
        """Xử lý các file đã được chọn"""
        selected_files = []
        for file_path, var in self.file_vars.items():
            if var.get():
                selected_files.append(file_path)
                
        if not selected_files:
            messagebox.showinfo("Thông báo", "Không có file nào được chọn!")
            return
            
        # Lấy URL từ ô nhập
        url = self.url_var.get().strip()
        if not url:
            # Sử dụng URL mặc định cho dịch subtitle
            url = "https://translatesubtitles.co/index.php"
            self.url_var.set(url)
            
        # Kiểm tra thư mục download
        download_folder = self.check_download_folder()
        if not download_folder:
            messagebox.showerror("Lỗi", "Không thể tạo thư mục download!")
            return
        
        # Hiển thị thông tin thư mục download
        messagebox.showinfo("Thông tin", f"File sẽ được download vào: {download_folder}")
        
        # Mở trang web và thực hiện tự động hóa
        try:
            self.init_webdriver()
            if self.driver:
                self.driver.get(url)
                
                # Thực hiện các action tự động hóa
                self.automate_actions(selected_files)
                
                messagebox.showinfo("Thành công", f"Đã xử lý {len(selected_files)} file!\nFile download tại: {download_folder}")
                
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi xử lý: {str(e)}")
        finally:
            if self.driver:
                # Không đóng browser ngay, để người dùng có thể xem kết quả
                pass
                
    def update_file_status(self, file_path, status):
        """Cập nhật trạng thái file trên bảng"""
        try:
            filename = os.path.basename(file_path)
            for item in self.tree.get_children():
                values = self.tree.item(item, "values")
                if values and values[1] == filename:  # Cột filename
                    self.tree.set(item, "status", status)
                    self.root.update()  # Cập nhật giao diện
                    break
        except Exception as e:
            print(f"Lỗi khi cập nhật trạng thái: {str(e)}")
    
    def update_overall_status(self, status):
        """Cập nhật trạng thái tổng thể"""
        try:
            if hasattr(self, 'status_label'):
                self.status_label.config(text=status)
                if "Lỗi" in status or "Thất bại" in status:
                    self.status_label.config(foreground="red")
                elif "Hoàn thành" in status or "Thành công" in status:
                    self.status_label.config(foreground="green")
                else:
                    self.status_label.config(foreground="blue")
                self.root.update()
            print(f"Trạng thái tổng thể: {status}")
        except Exception as e:
            print(f"Lỗi khi cập nhật trạng thái tổng thể: {str(e)}")
    
    def close_browser_safely(self):
        """Đóng trình duyệt một cách an toàn"""
        try:
            if self.driver:
                print("Đang đóng trình duyệt...")
                self.driver.quit()
                self.driver = None
                print("Đã đóng trình duyệt thành công")
                return True
            return False
        except Exception as e:
            print(f"Lỗi khi đóng trình duyệt: {str(e)}")
            return False
    
    def get_download_folder(self):
        """Lấy thư mục download hiện tại"""
        download_folder = self.download_folder_var.get().strip()
        if not download_folder:
            # Sử dụng thư mục hiện tại nếu không chọn
            download_folder = self.current_folder if self.current_folder else os.getcwd()
        return download_folder
    
    def check_download_folder(self):
        """Kiểm tra và tạo thư mục download"""
        try:
            download_folder = self.get_download_folder()
            os.makedirs(download_folder, exist_ok=True)
            print(f"Thư mục download: {download_folder}")
            return download_folder
        except Exception as e:
            print(f"Lỗi khi tạo thư mục download: {str(e)}")
            return None
    
    def handle_download_with_js(self, download_url):
        """Xử lý download bằng JavaScript để tránh dialog"""
        try:
            # Sử dụng JavaScript để download trực tiếp
            js_code = f"""
            var link = document.createElement('a');
            link.href = '{download_url}';
            link.download = '';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            """
            self.driver.execute_script(js_code)
            print(f"Đã thực hiện download bằng JavaScript: {download_url}")
            return True
        except Exception as e:
            print(f"Lỗi khi download bằng JavaScript: {str(e)}")
            return False
    
    def wait_for_download_complete(self, timeout=30):
        """Chờ download hoàn thành"""
        try:
            download_folder = self.get_download_folder()
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                # Kiểm tra file .crdownload (Chrome download temp file)
                temp_files = [f for f in os.listdir(download_folder) if f.endswith('.crdownload')]
                if not temp_files:
                    # Không có file temp, có thể đã download xong
                    time.sleep(1)
                    continue
                else:
                    # Còn file temp, đang download
                    time.sleep(2)
                    continue
            
            print("Download có thể đã hoàn thành")
            return True
        except Exception as e:
            print(f"Lỗi khi chờ download: {str(e)}")
            return False
    
    def check_downloaded_files(self):
        """Kiểm tra file đã download"""
        try:
            download_folder = self.get_download_folder()
            if not os.path.exists(download_folder):
                return []
            
            # Lấy danh sách file mới download (trong 5 phút gần đây)
            current_time = time.time()
            downloaded_files = []
            
            for filename in os.listdir(download_folder):
                file_path = os.path.join(download_folder, filename)
                if os.path.isfile(file_path):
                    # Kiểm tra file được tạo trong 5 phút gần đây
                    file_time = os.path.getctime(file_path)
                    if current_time - file_time < 300:  # 5 phút
                        downloaded_files.append(filename)
            
            return downloaded_files
        except Exception as e:
            print(f"Lỗi khi kiểm tra file download: {str(e)}")
            return []
    
    def automate_actions(self, selected_files):
        """Thực hiện các action tự động hóa trên trang web dựa trên logic automation_subtitle.py"""
        try:
            # Cập nhật trạng thái bắt đầu
            self.update_overall_status(f"Bắt đầu xử lý {len(selected_files)} file...")
            
            # Lặp qua từng file đã chọn
            for idx, file_path in enumerate(selected_files):
                filename = os.path.basename(file_path)
                print(f"Đang xử lý file {idx + 1}/{len(selected_files)}: {filename}")
                
                # Cập nhật trạng thái "Đang xử lý"
                self.update_file_status(file_path, "Đang xử lý")
                
                try:
                    # 1. Truy cập trang web dịch subtitle
                    url = self.url_var.get().strip()
                    self.driver.get(url)
                    
                    # Đợi trang web load
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "body"))
                    )
                    print("Trang web đã load")
                    
                    # 2. Upload file subtitle
                    input_file = self.driver.find_element(By.CSS_SELECTOR, "input[type='file']")
                    input_file.send_keys(file_path)
                    print(f"Đã upload file: {filename}")
                    
                    # Cập nhật trạng thái "Đã upload"
                    self.update_file_status(file_path, "Đã upload")
                    
                    # 3. Chọn ngôn ngữ dịch (tiếng Việt)
                    select_elem = WebDriverWait(self.driver, 20).until(
                        EC.visibility_of_element_located((By.CLASS_NAME, "goog-te-combo"))
                    )
                    select = Select(select_elem)
                    
                    found = False
                    for option in select.options:
                        if "Việt" in option.text:
                            select.select_by_visible_text(option.text)
                            print(f"Đã chọn ngôn ngữ: {option.text}")
                            self.update_file_status(file_path, f"Đã chọn ngôn ngữ: {option.text}")
                            found = True
                            break
                    
                    if not found:
                        print("Lỗi: Không tìm thấy ngôn ngữ Việt")
                        self.update_file_status(file_path, "Lỗi: Không tìm thấy ngôn ngữ Việt")
                        continue
                    
                    time.sleep(1)
                    
                    # 4. Nhấn nút Translate
                    buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    clicked = False
                    for btn in buttons:
                        if "1. Translate" in btn.text:
                            btn.click()
                            print("Đã nhấn Translate")
                            self.update_file_status(file_path, "Đã nhấn Translate")
                            clicked = True
                            break
                    
                    if not clicked:
                        print("Lỗi: Không tìm thấy nút Translate")
                        self.update_file_status(file_path, "Lỗi: Không tìm thấy nút Translate")
                        continue
                    
                    # 5. Chờ kết quả dịch và nhấn Download
                    try:
                        # Chờ thông báo thành công
                        WebDriverWait(self.driver, 30).until(
                            EC.visibility_of_element_located((By.CSS_SELECTOR, "h4.skiptranslate.success-msg"))
                        )
                        print("Đã dịch thành công")
                        self.update_file_status(file_path, "Đã dịch thành công")
                        
                        # Tìm và nhấn nút Download
                        buttons = self.driver.find_elements(By.TAG_NAME, "button")
                        download_clicked = False
                        download_url = None
                        
                        for btn in buttons:
                            if "2. Download" in btn.text:
                                # Lấy URL download trước khi click
                                try:
                                    download_url = btn.get_attribute("href") or btn.get_attribute("onclick")
                                except:
                                    pass
                                
                                btn.click()
                                print("Đã nhấn Download")
                                self.update_file_status(file_path, "Đã nhấn Download")
                                download_clicked = True
                                break
                        
                        if not download_clicked:
                            print("Lỗi: Không tìm thấy nút Download")
                            self.update_file_status(file_path, "Lỗi: Không tìm thấy nút Download")
                            continue
                        
                        # Chờ download hoàn thành
                        self.update_file_status(file_path, "Đang chờ download...")
                        time.sleep(3)  # Chờ trang xử lý
                        
                        # Thử download bằng JavaScript nếu có URL
                        if download_url:
                            self.handle_download_with_js(download_url)
                        
                        # Chờ download hoàn thành
                        self.wait_for_download_complete(timeout=30)
                        
                        print(f"Đã hoàn thành xử lý file: {filename}")
                        self.update_file_status(file_path, "Đã hoàn thành")
                        
                    except Exception as e:
                        print(f"Lỗi khi chờ kết quả dịch: {str(e)}")
                        self.update_file_status(file_path, f"Lỗi: Không thấy thông báo thành công")
                        
                except Exception as e:
                    print(f"Lỗi khi xử lý file {filename}: {str(e)}")
                    self.update_file_status(file_path, f"Lỗi: {str(e)}")
                
                # Delay giữa các file
                time.sleep(1)
                
            print("Đã hoàn thành xử lý tất cả file!")
            
            # Cập nhật trạng thái tổng thể
            self.update_overall_status("Đã hoàn thành tất cả file")
            
            # Đóng trình duyệt sau khi hoàn thành
            self.close_browser_safely()
            
            # Hiển thị thông báo hoàn thành
            messagebox.showinfo("Hoàn thành", "Đã xử lý xong tất cả file và đóng trình duyệt!")
            
        except Exception as e:
            print(f"Lỗi trong quá trình tự động hóa: {str(e)}")
            
            # Đóng trình duyệt khi có lỗi
            self.close_browser_safely()
            
            # Cập nhật trạng thái lỗi
            self.update_overall_status(f"Lỗi: {str(e)}")

def main():
    root = tk.Tk()
    app = SubtitleManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()
