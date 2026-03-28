from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt
from database.department_model import DepartmentModel

class DepartmentUI(QWidget):
    """Giao diện quản lý phòng ban - Chức năng 16-19"""
    def __init__(self):
        super().__init__()
        self.dept_model = DepartmentModel()
        self.selected_id = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("🏢 QUẢN LÝ PHÒNG BAN")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Form nhập liệu
        form = QGridLayout()
        self.txt_id = QLineEdit(); self.txt_id.setPlaceholderText("Mã phòng ban (VD: PB01)")
        self.txt_name = QLineEdit(); self.txt_name.setPlaceholderText("Tên phòng ban")
        self.txt_manager = QLineEdit(); self.txt_manager.setPlaceholderText("Mã trưởng phòng (tùy chọn)")
        self.txt_desc = QLineEdit(); self.txt_desc.setPlaceholderText("Mô tả")

        form.addWidget(QLabel("Mã PB:"), 0, 0); form.addWidget(self.txt_id, 0, 1)
        form.addWidget(QLabel("Tên PB:"), 0, 2); form.addWidget(self.txt_name, 0, 3)
        form.addWidget(QLabel("Trưởng phòng:"), 1, 0); form.addWidget(self.txt_manager, 1, 1)
        form.addWidget(QLabel("Mô tả:"), 1, 2); form.addWidget(self.txt_desc, 1, 3)
        layout.addLayout(form)

        # Nút chức năng
        btn_layout = QHBoxLayout()
        btns = [
            ("➕ Thêm", "#27ae60", self.add_dept),
            ("✏️ Cập nhật", "#3498db", self.edit_dept),
            ("🗑️ Xóa", "#e74c3c", self.delete_dept),
            ("🔄 Làm mới", "#95a5a6", self.clear_form),
        ]
        for text, color, func in btns:
            btn = QPushButton(text)
            btn.setStyleSheet(f"background-color: {color}; color: white; padding: 8px; font-weight: bold;")
            btn.clicked.connect(func)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        # Bảng dữ liệu
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Mã PB", "Tên Phòng Ban", "Trưởng Phòng", "Mô Tả"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setAlternatingRowColors(True)
        self.table.cellClicked.connect(self.on_table_click)
        layout.addWidget(self.table)

    def load_data(self):
        data = self.dept_model.get_all_departments()
        self.table.setRowCount(0)
        for row_idx, row in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, val in enumerate(row):
                item = QTableWidgetItem(str(val) if val else "")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def on_table_click(self, row, col):
        self.selected_id = self.table.item(row, 0).text()
        self.txt_id.setText(self.table.item(row, 0).text())
        self.txt_name.setText(self.table.item(row, 1).text())
        self.txt_manager.setText(self.table.item(row, 2).text() if self.table.item(row, 2) else "")
        self.txt_desc.setText(self.table.item(row, 3).text() if self.table.item(row, 3) else "")
        self.txt_id.setEnabled(False)

    def clear_form(self):
        self.txt_id.clear(); self.txt_id.setEnabled(True)
        self.txt_name.clear(); self.txt_manager.clear(); self.txt_desc.clear()
        self.selected_id = None
        self.load_data()

    def add_dept(self):
        dept_id = self.txt_id.text().strip()
        name = self.txt_name.text().strip()
        if not dept_id or not name:
            QMessageBox.warning(self, "Lỗi", "Nhập đủ mã và tên phòng ban!")
            return
        success, msg = self.dept_model.add_department(dept_id, name, self.txt_manager.text().strip(), self.txt_desc.text().strip())
        QMessageBox.information(self, "Kết quả", msg) if success else QMessageBox.critical(self, "Lỗi", msg)
        if success: self.clear_form()

    def edit_dept(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn phòng ban từ bảng!")
            return
        success, msg = self.dept_model.update_department(self.selected_id, self.txt_name.text().strip(), 
                                                          self.txt_manager.text().strip(), self.txt_desc.text().strip())
        QMessageBox.information(self, "Kết quả", msg) if success else QMessageBox.critical(self, "Lỗi", msg)
        if success: self.clear_form()

    def delete_dept(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn phòng ban cần xóa!")
            return
        reply = QMessageBox.question(self, "Xác nhận", f"Xóa phòng ban {self.selected_id}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, msg = self.dept_model.delete_department(self.selected_id)
            QMessageBox.information(self, "Kết quả", msg) if success else QMessageBox.critical(self, "Lỗi", msg)
            if success: self.clear_form()
