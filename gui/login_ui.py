from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt

from database.account_model import AccountModel
from database.system_log_model import SystemLogModel
from gui.dashboard_ui import DashboardUI

class LoginUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Đăng nhập hệ thống - HRM AI")
        self.resize(400, 250)
        self.dashboard_window = None
        self.acc_model = AccountModel()
        self.log_model = SystemLogModel()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(30, 30, 30, 30)

        title_label = QLabel("ĐĂNG NHẬP")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px; color: #2980b9;")
        layout.addWidget(title_label)

        self.user_label = QLabel("Tên đăng nhập:")
        self.user_label.setStyleSheet("font-size: 14px; color: #34495e; font-weight: bold;")
        self.user_input = QLineEdit()
        self.user_input.setStyleSheet("padding: 10px; font-size: 14px; border: 1px solid #bdc3c7; border-radius: 5px;")
        layout.addWidget(self.user_label)
        layout.addWidget(self.user_input)

        self.pass_label = QLabel("Mật khẩu:")
        self.pass_label.setStyleSheet("font-size: 14px; color: #34495e; font-weight: bold;")
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setStyleSheet("padding: 10px; font-size: 14px; border: 1px solid #bdc3c7; border-radius: 5px;")
        self.pass_input.returnPressed.connect(self.handle_login)
        layout.addWidget(self.pass_label)
        layout.addWidget(self.pass_input)

        layout.addSpacing(15)

        btn_layout = QHBoxLayout()
        self.login_btn = QPushButton("Đăng nhập")
        self.login_btn.clicked.connect(self.handle_login)
        self.login_btn.setStyleSheet("background-color: #27ae60; color: white; padding: 12px; font-size: 14px; font-weight: bold; border-radius: 5px;")
        
        self.cancel_btn = QPushButton("Thoát")
        self.cancel_btn.clicked.connect(self.close)
        self.cancel_btn.setStyleSheet("background-color: #e74c3c; color: white; padding: 12px; font-size: 14px; font-weight: bold; border-radius: 5px;")

        btn_layout.addWidget(self.login_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def handle_login(self):
        username = self.user_input.text().strip().lower()
        password = self.pass_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!")
            return

        account, msg = self.acc_model.authenticate(username, password)
        
        if account:
            role = account[2]  # Role từ DB
            emp_id = account[4]  # EmployeeID liên kết
            
            # Ghi log đăng nhập
            self.log_model.add_log(username, "Đăng nhập", f"Quyền: {role}")
            
            QMessageBox.information(self, "Thành công", f"Đăng nhập thành công!\nQuyền: {role}")
            
            # Mở Dashboard với quyền tương ứng
            self.dashboard_window = DashboardUI(role=role, current_user=username)
            self.dashboard_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Lỗi", msg)