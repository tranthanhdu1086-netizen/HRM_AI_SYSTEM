from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt
from database.position_model import PositionModel

class PositionUI(QWidget):
    """Giao diện quản lý chức vụ - Chức năng 20"""
    def __init__(self):
        super().__init__()
        self.pos_model = PositionModel()
        self.selected_id = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("💼 QUẢN LÝ CHỨC VỤ")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        form = QGridLayout()
        self.txt_id = QLineEdit(); self.txt_id.setPlaceholderText("Mã chức vụ (VD: CV01)")
        self.txt_name = QLineEdit(); self.txt_name.setPlaceholderText("Tên chức vụ")
        self.txt_salary = QLineEdit(); self.txt_salary.setPlaceholderText("Lương cơ bản (VD: 10000000)")
        self.txt_desc = QLineEdit(); self.txt_desc.setPlaceholderText("Mô tả")

        form.addWidget(QLabel("Mã CV:"), 0, 0); form.addWidget(self.txt_id, 0, 1)
        form.addWidget(QLabel("Tên CV:"), 0, 2); form.addWidget(self.txt_name, 0, 3)
        form.addWidget(QLabel("Lương CB:"), 1, 0); form.addWidget(self.txt_salary, 1, 1)
        form.addWidget(QLabel("Mô tả:"), 1, 2); form.addWidget(self.txt_desc, 1, 3)
        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        btns = [
            ("➕ Thêm", "#27ae60", self.add_pos),
            ("✏️ Cập nhật", "#3498db", self.edit_pos),
            ("🗑️ Xóa", "#e74c3c", self.delete_pos),
            ("🔄 Làm mới", "#95a5a6", self.clear_form),
        ]
        for text, color, func in btns:
            btn = QPushButton(text)
            btn.setStyleSheet(f"background-color: {color}; color: white; padding: 8px; font-weight: bold;")
            btn.clicked.connect(func)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Mã CV", "Tên Chức Vụ", "Lương Cơ Bản", "Mô Tả"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setAlternatingRowColors(True)
        self.table.cellClicked.connect(self.on_table_click)
        layout.addWidget(self.table)

    def load_data(self):
        data = self.pos_model.get_all_positions()
        self.table.setRowCount(0)
        for row_idx, row in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, val in enumerate(row):
                text = f"{val:,.0f}" if col_idx == 2 and val else str(val) if val else ""
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def on_table_click(self, row, col):
        self.selected_id = self.table.item(row, 0).text()
        self.txt_id.setText(self.table.item(row, 0).text())
        self.txt_name.setText(self.table.item(row, 1).text())
        self.txt_salary.setText(self.table.item(row, 2).text().replace(",", ""))
        self.txt_desc.setText(self.table.item(row, 3).text() if self.table.item(row, 3) else "")
        self.txt_id.setEnabled(False)

    def clear_form(self):
        self.txt_id.clear(); self.txt_id.setEnabled(True)
        self.txt_name.clear(); self.txt_salary.clear(); self.txt_desc.clear()
        self.selected_id = None
        self.load_data()

    def add_pos(self):
        pos_id = self.txt_id.text().strip()
        name = self.txt_name.text().strip()
        if not pos_id or not name:
            QMessageBox.warning(self, "Lỗi", "Nhập đủ mã và tên chức vụ!")
            return
        try:
            salary = float(self.txt_salary.text().strip() or 0)
        except ValueError:
            QMessageBox.warning(self, "Lỗi", "Lương phải là số!")
            return
        success, msg = self.pos_model.add_position(pos_id, name, salary, self.txt_desc.text().strip())
        QMessageBox.information(self, "Kết quả", msg) if success else QMessageBox.critical(self, "Lỗi", msg)
        if success: self.clear_form()

    def edit_pos(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn chức vụ từ bảng!")
            return
        try:
            salary = float(self.txt_salary.text().strip() or 0)
        except ValueError:
            QMessageBox.warning(self, "Lỗi", "Lương phải là số!")
            return
        success, msg = self.pos_model.update_position(self.selected_id, self.txt_name.text().strip(), salary, self.txt_desc.text().strip())
        QMessageBox.information(self, "Kết quả", msg) if success else QMessageBox.critical(self, "Lỗi", msg)
        if success: self.clear_form()

    def delete_pos(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Lỗi", "Chọn chức vụ cần xóa!")
            return
        reply = QMessageBox.question(self, "Xác nhận", f"Xóa chức vụ {self.selected_id}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, msg = self.pos_model.delete_position(self.selected_id)
            QMessageBox.information(self, "Kết quả", msg) if success else QMessageBox.critical(self, "Lỗi", msg)
            if success: self.clear_form()
