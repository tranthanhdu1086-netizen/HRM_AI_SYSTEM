import cv2
import numpy as np
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QImage

class CameraThread(QThread):
    # Tạo tín hiệu phát ra mang theo ảnh PyQt (hiển thị) và frame OpenCV (để AI xử lý)
    frame_signal = pyqtSignal(QImage, np.ndarray)
    
    # THÊM MỚI: Tín hiệu phát ra thông báo lỗi dạng chuỗi (string)
    error_signal = pyqtSignal(str) 

    def __init__(self):
        super().__init__()
        self.running = True

    def run(self):
        # 1. Cơ chế tự động dò tìm Camera tốt nhất
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) 
        
        # Nếu DSHOW thất bại, thử mở kiểu mặc định
        if not cap.isOpened():
            cap = cv2.VideoCapture(0)
            
        # Nếu Camera 0 không có, thử tìm Camera 1 (Webcam rời)
        if not cap.isOpened():
            cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

        # Nếu vẫn không mở được thì báo lỗi ra màn hình UI
        if not cap.isOpened():
            self.error_signal.emit("Không thể tìm thấy Camera. Vui lòng kiểm tra lại thiết bị hoặc tắt các app đang dùng Camera (Zalo, Zoom...)!")
            return

        while self.running:
            ret, frame = cap.read()
            if ret:
                # OpenCV dùng hệ màu BGR, trong khi PyQt dùng RGB nên phải chuyển đổi
                rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                
                # QUAN TRỌNG: Phải thêm .copy() để chốt dữ liệu vào bộ nhớ, chống lỗi đen màn hình
                qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
                
                # Bắn tín hiệu ra ngoài cho giao diện bắt lấy
                self.frame_signal.emit(qt_image, frame)
            else:
                # Tránh lặp vô hạn nếu lỡ rút dây camera đột ngột
                self.error_signal.emit("Mất kết nối khung hình với Camera!")
                break
        
        cap.release()

    def stop(self):
        """Hàm dùng để dừng camera an toàn"""
        self.running = False
        self.wait()