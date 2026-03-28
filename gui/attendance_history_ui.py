import csv
import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QLineEdit, QDateEdit, QFileDialog, QMessageBox)
from PyQt5.QtCore import QDate, Qt

from database.attendance_model import AttendanceModel

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

class AttendanceHistoryUI(QWidget):
    """Lịch sử & Tìm kiếm điểm danh - Phase 4 Feature 44-45"""
    def __init__(self, role="Employee"):
        super().__init__()
        self.role = role
        self.att_model = AttendanceModel()
        self.setup_ui()
        
        # Kiểm tra quyền truy cập
        if self.role not in ["Employee", "Manager"]:
            self.search()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Kiểm tra quyền truy cập
        if self.role in ["Employee", "Manager"]:
            icon = QLabel("🚫")
            icon.setAlignment(Qt.AlignCenter)
            icon.setStyleSheet("font-size: 100px;")
            layout.addWidget(icon)
            
            title = QLabel("TRUY CẬP BỊ TỪ CHỐI")
            title.setAlignment(Qt.AlignCenter)
            title.setStyleSheet("font-size: 28px; font-weight: bold; color: #c0392b; margin-top: 20px;")
            layout.addWidget(title)
            
            msg = QLabel("Quyền truy cập bị từ chối!\n\nChỉ Admin và HR mới có thể xem lịch sử điểm danh.\n\nVui lòng liên hệ quản lý để được hỗ trợ.")
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet("font-size: 16px; color: #7f8c8d; margin-top: 20px; line-height: 1.5;")
            layout.addWidget(msg)
            
            layout.addStretch()
            return

        title = QLabel("📋 LỊCH SỬ ĐIỂM DANH")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Khu vực tìm kiếm
        filter_layout = QHBoxLayout()

        lbl_from = QLabel("Từ ngày:")
        filter_layout.addWidget(lbl_from)
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        # Mặc định: từ đầu tháng
        first_day = QDate.currentDate().addDays(1 - QDate.currentDate().day())
        self.date_from.setDate(first_day)
        self.date_from.setStyleSheet("padding: 5px;")
        filter_layout.addWidget(self.date_from)

        lbl_to = QLabel("Đến ngày:")
        filter_layout.addWidget(lbl_to)
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setStyleSheet("padding: 5px;")
        filter_layout.addWidget(self.date_to)

        lbl_emp = QLabel("Mã / Tên NV:")
        filter_layout.addWidget(lbl_emp)
        self.txt_emp = QLineEdit()
        self.txt_emp.setPlaceholderText("Nhập mã hoặc tên...")
        self.txt_emp.setStyleSheet("padding: 5px;")
        filter_layout.addWidget(self.txt_emp)

        btn_search = QPushButton("🔍 Tìm kiếm")
        btn_search.setStyleSheet("background-color: #3498db; color: white; padding: 8px 15px; font-weight: bold; border-radius: 4px;")
        btn_search.clicked.connect(self.search)
        filter_layout.addWidget(btn_search)

        btn_export = QPushButton("📥 Xuất Excel")
        btn_export.setStyleSheet("background-color: #27ae60; color: white; padding: 8px 15px; font-weight: bold; border-radius: 4px;")
        btn_export.clicked.connect(self.export_csv)
        filter_layout.addWidget(btn_export)

        btn_export_pdf = QPushButton("📄 Xuất PDF")
        btn_export_pdf.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px 15px; font-weight: bold; border-radius: 4px;")
        btn_export_pdf.clicked.connect(self.export_pdf)
        filter_layout.addWidget(btn_export_pdf)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Kết quả
        self.lbl_count = QLabel("Kết quả: 0 bản ghi")
        self.lbl_count.setStyleSheet("font-size: 13px; color: #7f8c8d; margin-top: 5px;")
        layout.addWidget(self.lbl_count)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Ngày", "Giờ Vào", "Giờ Ra", "Tổng Giờ", "Trạng Thái"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.table)


    def search(self):
        start = self.date_from.date().toString("yyyy-MM-dd")
        end   = self.date_to.date().toString("yyyy-MM-dd")
        emp   = self.txt_emp.text().strip()

        records = self.att_model.get_attendance_history(
            start_date=start, end_date=end,
            emp_id=emp if emp else None
        )

        self.table.setRowCount(0)
        self.lbl_count.setText(f"Kết quả: {len(records)} bản ghi")

        work_start = "08:00:00"
        for i, row in enumerate(records):
            emp_id   = row[1]
            emp_name = row[2]
            date     = row[3]
            in_time  = row[4] or "--"
            out_time = row[5] or "Chưa ra"
            check_in = row[4] or ""

            # Tính tổng giờ
            total_hours = ""
            if row[4] and row[5]:
                try:
                    fmt = "%H:%M:%S"
                    dt1 = datetime.datetime.strptime(row[4], fmt)
                    dt2 = datetime.datetime.strptime(row[5], fmt)
                    diff = (dt2 - dt1).total_seconds() / 3600
                    if diff >= 0:
                        total_hours = f"{diff:.1f}h"
                except:
                    total_hours = ""

            if check_in and check_in > work_start:
                status = "⏰ Đi trễ"
            elif check_in:
                status = "✅ Đúng giờ"
            else:
                status = "❌ Vắng"

            self.table.insertRow(i)
            for col, val in enumerate([emp_id, emp_name, date, in_time, out_time, total_hours, status]):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(i, col, item)
        self.table.resizeRowsToContents()


    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu file", "lich_su_diem_danh.csv", "CSV (*.csv)")
        if not path:
            return
        try:
            with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                w = csv.writer(f)
                headers = [self.table.horizontalHeaderItem(c).text() for c in range(self.table.columnCount())]
                w.writerow(headers)
                for r in range(self.table.rowCount()):
                    w.writerow([
                        (self.table.item(r, c).text() if self.table.item(r, c) else "")
                        for c in range(self.table.columnCount())
                    ])
            QMessageBox.information(self, "Thành công", f"Đã lưu file:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", str(e))

    def export_pdf(self):
        if not REPORTLAB_OK:
            QMessageBox.warning(self, "Thiếu thư viện", 
                "Cần cài reportlab:\npip install reportlab")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Lưu file PDF", "lich_su_diem_danh.pdf", "PDF Files (*.pdf)")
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
            story.append(Paragraph("📋 LỊCH SỬ ĐIỂM DANH", title_style))
            story.append(Paragraph(
                f"Ngày xuất: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                styles['Normal']))
            story.append(Spacer(1, 0.5*cm))

            # Dữ liệu bảng
            headers = [self.table.horizontalHeaderItem(c).text() for c in range(self.table.columnCount())]
            data = [headers]
            for row in range(self.table.rowCount()):
                row_data = []
                for col in range(self.table.columnCount()):
                    item = self.table.item(row, col)
                    row_data.append(item.text() if item else "")
                data.append(row_data)

            col_widths = [(A4[0] - 3*cm) / self.table.columnCount()] * self.table.columnCount()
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
