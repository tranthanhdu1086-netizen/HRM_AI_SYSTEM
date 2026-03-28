from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QComboBox)
from PyQt5.QtCore import Qt
from database.salary_model import SalaryModel
from database.employee_model import EmployeeModel

class SalaryUI(QWidget):
    """Giao diện quản lý lương - Chức năng 24"""
    def __init__(self):
        super().__init__()
        self.salary_model = SalaryModel()
        self.emp_model = EmployeeModel()
        self.selected_id = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("💰 QUẢN LÝ LƯƠNG CƠ BẢN")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Lọc theo tháng
        filter_layout = QHBoxLayout()
        self.txt_filter_month = QLineEdit()
        self.txt_filter_month.setPlaceholderText("Lọc theo tháng (VD: 2026-03)")
        btn_filter = QPushButton("🔍 Lọc")
        btn_filter.setStyleSheet("background-color: #f39c12; color: white; padding: 5px; font-weight: bold;")
        btn_filter.clicked.connect(self.filter_by_month)
        btn_all = QPushButton("📋 Tất cả")
        btn_all.setStyleSheet("background-color: #3498db; color: white; padding: 5px; font-weight: bold;")
        btn_all.clicked.connect(self.load_data)
        filter_layout.addWidget(self.txt_filter_month)
        filter_layout.addWidget(btn_filter)
        filter_layout.addWidget(btn_all)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        form = QGridLayout()
        self.cb_emp = QComboBox()
        emps = self.emp_model.get_all_employees()
        for emp in emps:
            self.cb_emp.addItem(f"{emp[1]} [{emp[0]}]", userData=emp[0])

        self.txt_month = QLineEdit(); self.txt_month.setPlaceholderText("Tháng (VD: 2026-03)")
        self.txt_base = QLineEdit(); self.txt_base.setPlaceholderText("Lương cơ bản")
        self.txt_allow = QLineEdit(); self.txt_allow.setPlaceholderText("Phụ cấp")
        self.txt_deduct = QLineEdit(); self.txt_deduct.setPlaceholderText("Khấu trừ")

        form.addWidget(QLabel("Nhân viên:"), 0, 0); form.addWidget(self.cb_emp, 0, 1)
        form.addWidget(QLabel("Tháng:"), 0, 2); form.addWidget(self.txt_month, 0, 3)
        form.addWidget(QLabel("Lương CB:"), 1, 0); form.addWidget(self.txt_base, 1, 1)
        form.addWidget(QLabel("Phụ cấp:"), 1, 2); form.addWidget(self.txt_allow, 1, 3)
        form.addWidget(QLabel("Khấu trừ:"), 2, 0); form.addWidget(self.txt_deduct, 2, 1)
        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        for text, color, func in [("➕ Thêm", "#27ae60", self.add_salary),
                                   ("✏️ Cập nhật", "#3498db", self.edit_salary),
                                   ("🗑️ Xóa", "#e74c3c", self.delete_salary),
                                   ("🔄 Làm mới", "#95a5a6", self.clear_form)]:
            btn = QPushButton(text)
            btn.setStyleSheet(f"background-color: {color}; color: white; padding: 8px; font-weight: bold;")
            btn.clicked.connect(func)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["ID", "Mã NV", "Tên NV", "Tháng", "Lương CB", "Phụ Cấp", "Khấu Trừ", "Tổng Lương"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setAlternatingRowColors(True)
        self.table.cellClicked.connect(self.on_table_click)
        layout.addWidget(self.table)

    def load_data(self):
        data = self.salary_model.get_all_salaries()
        self.populate_table(data)

    def filter_by_month(self):
        month = self.txt_filter_month.text().strip()
        if not month:
            self.load_data(); return
        data = self.salary_model.get_salaries_by_month(month)
        self.populate_table(data)

    def populate_table(self, data):
        self.table.setRowCount(0)
        for row_idx, row in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, val in enumerate(row):
                if col_idx >= 4 and val:
                    text = f"{float(val):,.0f}"
                else:
                    text = str(val) if val else ""
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col_idx == 7:
                    item.setForeground(Qt.darkGreen)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def on_table_click(self, row, col):
        self.selected_id = self.table.item(row, 0).text()
        emp_id = self.table.item(row, 1).text()
        for i in range(self.cb_emp.count()):
            if self.cb_emp.itemData(i) == emp_id:
                self.cb_emp.setCurrentIndex(i); break
        self.txt_month.setText(self.table.item(row, 3).text())
        self.txt_base.setText(self.table.item(row, 4).text().replace(",", ""))
        self.txt_allow.setText(self.table.item(row, 5).text().replace(",", ""))
        self.txt_deduct.setText(self.table.item(row, 6).text().replace(",", ""))

    def clear_form(self):
        self.txt_month.clear(); self.txt_base.clear(); self.txt_allow.clear(); self.txt_deduct.clear()
        self.txt_filter_month.clear()
        self.selected_id = None; self.load_data()

    def _get_numbers(self):
        try:
            base = float(self.txt_base.text().strip() or 0)
            allow = float(self.txt_allow.text().strip() or 0)
            deduct = float(self.txt_deduct.text().strip() or 0)
            return base, allow, deduct
        except ValueError:
            QMessageBox.warning(self, "Lỗi", "Lương/Phụ cấp/Khấu trừ phải là số!")
            return None, None, None

    def add_salary(self):
        base, allow, deduct = self._get_numbers()
        if base is None: return
        if not self.txt_month.text().strip():
            QMessageBox.warning(self, "Lỗi", "Nhập tháng!"); return
        s, m = self.salary_model.add_salary(self.cb_emp.currentData(), self.txt_month.text().strip(), base, allow, deduct)
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.clear_form()

    def edit_salary(self):
        if not self.selected_id: QMessageBox.warning(self, "Lỗi", "Chọn bản ghi từ bảng!"); return
        base, allow, deduct = self._get_numbers()
        if base is None: return
        s, m = self.salary_model.update_salary(self.selected_id, self.cb_emp.currentData(), self.txt_month.text().strip(), base, allow, deduct)
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.clear_form()

    def delete_salary(self):
        if not self.selected_id: QMessageBox.warning(self, "Lỗi", "Chọn bản ghi cần xóa!"); return
        if QMessageBox.question(self, "Xác nhận", "Xóa bản ghi lương?", QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            s, m = self.salary_model.delete_salary(self.selected_id)
            if s: self.clear_form()
