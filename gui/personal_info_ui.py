from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QMessageBox, QGroupBox)
from PyQt5.QtCore import Qt
from database.employee_model import EmployeeModel

class PersonalInfoUI(QWidget):
    """Giao diện xem/sửa thông tin cá nhân - Chức năng 25"""
    def __init__(self, employee_id=None):
        super().__init__()
        self.emp_model = EmployeeModel()
        self.employee_id = employee_id
        self.setup_ui()
        if self.employee_id:
            self.load_info()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("👤 THÔNG TIN CÁ NHÂN")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Thanh tìm kiếm
        search_layout = QHBoxLayout()
        self.txt_search_id = QLineEdit()
        self.txt_search_id.setPlaceholderText("Nhập mã nhân viên để xem thông tin...")
        self.txt_search_id.setStyleSheet("padding: 8px; font-size: 14px;")
        btn_search = QPushButton("🔍 Tìm")
        btn_search.setStyleSheet("background-color: #3498db; color: white; padding: 8px; font-weight: bold;")
        btn_search.clicked.connect(self.search_info)
        search_layout.addWidget(self.txt_search_id)
        search_layout.addWidget(btn_search)
        layout.addLayout(search_layout)

        # Nhóm thông tin cá nhân
        group = QGroupBox("📋 Thông tin chi tiết")
        group.setStyleSheet("QGroupBox { font-size: 14px; font-weight: bold; padding: 15px; margin-top: 10px; }")
        form = QGridLayout()
        
        self.txt_id = QLineEdit(); self.txt_id.setReadOnly(True)
        self.txt_name = QLineEdit()
        self.txt_dob = QLineEdit()
        self.txt_gender = QLineEdit()
        self.txt_phone = QLineEdit()
        self.txt_email = QLineEdit()
        self.txt_dept = QLineEdit()
        self.txt_pos = QLineEdit()

        labels = ["Mã NV:", "Họ tên:", "Ngày sinh:", "Giới tính:", "SĐT:", "Email:", "Phòng ban:", "Chức vụ:"]
        fields = [self.txt_id, self.txt_name, self.txt_dob, self.txt_gender,
                  self.txt_phone, self.txt_email, self.txt_dept, self.txt_pos]
        
        for i, (label, field) in enumerate(zip(labels, fields)):
            r, c = divmod(i, 2)
            form.addWidget(QLabel(label), r, c*2)
            field.setStyleSheet("padding: 5px; font-size: 13px;")
            form.addWidget(field, r, c*2+1)
        
        group.setLayout(form)
        layout.addWidget(group)

        # Nút lưu
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("💾 Lưu thay đổi")
        btn_save.setStyleSheet("background-color: #27ae60; color: white; padding: 10px; font-size: 14px; font-weight: bold;")
        btn_save.clicked.connect(self.save_info)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        layout.addStretch()

    def search_info(self):
        emp_id = self.txt_search_id.text().strip()
        if not emp_id:
            QMessageBox.warning(self, "Lỗi", "Nhập mã nhân viên!")
            return
        self.employee_id = emp_id
        self.load_info()

    def load_info(self):
        if not self.employee_id:
            return
        emp = self.emp_model.get_employee_by_id(self.employee_id)
        if emp:
            self.txt_id.setText(str(emp[0]) if emp[0] else "")
            self.txt_name.setText(str(emp[1]) if emp[1] else "")
            self.txt_dob.setText(str(emp[2]) if emp[2] else "")
            self.txt_gender.setText(str(emp[3]) if emp[3] else "")
            self.txt_phone.setText(str(emp[4]) if emp[4] else "")
            self.txt_email.setText(str(emp[5]) if emp[5] else "")
            self.txt_dept.setText(str(emp[6]) if emp[6] else "")
            self.txt_pos.setText(str(emp[7]) if emp[7] else "")
        else:
            QMessageBox.warning(self, "Lỗi", f"Không tìm thấy nhân viên {self.employee_id}!")

    def save_info(self):
        if not self.txt_id.text().strip():
            QMessageBox.warning(self, "Lỗi", "Chưa có thông tin nhân viên!")
            return
        success, msg = self.emp_model.update_employee(
            self.txt_id.text(), self.txt_name.text(), self.txt_dob.text(), self.txt_gender.text(),
            self.txt_phone.text(), self.txt_email.text(), self.txt_dept.text(), self.txt_pos.text()
        )
        if success:
            QMessageBox.information(self, "Thành công", msg)
        else:
            QMessageBox.critical(self, "Lỗi", msg)
