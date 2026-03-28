from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QPushButton, QLabel, QStackedWidget, QScrollArea,
                             QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt

# Import các trang
from gui.employee_ui import EmployeeUI
from gui.face_register_ui import FaceRegisterUI
from gui.attendance_ui import AttendanceUI
from gui.attendance_history_ui import AttendanceHistoryUI
from gui.report_ui import ReportUI
from gui.account_ui import AccountUI
from gui.system_log_ui import SystemLogUI
from gui.department_ui import DepartmentUI
from gui.position_ui import PositionUI
from gui.shift_ui import ShiftUI
from gui.contract_ui import ContractUI
from gui.salary_ui import SalaryUI
from gui.personal_info_ui import PersonalInfoUI
from gui.manager_ui import ManagerUI
from gui.system_config_ui import SystemConfigUI
from gui.webcam_test_ui import WebcamTestUI

from database.db_connect import DatabaseConnect
from database.system_log_model import SystemLogModel

class DashboardUI(QMainWindow):
    def __init__(self, role="Employee", current_user="admin"):
        super().__init__()
        self.role = role
        self.current_user = current_user
        self.log_model = SystemLogModel()
        self.setWindowTitle(f"Hệ Thống Quản Lý Nhân Sự AI - ERP (Quyền: {self.role})")
        self.resize(1200, 750)
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ==========================================
        # 1. MENU BÊN TRÁI (DÙNG QSCROLLAREA THAY VÌ QTOOLBOX)
        # ==========================================
        menu_container = QWidget()
        menu_container.setFixedWidth(270)
        menu_container.setStyleSheet("background-color: #1a1a2e; color: white;")
        menu_layout = QVBoxLayout(menu_container)
        menu_layout.setContentsMargins(0, 0, 0, 0)
        menu_layout.setSpacing(0)

        # Logo
        logo = QLabel("HRM AI SYSTEM")
        logo.setStyleSheet("font-size: 20px; font-weight: bold; padding: 20px; color: #e94560; background-color: #0f3460;")
        logo.setAlignment(Qt.AlignCenter)
        menu_layout.addWidget(logo)

        user_info = QLabel(f"👤 {self.current_user.upper()} | {self.role}")
        user_info.setStyleSheet("font-size: 12px; padding: 10px; color: #a0a0b0; background-color: #0f3460; border-bottom: 2px solid #e94560;")
        user_info.setAlignment(Qt.AlignCenter)
        menu_layout.addWidget(user_info)

        # ScrollArea cho menu (Tránh bị ẩn tab như QToolBox)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; } QScrollBar:vertical { width: 5px; }")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 10, 0, 10)
        scroll_layout.setSpacing(2)

        # === KHỞI TẠO TẤT CẢ CÁC TRANG TRƯỚC ===
        self.init_pages()

        # --- MODULE ADMIN ---
        if self.role == "Admin":
            scroll_layout.addWidget(self.group_label("🔧 QUẢN TRỊ"))
            scroll_layout.addWidget(self.menu_btn("Tài khoản & Phân quyền", lambda: self.go(self.account_page)))
            scroll_layout.addWidget(self.menu_btn("Nhật ký hệ thống", lambda: self.go(self.log_page)))
            scroll_layout.addWidget(self.menu_btn("Backup Database", self.backup_db))
            scroll_layout.addWidget(self.menu_btn("Restore Database", self.restore_db))
            scroll_layout.addWidget(self.menu_btn("⚙️ Cấu hình Hệ thống", lambda: self.go(self.config_page)))

        # --- MODULE HR ---
        if self.role in ["Admin", "HR"]:
            scroll_layout.addWidget(self.group_label("👥 DIỄN ĐÀN NHÂN SỰ"))
            scroll_layout.addWidget(self.menu_btn("Danh sách Nhân viên", lambda: self.go(self.employee_page)))
            scroll_layout.addWidget(self.menu_btn("Thông tin cá nhân", lambda: self.go(self.personal_page)))
            scroll_layout.addWidget(self.menu_btn("Phòng ban", lambda: self.go(self.department_page)))
            scroll_layout.addWidget(self.menu_btn("Chức vụ", lambda: self.go(self.position_page)))
            scroll_layout.addWidget(self.menu_btn("Ca làm việc", lambda: self.go(self.shift_page)))
            scroll_layout.addWidget(self.menu_btn("Hợp đồng lao động", lambda: self.go(self.contract_page)))
            scroll_layout.addWidget(self.menu_btn("Quản lý Lương", lambda: self.go(self.salary_page)))

        # --- MODULE ĐIỂM DANH & AI ---
        if self.role in ["Admin", "HR"]:
            scroll_layout.addWidget(self.group_label("⏱️ ĐIỂM DANH & AI FACE"))
            scroll_layout.addWidget(self.menu_btn("Đăng ký & Huấn luyện", lambda: self.go(self.face_register_page)))
            scroll_layout.addWidget(self.menu_btn("Điểm danh Camera", lambda: self.go(self.attendance_page)))
            scroll_layout.addWidget(self.menu_btn("Điểm danh - Lịch sử", lambda: self.go(self.attendance_history_page)))
            scroll_layout.addWidget(self.menu_btn("Thống kê Điểm danh", lambda: self.go(self.report_page)))
        
        # --- MANAGER: QUẢN LÝ TỔNG HỢP ---
        if self.role == "Manager":
            scroll_layout.addWidget(self.group_label("📊 QUẢN LÝ"))
            scroll_layout.addWidget(self.menu_btn("Quản lý Tổng hợp", lambda: self.go(self.manager_page)))

        # --- MODULE HỆ THỐNG ---
        if self.role == "Admin":
            scroll_layout.addWidget(self.group_label("🖥️ HỆ THỐNG"))
            scroll_layout.addWidget(self.menu_btn("📷 Test Webcam", lambda: self.go(self.webcam_page)))
            scroll_layout.addWidget(self.menu_btn("📧 Gửi thông báo", lambda: self.go(self.config_page)))


        scroll.setWidget(scroll_content)
        menu_layout.addWidget(scroll)

        # Nút Đăng xuất
        btn_logout = QPushButton("🚪 Đăng xuất")
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #e94560; color: white; padding: 15px; 
                font-weight: bold; border: none; font-size: 14px;
            }
            QPushButton:hover { background-color: #c0392b; }
        """)
        btn_logout.clicked.connect(self.logout)
        menu_layout.addWidget(btn_logout)

        # ==========================================
        # 2. KHU VỰC NỘI DUNG
        # ==========================================
        self.content_area = QStackedWidget()
        self.content_area.setStyleSheet("background-color: #f0f2f5; color: #2c3e50;")
        self.add_pages_to_stack()

        main_layout.addWidget(menu_container)
        main_layout.addWidget(self.content_area)

    def group_label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #a0a0b0; font-weight: bold; font-size: 12px; padding: 15px 15px 5px 15px;")
        return lbl

    def menu_btn(self, text, func):
        btn = QPushButton(f"  {text}")
        btn.setStyleSheet("""
            QPushButton {
                text-align: left; padding: 12px 15px 12px 25px; border: none; 
                background-color: transparent; color: #e0e0e0; font-size: 13px;
            }
            QPushButton:hover { 
                background-color: #0f3460; color: #e94560; 
                border-left: 4px solid #e94560;
            }
        """)
        btn.clicked.connect(func)
        return btn

    def init_pages(self):
        # Trang chủ
        self.home_page = QWidget()
        home_layout = QVBoxLayout(self.home_page)
        welcome = QLabel(f"🏠 CHÀO MỪNG ĐẾN HỆ THỐNG ERP\n\n👤 {self.current_user.upper()}\n🔑 Quyền: {self.role}")
        welcome.setAlignment(Qt.AlignCenter)
        welcome.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        home_layout.addWidget(welcome)

        # Coming Soon
        self.coming_soon_page = QWidget()
        cs_layout = QVBoxLayout(self.coming_soon_page)
        cs = QLabel("🚀 Tính năng đang phát triển hoặc đã được gộp...")
        cs.setAlignment(Qt.AlignCenter)
        cs.setStyleSheet("font-size: 20px; font-weight: bold; color: #e67e22;")
        cs_layout.addWidget(cs)

        # Các trang thật
        self.employee_page = EmployeeUI()
        self.face_register_page = FaceRegisterUI()
        self.attendance_page = AttendanceUI(role=self.role)
        self.attendance_history_page = AttendanceHistoryUI(role=self.role)
        self.report_page = ReportUI()
        self.account_page = AccountUI(current_user=self.current_user)
        self.log_page = SystemLogUI()
        self.department_page = DepartmentUI()
        self.position_page = PositionUI()
        self.shift_page = ShiftUI()
        self.contract_page = ContractUI()
        self.salary_page = SalaryUI()
        self.personal_page = PersonalInfoUI()
        self.manager_page = ManagerUI()
        self.config_page = SystemConfigUI()
        self.webcam_page = WebcamTestUI()

    def add_pages_to_stack(self):
        pages = [self.home_page, self.coming_soon_page, self.employee_page,
                 self.face_register_page, self.attendance_page,
                 self.attendance_history_page, self.report_page,
                 self.account_page, self.log_page, self.department_page,
                 self.position_page, self.shift_page, self.contract_page,
                 self.salary_page, self.personal_page, self.manager_page,
                 self.config_page, self.webcam_page]
        for page in pages:
            self.content_area.addWidget(page)

    def go(self, page):
        self.content_area.setCurrentWidget(page)

    def coming_soon(self):
        self.content_area.setCurrentWidget(self.coming_soon_page)

    def backup_db(self):
        db = DatabaseConnect()
        success, result = db.backup_database()
        if success:
            self.log_model.add_log(self.current_user, "Backup Database", f"File: {result}")
            QMessageBox.information(self, "Thành công", f"Backup thành công!\nFile: {result}")
        else:
            QMessageBox.critical(self, "Lỗi", f"Backup thất bại: {result}")

    def restore_db(self):
        path, _ = QFileDialog.getOpenFileName(self, "Chọn file backup", "backups", "DB Files (*.db)")
        if path:
            reply = QMessageBox.question(self, "Xác nhận", 
                "Khôi phục sẽ ghi đè dữ liệu hiện tại!\nBạn có chắc?",
                QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                db = DatabaseConnect()
                success, msg = db.restore_database(path)
                if success:
                    self.log_model.add_log(self.current_user, "Restore Database", f"File: {path}")
                    QMessageBox.information(self, "Thành công", msg + "\nKhởi động lại ứng dụng.")
                else:
                    QMessageBox.critical(self, "Lỗi", msg)

    def logout(self):
        self.log_model.add_log(self.current_user, "Đăng xuất", "")
        from gui.login_ui import LoginUI
        self.login_window = LoginUI()
        self.login_window.show()
        self.close()