"""
Giao diện Test Webcam - Chức năng 66
Kiểm tra camera, cấu hình độ phân giải, xem thông số kỹ thuật
"""
import cv2
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QComboBox, QGroupBox, QGridLayout,
                             QSlider, QCheckBox, QFrame)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap


class WebcamTestUI(QWidget):
    """Test và cấu hình Webcam - Feature 66-67"""
    def __init__(self):
        super().__init__()
        self.camera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        title = QLabel("🎥 TEST & CẤU HÌNH WEBCAM")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1a1a2e;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Khu vực chính
        main_row = QHBoxLayout()

        # Camera preview
        left = QVBoxLayout()
        self.camera_label = QLabel("Camera chưa được bật")
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setFrameShape(QFrame.Box)
        self.camera_label.setStyleSheet("background:#1a1a2e; color:#aaa; font-size:16px;")
        self.camera_label.setMinimumSize(640, 480)
        left.addWidget(self.camera_label)

        # Thông tin frame
        self.lbl_fps = QLabel("FPS: --  |  Độ phân giải: --  |  Độ sáng: --")
        self.lbl_fps.setStyleSheet("font-size: 12px; color: #7f8c8d; text-align: center;")
        self.lbl_fps.setAlignment(Qt.AlignCenter)
        left.addWidget(self.lbl_fps)

        main_row.addLayout(left, stretch=6)

        # Panel điều khiển bên phải
        right = QVBoxLayout()

        # Chọn camera
        grp_cam = QGroupBox("📹 Chọn Camera")
        grp_cam.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        gl = QHBoxLayout(grp_cam)
        self.cb_camera_idx = QComboBox()
        self.cb_camera_idx.addItems(["Camera 0", "Camera 1", "Camera 2"])
        self.cb_camera_idx.setStyleSheet("padding: 6px; font-size: 13px;")
        gl.addWidget(self.cb_camera_idx)
        right.addWidget(grp_cam)

        # Cấu hình
        grp_cfg = QGroupBox("⚙️ Cấu hình")
        grp_cfg.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        gf = QGridLayout(grp_cfg)
        gf.addWidget(QLabel("Độ phân giải:"), 0, 0)
        self.cb_resolution = QComboBox()
        self.cb_resolution.addItems(["640x480", "1280x720", "1920x1080", "320x240"])
        self.cb_resolution.setStyleSheet("padding: 5px; font-size: 12px;")
        gf.addWidget(self.cb_resolution, 0, 1)

        gf.addWidget(QLabel("FPS giới hạn:"), 1, 0)
        self.cb_fps = QComboBox()
        self.cb_fps.addItems(["30", "25", "15", "10"])
        self.cb_fps.setStyleSheet("padding: 5px; font-size: 12px;")
        gf.addWidget(self.cb_fps, 1, 1)

        gf.addWidget(QLabel("Flip ngang:"), 2, 0)
        self.cb_flip = QCheckBox()
        self.cb_flip.setChecked(True)
        gf.addWidget(self.cb_flip, 2, 1)
        right.addWidget(grp_cfg)

        # Thông số kỹ thuật
        grp_info = QGroupBox("📊 Thông số kỹ thuật")
        grp_info.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; }")
        gi = QVBoxLayout(grp_info)
        self.lbl_tech_info = QLabel("Chưa có thông tin.\nBật camera để xem.")
        self.lbl_tech_info.setStyleSheet("font-size: 12px; color: #2c3e50; line-height: 1.6;")
        self.lbl_tech_info.setWordWrap(True)
        gi.addWidget(self.lbl_tech_info)
        right.addWidget(grp_info)

        # Nút điều khiển
        self.btn_toggle = QPushButton("▶️ Bật Camera")
        self.btn_toggle.setStyleSheet("background:#27ae60; color:white; padding:10px; font-weight:bold; border-radius:4px; font-size:14px;")
        self.btn_toggle.clicked.connect(self.toggle_camera)
        right.addWidget(self.btn_toggle)

        btn_apply_cfg = QPushButton("✅ Áp dụng cấu hình")
        btn_apply_cfg.setStyleSheet("background:#3498db; color:white; padding:9px; font-weight:bold; border-radius:4px; font-size:13px;")
        btn_apply_cfg.clicked.connect(self.apply_config)
        right.addWidget(btn_apply_cfg)

        btn_snapshot = QPushButton("📸 Chụp ảnh")
        btn_snapshot.setStyleSheet("background:#e67e22; color:white; padding:9px; font-weight:bold; border-radius:4px; font-size:13px;")
        btn_snapshot.clicked.connect(self.take_snapshot)
        right.addWidget(btn_snapshot)

        right.addStretch()
        main_row.addLayout(right, stretch=4)
        layout.addLayout(main_row)

        self.frame_count = 0
        import datetime as dt
        self._dt = dt
        self.last_fps_time = dt.datetime.now()
        self.current_frame = None

    def toggle_camera(self):
        if not self.timer.isActive():
            idx = self.cb_camera_idx.currentIndex()
            self.camera = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if not self.camera.isOpened():
                self.camera = cv2.VideoCapture(idx)
            if not self.camera.isOpened():
                from PyQt5.QtWidgets import QMessageBox
                QMessageBox.warning(self, "Lỗi", f"Không thể mở Camera {idx}!")
                return
            self.apply_config()
            fps_val = int(self.cb_fps.currentText())
            self.timer.start(1000 // fps_val)
            self.btn_toggle.setText("⏹️ Tắt Camera")
            self.btn_toggle.setStyleSheet("background:#e74c3c; color:white; padding:10px; font-weight:bold; border-radius:4px; font-size:14px;")
            # Cập nhật thông số kỹ thuật
            w = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.camera.get(cv2.CAP_PROP_FPS)
            backend = self.camera.getBackendName() if hasattr(self.camera, 'getBackendName') else "N/A"
            self.lbl_tech_info.setText(
                f"📐 Độ phân giải: {w} x {h}\n"
                f"🎞️ FPS camera: {fps:.0f}\n"
                f"🔌 Backend: {backend}\n"
                f"📷 Camera index: {idx}\n"
                f"💡 Auto-focus: Đang bật"
            )
        else:
            self.timer.stop()
            if self.camera:
                self.camera.release()
            self.camera_label.clear()
            self.camera_label.setText("Camera chưa được bật")
            self.btn_toggle.setText("▶️ Bật Camera")
            self.btn_toggle.setStyleSheet("background:#27ae60; color:white; padding:10px; font-weight:bold; border-radius:4px; font-size:14px;")
            self.lbl_fps.setText("FPS: --  |  Độ phân giải: --  |  Độ sáng: --")
            self.lbl_tech_info.setText("Chưa có thông tin.\nBật camera để xem.")

    def apply_config(self):
        if self.camera is None:
            return
        res = self.cb_resolution.currentText().split("x")
        if len(res) == 2:
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, int(res[0]))
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, int(res[1]))

    def update_frame(self):
        if not self.camera:
            return
        ret, frame = self.camera.read()
        if not ret:
            return
        if self.cb_flip.isChecked():
            frame = cv2.flip(frame, 1)
        self.current_frame = frame.copy()

        # Tính FPS và độ sáng
        self.frame_count += 1
        now = self._dt.datetime.now()
        elapsed = (now - self.last_fps_time).total_seconds()
        if elapsed >= 1.0:
            fps = self.frame_count / elapsed
            self.frame_count = 0
            self.last_fps_time = now
            import numpy as np
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            brightness = float(np.mean(gray))
            h, w = frame.shape[:2]
            self.lbl_fps.setText(f"FPS: {fps:.1f}  |  Độ phân giải: {w}x{h}  |  Độ sáng: {brightness:.0f}/255")

        # Vẽ thông tin lên frame
        h, w = frame.shape[:2]
        cv2.putText(frame, f"{w}x{h}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        fh, fw, ch = rgb.shape
        qt_img = QImage(rgb.data, fw, fh, ch * fw, QImage.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(qt_img).scaled(
            self.camera_label.width(), self.camera_label.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.camera_label.setPixmap(pixmap)

    def take_snapshot(self):
        if self.current_frame is None:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Lỗi", "Camera chưa được bật!")
            return
        import datetime as dt
        ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"snapshot_{ts}.jpg"
        cv2.imwrite(path, self.current_frame)
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.information(self, "Đã lưu", f"Ảnh đã được lưu:\n{path}")

    def closeEvent(self, event):
        if self.timer.isActive():
            self.timer.stop()
        if self.camera:
            self.camera.release()
        event.accept()
