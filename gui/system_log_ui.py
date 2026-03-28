from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QDateEdit)
from PyQt5.QtCore import QDate, Qt
from database.system_log_model import SystemLogModel

class SystemLogUI(QWidget):
    """Giao diện xem nhật ký hệ thống - Chức năng 8"""
    def __init__(self):
        super().__init__()
        self.log_model = SystemLogModel()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # --- TIÊU ĐỀ ---
        title = QLabel("📋 NHẬT KÝ HỆ THỐNG")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # === THANH LỌC ===
        filter_layout = QHBoxLayout()
        
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("🔍 Tìm kiếm theo username, hành động...")
        self.txt_search.setStyleSheet("padding: 5px; font-size: 14px;")
        
        self.btn_search = QPushButton("Tìm kiếm")
        self.btn_search.setStyleSheet("background-color: #f39c12; color: white; padding: 5px; font-weight: bold;")
        self.btn_search.clicked.connect(self.search_logs)

        self.date_picker = QDateEdit()
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.setStyleSheet("padding: 5px; font-size: 14px;")

        self.btn_filter_date = QPushButton("Lọc theo ngày")
        self.btn_filter_date.setStyleSheet("background-color: #3498db; color: white; padding: 5px; font-weight: bold;")
        self.btn_filter_date.clicked.connect(self.filter_by_date)

        self.btn_refresh = QPushButton("🔄 Tải lại")
        self.btn_refresh.setStyleSheet("background-color: #27ae60; color: white; padding: 5px; font-weight: bold;")
        self.btn_refresh.clicked.connect(self.load_data)

        filter_layout.addWidget(self.txt_search)
        filter_layout.addWidget(self.btn_search)
        filter_layout.addWidget(self.date_picker)
        filter_layout.addWidget(self.btn_filter_date)
        filter_layout.addWidget(self.btn_refresh)
        layout.addLayout(filter_layout)

        # --- BẢNG NHẬT KÝ ---
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "Hành động", "Chi tiết", "Thời gian"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.table)

    def load_data(self):
        logs = self.log_model.get_all_logs()
        self.populate_table(logs)

    def populate_table(self, data):
        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table.insertRow(row_idx)
            for col_idx, col_data in enumerate(row_data):
                val = str(col_data) if col_data is not None else ""
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(row_idx, col_idx, item)
        self.table.resizeRowsToContents()

    def search_logs(self):
        keyword = self.txt_search.text().strip()
        if not keyword:
            self.load_data()
            return
        results = self.log_model.search_logs(keyword)
        self.populate_table(results)

    def filter_by_date(self):
        date_str = self.date_picker.date().toString("yyyy-MM-dd")
        results = self.log_model.get_logs_by_date(date_str)
        self.populate_table(results)
