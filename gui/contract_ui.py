from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QComboBox)
from PyQt5.QtCore import Qt
from database.contract_model import ContractModel
from database.employee_model import EmployeeModel

class ContractUI(QWidget):
    """Giao diện quản lý hợp đồng - Chức năng 23"""
    def __init__(self):
        super().__init__()
        self.contract_model = ContractModel()
        self.emp_model = EmployeeModel()
        self.selected_id = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("📄 QUẢN LÝ HỢP ĐỒNG LAO ĐỘNG")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        form = QGridLayout()
        self.txt_id = QLineEdit(); self.txt_id.setPlaceholderText("Mã hợp đồng (VD: HD001)")
        
        self.cb_emp = QComboBox()
        emps = self.emp_model.get_all_employees()
        for emp in emps:
            self.cb_emp.addItem(f"{emp[1]} [{emp[0]}]", userData=emp[0])
        
        self.cb_type = QComboBox()
        self.cb_type.addItems(["Thử việc", "Có thời hạn 1 năm", "Có thời hạn 3 năm", "Không thời hạn"])
        
        self.txt_start = QLineEdit(); self.txt_start.setPlaceholderText("Ngày bắt đầu (YYYY-MM-DD)")
        self.txt_end = QLineEdit(); self.txt_end.setPlaceholderText("Ngày kết thúc (YYYY-MM-DD)")
        self.txt_salary = QLineEdit(); self.txt_salary.setPlaceholderText("Lương cơ bản")
        
        self.cb_status = QComboBox()
        self.cb_status.addItems(["Active", "Expired", "Terminated"])

        form.addWidget(QLabel("Mã HĐ:"), 0, 0); form.addWidget(self.txt_id, 0, 1)
        form.addWidget(QLabel("Nhân viên:"), 0, 2); form.addWidget(self.cb_emp, 0, 3)
        form.addWidget(QLabel("Loại HĐ:"), 1, 0); form.addWidget(self.cb_type, 1, 1)
        form.addWidget(QLabel("Trạng thái:"), 1, 2); form.addWidget(self.cb_status, 1, 3)
        form.addWidget(QLabel("Ngày BĐ:"), 2, 0); form.addWidget(self.txt_start, 2, 1)
        form.addWidget(QLabel("Ngày KT:"), 2, 2); form.addWidget(self.txt_end, 2, 3)
        form.addWidget(QLabel("Lương CB:"), 3, 0); form.addWidget(self.txt_salary, 3, 1)
        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        for text, color, func in [("➕ Thêm", "#27ae60", self.add_contract),
                                   ("✏️ Cập nhật", "#3498db", self.edit_contract),
                                   ("🗑️ Xóa", "#e74c3c", self.delete_contract),
                                   ("🔄 Làm mới", "#95a5a6", self.clear_form)]:
            btn = QPushButton(text)
            btn.setStyleSheet(f"background-color: {color}; color: white; padding: 8px; font-weight: bold;")
            btn.clicked.connect(func)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["Mã HĐ", "Mã NV", "Tên NV", "Loại HĐ", "Ngày BĐ", "Ngày KT", "Lương CB", "Trạng Thái"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setAlternatingRowColors(True)
        self.table.cellClicked.connect(self.on_table_click)
        layout.addWidget(self.table)

    def load_data(self):
        data = self.contract_model.get_all_contracts()
        self.table.setRowCount(0)
        for row_idx, row in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, val in enumerate(row):
                text = f"{val:,.0f}" if col_idx == 6 and val else str(val) if val else ""
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col_idx == 7:
                    if str(val) == "Active": item.setForeground(Qt.darkGreen)
                    elif str(val) == "Expired": item.setForeground(Qt.red)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def on_table_click(self, row, col):
        self.selected_id = self.table.item(row, 0).text()
        self.txt_id.setText(self.table.item(row, 0).text()); self.txt_id.setEnabled(False)
        # Set employee combo
        emp_id = self.table.item(row, 1).text()
        for i in range(self.cb_emp.count()):
            if self.cb_emp.itemData(i) == emp_id:
                self.cb_emp.setCurrentIndex(i); break
        self.cb_type.setCurrentText(self.table.item(row, 3).text())
        self.txt_start.setText(self.table.item(row, 4).text())
        self.txt_end.setText(self.table.item(row, 5).text())
        self.txt_salary.setText(self.table.item(row, 6).text().replace(",", ""))
        self.cb_status.setCurrentText(self.table.item(row, 7).text())

    def clear_form(self):
        self.txt_id.clear(); self.txt_id.setEnabled(True)
        self.txt_start.clear(); self.txt_end.clear(); self.txt_salary.clear()
        self.cb_type.setCurrentIndex(0); self.cb_status.setCurrentIndex(0)
        self.selected_id = None; self.load_data()

    def add_contract(self):
        if not self.txt_id.text().strip():
            QMessageBox.warning(self, "Lỗi", "Nhập mã hợp đồng!"); return
        try: salary = float(self.txt_salary.text().strip() or 0)
        except: QMessageBox.warning(self, "Lỗi", "Lương phải là số!"); return
        s, m = self.contract_model.add_contract(self.txt_id.text().strip(), self.cb_emp.currentData(),
                self.cb_type.currentText(), self.txt_start.text().strip(), self.txt_end.text().strip(), salary)
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.clear_form()

    def edit_contract(self):
        if not self.selected_id: QMessageBox.warning(self, "Lỗi", "Chọn HĐ từ bảng!"); return
        try: salary = float(self.txt_salary.text().strip() or 0)
        except: QMessageBox.warning(self, "Lỗi", "Lương phải là số!"); return
        s, m = self.contract_model.update_contract(self.selected_id, self.cb_emp.currentData(),
                self.cb_type.currentText(), self.txt_start.text().strip(), self.txt_end.text().strip(), salary, self.cb_status.currentText())
        QMessageBox.information(self, "OK", m) if s else QMessageBox.critical(self, "Lỗi", m)
        if s: self.clear_form()

    def delete_contract(self):
        if not self.selected_id: QMessageBox.warning(self, "Lỗi", "Chọn HĐ cần xóa!"); return
        if QMessageBox.question(self, "Xác nhận", "Xóa hợp đồng?", QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            s, m = self.contract_model.delete_contract(self.selected_id)
            if s: self.clear_form()
