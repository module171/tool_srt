import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import glob
import datetime

class SubtitleManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Quản lý File Subtitle - Phiên bản cuối")
        self.root.geometry("1000x600")
        
        # Biến lưu trữ
        self.current_folder = ""
        self.subtitle_files = []
        self.filtered_files = []
        self.file_vars = {}  # Lưu trữ trạng thái checkbox của từng file
        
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
        
        # Bảng hiển thị file
        self.setup_table(main_frame)
        
    def setup_table(self, parent):
        # Frame chứa bảng
        table_frame = ttk.Frame(parent)
        table_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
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
        
        # Frame chứa các nút điều khiển
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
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
        
    def select_folder(self):
        """Chọn thư mục chứa file subtitle"""
        folder = filedialog.askdirectory(title="Chọn thư mục chứa file subtitle")
        if folder:
            self.current_folder = folder
            self.folder_var.set(folder)
            self.scan_subtitle_files()
            
    def scan_subtitle_files(self):
        """Quét tìm file subtitle trong thư mục"""
        if not self.current_folder:
            return
            
        self.subtitle_files = []
        all_extensions = []
        
        # Lấy tất cả extension từ dictionary
        for ext_list in self.subtitle_extensions.values():
            all_extensions.extend(ext_list)
            
        print(f"Đang quét thư mục: {self.current_folder}")
        print(f"Các extension tìm kiếm: {all_extensions}")
        
        # Tìm tất cả file subtitle
        for ext in all_extensions:
            pattern = os.path.join(self.current_folder, ext)
            files = glob.glob(pattern, recursive=True)
            print(f"Tìm thấy {len(files)} file với pattern {pattern}")
            self.subtitle_files.extend(files)
            
        # Loại bỏ trùng lặp
        self.subtitle_files = list(set(self.subtitle_files))
        self.subtitle_files.sort()
        
        print(f"Tổng cộng tìm thấy {len(self.subtitle_files)} file subtitle")
        for i, file in enumerate(self.subtitle_files):
            print(f"  {i+1}. {os.path.basename(file)}")
        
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
                        
        print(f"Lọc theo '{filter_type}': {len(self.filtered_files)} file")
        self.update_table()
        
    def update_table(self):
        """Cập nhật bảng hiển thị"""
        # Xóa tất cả items cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.file_vars = {}
        
        print(f"Đang hiển thị {len(self.filtered_files)} file")
        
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
                modified_str = datetime.datetime.fromtimestamp(modified_time).strftime("%d/%m/%Y %H:%M")
                
                # Trạng thái file
                status = "Tốt" if os.path.exists(file_path) else "Lỗi"
                
                # Tạo checkbox variable
                var = tk.BooleanVar()
                self.file_vars[file_path] = var
                
                # Thêm item vào tree với checkbox
                item = self.tree.insert("", "end", values=("☐", filename, status, size_str, modified_str))
                
                # Tạo checkbox và đặt vào cột đầu tiên
                cb = ttk.Checkbutton(self.tree, variable=var, text="")
                self.tree.window_create(item, window=cb, column="select")
                
                print(f"Đã thêm file {i+1}: {filename}")
                
            except Exception as e:
                print(f"Lỗi khi thêm file {file_path}: {e}")
                continue
                
    def toggle_check_all(self):
        """Chọn/bỏ chọn tất cả file"""
        check_all = self.check_all_var.get()
        for var in self.file_vars.values():
            var.set(check_all)
            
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
        
    def process_selected_files(self):
        """Xử lý các file đã được chọn"""
        selected_files = []
        for file_path, var in self.file_vars.items():
            if var.get():
                selected_files.append(file_path)
                
        if not selected_files:
            messagebox.showinfo("Thông báo", "Không có file nào được chọn!")
            return
            
        # Hiển thị danh sách file đã chọn
        file_list = "\n".join([os.path.basename(f) for f in selected_files])
        messagebox.showinfo("File đã chọn", f"Đã chọn {len(selected_files)} file:\n\n{file_list}")

def main():
    root = tk.Tk()
    app = SubtitleManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()
