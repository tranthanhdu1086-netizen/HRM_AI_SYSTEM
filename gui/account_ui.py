from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QComboBox)
from PyQt5.QtCore import Qt
from database.account_model import AccountModel
from database.system_log_model import SystemLogModel

class AccountUI(QWidget):
    """Giao diện Quản lý tài khoản - Chức năng 1-7"""
    def __init__(self, current_user="admin"):
        super().__init__()
        self.acc_model = AccountModel()
        self.log_model = SystemLogModel()
        self.current_user = current_user
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # --- TIÊU ĐỀ ---
        title = QLabel("🔐 QUẢN LÝ TÀI KHOẢN HỆ THỐNG")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # === THANH TÌM KIẾM ===
        search_layout = QHBoxLayout()
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("🔍 Tìm kiếm tài khoản...")
        self.txt_search.setStyleSheet("padding: 5px; font-size: 14px;")
        self.btn_search = QPushButton("Tìm kiếm")
        self.btn_search.setStyleSheet("background-color: #f39c12; color: white; padding: 5px; font-weight: bold;")
        self.btn_search.clicked.connect(self.search_account)
        search_layout.addWidget(self.txt_search)
        search_layout.addWidget(self.btn_search)
        layout.addLayout(search_layout)

        # --- KHU VỰC NHẬP LIỆU ---
        form_layout = QGridLayout()

        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("Tên đăng nhập")
        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Mật khẩu (mặc định: 123456)")
        self.txt_emp_id = QLineEdit()
        self.txt_emp_id.setPlaceholderText("Mã NV liên kết (tùy chọn)")
        
        self.cb_role = QComboBox()
        self.cb_role.addItems(["Employee", "HR", "Manager", "Admin"])

        form_layout.addWidget(QLabel("Tên đăng nhập:"), 0, 0)
        form_layout.addWidget(self.txt_username, 0, 1)
        form_layout.addWidget(QLabel("Mật khẩu:"), 0, 2)
        form_layout.addWidget(self.txt_password, 0, 3)
        form_layout.addWidget(QLabel("Quyền:"), 1, 0)
        form_layout.addWidget(self.cb_role, 1, 1)
        form_layout.addWidget(QLabel("Mã NV liên kết:"), 1, 2)
        form_layout.addWidget(self.txt_emp_id, 1, 3)
        layout.addLayout(form_layout)

        # --- NÚT CHỨC NĂNG ---
        btn_layout = QHBoxLayout()
        
        self.btn_add = QPushButton("➕ Thêm TK")
        self.btn_add.setStyleSheet("background-color: #27ae60; color: white; padding: 8px; font-weight: bold;")
        self.btn_add.clicked.connect(self.add_account)

        self.btn_edit = QPushButton("✏️ Cập Nhật")
        self.btn_edit.setStyleSheet("background-color: #3498db; color: white; padding: 8px; font-weight: bold;")
        self.btn_edit.clicked.connect(self.edit_account)

        self.btn_delete = QPushButton("🗑️ Xóa TK")
        self.btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px; font-weight: bold;")
        self.btn_delete.clicked.connect(self.delete_account)

        self.btn_lock = QPushButton("🔒 Khóa TK")
        self.btn_lock.setStyleSheet("background-color: #e67e22; color: white; padding: 8px; font-weight: bold;")
        self.btn_lock.clicked.connect(self.lock_account)

        self.btn_unlock = QPushButton("🔓 Mở Khóa")
        self.btn_unlock.setStyleSheet("background-color: #1abc9c; color: white; padding: 8px; font-weight: bold;")
        self.btn_unlock.clicked.connect(self.unlock_account)

        self.btn_clear = QPushButton("🔄 Làm mới")
        self.btn_clear.clicked.connect(self.clear_form)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_lock)
        btn_layout.addWidget(self.btn_unlock)
        btn_layout.addWidget(self.btn_clear)
        layout.addLayout(btn_layout)

        # --- BẢNG DỮ LIỆU ---
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "Password", "Quyền", "Mã NV", "Trạng thái", "Ngày tạo"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.cellClicked.connect(self.on_table_click)
        layout.addWidget(self.table)

        self.selected_id = None

    def load_data(self):
        accounts = self.acc_model.get_all_accounts()
        self.populate_table(accounts)

    def populate_table(self, data):
        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, col_data in enumerate(row_data):
                val = str(col_data) if col_data is not None else ""
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                # Tô màu trạng thái
                if col_idx == 5:
                    if val == "Đã khóa":
                        item.setForeground(Qt.red)
                    else:
                        item.setForeground(Qt.darkGreen)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def on_table_click(self, row, col):
        self.selected_id = self.table.item(row, 0).text()
        self.txt_username.setText(self.table.item(row, 1).text())
        self.txt_password.setText(self.table.item(row, 2).text())
        role_text = self.table.item(row, 3).text()
        idx = self.cb_role.findText(role_text)
        if idx >= 0:
            self.cb_role.setCurrentIndex(idx)
        emp_id = self.table.item(row, 4).text()
        self.txt_emp_id.setText(emp_id if emp_id != "None" else "")

    def clear_form(self):
        self.txt_username.clear()
        self.txt_password.clear()
        self.txt_emp_id.clear()
        self.cb_role.setCurrentIndex(0)
        self.txt_search.clear()
        self.selected_id = None
        self.load_data()

    def add_account(self):
        username = self.txt_username.text().strip()
        password = self.txt_password.text().strip() or "123456"
        if not username:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên đăng nhập!")
            return
        role = self.cb_role.currentText()
        emp_id = self.txt_emp_id.text().strip() or None
        success, msg = self.acc_model.add_account(username, password, role, emp_id)
        if success:
            self.log_model.add_log(self.current_user, "Thêm tài khoản", f"Username: {username}, Role: {role}")
            QMessageBox.information(self, "Thành công", msg)
            self.clear_form()
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def edit_account(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn tài khoản từ bảng để sửa!")
            return
        username = self.txt_username.text().strip()
        password = self.txt_password.text().strip() or "123456"
        role = self.cb_role.currentText()
        emp_id = self.txt_emp_id.text().strip() or None
        success, msg = self.acc_model.update_account(self.selected_id, username, password, role, emp_id)
        if success:
            self.log_model.add_log(self.current_user, "Sửa tài khoản", f"ID: {self.selected_id}, Username: {username}")
            QMessageBox.information(self, "Thành công", msg)
            self.clear_form()
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def delete_account(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn tài khoản cần xóa!")
            return
        reply = QMessageBox.question(self, "Xác nhận", "Bạn có chắc muốn xóa tài khoản này?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, msg = self.acc_model.delete_account(self.selected_id)
            if success:
                self.log_model.add_log(self.current_user, "Xóa tài khoản", f"ID: {self.selected_id}")
                QMessageBox.information(self, "Thành công", msg)
                self.clear_form()
            else:
                QMessageBox.critical(self, "Lỗi", msg)

    def lock_account(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn tài khoản cần khóa!")
            return
        success, msg = self.acc_model.lock_account(self.selected_id)
        if success:
            self.log_model.add_log(self.current_user, "Khóa tài khoản", f"ID: {self.selected_id}")
            QMessageBox.information(self, "Thành công", msg)
            self.clear_form()
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def unlock_account(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn tài khoản cần mở khóa!")
            return
        success, msg = self.acc_model.unlock_account(self.selected_id)
        if success:
            self.log_model.add_log(self.current_user, "Mở khóa tài khoản", f"ID: {self.selected_id}")
            QMessageBox.information(self, "Thành công", msg)
            self.clear_form()
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def search_account(self):
        keyword = self.txt_search.text().strip()
        if not keyword:
            self.load_data()
            return
        results = self.acc_model.search_accounts(keyword)
        self.populate_table(results)
