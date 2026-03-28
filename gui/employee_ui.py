from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QComboBox)
from PyQt5.QtCore import Qt
from database.employee_model import EmployeeModel
from database.department_model import DepartmentModel
from database.position_model import PositionModel

class EmployeeUI(QWidget):
    def __init__(self):
        super().__init__()
        self.emp_model = EmployeeModel()
        self.dept_model = DepartmentModel()
        self.pos_model = PositionModel()
        self.setup_ui()
        self._load_dept_pos_combos()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # --- TIÊU ĐỀ ---
        title = QLabel("👥 QUẢN LÝ THÔNG TIN NHÂN VIÊN")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2980b9; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # === TÍNH NĂNG 14: THANH TÌM KIẾM (Của bạn) ===
        search_layout = QHBoxLayout()
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("🔍 Nhập Tên hoặc Mã NV để tìm kiếm...")
        self.txt_search.setStyleSheet("padding: 5px; font-size: 14px;")
        
        self.btn_search = QPushButton("Tìm kiếm")
        self.btn_search.setStyleSheet("background-color: #f39c12; color: white; padding: 5px; font-weight: bold;")
        self.btn_search.clicked.connect(self.search_employee)
        
        search_layout.addWidget(self.txt_search)
        search_layout.addWidget(self.btn_search)
        layout.addLayout(search_layout)
        # ====================================

        # --- KHU VỰC NHẬP LIỆU (Đủ 8 Trường Dữ Liệu) ---
        form_layout = QGridLayout()
        
        self.txt_id = QLineEdit(); self.txt_id.setPlaceholderText("VD: NV01")
        self.txt_name = QLineEdit(); self.txt_name.setPlaceholderText("Họ và tên")
        self.txt_dob = QLineEdit(); self.txt_dob.setPlaceholderText("DD/MM/YYYY")
        
        self.cb_gender = QComboBox()
        self.cb_gender.addItems(["Nam", "Nữ", "Khác"])
        
        self.txt_phone = QLineEdit(); self.txt_phone.setPlaceholderText("Số điện thoại")
        self.txt_email = QLineEdit(); self.txt_email.setPlaceholderText("Email")
        
        self.cb_department = QComboBox()
        # Sẽ load từ DB trong _load_dept_pos_combos()
        
        self.cb_position = QComboBox()
        # Sẽ load từ DB trong _load_dept_pos_combos()

        # Dàn form thành 2 cột cho đẹp
        form_layout.addWidget(QLabel("Mã NV:"), 0, 0); form_layout.addWidget(self.txt_id, 0, 1)
        form_layout.addWidget(QLabel("Họ tên:"), 0, 2); form_layout.addWidget(self.txt_name, 0, 3)
        form_layout.addWidget(QLabel("Ngày sinh:"), 1, 0); form_layout.addWidget(self.txt_dob, 1, 1)
        form_layout.addWidget(QLabel("Giới tính:"), 1, 2); form_layout.addWidget(self.cb_gender, 1, 3)
        form_layout.addWidget(QLabel("SĐT:"), 2, 0); form_layout.addWidget(self.txt_phone, 2, 1)
        form_layout.addWidget(QLabel("Email:"), 2, 2); form_layout.addWidget(self.txt_email, 2, 3)
        form_layout.addWidget(QLabel("Phòng ban:"), 3, 0); form_layout.addWidget(self.cb_department, 3, 1)
        form_layout.addWidget(QLabel("Chức vụ:"), 3, 2); form_layout.addWidget(self.cb_position, 3, 3)

        layout.addLayout(form_layout)

        # --- KHU VỰC NÚT BẤM ---
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ Thêm Mới")
        self.btn_add.setStyleSheet("background-color: #27ae60; color: white; padding: 8px; font-weight: bold;")
        self.btn_add.clicked.connect(self.add_employee)

        self.btn_edit = QPushButton("✏️ Cập Nhật")
        self.btn_edit.setStyleSheet("background-color: #3498db; color: white; padding: 8px; font-weight: bold;")
        self.btn_edit.clicked.connect(self.edit_employee)

        self.btn_delete = QPushButton("🗑️ Xóa")
        self.btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px; font-weight: bold;")
        self.btn_delete.clicked.connect(self.delete_employee)

        self.btn_clear = QPushButton("🔄 Làm mới Form")
        self.btn_clear.clicked.connect(self.clear_form)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_clear)
        layout.addLayout(btn_layout)

        # --- BẢNG DỮ LIỆU ---
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Ngày Sinh", "Giới Tính", "SĐT", "Email", "Phòng Ban", "Chức Vụ"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setAlternatingRowColors(True)
        self.table.cellClicked.connect(self.on_table_click)
        layout.addWidget(self.table)

    def _load_dept_pos_combos(self):
        """Nạp Phòng ban & Chức vụ từ DB vào ComboBox"""
        self.cb_department.clear()
        for dept in self.dept_model.get_all_departments():
            # dept = (DepartmentID, DepartmentName, ManagerID, Description)
            self.cb_department.addItem(dept[1], userData=dept[0])  # hiển thị tên, lưu ID
        self.cb_position.clear()
        for pos in self.pos_model.get_all_positions():
            # pos = (PositionID, PositionName, BaseSalary, Description)
            label = f"{pos[1]}  (Lương CB: {pos[2]:,.0f}đ)" if pos[2] else pos[1]
            self.cb_position.addItem(label, userData=pos[0])  # hiển thị tên+lương, lưu ID

    def load_data(self):
        """Tải dữ liệu từ DB lên bảng"""
        employees = self.emp_model.get_all_employees()
        self.populate_table(employees)

    def populate_table(self, employees):
        """Hàm phụ trợ để in dữ liệu ra bảng"""
        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(employees):
            self.table.insertRow(row_idx)
            for col_idx, col_data in enumerate(row_data):
                val = str(col_data) if col_data is not None else ""
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def search_employee(self):
        """Tính năng 14: Tìm kiếm nhân viên"""
        keyword = self.txt_search.text().strip().lower()
        if not keyword:
            self.load_data()
            return
        
        # Lọc dữ liệu trực tiếp từ danh sách
        all_emps = self.emp_model.get_all_employees()
        filtered_emps = [
            emp for emp in all_emps 
            if keyword in str(emp[0]).lower() or keyword in str(emp[1]).lower()
        ]
        self.populate_table(filtered_emps)

    def on_table_click(self, row, col):
        """Đẩy dữ liệu từ bảng lên Form khi click"""
        self.txt_id.setText(self.table.item(row, 0).text())
        self.txt_name.setText(self.table.item(row, 1).text())
        self.txt_dob.setText(self.table.item(row, 2).text())
        self.cb_gender.setCurrentText(self.table.item(row, 3).text())
        self.txt_phone.setText(self.table.item(row, 4).text())
        self.txt_email.setText(self.table.item(row, 5).text())
        # Tìm và set theo ID (userData) thay vì hiển thị text
        dept_id = self.table.item(row, 6).text()
        for i in range(self.cb_department.count()):
            if self.cb_department.itemData(i) == dept_id:
                self.cb_department.setCurrentIndex(i); break
        pos_id = self.table.item(row, 7).text()
        for i in range(self.cb_position.count()):
            if self.cb_position.itemData(i) == pos_id:
                self.cb_position.setCurrentIndex(i); break
        self.txt_id.setEnabled(False)

    def clear_form(self):
        self.txt_id.clear(); self.txt_id.setEnabled(True)
        self.txt_name.clear(); self.txt_dob.clear(); self.txt_phone.clear(); self.txt_email.clear()
        self.cb_gender.setCurrentIndex(0); self.cb_department.setCurrentIndex(0); self.cb_position.setCurrentIndex(0)
        self.txt_search.clear()
        self.load_data()

    def add_employee(self):
        emp_id = self.txt_id.text().strip(); name = self.txt_name.text().strip()
        if not emp_id or not name:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đủ Mã NV và Họ tên!")
            return
        # Lày DepartmentID và PositionID thực từ userData (không phải text hiển thị)
        dept_id = self.cb_department.currentData() or self.cb_department.currentText()
        pos_id  = self.cb_position.currentData()  or self.cb_position.currentText()
            
        success, msg = self.emp_model.add_employee(
            emp_id, name, self.txt_dob.text(), self.cb_gender.currentText(),
            self.txt_phone.text(), self.txt_email.text(), dept_id, pos_id
        )
        if success:
            QMessageBox.information(self, "Thành công", msg)
            self.load_data(); self.clear_form()
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def edit_employee(self):
        emp_id = self.txt_id.text().strip()
        if not emp_id or self.txt_id.isEnabled():
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn nhân viên từ bảng để cập nhật!")
            return
        # Lấy DepartmentID và PositionID thực từ userData
        dept_id = self.cb_department.currentData() or self.cb_department.currentText()
        pos_id  = self.cb_position.currentData()  or self.cb_position.currentText()
            
        success, msg = self.emp_model.update_employee(
            emp_id, self.txt_name.text(), self.txt_dob.text(), self.cb_gender.currentText(),
            self.txt_phone.text(), self.txt_email.text(), dept_id, pos_id
        )
        if success:
            QMessageBox.information(self, "Thành công", msg)
            self.load_data(); self.clear_form()
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def delete_employee(self):
        emp_id = self.txt_id.text().strip()
        if not emp_id: 
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn nhân viên cần xóa!")
            return
        
        reply = QMessageBox.question(self, "Xác nhận", f"Xóa nhân viên {emp_id}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, msg = self.emp_model.delete_employee(emp_id)
            if success:
                QMessageBox.information(self, "Thành công", msg)
                self.load_data(); self.clear_form()
            else:
                QMessageBox.critical(self, "Lỗi", msg)