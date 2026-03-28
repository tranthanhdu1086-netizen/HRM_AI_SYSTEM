from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QComboBox, QTabWidget)
from PyQt5.QtCore import Qt
from database.shift_model import ShiftModel
from database.employee_model import EmployeeModel

class ShiftUI(QWidget):
    """Giao diện quản lý ca làm - Chức năng 21-22"""
    def __init__(self):
        super().__init__()
        self.shift_model = ShiftModel()
        self.emp_model = EmployeeModel()
        self.selected_id = None
        self.selected_assign_id = None
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel("🕐 QUẢN LÝ CA LÀM VIỆC")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Tab chuyển đổi
        self.tabs = QTabWidget()
        self.tab_shifts = QWidget()
        self.tab_assign = QWidget()
        self.tabs.addTab(self.tab_shifts, "📋 Danh sách ca làm")
        self.tabs.addTab(self.tab_assign, "👤 Gán ca cho nhân viên")
        layout.addWidget(self.tabs)

        self.setup_shift_tab()
        self.setup_assign_tab()
        self.load_shifts()
        self.load_assignments()

    def setup_shift_tab(self):
        layout = QVBoxLayout(self.tab_shifts)
        form = QGridLayout()
        self.txt_id = QLineEdit(); self.txt_id.setPlaceholderText("Mã ca (VD: CA01)")
        self.txt_name = QLineEdit(); self.txt_name.setPlaceholderText("Tên ca")
        self.txt_start = QLineEdit(); self.txt_start.setPlaceholderText("Giờ bắt đầu (08:00)")
        self.txt_end = QLineEdit(); self.txt_end.setPlaceholderText("Giờ kết thúc (17:00)")
        self.txt_desc = QLineEdit(); self.txt_desc.setPlaceholderText("Mô tả")

        form.addWidget(QLabel("Mã ca:"), 0, 0); form.addWidget(self.txt_id, 0, 1)
        form.addWidget(QLabel("Tên ca:"), 0, 2); form.addWidget(self.txt_name, 0, 3)
        form.addWidget(QLabel("Bắt đầu:"), 1, 0); form.addWidget(self.txt_start, 1, 1)
        form.addWidget(QLabel("Kết thúc:"), 1, 2); form.addWidget(self.txt_end, 1, 3)
        form.addWidget(QLabel("Mô tả:"), 2, 0); form.addWidget(self.txt_desc, 2, 1, 1, 3)
        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        for text, color, func in [("➕ Thêm", "#27ae60", self.add_shift), ("✏️ Cập nhật", "#3498db", self.edit_shift),
                                   ("🗑️ Xóa", "#e74c3c", self.delete_shift), ("🔄 Làm mới", "#95a5a6", self.clear_shift)]:
            btn = QPushButton(text)
            btn.setStyleSheet(f"background-color: {color}; color: white; padding: 8px; font-weight: bold;")
            btn.clicked.connect(func)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.shift_table = QTableWidget(0, 5)
        self.shift_table.setHorizontalHeaderLabels(["Mã Ca", "Tên Ca", "Bắt Đầu", "Kết Thúc", "Mô Tả"])
        self.shift_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.shift_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.shift_table.setWordWrap(True)
        self.shift_table.verticalHeader().setDefaultSectionSize(36)
        self.shift_table.setAlternatingRowColors(True)
        self.shift_table.cellClicked.connect(self.on_shift_click)
        layout.addWidget(self.shift_table)

    def setup_assign_tab(self):
        layout = QVBoxLayout(self.tab_assign)
        form = QHBoxLayout()
        self.cb_emp = QComboBox(); self.cb_emp.setMinimumWidth(200)
        self.cb_shift = QComboBox(); self.cb_shift.setMinimumWidth(150)
        self.txt_date = QLineEdit(); self.txt_date.setPlaceholderText("Ngày áp dụng (YYYY-MM-DD)")

        form.addWidget(QLabel("Nhân viên:")); form.addWidget(self.cb_emp)
        form.addWidget(QLabel("Ca làm:")); form.addWidget(self.cb_shift)
        form.addWidget(QLabel("Ngày:")); form.addWidget(self.txt_date)

        btn_assign = QPushButton("✅ Gán ca")
        btn_assign.setStyleSheet("background-color: #27ae60; color: white; padding: 8px; font-weight: bold;")
        btn_assign.clicked.connect(self.assign_shift)
        btn_del = QPushButton("🗑️ Xóa gán ca")
        btn_del.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px; font-weight: bold;")
        btn_del.clicked.connect(self.delete_assign)
        form.addWidget(btn_assign); form.addWidget(btn_del)
        layout.addLayout(form)

        self.assign_table = QTableWidget(0, 7)
        self.assign_table.setHorizontalHeaderLabels(["ID", "Mã NV", "Tên NV", "Ca Làm", "Bắt Đầu", "Kết Thúc", "Ngày Áp Dụng"])
        self.assign_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.assign_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.assign_table.setWordWrap(True)
        self.assign_table.verticalHeader().setDefaultSectionSize(36)
        self.assign_table.setAlternatingRowColors(True)
        self.assign_table.cellClicked.connect(lambda r, c: setattr(self, 'selected_assign_id', self.assign_table.item(r, 0).text()))
        layout.addWidget(self.assign_table)

    def load_shifts(self):
        data = self.shift_model.get_all_shifts()
        self.shift_table.setRowCount(0)
        self.cb_shift.clear()
        for row_idx, row in enumerate(data):
            self.shift_table.insertRow(row_idx)
            for col_idx, val in enumerate(row):
                item = QTableWidgetItem(str(val) if val else "")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.shift_table.setItem(row_idx, col_idx, item)
            self.cb_shift.addItem(f"{row[1]} ({row[2]}-{row[3]})", userData=row[0])
        self.shift_table.resizeRowsToContents()
        # Load employees
        self.cb_emp.clear()
        for emp in self.emp_model.get_all_employees():
            self.cb_emp.addItem(f"{emp[1]} [{emp[0]}]", userData=emp[0])

    def load_assignments(self):
        data = self.shift_model.get_employee_shifts()
        self.assign_table.setRowCount(0)
        for row_idx, row in enumerate(data):
            self.assign_table.insertRow(row_idx)
            for col_idx, val in enumerate(row):
                item = QTableWidgetItem(str(val) if val else "")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.assign_table.setItem(row_idx, col_idx, item)
        self.assign_table.resizeRowsToContents()

    def on_shift_click(self, row, col):
        self.selected_id = self.shift_table.item(row, 0).text()
        self.txt_id.setText(self.shift_table.item(row, 0).text())
        self.txt_name.setText(self.shift_table.item(row, 1).text())
        self.txt_start.setText(self.shift_table.item(row, 2).text())
        self.txt_end.setText(self.shift_table.item(row, 3).text())
        self.txt_desc.setText(self.shift_table.item(row, 4).text() if self.shift_table.item(row, 4) else "")
        self.txt_id.setEnabled(False)

    def clear_shift(self):
        self.txt_id.clear(); self.txt_id.setEnabled(True)
        self.txt_name.clear(); self.txt_start.clear(); self.txt_end.clear(); self.txt_desc.clear()
        self.selected_id = None
        self.load_shifts(); self.load_assignments()

    def add_shift(self):
        if not self.txt_id.text().strip() or not self.txt_name.text().strip():
            QMessageBox.warning(self, "Lỗi", "Nhập đủ mã và tên ca!"); return
        s, m = self.shift_model.add_shift(self.txt_id.text().strip(), self.txt_name.text().strip(),
                                           self.txt_start.text().strip(), self.txt_end.text().strip(), self.txt_desc.text().strip())
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.clear_shift()

    def edit_shift(self):
        if not self.selected_id: QMessageBox.warning(self, "Lỗi", "Chọn ca từ bảng!"); return
        s, m = self.shift_model.update_shift(self.selected_id, self.txt_name.text().strip(),
                                              self.txt_start.text().strip(), self.txt_end.text().strip(), self.txt_desc.text().strip())
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.clear_shift()

    def delete_shift(self):
        if not self.selected_id: QMessageBox.warning(self, "Lỗi", "Chọn ca cần xóa!"); return
        if QMessageBox.question(self, "Xác nhận", "Xóa ca này?", QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            s, m = self.shift_model.delete_shift(self.selected_id)
            if s: self.clear_shift()

    def assign_shift(self):
        if self.cb_emp.count() == 0 or self.cb_shift.count() == 0:
            QMessageBox.warning(self, "Lỗi", "Chưa có nhân viên hoặc ca làm!"); return
        s, m = self.shift_model.assign_shift(self.cb_emp.currentData(), self.cb_shift.currentData(), self.txt_date.text().strip())
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.load_assignments()

    def delete_assign(self):
        if not self.selected_assign_id: QMessageBox.warning(self, "Lỗi", "Chọn dòng cần xóa!"); return
        s, m = self.shift_model.delete_assignment(self.selected_assign_id)
        if s: self.selected_assign_id = None; self.load_assignments()
