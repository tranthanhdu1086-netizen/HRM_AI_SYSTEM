import sys
import io

# Bắt buộc dùng UTF-8 để tránh lỗi khi in Tiếng Việt trên Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from PyQt5.QtWidgets import QApplication

# Import các module đã viết
from database.db_connect import DatabaseConnect
from gui.login_ui import LoginUI

def main():
    print("Đang khởi động hệ thống HRM AI...")
    
    # 1. Khởi tạo và kết nối Database (tạo file hrm_system.db nếu chưa có)
    db = DatabaseConnect()
    db.create_tables()

    # 2. Khởi chạy ứng dụng Desktop (PyQt5)
    app = QApplication(sys.argv)
    
    # 3. Mở màn hình đăng nhập
    login_window = LoginUI()
    login_window.show()
    
    # Chạy vòng lặp sự kiện của ứng dụng
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()