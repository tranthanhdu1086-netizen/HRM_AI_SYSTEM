import cv2
import datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFrame, QCheckBox)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap

# Kết nối với các module cốt lõi
from ai.face_recognizer import AI_FaceRecognizer
from ai.face_anti_spoof import FaceAnalyzer
from database.employee_model import EmployeeModel
from database.attendance_model import AttendanceModel # ĐÃ MỞ KHÓA
from database.db_connect import DatabaseConnect

class AttendanceUI(QWidget):
    def __init__(self, role="Employee"):
        super().__init__()
        self.role = role
        self.emp_model = EmployeeModel()
        self.att_model = AttendanceModel() # ĐÃ MỞ KHÓA
        
        # Đọc cấu hình AI từ database
        db = DatabaseConnect()
        confidence_threshold = self._get_config_value(db, "ai_confidence_threshold", 55)
        
        # Khởi tạo AI và tải "Não" lên với cấu hình từ database
        self.recognizer = AI_FaceRecognizer(confidence_threshold=confidence_threshold)
        self.is_ai_ready = self.recognizer.load_model()
        
        # Khởi tạo AI nâng cao (Anti-Spoofing, Mask)
        self.face_analyzer = FaceAnalyzer()
        
        # Biến Camera
        self.camera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        
        # Từ điển lưu thời gian điểm danh cuối cùng để tránh spam (Cooldown)
        self.last_attendance_time = {} 
        self.cooldown_seconds = 60 # Khoảng cách giữa 2 lần điểm danh liên tiếp là 60 giây
        
        self.setup_ui()
        
        # Kiểm tra quyền truy cập
        if self.role in ["Employee", "Manager"]:
            self.show_access_denied()
        elif not self.is_ai_ready:
            QMessageBox.warning(self, "Cảnh báo", "Chưa có dữ liệu AI! Hãy sang tab Đăng ký để Huấn luyện AI trước.")

    def show_access_denied(self):
        """Hiển thị thông báo từ chối truy cập cho Employee"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 100, 50, 100)
        
        icon = QLabel("🚫")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 100px;")
        layout.addWidget(icon)
        
        title = QLabel("TRUY CẬP BỊ TỪ CHỐI")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #c0392b; margin-top: 20px;")
        layout.addWidget(title)
        
        msg = QLabel("Quyền truy cập bị từ chối!\n\nChỉ Admin và HR mới có thể sử dụng Điểm danh AI.\n\nVui lòng liên hệ quản lý để được hỗ trợ.")
        msg.setAlignment(Qt.AlignCenter)
        msg.setStyleSheet("font-size: 16px; color: #7f8c8d; margin-top: 20px; line-height: 1.5;")
        layout.addWidget(msg)
        
        layout.addStretch()

    def _get_config_value(self, db, key, default):
        """Hàm lấy giá trị từ cấu hình hệ thống"""
        try:
            conn = db.create_connection()
            cur = conn.cursor()
            cur.execute("SELECT ConfigValue FROM SystemConfig WHERE ConfigKey = ?", (key,))
            result = cur.fetchone()
            db.close_connection()
            if result:
                return int(result[0]) if key == "ai_confidence_threshold" else result[0]
            return default
        except Exception as e:
            print(f"Lỗi đọc config {key}: {e}")
            return default

    def setup_ui(self):
        # Nếu Employee thì không tạo giao diện bình thường
        if self.role == "Employee":
            return
            
        layout = QHBoxLayout(self)

        # ================= CỘT TRÁI: CAMERA =================
        left_layout = QVBoxLayout()
        
        title = QLabel("📷 ĐIỂM DANH TỰ ĐỘNG BẰNG AI")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2980b9; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(title)

        self.camera_label = QLabel("Màn hình Camera")
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setFrameShape(QFrame.Box)
        self.camera_label.setStyleSheet("background-color: #000; color: #fff; font-size: 16px;")
        self.camera_label.setFixedSize(640, 480)
        left_layout.addWidget(self.camera_label)

        # Nút điều khiển
        btn_layout = QHBoxLayout()
        self.btn_toggle_cam = QPushButton("Mở Camera Điểm Danh")
        self.btn_toggle_cam.setStyleSheet("background-color: #27ae60; color: white; padding: 10px; font-size: 16px; font-weight: bold;")
        self.btn_toggle_cam.clicked.connect(self.toggle_camera)
        
        if not self.is_ai_ready:
            self.btn_toggle_cam.setEnabled(False)
            self.btn_toggle_cam.setText("AI chưa sẵn sàng!")

        btn_layout.addWidget(self.btn_toggle_cam)
        left_layout.addLayout(btn_layout)
        
        # Layout cho các tùy chọn AI nâng cao - hàng 1
        ai_options_layout = QHBoxLayout()
        self.cb_spoofing = QCheckBox("Bật Chống giả mạo")
        self.cb_spoofing.setStyleSheet("font-size: 13px; font-weight: bold; color: #2c3e50;")
        self.cb_blur = QCheckBox("Kiểm tra độ mờ Camera")
        self.cb_blur.setStyleSheet("font-size: 13px; font-weight: bold; color: #8e44ad;")
        self.cb_brightness = QCheckBox("Kiểm tra ánh sáng")
        self.cb_brightness.setStyleSheet("font-size: 13px; font-weight: bold; color: #e67e22;")
        ai_options_layout.addWidget(self.cb_spoofing)
        ai_options_layout.addWidget(self.cb_blur)
        ai_options_layout.addWidget(self.cb_brightness)
        left_layout.addLayout(ai_options_layout)

        # Label cảnh báo chất lượng camera
        self.lbl_camera_quality = QLabel("")
        self.lbl_camera_quality.setStyleSheet("font-size: 12px; color: #e67e22; margin: 0;")
        self.lbl_camera_quality.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.lbl_camera_quality)

        # Label trạng thái
        self.lbl_status = QLabel("Trạng thái: Đang chờ...")
        self.lbl_status.setStyleSheet("font-size: 14px; font-style: italic; color: #7f8c8d; margin-top: 5px;")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.lbl_status)

        layout.addLayout(left_layout, stretch=6)

        # ================= CỘT PHẢI: LỊCH SỬ ĐIỂM DANH =================
        right_layout = QVBoxLayout()
        
        history_title = QLabel("🕒 LỊCH SỬ ĐIỂM DANH HÔM NAY")
        history_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        history_title.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(history_title)

        self.table_history = QTableWidget(0, 4)
        self.table_history.setHorizontalHeaderLabels(["Thời Gian", "Mã NV", "Họ Tên", "Loại (IN/OUT)"])
        self.table_history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_history.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_history.setStyleSheet("background-color: white;")
        right_layout.addWidget(self.table_history)

        layout.addLayout(right_layout, stretch=4)
        
        # Load dữ liệu của ngày hôm nay vào bảng
        self.load_today_history()

    def add_history_row(self, time_str, emp_id, emp_name, type_str):
        """Hàm phụ trợ để thêm 1 dòng vào bảng lịch sử"""
        row = self.table_history.rowCount()
        self.table_history.insertRow(row)
        self.table_history.setItem(row, 0, QTableWidgetItem(str(time_str)))
        self.table_history.setItem(row, 1, QTableWidgetItem(str(emp_id)))
        self.table_history.setItem(row, 2, QTableWidgetItem(str(emp_name)))
        self.table_history.setItem(row, 3, QTableWidgetItem(str(type_str)))
        self.table_history.scrollToBottom()

    def load_today_history(self):
        """Tải dữ liệu điểm danh hôm nay từ DB lên UI để không bị trống khi mở app"""
        self.table_history.setRowCount(0)
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        records = self.att_model.get_attendance_by_date(today)
        
        if not records:
            return
            
        # records (join từ DB): AttendanceID, EmployeeID, FullName, CheckDate, CheckInTime, CheckOutTime, Status
        # Vòng lặp phải ngược lại từ cũ đến mới (vì get_attendance_history đang ORDER DESC)
        for row in reversed(records):
            emp_id = row[1]
            emp_name = row[2]
            in_time = row[4]
            out_time = row[5]
            
            # Luôn có IN
            if in_time:
                self.add_history_row(in_time, emp_id, emp_name, "IN")
            
            # Nếu đã có OUT
            if out_time:
                self.add_history_row(out_time, emp_id, emp_name, "OUT")

    def toggle_camera(self):
        """Bật / Tắt Camera"""
        if not self.timer.isActive():
            self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not self.camera.isOpened():
                self.camera = cv2.VideoCapture(0)
                
            if not self.camera.isOpened():
                QMessageBox.warning(self, "Lỗi", "Không thể mở Camera!")
                return
                
            self.timer.start(30) 
            self.btn_toggle_cam.setText("Tắt Camera")
            self.btn_toggle_cam.setStyleSheet("background-color: #c0392b; color: white; padding: 10px; font-size: 16px; font-weight: bold;")
            self.lbl_status.setText("Trạng thái: Hệ thống đang quét khuôn mặt...")
        else:
            self.timer.stop()
            if self.camera:
                self.camera.release()
            self.camera_label.clear()
            self.camera_label.setText("Màn hình Camera")
            self.btn_toggle_cam.setText("Mở Camera Điểm Danh")
            self.btn_toggle_cam.setStyleSheet("background-color: #27ae60; color: white; padding: 10px; font-size: 16px; font-weight: bold;")
            self.lbl_status.setText("Trạng thái: Đã tắt hệ thống.")

    def update_frame(self):
        """Chạy liên tục: Lấy ảnh -> Gửi AI -> Chấm công -> Hiển thị Tiếng Việt"""
        ret, frame = self.camera.read()
        if not ret: return

        frame = cv2.flip(frame, 1)

        # Kiểm tra chất lượng camera trước khi nhận diện
        quality_warnings = []
        if self.cb_blur.isChecked():
            is_blurry, blur_msg, _ = self.face_analyzer.check_blur(frame)
            if is_blurry:
                quality_warnings.append(f"⚠️ {blur_msg}")
        if self.cb_brightness.isChecked():
            bright_status, bright_msg, _ = self.face_analyzer.check_brightness(frame)
            if bright_status != 'ok':
                quality_warnings.append(f"💡 {bright_msg}")

        if quality_warnings:
            self.lbl_camera_quality.setText(" | ".join(quality_warnings))
        else:
            self.lbl_camera_quality.setText("")

        # Gọi AI nhận diện
        locations, names = self.recognizer.recognize(frame)

        # 1. Vẽ khung viền bằng OpenCV trước và kiểm tra nâng cao
        for (top, right, bottom, left), emp_id in zip(locations, names):
            color = (0, 255, 0) if emp_id != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Cắt vùng khuôn mặt để phân tích
            face_roi = frame[top:bottom, left:right]
            
            error_msg = None
            # Kiểm tra Anti-Spoofing nếu bật
            if self.cb_spoofing.isChecked():
                is_real, spoof_msg = self.face_analyzer.check_spoofing(face_roi)
                if not is_real:
                    error_msg = spoof_msg
                    color = (0, 0, 255) # Đổi khung viền thành màu đỏ
                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Kiểm tra Khẩu trang - ĐÃ BỎ theo yêu cầu
            
            # Lưu lại trạng thái của từng khuôn mặt
            # Tuy nhiên zip(locations, names) không sửa được dictionary trực tiếp trong loop
            # Ta sẽ tạo 1 logic tí nữa để không cho điểm danh nếu error_msg != None

        # 2. Chuyển ảnh sang hệ màu RGB và dùng PIL để chuẩn bị vẽ chữ Tiếng Việt
        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_image)
        draw = ImageDraw.Draw(pil_img)
        
        try:
            # Dùng font Arial mặc định của Windows để hiển thị Tiếng Việt
            font = ImageFont.truetype("arial.ttf", 26)
        except:
            font = ImageFont.load_default()

        # 3. Vẽ tên và xử lý điểm danh
        for (top, right, bottom, left), emp_id in zip(locations, names):
            # Cắt lại face_roi vì ta cần check lại logic chống giả mạo cho từng mặt
            face_roi = frame[top:bottom, left:right]
            error_msg = None
            
            if self.cb_spoofing.isChecked():
                is_real, spoof_msg = self.face_analyzer.check_spoofing(face_roi)
                if not is_real: error_msg = spoof_msg
                


            if error_msg:
                # Nếu có cảnh báo (Giả mạo / Khẩu trang), hiển thị cảnh báo, KO ĐIỂM DANH
                display_text = f"Cảnh báo: {error_msg}"
                text_color = (255, 0, 0) # Đỏ
            else:
                if emp_id != "Unknown":
                    self.process_attendance(emp_id)
                    emp_info = self.emp_model.get_employee_by_id(emp_id)
                    display_text = f"{emp_info[1]}" if emp_info else emp_id
                    text_color = (0, 255, 0) # Màu Xanh lá
                else:
                    display_text = "Khách Lạ"
                    text_color = (255, 0, 0) # Màu Đỏ

            # Vẽ chữ Tiếng Việt lên trên khung viền một chút
            draw.text((left, top - 35), display_text, font=font, fill=text_color)

        # 4. Chuyển lại ảnh đã có chữ về dạng mảng để PyQt5 hiển thị
        final_image = np.array(pil_img)
        h, w, ch = final_image.shape
        bytes_per_line = ch * w
        qt_img = QImage(final_image.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
        self.camera_label.setPixmap(QPixmap.fromImage(qt_img))

    def process_attendance(self, emp_id):
        """Xử lý logic điểm danh IN/OUT thông minh"""
        current_time = datetime.datetime.now()
        
        # Cooldown giao diện: Mỗi nhân viên 5 giây mới quét lại 1 lần để tránh gián đoạn
        # Lưu ý: Cooldown này chỉ để tránh gọi DB liên tục. Cooldown thực sự (1 phút giữa IN và OUT) nằm ở DB
        if emp_id in self.last_attendance_time:
            time_diff = (current_time - self.last_attendance_time[emp_id]).total_seconds()
            if time_diff < 5:  # Cooldown UI: 5s
                return

        self.last_attendance_time[emp_id] = current_time
        
        emp_info = self.emp_model.get_employee_by_id(emp_id)
        emp_name = emp_info[1] if emp_info else "Khách lạ"

        # GỌI HÀM XỬ LÝ DATABASE
        success, msg, att_type = self.att_model.process_attendance(emp_id) 
        
        time_str = current_time.strftime("%H:%M:%S")

        # Cập nhật thông báo lên màn hình
        if att_type == "WAIT":
             # Cảnh báo chờ
             self.lbl_status.setText(f"⏳ {emp_name}: {msg}")
             self.lbl_status.setStyleSheet("font-size: 14px; font-weight: bold; color: #e67e22; margin-top: 5px;")
             return
             
        elif att_type == "IN":
            self.lbl_status.setText(f"✅ VÀO CA - {emp_name} ({time_str})")
            self.lbl_status.setStyleSheet("font-size: 14px; font-weight: bold; color: #27ae60; margin-top: 5px;")
            self.add_history_row(time_str, emp_id, emp_name, "IN")

        elif att_type == "OUT":
            self.lbl_status.setText(f"✅ TAN CA - {emp_name} ({time_str})")
            self.lbl_status.setStyleSheet("font-size: 14px; font-weight: bold; color: #2980b9; margin-top: 5px;")
            self.add_history_row(time_str, emp_id, emp_name, "OUT")
            
        elif att_type == "IN_NEXT_SHIFT":
            self.lbl_status.setText(f"✅ VÀO CA TIẾP THEO - {emp_name} ({time_str})")
            self.lbl_status.setStyleSheet("font-size: 14px; font-weight: bold; color: #16a085; margin-top: 5px;")
            self.add_history_row(time_str, emp_id, emp_name, "IN")
            
        elif att_type == "OUT_UPDATE":
            self.lbl_status.setText(f"ℹ️ CẬP NHẬT GIỜ RA - {emp_name} ({time_str})")
            self.lbl_status.setStyleSheet("font-size: 14px; font-weight: bold; color: #8e44ad; margin-top: 5px;")
            
            # Quét tìm dòng OUT trước đó của nhân viên này để cập nhật giờ (Giao diện) thay vì chèn dòng mới
            found_out = False
            for r in range(self.table_history.rowCount() - 1, -1, -1):
                if self.table_history.item(r, 1).text() == emp_id and self.table_history.item(r, 3).text() == "OUT":
                    self.table_history.setItem(r, 0, QTableWidgetItem(time_str))
                    found_out = True
                    break
            
            # Nếu chưa có dòng OUT trên giao diện (do lỗi gì đó), thì tạo mới
            if not found_out:
                self.add_history_row(time_str, emp_id, emp_name, "OUT")

    def closeEvent(self, event):
        if self.timer.isActive():
            self.timer.stop()
        if self.camera:
            self.camera.release()
        event.accept()