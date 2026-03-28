import cv2
import os
import shutil
import numpy as np
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QComboBox, QMessageBox, QFrame,
                             QTabWidget, QTableWidget, QTableWidgetItem,
                             QHeaderView, QProgressBar, QGroupBox, QSpinBox)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
from database.employee_model import EmployeeModel
from ai.face_recognizer import AI_FaceRecognizer


class FaceRegisterUI(QWidget):
    """Quản lý dữ liệu khuôn mặt AI - Chức năng 26-35"""
    def __init__(self):
        super().__init__()
        self.emp_model = EmployeeModel()
        # Khởi tạo AI_FaceRecognizer với confidence_threshold mặc định 55
        self.recognizer = AI_FaceRecognizer(confidence_threshold=55)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        self.camera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.is_capturing = False
        self.sample_num = 0
        self.max_samples = 50
        self.current_emp_id = ""

        if not os.path.exists('dataset'):
            os.makedirs('dataset')

        self.setup_ui()
        self.load_employees_to_combo()
        self.refresh_face_table()
        
        # Auto-refresh danh sách NV khi chuyển tab
        self.tabs.currentChanged.connect(self.on_tab_changed)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        title = QLabel("📷 QUẢN LÝ DỮ LIỆU KHUÔN MẶT AI")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1a1a2e;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #dee2e6; background: white; }
            QTabBar::tab { padding: 8px 12px; font-size: 12px; font-weight: bold;
                           background: #f8f9fa; border: 1px solid #dee2e6; border-bottom: none;
                           min-width: 0px; }
            QTabBar::tab:selected { background: white; color: #0f3460; border-bottom: 2px solid #e94560; }
            QTabBar { alignment: left; }
        """)

        # Tab 1: Đăng ký & Huấn luyện
        tab_register = QWidget()
        self._build_register_tab(tab_register)
        self.tabs.addTab(tab_register, "📸 Đăng ký")

        # Tab 2: Quản lý dữ liệu
        tab_manage = QWidget()
        self._build_manage_tab(tab_manage)
        self.tabs.addTab(tab_manage, "🗂️ Quản lý")

        # Tab 3: Kiểm tra / So sánh
        tab_verify = QWidget()
        self._build_verify_tab(tab_verify)
        self.tabs.addTab(tab_verify, "🔍 Kiểm tra")

        # Tab 4: AI Nâng cao
        tab_advanced = QWidget()
        self._build_advanced_tab(tab_advanced)
        self.tabs.addTab(tab_advanced, "🧠 AI Nâng cao")

        layout.addWidget(self.tabs)

    # ==================== TAB 1: ĐĂNG KÝ ====================
    def _build_register_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(10, 10, 10, 10)

        # Camera view
        cam_layout = QHBoxLayout()
        cam_layout.addStretch()
        self.camera_label = QLabel("Màn hình Camera")
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setFrameShape(QFrame.Box)
        self.camera_label.setStyleSheet("background:#000; color:#fff; font-size:16px;")
        self.camera_label.setFixedSize(640, 420)
        cam_layout.addWidget(self.camera_label)
        cam_layout.addStretch()
        layout.addLayout(cam_layout)

        # Thanh tiến độ
        self.progress = QProgressBar()
        self.progress.setRange(0, self.max_samples)
        self.progress.setValue(0)
        self.progress.setFormat("Ảnh chụp: %v / %m")
        self.progress.setStyleSheet("""
            QProgressBar { border: 1px solid #bdc3c7; border-radius: 4px; text-align: center; font-size: 13px; height: 20px; }
            QProgressBar::chunk { background: #27ae60; }
        """)
        layout.addWidget(self.progress)

        # Controls
        ctrl = QHBoxLayout()
        ctrl.addStretch()

        lbl_nv = QLabel("Chọn Nhân viên:")
        lbl_nv.setStyleSheet("font-size: 13px; font-weight:bold;")
        self.cb_employee = QComboBox()
        self.cb_employee.setStyleSheet("padding: 7px; font-size: 13px; min-width: 350px;")
        self.cb_employee.setMinimumWidth(350)  # Đảm bảo chiều rộng tối thiểu

        lbl_samples = QLabel("Số mẫu:")
        lbl_samples.setStyleSheet("font-size: 13px; font-weight:bold;")
        self.spin_samples = QSpinBox()
        self.spin_samples.setRange(20, 200)
        self.spin_samples.setValue(50)
        self.spin_samples.setStyleSheet("padding: 5px; font-size: 13px; min-width: 60px;")

        self.btn_toggle_cam = QPushButton("📷 Mở Camera")
        self.btn_toggle_cam.setStyleSheet("background:#3498db; color:white; padding:8px 14px; font-weight:bold; border-radius:4px;")
        self.btn_toggle_cam.clicked.connect(self.toggle_camera)

        self.btn_capture = QPushButton("🎯 Lấy Dữ Liệu")
        self.btn_capture.setStyleSheet("background:#e67e22; color:white; padding:8px 14px; font-weight:bold; border-radius:4px;")
        self.btn_capture.clicked.connect(self.start_capture)
        self.btn_capture.setEnabled(False)

        self.btn_train = QPushButton("🧠 Huấn Luyện AI")
        self.btn_train.setStyleSheet("background:#8e44ad; color:white; padding:8px 14px; font-weight:bold; border-radius:4px;")
        self.btn_train.clicked.connect(self.train_ai_model)

        ctrl.addWidget(lbl_nv)
        ctrl.addWidget(self.cb_employee)
        ctrl.addWidget(lbl_samples)
        ctrl.addWidget(self.spin_samples)
        ctrl.addWidget(self.btn_toggle_cam)
        ctrl.addWidget(self.btn_capture)
        ctrl.addWidget(self.btn_train)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        self.lbl_status = QLabel("Trạng thái: Sẵn sàng")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color:#27ae60; font-weight:bold; font-size:13px; margin-top:5px;")
        layout.addWidget(self.lbl_status)

    # ==================== TAB 2: QUẢN LÝ ====================
    def _build_manage_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(10, 10, 10, 10)

        info = QLabel("📋 Danh sách nhân viên có dữ liệu khuôn mặt trong thư mục dataset/")
        info.setStyleSheet("font-size: 13px; color: #7f8c8d; margin-bottom: 8px;")
        layout.addWidget(info)

        # Bảng thống kê
        self.face_table = QTableWidget()
        self.face_table.setColumnCount(3)
        self.face_table.setHorizontalHeaderLabels(["Mã NV", "Số ảnh mẫu", "Trạng thái"])
        self.face_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.face_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.face_table.setAlternatingRowColors(True)
        self.face_table.setStyleSheet("font-size: 13px;")
        layout.addWidget(self.face_table)

        # Nút thao tác
        btn_row = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Làm mới")
        btn_refresh.setStyleSheet("background:#3498db; color:white; padding:8px 14px; border-radius:4px; font-size:13px;")
        btn_refresh.clicked.connect(self.refresh_face_table)

        btn_delete = QPushButton("🗑️ Xóa dữ liệu NV đã chọn")
        btn_delete.setStyleSheet("background:#e74c3c; color:white; padding:8px 14px; border-radius:4px; font-size:13px;")
        btn_delete.clicked.connect(self.delete_face_data)

        btn_update = QPushButton("🔄 Cập nhật (xóa & chụp lại)")
        btn_update.setStyleSheet("background:#e67e22; color:white; padding:8px 14px; border-radius:4px; font-size:13px;")
        btn_update.clicked.connect(self.update_face_data)

        btn_retrain = QPushButton("🧠 Huấn luyện lại AI")
        btn_retrain.setStyleSheet("background:#8e44ad; color:white; padding:8px 14px; border-radius:4px; font-size:13px;")
        btn_retrain.clicked.connect(self.train_ai_model)

        btn_row.addWidget(btn_refresh)
        btn_row.addWidget(btn_delete)
        btn_row.addWidget(btn_update)
        btn_row.addWidget(btn_retrain)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    # ==================== TAB 3: KIỂM TRA ====================
    def _build_verify_tab(self, parent):
        layout = QHBoxLayout(parent)
        layout.setContentsMargins(10, 10, 10, 10)

        # Trái: camera
        left = QVBoxLayout()
        self.camera_label_verify = QLabel("Camera kiểm tra")
        self.camera_label_verify.setAlignment(Qt.AlignCenter)
        self.camera_label_verify.setFrameShape(QFrame.Box)
        self.camera_label_verify.setStyleSheet("background:#000; color:#fff; font-size:14px;")
        self.camera_label_verify.setFixedSize(480, 360)
        left.addWidget(self.camera_label_verify, alignment=Qt.AlignCenter)

        verify_ctrl = QHBoxLayout()
        self.btn_verify_cam = QPushButton("📷 Bật Camera Kiểm tra")
        self.btn_verify_cam.setStyleSheet("background:#27ae60; color:white; padding:8px; font-weight:bold; border-radius:4px;")
        self.btn_verify_cam.clicked.connect(self.toggle_verify_camera)
        verify_ctrl.addWidget(self.btn_verify_cam)
        left.addLayout(verify_ctrl)
        layout.addLayout(left, stretch=6)

        # Phải: kết quả
        right = QVBoxLayout()
        result_box = QGroupBox("🔍 Kết quả nhận diện")
        result_box.setStyleSheet("QGroupBox { font-size:14px; font-weight:bold; }")
        rb_layout = QVBoxLayout(result_box)

        self.lbl_verify_name = QLabel("--")
        self.lbl_verify_name.setStyleSheet("font-size: 24px; font-weight: bold; color: #0f3460;")
        self.lbl_verify_name.setAlignment(Qt.AlignCenter)
        rb_layout.addWidget(self.lbl_verify_name)

        self.lbl_verify_confidence = QLabel("Độ chính xác: --")
        self.lbl_verify_confidence.setStyleSheet("font-size: 15px; color: #7f8c8d;")
        self.lbl_verify_confidence.setAlignment(Qt.AlignCenter)
        rb_layout.addWidget(self.lbl_verify_confidence)

        self.lbl_verify_faces = QLabel("Số khuôn mặt: 0")
        self.lbl_verify_faces.setStyleSheet("font-size: 13px; color: #7f8c8d;")
        self.lbl_verify_faces.setAlignment(Qt.AlignCenter)
        rb_layout.addWidget(self.lbl_verify_faces)

        right.addWidget(result_box)

        btn_load_model = QPushButton("🔄 Tải lại Model AI")
        btn_load_model.setStyleSheet("background:#0f3460; color:white; padding:8px; border-radius:4px; font-size:13px;")
        btn_load_model.clicked.connect(self.reload_ai_model)
        right.addWidget(btn_load_model)
        right.addStretch()
        layout.addLayout(right, stretch=4)

        # Timer riêng cho tab verify
        self.timer_verify = QTimer()
        self.timer_verify.timeout.connect(self.update_verify_frame)
        self.camera_verify = None
        self.recognizer.load_model()

    # ==================== TAB 4: AI NÂNG CAO ====================
    def _build_advanced_tab(self, parent):
        from PyQt5.QtWidgets import QGroupBox, QTextEdit, QScrollArea
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(10, 10, 10, 10)

        # Camera nhanh
        cam_row = QHBoxLayout()
        cam_row.addStretch()
        self.camera_label_adv = QLabel("📷 Camera AI Nâng cao")
        self.camera_label_adv.setAlignment(Qt.AlignCenter)
        self.camera_label_adv.setFrameShape(self.camera_label_adv.Box)
        self.camera_label_adv.setStyleSheet("background:#000; color:#fff; font-size:14px;")
        self.camera_label_adv.setFixedSize(480, 330)
        cam_row.addWidget(self.camera_label_adv)
        cam_row.addStretch()
        layout.addLayout(cam_row)

        # Nút bật camera
        btn_adv_cam = QPushButton("📷 Bật/Tắt Camera AI Nâng cao")
        btn_adv_cam.setStyleSheet("background:#27ae60; color:white; padding:8px; font-weight:bold; border-radius:4px; font-size:13px;")
        btn_adv_cam.clicked.connect(self.toggle_advanced_camera)
        layout.addWidget(btn_adv_cam, alignment=Qt.AlignCenter)

        # Kết quả AI
        results_row = QHBoxLayout()

        # Box: Phát hiện khuẩu trang
        grp_mask = QGroupBox("😷 Phát hiện Khuẩu trang")
        grp_mask.setStyleSheet("QGroupBox { font-weight:bold; font-size:13px; }")
        ml = QVBoxLayout(grp_mask)
        self.lbl_mask = QLabel("--")
        self.lbl_mask.setAlignment(Qt.AlignCenter)
        self.lbl_mask.setStyleSheet("font-size:18px; font-weight:bold; padding:10px;")
        ml.addWidget(self.lbl_mask)
        results_row.addWidget(grp_mask)

        # Box: Anti-spoof
        grp_spoof = QGroupBox("🕵️ Phát hiện Giả mạo")
        grp_spoof.setStyleSheet("QGroupBox { font-weight:bold; font-size:13px; }")
        sl = QVBoxLayout(grp_spoof)
        self.lbl_spoof = QLabel("--")
        self.lbl_spoof.setAlignment(Qt.AlignCenter)
        self.lbl_spoof.setStyleSheet("font-size:18px; font-weight:bold; padding:10px;")
        sl.addWidget(self.lbl_spoof)
        results_row.addWidget(grp_spoof)

        # Box: Ánh sáng camera
        grp_light = QGroupBox("☀️ Ánh sáng Camera")
        grp_light.setStyleSheet("QGroupBox { font-weight:bold; font-size:13px; }")
        ll = QVBoxLayout(grp_light)
        self.lbl_light = QLabel("--")
        self.lbl_light.setAlignment(Qt.AlignCenter)
        self.lbl_light.setStyleSheet("font-size:18px; font-weight:bold; padding:10px;")
        ll.addWidget(self.lbl_light)
        results_row.addWidget(grp_light)

        # Box: Số khuôn mặt
        grp_faces = QGroupBox("👥 Phát hiện khuôn mặt")
        grp_faces.setStyleSheet("QGroupBox { font-weight:bold; font-size:13px; }")
        fl = QVBoxLayout(grp_faces)
        self.lbl_adv_faces = QLabel("0 khuôn mặt")
        self.lbl_adv_faces.setAlignment(Qt.AlignCenter)
        self.lbl_adv_faces.setStyleSheet("font-size:18px; font-weight:bold; padding:10px; color:#0f3460;")
        fl.addWidget(self.lbl_adv_faces)
        results_row.addWidget(grp_faces)

        layout.addLayout(results_row)

        # Thông tin
        info = QLabel("💡 AI Nâng cao: Phát hiện khuẩu trang (dựa trên LAB color), chất lượng ảnh, và kiểm tra kỹ thuật số (anti-spoof cơ bản).")
        info.setWordWrap(True)
        info.setStyleSheet("font-size:12px; color:#7f8c8d; margin:5px; background:#f8f9fa; padding:8px; border-radius:4px;")
        layout.addWidget(info)

        # Timer cho tab Advanced AI
        self.timer_advanced = QTimer()
        self.timer_advanced.timeout.connect(self.update_advanced_frame)
        self.camera_advanced = None

    # ==================== LOGIC ====================
    def load_employees_to_combo(self):
        self.cb_employee.clear()
        employees = self.emp_model.get_all_employees()
        if not employees:
            self.cb_employee.addItem("-- Trống --")
            self.cb_employee.setEnabled(False)
            return
        self.cb_employee.setEnabled(True)
        for emp in employees:
            # emp[0] = EmployeeID, emp[1] = EmployeeName
            self.cb_employee.addItem(f"{emp[1]} - [{emp[0]}]", emp[0])

    def refresh_face_table(self):
        """Quét thư mục dataset và hiển thị số ảnh của từng NV"""
        self.face_table.setRowCount(0)
        if not os.path.exists('dataset'):
            return
        files = [f for f in os.listdir('dataset') if f.endswith('.jpg')]
        emp_counts = {}
        for f in files:
            parts = f.split('.')
            if len(parts) >= 3:
                emp_id = parts[1]
                emp_counts[emp_id] = emp_counts.get(emp_id, 0) + 1

        # Lấy danh sách NV từ DB để đối chiếu
        all_emps = self.emp_model.get_all_employees()
        emp_names = {e[0]: e[1] for e in all_emps} if all_emps else {}

        model_path = "ai/trainer.yml"
        model_exists = os.path.exists(model_path)

        for idx, (emp_id, count) in enumerate(sorted(emp_counts.items())):
            name = emp_names.get(emp_id, f"[{emp_id}]")
            status = "✅ AI đã huấn luyện" if model_exists else "⚠️ AI chưa huấn luyện"
            self.face_table.insertRow(idx)
            self.face_table.setItem(idx, 0, QTableWidgetItem(f"{name} ({emp_id})"))
            self.face_table.setItem(idx, 1, QTableWidgetItem(str(count)))
            self.face_table.setItem(idx, 2, QTableWidgetItem(status))

    def delete_face_data(self):
        """Xóa toàn bộ ảnh mẫu của NV đã chọn trong bảng"""
        row = self.face_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Lỗi", "Chọn nhân viên trong bảng để xóa!")
            return
        cell_text = self.face_table.item(row, 0).text()
        # Extract mã NV từ "Tên (MaNV)"
        try:
            emp_id = cell_text.split("(")[-1].rstrip(")")
        except:
            QMessageBox.warning(self, "Lỗi", "Không thể xác định mã nhân viên!")
            return

        reply = QMessageBox.question(self, "Xác nhận xóa",
            f"Xóa toàn bộ dữ liệu khuôn mặt của NV '{emp_id}'?\nBạn cần huấn luyện lại AI sau khi xóa.",
            QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        deleted = 0
        for f in os.listdir('dataset'):
            if f.startswith(f"User.{emp_id}."):
                os.remove(os.path.join('dataset', f))
                deleted += 1

        QMessageBox.information(self, "Thành công", f"Đã xóa {deleted} ảnh của NV {emp_id}.\nHãy huấn luyện lại AI!")
        self.refresh_face_table()

    def update_face_data(self):
        """Xóa ảnh cũ và chuyển sang tab đăng ký để chụp lại"""
        row = self.face_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Lỗi", "Chọn nhân viên trong bảng để cập nhật!")
            return
        cell_text = self.face_table.item(row, 0).text()
        try:
            emp_id = cell_text.split("(")[-1].rstrip(")")
        except:
            return

        reply = QMessageBox.question(self, "Xác nhận",
            f"Xóa ảnh cũ và chụp lại cho NV '{emp_id}'?",
            QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        # Xóa ảnh cũ
        for f in os.listdir('dataset'):
            if f.startswith(f"User.{emp_id}."):
                os.remove(os.path.join('dataset', f))

        # Chuyển sang tab đăng ký và chọn NV đó
        self.tabs.setCurrentIndex(0)
        for i in range(self.cb_employee.count()):
            if self.cb_employee.itemData(i) == emp_id:
                self.cb_employee.setCurrentIndex(i)
                break

        QMessageBox.information(self, "Sẵn sàng",
            f"Đã xóa ảnh cũ của NV {emp_id}.\nHãy mở camera và bấm 'Lấy Dữ Liệu' để chụp lại.")
        self.refresh_face_table()

    def toggle_camera(self):
        if not self.timer.isActive():
            self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.camera.isOpened():
                self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                QMessageBox.warning(self, "Lỗi", "Không thể mở Camera!")
                return
            self.timer.start(30)
            self.btn_toggle_cam.setText("🔴 Tắt Camera")
            self.btn_toggle_cam.setStyleSheet("background:#e74c3c; color:white; padding:8px 14px; font-weight:bold; border-radius:4px;")
            self.btn_capture.setEnabled(True)
            self.lbl_status.setText("Trạng thái: Camera đang mở")
        else:
            self.timer.stop()
            if self.camera:
                self.camera.release()
            self.camera_label.clear()
            self.camera_label.setText("Màn hình Camera")
            self.btn_toggle_cam.setText("📷 Mở Camera")
            self.btn_toggle_cam.setStyleSheet("background:#3498db; color:white; padding:8px 14px; font-weight:bold; border-radius:4px;")
            self.btn_capture.setEnabled(False)
            self.is_capturing = False
            self.progress.setValue(0)
            self.lbl_status.setText("Trạng thái: Đã tắt Camera")

    def start_capture(self):
        if self.cb_employee.currentText() == "-- Trống --":
            QMessageBox.warning(self, "Lỗi", "Chưa có nhân viên. Hãy thêm nhân viên trước!")
            return
        self.max_samples = self.spin_samples.value()
        self.progress.setMaximum(self.max_samples)
        self.current_emp_id = self.cb_employee.currentData()
        self.sample_num = 0
        self.is_capturing = True
        self.cb_employee.setEnabled(False)
        self.btn_capture.setEnabled(False)
        self.btn_train.setEnabled(False)
        self.progress.setValue(0)
        self.lbl_status.setText(f"Đang chụp khuôn mặt cho NV {self.current_emp_id}...")

    def train_ai_model(self):
        self.lbl_status.setText("🔄 Đang huấn luyện AI...")
        if hasattr(self, 'btn_train'):
            self.btn_train.setEnabled(False)
        self.repaint()
        try:
            success, num_people = self.recognizer.train_model("dataset")
            if success:
                QMessageBox.information(self, "Thành công",
                    f"✅ Đã huấn luyện AI xong!\nSố nhân viên đã học: {num_people}")
                self.lbl_status.setText("✅ Huấn luyện AI hoàn tất!")
                self.refresh_face_table()
            else:
                QMessageBox.warning(self, "Cảnh báo", "Không tìm thấy dữ liệu ảnh trong dataset!")
                self.lbl_status.setText("❌ Lỗi huấn luyện!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", str(e))
        finally:
            if hasattr(self, 'btn_train'):
                self.btn_train.setEnabled(True)

    def update_frame(self):
        ret, frame = self.camera.read()
        if not ret:
            return
        frame = cv2.flip(frame, 1)

        if self.is_capturing:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            for (x, y, w, h) in faces:
                self.sample_num += 1
                face_img = gray[y:y+h, x:x+w]
                img_path = f"dataset/User.{self.current_emp_id}.{self.sample_num}.jpg"
                cv2.imwrite(img_path, face_img)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"{self.sample_num}/{self.max_samples}",
                            (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            self.progress.setValue(self.sample_num)
            self.lbl_status.setText(f"Đang chụp: {self.sample_num}/{self.max_samples} ảnh...")
            if self.sample_num >= self.max_samples:
                self.is_capturing = False
                self.cb_employee.setEnabled(True)
                self.btn_capture.setEnabled(True)
                self.btn_train.setEnabled(True)
                self.lbl_status.setText("✅ Lấy dữ liệu thành công! Hãy bấm Huấn Luyện AI.")
                self.refresh_face_table()
                QMessageBox.information(self, "Thành công",
                    f"Đã chụp {self.max_samples} ảnh cho NV {self.current_emp_id}.\nBấm 🧠 Huấn Luyện AI để hoàn tất.")

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888).copy()
        self.camera_label.setPixmap(QPixmap.fromImage(qt_img))

    def toggle_verify_camera(self):
        if not self.timer_verify.isActive():
            self.camera_verify = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.camera_verify.isOpened():
                self.camera_verify = cv2.VideoCapture(0)
            if not self.camera_verify.isOpened():
                QMessageBox.warning(self, "Lỗi", "Không thể mở camera!")
                return
            self.timer_verify.start(30)
            self.btn_verify_cam.setText("🔴 Tắt Camera Kiểm tra")
            self.btn_verify_cam.setStyleSheet("background:#e74c3c; color:white; padding:8px; font-weight:bold; border-radius:4px;")
        else:
            self.timer_verify.stop()
            if self.camera_verify:
                self.camera_verify.release()
            self.camera_label_verify.clear()
            self.camera_label_verify.setText("Camera kiểm tra")
            self.btn_verify_cam.setText("📷 Bật Camera Kiểm tra")
            self.btn_verify_cam.setStyleSheet("background:#27ae60; color:white; padding:8px; font-weight:bold; border-radius:4px;")
            self.lbl_verify_name.setText("--")
            self.lbl_verify_confidence.setText("Độ chính xác: --")
            self.lbl_verify_faces.setText("Số khuôn mặt: 0")

    def update_verify_frame(self):
        ret, frame = self.camera_verify.read()
        if not ret:
            return
        frame = cv2.flip(frame, 1)
        locations, names = self.recognizer.recognize(frame)
        self.lbl_verify_faces.setText(f"Số khuôn mặt phát hiện: {len(locations)}")
        for (top, right, bottom, left), emp_id in zip(locations, names):
            color = (0, 200, 0) if emp_id != "Unknown" else (0, 0, 200)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.putText(frame, emp_id, (left, top - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        if names:
            known = [n for n in names if n != "Unknown"]
            if known:
                self.lbl_verify_name.setText(f"✅ {', '.join(known)}")
                self.lbl_verify_name.setStyleSheet("font-size:20px; font-weight:bold; color:#27ae60;")
            else:
                self.lbl_verify_name.setText("❓ Không nhận ra")
                self.lbl_verify_name.setStyleSheet("font-size:20px; font-weight:bold; color:#e74c3c;")
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888).copy()
        self.camera_label_verify.setPixmap(QPixmap.fromImage(qt_img))

    def reload_ai_model(self):
        ok = self.recognizer.load_model()
        if ok:
            QMessageBox.information(self, "OK", "✅ Đã tải lại model AI thành công!")
        else:
            QMessageBox.warning(self, "Chưa có model", "Chưa có model trainer.yml. Hãy huấn luyện trước!")

    # ==================== ADVANCED AI CAMERA ====================
    def toggle_advanced_camera(self):
        if not self.timer_advanced.isActive():
            self.camera_advanced = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.camera_advanced.isOpened():
                self.camera_advanced = cv2.VideoCapture(0)
            if not self.camera_advanced.isOpened():
                QMessageBox.warning(self, "Lỗi", "Không thể mở Camera!")
                return
            self.timer_advanced.start(30)
            self.lbl_mask.setText("🔄 Đang phân tích...")
            self.lbl_spoof.setText("🔄 Đang phân tích...")
            self.lbl_light.setText("🔄 Đang đo...")
        else:
            self.timer_advanced.stop()
            if self.camera_advanced:
                self.camera_advanced.release()
            self.camera_label_adv.clear()
            self.camera_label_adv.setText("📷 Camera AI Nâng cao")
            self.lbl_mask.setText("--")
            self.lbl_spoof.setText("--")
            self.lbl_light.setText("--")
            self.lbl_adv_faces.setText("0 khuôn mặt")

    def update_advanced_frame(self):
        if not self.camera_advanced or not self.camera_advanced.isOpened():
            return
        ret, frame = self.camera_advanced.read()
        if not ret:
            return
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 1. Phát hiện khuôn mặt
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(80, 80))
        num_faces = len(faces)
        self.lbl_adv_faces.setText(f"{num_faces} khuôn mặt")
        self.lbl_adv_faces.setStyleSheet(
            "font-size:18px; font-weight:bold; padding:10px; color:" +
            ("#e74c3c" if num_faces > 1 else ("#27ae60" if num_faces == 1 else "#7f8c8d"))
        )

        # 2. Kiểm tra ánh sáng camera (dùng độ sáng trung bình)
        brightness = np.mean(gray)
        if brightness < 60:
            light_text = "🔦 Rất tối"
            light_color = "#e74c3c"
        elif brightness < 100:
            light_text = "🌑 Hơi tối"
            light_color = "#e67e22"
        elif brightness < 180:
            light_text = "☀️ Tốt"
            light_color = "#27ae60"
        else:
            light_text = "💡 Quá sáng"
            light_color = "#e67e22"
        self.lbl_light.setText(light_text)
        self.lbl_light.setStyleSheet(f"font-size:18px; font-weight:bold; padding:10px; color:{light_color};")

        # 3. Phát hiện khuẩu trang (dùng LAB color space - khu vực miệng thường có tôn màu khi đeo khẩu trang)
        mask_detected = False
        for (x, y, w, h) in faces:
            # Vẽ khung
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 200, 0), 2)
            # Kiểm tra vùng mỏ / cằm (1/2 dưới của mặt)
            face_lower = frame[y + h//2: y + h, x: x + w]
            if face_lower.size > 0:
                lab = cv2.cvtColor(face_lower, cv2.COLOR_BGR2LAB)
                avg_b_channel = np.mean(lab[:, :, 2])  # B channel in LAB
                # Khu trang thường khiến B channel khác biệt
                if avg_b_channel < 110 or avg_b_channel > 150:
                    mask_detected = True

        if num_faces > 0:
            if mask_detected:
                self.lbl_mask.setText("😷 Có khuẩu trang!")
                self.lbl_mask.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#e74c3c;")
            else:
                self.lbl_mask.setText("✅ Không có khuẩu trang")
                self.lbl_mask.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#27ae60;")
        else:
            self.lbl_mask.setText("-- Chưa có khuôn mặt")
            self.lbl_mask.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#7f8c8d;")

        # 4. Anti-spoof cơ bản: kiểm tra texture (Laplacian variance - ảnh thật có texture đa dạng hơn)
        if num_faces > 0:
            for (x, y, w, h) in faces:
                face_roi = gray[y:y+h, x:x+w]
                if face_roi.size > 0:
                    lap_var = cv2.Laplacian(face_roi, cv2.CV_64F).var()
                    if lap_var < 20:
                        self.lbl_spoof.setText("⚠️ Có thể giả mạo!")
                        self.lbl_spoof.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#e74c3c;")
                    elif lap_var < 80:
                        self.lbl_spoof.setText("❓ Ngỏ vực")
                        self.lbl_spoof.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#e67e22;")
                    else:
                        self.lbl_spoof.setText("✅ Khuôn mặt thật")
                        self.lbl_spoof.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#27ae60;")
                    break
        else:
            self.lbl_spoof.setText("-- Chưa có khuôn mặt")
            self.lbl_spoof.setStyleSheet("font-size:17px; font-weight:bold; padding:10px; color:#7f8c8d;")

        # Hiển thị frame
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888).copy()
        self.camera_label_adv.setPixmap(QPixmap.fromImage(qt_img))

    def on_tab_changed(self, tab_index):
        """Auto-refresh danh sách nhân viên khi chuyển sang tab Đăng ký"""
        # Tab 0 = Đăng ký, Tab 1 = Quản lý, Tab 2 = Kiểm tra, Tab 3 = AI Nâng cao
        if tab_index == 0:
            # Refresh danh sách nhân viên
            self.load_employees_to_combo()
        elif tab_index == 1:
            # Refresh bảng dữ liệu
            self.refresh_face_table()

    def closeEvent(self, event):
        if self.timer.isActive():
            self.timer.stop()
        if self.camera:
            self.camera.release()
        if self.timer_verify.isActive():
            self.timer_verify.stop()
        if self.camera_verify:
            self.camera_verify.release()
        if hasattr(self, 'timer_advanced') and self.timer_advanced.isActive():
            self.timer_advanced.stop()
        if hasattr(self, 'camera_advanced') and self.camera_advanced:
            self.camera_advanced.release()
        event.accept()