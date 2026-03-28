import csv
import datetime
import io
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QDateEdit, QMessageBox, QFileDialog,
                             QTabWidget, QComboBox, QSpinBox, QGroupBox,
                             QGridLayout, QFrame, QSizePolicy)
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QFont
try:
    from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
    PRINT_OK = True
except ImportError:
    PRINT_OK = False

from database.attendance_model import AttendanceModel


class ReportUI(QWidget):
    def __init__(self):
        super().__init__()
        self.att_model = AttendanceModel()
        self.setup_ui()
        self.load_daily_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Tiêu đề
        title = QLabel("📊 BÁO CÁO & THỐNG KÊ ĐIỂM DANH")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1a1a2e; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Tab widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #dee2e6; background: white; border-radius: 4px; }
            QTabBar::tab { padding: 10px 20px; font-size: 13px; font-weight: bold; background: #f8f9fa;
                           border: 1px solid #dee2e6; border-bottom: none; border-radius: 4px 4px 0 0; }
            QTabBar::tab:selected { background: white; color: #0f3460; border-bottom: 2px solid #e94560; }
        """)

        # Tab 1: Theo ngày
        self.tab_daily = QWidget()
        self.setup_daily_tab()
        self.tabs.addTab(self.tab_daily, "📅 Theo Ngày")

        # Tab 2: Theo tháng
        self.tab_monthly = QWidget()
        self.setup_monthly_tab()
        self.tabs.addTab(self.tab_monthly, "📆 Theo Tháng")

        # Tab 3: Nhân viên đi trễ
        self.tab_late = QWidget()
        self.setup_late_tab()
        self.tabs.addTab(self.tab_late, "⚠️ Đi Trễ")

        # Tab 4: Nhân viên vắng
        self.tab_absent = QWidget()
        self.setup_absent_tab()
        self.tabs.addTab(self.tab_absent, "❌ Vắng Mặt")

        # Tab 5: Biểu đồ
        self.tab_chart = QWidget()
        self.setup_chart_tab()
        self.tabs.addTab(self.tab_chart, "📈 Biểu Đồ")

        layout.addWidget(self.tabs)

    # ==================== TAB NGÀY ====================
    def setup_daily_tab(self):
        layout = QVBoxLayout(self.tab_daily)
        layout.setContentsMargins(10, 10, 10, 10)

        # Bộ lọc
        filter_box = QGroupBox("Bộ lọc")
        filter_box.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        fl = QHBoxLayout(filter_box)

        fl.addWidget(QLabel("Ngày:"))
        self.date_picker = QDateEdit()
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.setStyleSheet("padding: 6px; font-size: 13px; min-width: 130px;")
        fl.addWidget(self.date_picker)

        btn_filter = QPushButton("🔍 Lọc")
        btn_filter.setStyleSheet("background:#0f3460; color:white; padding:7px 18px; font-size:13px; border-radius:4px;")
        btn_filter.clicked.connect(self.load_daily_data)
        fl.addWidget(btn_filter)
        fl.addStretch()

        # Thống kê nhanh
        self.daily_stats_labels = {}
        for key, label in [("present","Có mặt"), ("on_time","Đúng giờ"), ("late","Đi trễ"), ("absent","Vắng mặt")]:
            lbl = QLabel("0")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("font-size: 22px; font-weight: bold;")
            box = QVBoxLayout()
            box.addWidget(lbl)
            box.addWidget(QLabel(label))
            frame = QFrame()
            frame.setFrameShape(QFrame.Box)
            frame.setStyleSheet("QFrame { border: 1px solid #dee2e6; border-radius: 6px; padding: 6px; background: #f8f9fa; }")
            frame.setLayout(box)
            fl.addWidget(frame)
            self.daily_stats_labels[key] = lbl

        layout.addWidget(filter_box)

        # Nút xuất
        btn_row = QHBoxLayout()
        btn_export_csv = QPushButton("📥 Xuất CSV")
        btn_export_csv.setStyleSheet("background:#27ae60; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_csv.clicked.connect(lambda: self.export_csv(self.table_daily))
        btn_export_pdf = QPushButton("📄 Xuất PDF")
        btn_export_pdf.setStyleSheet("background:#e74c3c; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_pdf.clicked.connect(lambda: self.export_pdf(self.table_daily, "Báo cáo điểm danh ngày"))
        btn_print = QPushButton("🖨️ In báo cáo")
        btn_print.setStyleSheet("background:#8e44ad; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_print.clicked.connect(lambda: self.print_table(self.table_daily, "Báo cáo điểm danh ngày"))
        btn_row.addWidget(btn_export_csv)
        btn_row.addWidget(btn_export_pdf)
        btn_row.addWidget(btn_print)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Bảng dữ liệu
        self.table_daily = QTableWidget()
        self.table_daily.setColumnCount(6)
        self.table_daily.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Giờ Vào", "Giờ Ra", "Tổng Giờ", "Trạng Thái"])
        self.table_daily.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_daily.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_daily.setAlternatingRowColors(True)
        self.table_daily.setWordWrap(True)
        self.table_daily.verticalHeader().setDefaultSectionSize(36)
        self.table_daily.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.table_daily)

    # ==================== TAB THÁNG ====================
    def setup_monthly_tab(self):
        layout = QVBoxLayout(self.tab_monthly)
        layout.setContentsMargins(10, 10, 10, 10)

        filter_box = QGroupBox("Chọn tháng thống kê")
        filter_box.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        fl = QHBoxLayout(filter_box)

        fl.addWidget(QLabel("Tháng:"))
        self.spin_month = QSpinBox()
        self.spin_month.setRange(1, 12)
        self.spin_month.setValue(datetime.datetime.now().month)
        self.spin_month.setStyleSheet("padding: 6px; font-size: 13px; min-width: 60px;")
        fl.addWidget(self.spin_month)

        fl.addWidget(QLabel("Năm:"))
        self.spin_year = QSpinBox()
        self.spin_year.setRange(2020, 2030)
        self.spin_year.setValue(datetime.datetime.now().year)
        self.spin_year.setStyleSheet("padding: 6px; font-size: 13px; min-width: 80px;")
        fl.addWidget(self.spin_year)

        btn_filter = QPushButton("🔍 Thống kê")
        btn_filter.setStyleSheet("background:#0f3460; color:white; padding:7px 18px; font-size:13px; border-radius:4px;")
        btn_filter.clicked.connect(self.load_monthly_data)
        fl.addWidget(btn_filter)
        fl.addStretch()
        layout.addWidget(filter_box)

        btn_row = QHBoxLayout()
        btn_export_csv = QPushButton("📥 Xuất CSV")
        btn_export_csv.setStyleSheet("background:#27ae60; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_csv.clicked.connect(lambda: self.export_csv(self.table_monthly))
        btn_export_pdf = QPushButton("📄 Xuất PDF")
        btn_export_pdf.setStyleSheet("background:#e74c3c; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_pdf.clicked.connect(lambda: self.export_pdf(self.table_monthly, "Báo cáo điểm danh tháng"))
        btn_print = QPushButton("🖨️ In báo cáo")
        btn_print.setStyleSheet("background:#8e44ad; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_print.clicked.connect(lambda: self.print_table(self.table_monthly, "Báo cáo điểm danh tháng"))
        btn_row.addWidget(btn_export_csv)
        btn_row.addWidget(btn_export_pdf)
        btn_row.addWidget(btn_print)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.table_monthly = QTableWidget()
        self.table_monthly.setColumnCount(5)
        self.table_monthly.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Ngày Đi Làm", "Ngày Trễ", "Tổng Giờ Làm"])
        self.table_monthly.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_monthly.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_monthly.setAlternatingRowColors(True)
        self.table_monthly.setWordWrap(True)
        self.table_monthly.verticalHeader().setDefaultSectionSize(36)
        self.table_monthly.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.table_monthly)

    # ==================== TAB ĐI TRỄ ====================
    def setup_late_tab(self):
        layout = QVBoxLayout(self.tab_late)
        layout.setContentsMargins(10, 10, 10, 10)

        filter_box = QGroupBox("Bộ lọc")
        filter_box.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        fl = QHBoxLayout(filter_box)
        fl.addWidget(QLabel("Ngày:"))
        self.date_picker_late = QDateEdit()
        self.date_picker_late.setCalendarPopup(True)
        self.date_picker_late.setDate(QDate.currentDate())
        self.date_picker_late.setStyleSheet("padding: 6px; font-size: 13px; min-width: 130px;")
        fl.addWidget(self.date_picker_late)
        btn_filter = QPushButton("🔍 Lọc")
        btn_filter.setStyleSheet("background:#0f3460; color:white; padding:7px 18px; font-size:13px; border-radius:4px;")
        btn_filter.clicked.connect(self.load_late_data)
        fl.addWidget(btn_filter)
        fl.addStretch()
        layout.addWidget(filter_box)

        btn_row = QHBoxLayout()
        btn_export_csv = QPushButton("📥 Xuất CSV")
        btn_export_csv.setStyleSheet("background:#27ae60; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_csv.clicked.connect(lambda: self.export_csv(self.table_late))
        btn_export_pdf = QPushButton("📄 Xuất PDF")
        btn_export_pdf.setStyleSheet("background:#e74c3c; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_pdf.clicked.connect(lambda: self.export_pdf(self.table_late, "Danh sách nhân viên đi trễ"))
        btn_row.addWidget(btn_export_csv)
        btn_row.addWidget(btn_export_pdf)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.table_late = QTableWidget()
        self.table_late.setColumnCount(4)
        self.table_late.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Giờ Vào", "Số Phút Trễ"])
        self.table_late.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_late.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_late.setAlternatingRowColors(True)
        self.table_late.setWordWrap(True)
        self.table_late.verticalHeader().setDefaultSectionSize(36)
        self.table_late.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.table_late)

    # ==================== TAB VẮNG MẶT ====================
    def setup_absent_tab(self):
        layout = QVBoxLayout(self.tab_absent)
        layout.setContentsMargins(10, 10, 10, 10)

        filter_box = QGroupBox("Bộ lọc")
        filter_box.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        fl = QHBoxLayout(filter_box)
        fl.addWidget(QLabel("Ngày:"))
        self.date_picker_absent = QDateEdit()
        self.date_picker_absent.setCalendarPopup(True)
        self.date_picker_absent.setDate(QDate.currentDate())
        self.date_picker_absent.setStyleSheet("padding: 6px; font-size: 13px; min-width: 130px;")
        fl.addWidget(self.date_picker_absent)
        btn_filter = QPushButton("🔍 Lọc")
        btn_filter.setStyleSheet("background:#0f3460; color:white; padding:7px 18px; font-size:13px; border-radius:4px;")
        btn_filter.clicked.connect(self.load_absent_data)
        fl.addWidget(btn_filter)
        fl.addStretch()
        layout.addWidget(filter_box)

        btn_row = QHBoxLayout()
        btn_export_csv = QPushButton("📥 Xuất CSV")
        btn_export_csv.setStyleSheet("background:#27ae60; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_csv.clicked.connect(lambda: self.export_csv(self.table_absent))
        btn_export_pdf = QPushButton("📄 Xuất PDF")
        btn_export_pdf.setStyleSheet("background:#e74c3c; color:white; padding:7px 15px; font-size:13px; border-radius:4px;")
        btn_export_pdf.clicked.connect(lambda: self.export_pdf(self.table_absent, "Danh sách nhân viên vắng mặt"))
        btn_row.addWidget(btn_export_csv)
        btn_row.addWidget(btn_export_pdf)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.table_absent = QTableWidget()
        self.table_absent.setColumnCount(2)
        self.table_absent.setHorizontalHeaderLabels(["Mã NV", "Họ Tên"])
        self.table_absent.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_absent.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_absent.setAlternatingRowColors(True)
        self.table_absent.setWordWrap(True)
        self.table_absent.verticalHeader().setDefaultSectionSize(36)
        self.table_absent.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.table_absent)

    # ==================== TAB BIỂU ĐỒ ====================
    def setup_chart_tab(self):
        layout = QVBoxLayout(self.tab_chart)
        layout.setContentsMargins(10, 10, 10, 10)

        filter_box = QGroupBox("Chọn dữ liệu")
        filter_box.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        fl = QHBoxLayout(filter_box)
        fl.addWidget(QLabel("Ngày:"))
        self.date_picker_chart = QDateEdit()
        self.date_picker_chart.setCalendarPopup(True)
        self.date_picker_chart.setDate(QDate.currentDate())
        self.date_picker_chart.setStyleSheet("padding: 6px; font-size: 13px; min-width: 130px;")
        fl.addWidget(self.date_picker_chart)
        btn_chart = QPushButton("📊 Vẽ Biểu Đồ")
        btn_chart.setStyleSheet("background:#0f3460; color:white; padding:7px 18px; font-size:13px; border-radius:4px;")
        btn_chart.clicked.connect(self.draw_chart)
        fl.addWidget(btn_chart)
        fl.addStretch()
        layout.addWidget(filter_box)

        if MATPLOTLIB_OK:
            self.figure = Figure(figsize=(12, 5), facecolor='#f8f9fa')
            self.canvas = FigureCanvas(self.figure)
            self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            layout.addWidget(self.canvas)
        else:
            lbl = QLabel("⚠️ Cần cài thư viện:\npip install matplotlib")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("font-size: 16px; color: #e74c3c;")
            layout.addWidget(lbl)

    # ==================== LOAD DATA ====================
    def load_daily_data(self):
        selected_date = self.date_picker.date().toString("yyyy-MM-dd")
        records = self.att_model.get_attendance_by_date(selected_date)
        summary = self.att_model.get_daily_summary(selected_date)

        # Cập nhật số liệu nhanh
        colors_map = {"present": "#27ae60", "on_time": "#2980b9", "late": "#e67e22", "absent": "#e74c3c"}
        for key, lbl in self.daily_stats_labels.items():
            lbl.setText(str(summary.get(key, 0)))
            lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {colors_map[key]};")

        # Đổ dữ liệu vào bảng
        self.table_daily.setRowCount(0)
        for row_data in records:
            emp_id = row_data[1]
            full_name = row_data[2]
            check_in = row_data[4] or ""
            check_out = row_data[5] or "Chưa ra"

            # Tính tổng giờ
            total_hours = ""
            if row_data[4] and row_data[5]:
                try:
                    fmt = "%H:%M:%S"
                    dt1 = datetime.datetime.strptime(row_data[4], fmt)
                    dt2 = datetime.datetime.strptime(row_data[5], fmt)
                    diff = (dt2 - dt1).total_seconds() / 3600
                    total_hours = f"{diff:.1f}h"
                except:
                    total_hours = ""

            # Trạng thái
            if check_in and check_in <= "08:00:00":
                status = "✅ Đúng giờ"
            elif check_in:
                status = "⚠️ Đi trễ"
            else:
                status = "❌ Vắng"

            row_idx = self.table_daily.rowCount()
            self.table_daily.insertRow(row_idx)
            for col, val in enumerate([emp_id, full_name, check_in, check_out, total_hours, status]):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table_daily.setItem(row_idx, col, item)
        self.table_daily.resizeRowsToContents()

    def load_monthly_data(self):
        month = self.spin_month.value()
        year = self.spin_year.value()
        records = self.att_model.get_monthly_stats(year, month)
        self.table_monthly.setRowCount(0)
        for row_data in records:
            row_idx = self.table_monthly.rowCount()
            self.table_monthly.insertRow(row_idx)
            for col, val in enumerate(row_data):
                item = QTableWidgetItem(str(val) if val is not None else "0")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table_monthly.setItem(row_idx, col, item)
        self.table_monthly.resizeRowsToContents()

    def load_late_data(self):
        selected_date = self.date_picker_late.date().toString("yyyy-MM-dd")
        records = self.att_model.get_late_employees(selected_date)
        self.table_late.setRowCount(0)
        for row_data in records:
            row_idx = self.table_late.rowCount()
            self.table_late.insertRow(row_idx)
            for col, val in enumerate(row_data):
                item = QTableWidgetItem(str(val) if val is not None else "")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table_late.setItem(row_idx, col, item)
        self.table_late.resizeRowsToContents()

    def load_absent_data(self):
        selected_date = self.date_picker_absent.date().toString("yyyy-MM-dd")
        records = self.att_model.get_absent_employees(selected_date)
        self.table_absent.setRowCount(0)
        for row_data in records:
            row_idx = self.table_absent.rowCount()
            self.table_absent.insertRow(row_idx)
            for col, val in enumerate(row_data):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table_absent.setItem(row_idx, col, item)
        self.table_absent.resizeRowsToContents()

    def draw_chart(self):
        if not MATPLOTLIB_OK:
            QMessageBox.warning(self, "Thiếu thư viện", "Cần cài: pip install matplotlib")
            return
        selected_date = self.date_picker_chart.date().toString("yyyy-MM-dd")
        summary = self.att_model.get_daily_summary(selected_date)
        self.figure.clear()

        # Biểu đồ tròn bên trái
        ax1 = self.figure.add_subplot(1, 2, 1)
        labels = ['Đúng giờ', 'Đi trễ', 'Vắng mặt']
        sizes = [summary['on_time'], summary['late'], summary['absent']]
        clrs = ['#27ae60', '#e67e22', '#e74c3c']
        non_zero = [(l, s, c) for l, s, c in zip(labels, sizes, clrs) if s > 0]
        if non_zero:
            ls, ss, cs = zip(*non_zero)
            ax1.pie(ss, labels=ls, colors=cs, autopct='%1.1f%%', startangle=90,
                    textprops={'fontsize': 11})
            ax1.set_title(f'Tỉ lệ chấm công - {selected_date}', fontsize=13, fontweight='bold', pad=15)
        else:
            ax1.text(0.5, 0.5, 'Không có dữ liệu', ha='center', va='center', fontsize=14)
            ax1.set_title(f'Tỉ lệ chấm công - {selected_date}', fontsize=13, fontweight='bold')

        # Biểu đồ cột bên phải
        ax2 = self.figure.add_subplot(1, 2, 2)
        bar_labels = ['Tổng NV', 'Có mặt', 'Đúng giờ', 'Đi trễ', 'Vắng mặt']
        bar_values = [summary['total'], summary['present'], summary['on_time'], summary['late'], summary['absent']]
        bar_colors = ['#3498db', '#2ecc71', '#27ae60', '#e67e22', '#e74c3c']
        bars = ax2.bar(bar_labels, bar_values, color=bar_colors, edgecolor='white', linewidth=0.5)
        for bar, val in zip(bars, bar_values):
            ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.1,
                     str(val), ha='center', va='bottom', fontweight='bold', fontsize=11)
        ax2.set_title(f'Thống kê chi tiết - {selected_date}', fontsize=13, fontweight='bold', pad=15)
        ax2.set_ylabel('Số nhân viên', fontsize=11)
        ax2.set_ylim(0, max(bar_values) + 2 if max(bar_values) > 0 else 5)
        ax2.grid(axis='y', linestyle='--', alpha=0.5)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)

        self.figure.tight_layout(pad=3)
        self.canvas.draw()

    # ==================== XUẤT FILE ====================
    def export_csv(self, table_widget):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu file CSV", "Bao_Cao.csv", "CSV Files (*.csv)")
        if not path:
            return
        try:
            with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                headers = [table_widget.horizontalHeaderItem(c).text()
                           for c in range(table_widget.columnCount())]
                writer.writerow(headers)
                for row in range(table_widget.rowCount()):
                    row_data = []
                    for col in range(table_widget.columnCount()):
                        item = table_widget.item(row, col)
                        row_data.append(item.text() if item else "")
                    writer.writerow(row_data)
            QMessageBox.information(self, "Thành công", f"Đã xuất CSV:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", str(e))

    def export_pdf(self, table_widget, title_text="Báo cáo"):
        if not REPORTLAB_OK:
            QMessageBox.warning(self, "Thiếu thư viện",
                "Cần cài reportlab:\npip install reportlab")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Lưu file PDF", "BaoCao.pdf", "PDF Files (*.pdf)")
        if not path:
            return
        try:
            doc = SimpleDocTemplate(path, pagesize=A4,
                                    rightMargin=1.5*cm, leftMargin=1.5*cm,
                                    topMargin=2*cm, bottomMargin=2*cm)
            styles = getSampleStyleSheet()
            story = []

            # Tiêu đề
            title_style = ParagraphStyle('Title', parent=styles['Title'],
                                          fontSize=16, spaceAfter=12,
                                          alignment=1)
            story.append(Paragraph(title_text, title_style))
            story.append(Paragraph(
                f"Ngày xuất: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                styles['Normal']))
            story.append(Spacer(1, 0.5*cm))

            # Dữ liệu bảng
            headers = [table_widget.horizontalHeaderItem(c).text()
                       for c in range(table_widget.columnCount())]
            data = [headers]
            for row in range(table_widget.rowCount()):
                row_data = []
                for col in range(table_widget.columnCount()):
                    item = table_widget.item(row, col)
                    row_data.append(item.text() if item else "")
                data.append(row_data)

            col_widths = [(A4[0] - 3*cm) / table_widget.columnCount()] * table_widget.columnCount()
            t = Table(data, colWidths=col_widths, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f3460')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('FONTSIZE', (0, 1), (-1, -1), 11),
            ]))
            story.append(t)
            doc.build(story)
            QMessageBox.information(self, "Thành công", f"Đã xuất PDF:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi PDF", str(e))

    def print_table(self, table_widget, title_text="Báo cáo"):
        if not PRINT_OK:
            QMessageBox.warning(self, "Lỗi", "Không thể in trên hệ thống này.")
            return
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec_() == QPrintDialog.Accepted:
            from PyQt5.QtGui import QTextDocument
            from PyQt5.QtCore import QSizeF

            # Tạo bảng HTML để in - FONT LỚN HƠN
            html = f"<h2 style='text-align:center; font-size:20px; margin-bottom:10px;'>{title_text}</h2>"
            html += f"<p style='text-align:center; font-size:14px; margin-bottom:15px;'>Ngày in: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}</p>"
            html += "<table border='1' cellspacing='0' cellpadding='8' style='width:100%; font-size:13px; border-collapse:collapse; margin-top:10px;'>"
            
            # Header - font lớn, bold
            html += "<tr style='background:#0f3460; color:white; font-weight:bold; font-size:14px; height:30px;'>"
            for col in range(table_widget.columnCount()):
                header = table_widget.horizontalHeaderItem(col)
                html += f"<th style='border:1px solid #0f3460; padding:10px;'>{header.text() if header else ''}</th>"
            html += "</tr>"
            
            # Dữ liệu
            for row in range(table_widget.rowCount()):
                bg = "#f8f9fa" if row % 2 == 0 else "white"
                html += f"<tr style='background:{bg}; height:28px;'>"
                for col in range(table_widget.columnCount()):
                    item = table_widget.item(row, col)
                    html += f"<td style='text-align:center; border:1px solid #dee2e6; padding:8px; font-size:13px;'>{item.text() if item else ''}</td>"
                html += "</tr>"
            html += "</table>"

            doc = QTextDocument()
            doc.setHtml(html)
            doc.setPageSize(QSizeF(printer.pageRect().size()))
            doc.print_(printer)