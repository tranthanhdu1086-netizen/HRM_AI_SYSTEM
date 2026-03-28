import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QComboBox, QDateEdit, QGroupBox,
                             QTabWidget, QSizePolicy)
from PyQt5.QtCore import Qt, QDate

from database.attendance_model import AttendanceModel
from database.employee_model import EmployeeModel
from database.department_model import DepartmentModel


class ManagerUI(QWidget):
    """Giao diện tổng hợp dành cho Manager - Chức năng 46-50"""
    def __init__(self):
        super().__init__()
        self.att_model = AttendanceModel()
        self.emp_model = EmployeeModel()
        try:
            self.dept_model = DepartmentModel()
        except Exception:
            self.dept_model = None
        self.setup_ui()
        self.load_departments()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        title = QLabel("📊 TỔNG HỢP QUẢN LÝ NHÂN SỰ")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1a1a2e;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Khu vực thống kê nhanh
        stats_row = QHBoxLayout()
        self.lbl_total_emp = self._stat_box("👥 Tổng NV", "0", "#3498db")
        self.lbl_present = self._stat_box("✅ Có mặt hôm nay", "0", "#27ae60")
        self.lbl_absent = self._stat_box("❌ Vắng mặt", "0", "#e74c3c")
        self.lbl_late = self._stat_box("⏰ Đi trễ", "0", "#e67e22")
        self.lbl_total_hours = self._stat_box("🕐 Tổng giờ làm hôm nay", "0h", "#8e44ad")
        for box in [self.lbl_total_emp, self.lbl_present, self.lbl_absent,
                    self.lbl_late, self.lbl_total_hours]:
            stats_row.addWidget(box)
        layout.addLayout(stats_row)

        # Bộ lọc
        filter_box = QGroupBox("Bộ lọc")
        filter_box.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        fl = QHBoxLayout(filter_box)

        fl.addWidget(QLabel("Phòng ban:"))
        self.cb_dept = QComboBox()
        self.cb_dept.setStyleSheet("padding: 6px; font-size: 13px; min-width: 150px;")
        fl.addWidget(self.cb_dept)

        fl.addWidget(QLabel("Ngày:"))
        self.date_picker = QDateEdit()
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.setStyleSheet("padding: 6px; font-size: 13px;")
        fl.addWidget(self.date_picker)

        btn_refresh = QPushButton("🔄 Làm mới")
        btn_refresh.setStyleSheet("background:#0f3460; color:white; padding:7px 16px; font-size:13px; border-radius:4px;")
        btn_refresh.clicked.connect(self.load_data)
        fl.addWidget(btn_refresh)
        fl.addStretch()
        layout.addWidget(filter_box)

        # Tabs chi tiết
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #dee2e6; background: white; }
            QTabBar::tab { padding: 8px 16px; font-size: 13px; font-weight: bold;
                           background: #f8f9fa; border: 1px solid #dee2e6; border-bottom: none; }
            QTabBar::tab:selected { background: white; color: #0f3460; border-bottom: 2px solid #e94560; }
        """)

        # Tab: Chi tiết điểm danh
        tab_attendance = QWidget()
        t1 = QVBoxLayout(tab_attendance)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Phòng Ban", "Giờ Vào", "Giờ Ra", "Trạng Thái"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.setStyleSheet("font-size: 13px;")
        t1.addWidget(self.table)
        self.tabs.addTab(tab_attendance, "📋 Chi tiết")

        # Tab: Nhân viên đi trễ
        tab_late = QWidget()
        t2 = QVBoxLayout(tab_late)
        self.table_late = QTableWidget(0, 4)
        self.table_late.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Giờ Vào", "Phút Trễ"])
        self.table_late.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_late.setAlternatingRowColors(True)
        self.table_late.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_late.setWordWrap(True)
        self.table_late.verticalHeader().setDefaultSectionSize(36)
        self.table_late.setStyleSheet("font-size: 13px;")
        t2.addWidget(self.table_late)
        self.tabs.addTab(tab_late, "⏰ Đi trễ")

        # Tab: Nhân viên vắng
        tab_absent = QWidget()
        t3 = QVBoxLayout(tab_absent)
        self.table_absent = QTableWidget(0, 3)
        self.table_absent.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Phòng Ban"])
        self.table_absent.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_absent.setAlternatingRowColors(True)
        self.table_absent.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_absent.setWordWrap(True)
        self.table_absent.verticalHeader().setDefaultSectionSize(36)
        self.table_absent.setStyleSheet("font-size: 13px;")
        t3.addWidget(self.table_absent)
        self.tabs.addTab(tab_absent, "❌ Vắng mặt")

        # Tab: Tổng giờ làm
        tab_hours = QWidget()
        t4 = QVBoxLayout(tab_hours)
        self.table_hours = QTableWidget(0, 3)
        self.table_hours.setHorizontalHeaderLabels(["Mã NV", "Họ Tên", "Tổng Giờ Làm"])
        self.table_hours.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_hours.setAlternatingRowColors(True)
        self.table_hours.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_hours.setWordWrap(True)
        self.table_hours.verticalHeader().setDefaultSectionSize(36)
        self.table_hours.setStyleSheet("font-size: 13px;")
        t4.addWidget(self.table_hours)
        self.tabs.addTab(tab_hours, "🕐 Tổng giờ làm")

        layout.addWidget(self.tabs)

    def _stat_box(self, label, value, color):
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{ background: {color}; border-radius: 10px; }}
        """)
        vl = QVBoxLayout(widget)
        lbl_val = QLabel(value)
        lbl_val.setObjectName("value")
        lbl_val.setStyleSheet("font-size: 26px; font-weight: bold; color: white; background: transparent;")
        lbl_val.setAlignment(Qt.AlignCenter)
        lbl_title = QLabel(label)
        lbl_title.setStyleSheet("font-size: 11px; color: rgba(255,255,255,0.9); background: transparent;")
        lbl_title.setAlignment(Qt.AlignCenter)
        vl.addWidget(lbl_val)
        vl.addWidget(lbl_title)
        return widget

    def _update_stat(self, widget, value):
        lbl = widget.findChild(QLabel, "value")
        if lbl:
            lbl.setText(str(value))

    def load_departments(self):
        self.cb_dept.clear()
        self.cb_dept.addItem("-- Tất cả phòng ban --", userData=None)
        if self.dept_model:
            try:
                depts = self.dept_model.get_all_departments()
                for d in depts:
                    self.cb_dept.addItem(d[1], userData=d[0])
            except Exception:
                pass

    def load_data(self):
        selected_date = self.date_picker.date().toString("yyyy-MM-dd")
        selected_dept_id = self.cb_dept.currentData()
        work_start = "08:00:00"

        # Lấy tất cả nhân viên
        all_employees = self.emp_model.get_all_employees()
        if selected_dept_id:
            all_employees = [e for e in all_employees if len(e) > 3 and e[6] == selected_dept_id]
        total = len(all_employees) if all_employees else 0

        # Lấy bản ghi điểm danh
        records = self.att_model.get_attendance_by_date(selected_date)

        # Tính stats
        present_ids = set(r[1] for r in records) if records else set()
        present = len(present_ids)
        absent = total - present
        late = sum(1 for r in records if r[4] and r[4] > work_start) if records else 0

        # Tổng giờ làm
        total_hours = 0.0
        for r in (records or []):
            if r[4] and r[5]:
                try:
                    fmt = "%H:%M:%S"
                    dt1 = datetime.datetime.strptime(r[4], fmt)
                    dt2 = datetime.datetime.strptime(r[5], fmt)
                    diff = (dt2 - dt1).total_seconds() / 3600
                    if diff > 0:
                        total_hours += diff
                except:
                    pass

        self._update_stat(self.lbl_total_emp, total)
        self._update_stat(self.lbl_present, present)
        self._update_stat(self.lbl_absent, absent)
        self._update_stat(self.lbl_late, late)
        self._update_stat(self.lbl_total_hours, f"{total_hours:.1f}h")

        # Map phòng ban
        dept_map = {}
        if self.dept_model:
            try:
                for d in self.dept_model.get_all_departments():
                    dept_map[d[0]] = d[1]
            except:
                pass
        emp_dept_map = {}
        if all_employees:
            for e in all_employees:
                dept_id = e[6] if len(e) > 6 else None
                emp_dept_map[e[0]] = dept_map.get(dept_id, "--") if dept_id else "--"

        # === Tab 1: Chi tiết điểm danh ===
        self.table.setRowCount(0)
        for i, row in enumerate(records or []):
            emp_id = row[1]
            dept_name = emp_dept_map.get(emp_id, "--")
            in_time = row[4] or "--"
            out_time = row[5] or "Chưa ra"
            status = "⏰ Đi trễ" if (row[4] and row[4] > work_start) else ("✅ Đúng giờ" if row[4] else "❌ Vắng")
            self.table.insertRow(i)
            for col, val in enumerate([emp_id, row[2], dept_name, in_time, out_time, status]):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(i, col, item)
        self.table.resizeRowsToContents()

        # === Tab 2: Đi trễ ===
        late_records = self.att_model.get_late_employees(selected_date, work_start)
        self.table_late.setRowCount(0)
        for i, r in enumerate(late_records or []):
            self.table_late.insertRow(i)
            for col, val in enumerate(r):
                item = QTableWidgetItem(str(val) if val is not None else "")
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table_late.setItem(i, col, item)
        self.table_late.resizeRowsToContents()

        # === Tab 3: Vắng mặt ===
        absent_records = self.att_model.get_absent_employees(selected_date)
        self.table_absent.setRowCount(0)
        for i, r in enumerate(absent_records or []):
            emp_id = r[0]
            dept_name = emp_dept_map.get(emp_id, "--")
            self.table_absent.insertRow(i)
            for col, val in enumerate([emp_id, r[1], dept_name]):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table_absent.setItem(i, col, item)
        self.table_absent.resizeRowsToContents()

        # === Tab 4: Tổng giờ ===
        self.table_hours.setRowCount(0)
        for i, row in enumerate(records or []):
            if row[4] and row[5]:
                try:
                    fmt = "%H:%M:%S"
                    dt1 = datetime.datetime.strptime(row[4], fmt)
                    dt2 = datetime.datetime.strptime(row[5], fmt)
                    hrs = (dt2 - dt1).total_seconds() / 3600
                    self.table_hours.insertRow(self.table_hours.rowCount())
                    self.table_hours.setItem(self.table_hours.rowCount()-1, 0, QTableWidgetItem(str(row[1])))
                    self.table_hours.setItem(self.table_hours.rowCount()-1, 1, QTableWidgetItem(str(row[2])))
                    self.table_hours.setItem(self.table_hours.rowCount()-1, 2, QTableWidgetItem(f"{hrs:.2f}h"))
                except:
                    pass
