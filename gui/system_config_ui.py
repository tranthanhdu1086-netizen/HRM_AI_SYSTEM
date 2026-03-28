from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QLineEdit, QFormLayout, QGroupBox,
                             QMessageBox, QSpinBox, QTabWidget, QTextEdit,
                             QComboBox)
from PyQt5.QtCore import Qt

from database.db_connect import DatabaseConnect
import sqlite3


class SystemConfigUI(QWidget):
    """Giao diện cấu hình hệ thống"""
    def __init__(self):
        super().__init__()
        self.db = DatabaseConnect()
        self.setup_ui()
        self.load_config()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        title = QLabel("⚙️ CẤU HÌNH HỆ THỐNG")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1a1a2e;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #dee2e6; background: white; border-radius: 4px; }
            QTabBar::tab { padding: 8px 12px; font-size: 12px; font-weight: bold;
                           background: #f8f9fa; border: 1px solid #dee2e6; border-bottom: none;
                           border-radius: 4px 4px 0 0; min-width: 0px; }
            QTabBar::tab:selected { background: white; color: #0f3460; border-bottom: 2px solid #e94560; }
            QTabBar { alignment: left; }
        """)

        # Tab 1: Cấu hình hệ thống
        tab_sys = QWidget()
        self._build_sys_tab(tab_sys)
        self.tabs.addTab(tab_sys, "⚙️ Hệ thống")

        # Tab 2: Email
        tab_email = QWidget()
        self._build_email_tab(tab_email)
        self.tabs.addTab(tab_email, "📧 Email")

        # Tab 3: Xem tất cả config
        tab_all = QWidget()
        self._build_all_tab(tab_all)
        self.tabs.addTab(tab_all, "🗂️ Tất cả")

        layout.addWidget(self.tabs)

    def _build_sys_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # Thời gian làm việc
        grp_time = QGroupBox("🕐 Cài đặt Giờ làm việc")
        grp_time.setStyleSheet("QGroupBox { font-size: 13px; font-weight: bold; }")
        form_time = QFormLayout(grp_time)
        self.txt_start = QLineEdit(); self.txt_start.setPlaceholderText("VD: 08:00:00")
        self.txt_end = QLineEdit(); self.txt_end.setPlaceholderText("VD: 17:00:00")
        self.txt_late = QLineEdit(); self.txt_late.setPlaceholderText("VD: 15 (phút)")
        form_time.addRow("Giờ bắt đầu làm việc:", self.txt_start)
        form_time.addRow("Giờ kết thúc làm việc:", self.txt_end)
        form_time.addRow("Số phút cho phép trễ:", self.txt_late)
        layout.addWidget(grp_time)

        # AI & Camera
        grp_ai = QGroupBox("🤖 Cài đặt AI & Camera")
        grp_ai.setStyleSheet("QGroupBox { font-size: 13px; font-weight: bold; }")
        form_ai = QFormLayout(grp_ai)
        self.txt_confidence = QLineEdit(); self.txt_confidence.setPlaceholderText("VD: 65")
        self.txt_cooldown = QLineEdit(); self.txt_cooldown.setPlaceholderText("VD: 60 (giây)")
        form_ai.addRow("Ngưỡng nhận diện AI (%):", self.txt_confidence)
        form_ai.addRow("Cooldown giữa 2 lần quét (s):", self.txt_cooldown)
        layout.addWidget(grp_ai)

        btn_save = QPushButton("💾 Lưu cấu hình")
        btn_save.setStyleSheet("background:#27ae60; color:white; padding:10px; font-weight:bold; border-radius:4px; font-size:14px;")
        btn_save.clicked.connect(self.save_config)
        layout.addWidget(btn_save)
        layout.addStretch()

    def _build_email_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(14)

        # === GỬI EMAIL NHANH ===
        grp_send = QGroupBox("✉️ Gửi Email nhanh")
        grp_send.setStyleSheet("QGroupBox { font-size: 14px; font-weight: bold; color: #0f3460; }")
        form_send = QFormLayout(grp_send)
        form_send.setSpacing(10)

        self.txt_receiver_emails = QLineEdit()
        self.txt_receiver_emails.setPlaceholderText("Nhập email người nhận, VD: ten@gmail.com")
        self.txt_receiver_emails.setStyleSheet("padding: 10px; font-size: 14px; border: 2px solid #3498db; border-radius: 5px;")
        form_send.addRow("📥 Gửi đến:", self.txt_receiver_emails)

        self.txt_quick_subject = QLineEdit()
        self.txt_quick_subject.setText("[HRM] Thông báo từ Hệ thống Nhân sự")
        self.txt_quick_subject.setStyleSheet("padding: 8px; font-size: 13px; border: 1px solid #ccc; border-radius: 4px;")
        form_send.addRow("📝 Tiêu đề:", self.txt_quick_subject)

        self.txt_quick_body = QTextEdit()
        self.txt_quick_body.setPlaceholderText("Nhập nội dung email tại đây...")
        self.txt_quick_body.setFixedHeight(100)
        self.txt_quick_body.setStyleSheet("padding: 8px; font-size: 13px; border: 1px solid #ccc; border-radius: 4px;")
        form_send.addRow("💬 Nội dung:", self.txt_quick_body)

        btn_send = QPushButton("📨 Gửi ngay!")
        btn_send.setStyleSheet("""
            QPushButton { background: #e94560; color: white; padding: 12px 30px;
                          font-size: 15px; font-weight: bold; border-radius: 6px; }
            QPushButton:hover { background: #c0392b; }
        """)
        btn_send.clicked.connect(self.send_custom_email)
        form_send.addRow("", btn_send)
        layout.addWidget(grp_send)

        # === Nút gửi thông báo tự động ===
        grp_auto = QGroupBox("⚡ Gửi thông báo tự động (lấy dữ liệu hôm nay)")
        grp_auto.setStyleSheet("QGroupBox { font-size: 12px; font-weight: bold; color: #555; }")
        auto_row = QHBoxLayout(grp_auto)

        btn_late = QPushButton("⚠️ Gửi DS đi trễ")
        btn_late.setStyleSheet("background:#e67e22; color:white; padding:8px 12px; font-size:12px; border-radius:4px;")
        btn_late.clicked.connect(self.send_late_alert_now)

        btn_absent = QPushButton("❌ Gửi DS vắng mặt")
        btn_absent.setStyleSheet("background:#e74c3c; color:white; padding:8px 12px; font-size:12px; border-radius:4px;")
        btn_absent.clicked.connect(self.send_absent_alert_now)

        btn_report = QPushButton("📊 Gửi báo cáo tổng hợp")
        btn_report.setStyleSheet("background:#0f3460; color:white; padding:8px 12px; font-size:12px; border-radius:4px;")
        btn_report.clicked.connect(self.send_daily_report_now)

        auto_row.addWidget(btn_late)
        auto_row.addWidget(btn_absent)
        auto_row.addWidget(btn_report)
        auto_row.addStretch()
        layout.addWidget(grp_auto)

        # === CÀI ĐẶT APP PASSWORD (chỉ 1 lần) ===
        grp_setup = QGroupBox("🔐 Cài đặt App Password (chỉ cần làm 1 lần)")
        grp_setup.setStyleSheet("QGroupBox { font-size: 12px; font-weight: bold; color: #0f3460; }")
        form_setup = QFormLayout(grp_setup)
        form_setup.setSpacing(8)

        # Gmail gửi - mặc định
        self.txt_sender_email = QLineEdit("thanhduong511@gmail.com")
        self.txt_sender_email.setStyleSheet("padding: 7px; font-size: 13px; border: 1px solid #ccc; border-radius: 4px;")
        form_setup.addRow("📧 Gmail gửi:", self.txt_sender_email)

        # App Password
        self.txt_app_password = QLineEdit()
        self.txt_app_password.setEchoMode(QLineEdit.Password)
        self.txt_app_password.setPlaceholderText("Dán App Password vào đây (16 ký tự)")
        self.txt_app_password.setStyleSheet("padding: 7px; font-size: 13px; border: 1px solid #ccc; border-radius: 4px;")
        form_setup.addRow("🔑 App Password:", self.txt_app_password)

        # Hướng dẫn
        hint = QLabel("""💡 Cách tạo App Password:
1. Vào myaccount.google.com → Bảo mật
2. Bật Xác minh 2 bước (2FA)
3. Tìm mục 'App Passwords' → Tạo mới
4. Copy 16 ký tự và dán vào ô trên""")
        hint.setStyleSheet("font-size: 11px; color: #e67e22; padding: 4px; background: #fff8e1; border-radius: 4px;")
        hint.setWordWrap(True)
        form_setup.addRow("", hint)

        # Trạng thái
        self.lbl_email_status = QLabel("")
        self.lbl_email_status.setStyleSheet("font-size: 12px; color: #27ae60; font-weight: bold;")
        form_setup.addRow("", self.lbl_email_status)

        btn_row = QHBoxLayout()
        btn_save_pass = QPushButton("💾 Lưu App Password")
        btn_save_pass.setStyleSheet("background:#27ae60; color:white; padding:8px 18px; font-size:12px; font-weight:bold; border-radius:4px;")
        btn_save_pass.clicked.connect(self.save_app_password)

        btn_test = QPushButton("🔌 Test kết nối")
        btn_test.setStyleSheet("background:#3498db; color:white; padding:8px 18px; font-size:12px; font-weight:bold; border-radius:4px;")
        btn_test.clicked.connect(self.test_email_connection)

        btn_row.addWidget(btn_save_pass)
        btn_row.addWidget(btn_test)
        btn_row.addStretch()
        form_setup.addRow("", btn_row)
        layout.addWidget(grp_setup)
        layout.addStretch()

    def _build_all_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(10, 10, 10, 10)
        label = QLabel("Tất cả cấu hình trong cơ sở dữ liệu:")
        label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(label)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Khóa", "Giá trị", "Mô tả"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

    def load_config(self):
        try:
            conn = self.db.create_connection()
            cur = conn.cursor()
            cur.execute("SELECT ConfigKey, ConfigValue, Description FROM SystemConfig")
            rows = cur.fetchall()
            self.db.close_connection()

            cfg = {r[0]: r[1] for r in rows}
            self.txt_start.setText(cfg.get("work_start_time", "08:00:00"))
            self.txt_end.setText(cfg.get("work_end_time", "17:00:00"))
            self.txt_late.setText(cfg.get("late_threshold_minutes", "15"))
            self.txt_confidence.setText(cfg.get("ai_confidence_threshold", "65"))
            self.txt_cooldown.setText(cfg.get("cooldown_seconds", "60"))

            # Load email sender nếu đã lưu
            saved_sender = cfg.get("email_sender", "thanhduong511@gmail.com")
            self.txt_sender_email.setText(saved_sender)
            if cfg.get("email_password"):
                self.lbl_email_status.setText(f"✅ Đã cài đặt! Gmail: {saved_sender}")
            else:
                self.lbl_email_status.setText("⚠️ Chưa có App Password - cần cài đặt")

            self.table.setRowCount(0)
            for i, row in enumerate(rows):
                self.table.insertRow(i)
                for j in range(3):
                    item = QTableWidgetItem(str(row[j]) if row[j] else "")
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                    self.table.setItem(i, j, item)
            self.table.resizeRowsToContents()
        except Exception as e:
            print(f"Lỗi load config: {e}")

    def save_config(self):
        updates = {
            "work_start_time": self.txt_start.text().strip(),
            "work_end_time": self.txt_end.text().strip(),
            "late_threshold_minutes": self.txt_late.text().strip(),
            "ai_confidence_threshold": self.txt_confidence.text().strip(),
            "cooldown_seconds": self.txt_cooldown.text().strip(),
        }
        self._save_to_db(updates)
        QMessageBox.information(self, "Thành công", "Đã lưu cấu hình hệ thống!")
        self.load_config()

    def _save_to_db(self, updates):
        try:
            conn = self.db.create_connection()
            cur = conn.cursor()
            for key, value in updates.items():
                if value is not None:
                    cur.execute("INSERT OR REPLACE INTO SystemConfig(ConfigKey, ConfigValue) VALUES(?,?)", (key, value))
            conn.commit()
            self.db.close_connection()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", str(e))

    def save_app_password(self):
        sender = self.txt_sender_email.text().strip()
        app_pass = self.txt_app_password.text().strip()
        if not sender:
            QMessageBox.warning(self, "Thiếu", "Nhập Gmail gửi!")
            return
        if not app_pass:
            QMessageBox.warning(self, "Thiếu", "Nhập App Password!")
            return
        self._save_to_db({
            "email_smtp_server": "smtp.gmail.com",
            "email_smtp_port": "587",
            "email_sender": sender,
            "email_password": app_pass,
        })
        self.txt_app_password.clear()
        self.lbl_email_status.setText(f"✅ Đã lưu! Gmail: {sender}")
        QMessageBox.information(self, "✅ Xong", f"App Password đã lưu cho {sender}!\nGiờ bạn có thể gửi email.")
        self.load_config()

    def _get_email_notifier(self):
        from gui.email_notification import EmailNotification
        try:
            conn = self.db.create_connection()
            cur = conn.cursor()
            cur.execute("SELECT ConfigKey, ConfigValue FROM SystemConfig WHERE ConfigKey IN ('email_sender','email_password')")
            cfg = {r[0]: r[1] for r in cur.fetchall()}
            self.db.close_connection()
        except:
            cfg = {}
        return EmailNotification(
            smtp_server="smtp.gmail.com",
            smtp_port=587,
            sender_email=cfg.get("email_sender", "thanhduong511@gmail.com"),
            sender_password=cfg.get("email_password", ""),
        )

    def _get_receivers(self):
        raw = self.txt_receiver_emails.text().strip()
        return [e.strip() for e in raw.split(",") if e.strip()]

    def send_custom_email(self):
        """Nút Gửi ngay - gửi email tùy chỉnh"""
        receivers = self._get_receivers()
        if not receivers:
            QMessageBox.warning(self, "Thiếu email", "📥 Nhập email người nhận!")
            self.txt_receiver_emails.setFocus()
            return
        subject = self.txt_quick_subject.text().strip() or "[HRM] Thông báo"
        body = self.txt_quick_body.toPlainText().strip()
        if not body:
            QMessageBox.warning(self, "Thiếu nội dung", "💬 Nhập nội dung email!")
            self.txt_quick_body.setFocus()
            return
        notifier = self._get_email_notifier()
        success, msg = notifier.send_custom(receivers, subject, body)
        if success:
            self.txt_quick_body.clear()
            QMessageBox.information(self, "✅ Đã gửi", f"Email đã gửi tới:\n{', '.join(receivers)}")
        else:
            QMessageBox.critical(self, "Lỗi gửi", f"❌ {msg}")

    def test_email_connection(self):
        notifier = self._get_email_notifier()
        success, msg = notifier.test_connection()
        if success:
            QMessageBox.information(self, "OK", f"✅ {msg}")
        else:
            QMessageBox.critical(self, "Lỗi", f"❌ {msg}")

    def send_late_alert_now(self):
        from database.attendance_model import AttendanceModel
        import datetime
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        att_model = AttendanceModel()
        late_list = att_model.get_late_employees(today)
        if not late_list:
            QMessageBox.information(self, "OK", "Hôm nay không có nhân viên đi trễ.")
            return
        receivers = self._get_receivers()
        if not receivers:
            QMessageBox.warning(self, "Thiếu email", "Nhập email người nhận trước!")
            return
        notifier = self._get_email_notifier()
        success, msg = notifier.send_late_alert(receivers, late_list)
        if success:
            QMessageBox.information(self, "✅", msg)
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def send_absent_alert_now(self):
        from database.attendance_model import AttendanceModel
        import datetime
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        att_model = AttendanceModel()
        absent_list = att_model.get_absent_employees(today)
        if not absent_list:
            QMessageBox.information(self, "OK", "Hôm nay không có nhân viên vắng mặt.")
            return
        receivers = self._get_receivers()
        if not receivers:
            QMessageBox.warning(self, "Thiếu email", "Nhập email người nhận trước!")
            return
        notifier = self._get_email_notifier()
        success, msg = notifier.send_absent_alert(receivers, absent_list)
        if success:
            QMessageBox.information(self, "✅", msg)
        else:
            QMessageBox.critical(self, "Lỗi", msg)

    def send_daily_report_now(self):
        from database.attendance_model import AttendanceModel
        import datetime
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        att_model = AttendanceModel()
        summary = att_model.get_daily_summary(today)
        receivers = self._get_receivers()
        if not receivers:
            QMessageBox.warning(self, "Thiếu email", "Nhập email người nhận trước!")
            return
        notifier = self._get_email_notifier()
        success, msg = notifier.send_report_email(receivers, summary)
        if success:
            QMessageBox.information(self, "✅", msg)
        else:
            QMessageBox.critical(self, "Lỗi", msg)
