import cv2
import numpy as np
import os
import json

class AI_FaceRecognizer:
    def __init__(self, confidence_threshold=55):
        # Dùng file haarcascade có sẵn của OpenCV để tìm khuôn mặt
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        # Thuật toán nhận diện khuôn mặt LBPH (Local Binary Patterns Histograms)
        try:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        except AttributeError:
            raise Exception("Chưa cài thư viện! Hãy chạy: pip install opencv-contrib-python")
        
        # Đường dẫn lưu Model sau khi huấn luyện
        self.model_path = "ai/trainer.yml"
        self.label_map_path = "ai/label_map.json"
        self.labels = {} # Dùng để ánh xạ từ ID số (1, 2) sang Mã NV (NV01, NV02)
        
        # Ngưỡng nhận diện AI từ cấu hình hệ thống (đọc từ database)
        self.confidence_threshold = confidence_threshold

    def train_model(self, dataset_path="dataset"):
        """Học dữ liệu từ thư mục dataset và tạo ra trainer.yml
        
        Lọc ảnh huấn luyện:
        - Face phải đủ lớn (>= 90x90 px)
        - Chỉ lấy ảnh có khuôn mặt rõ (tránh ảnh mư mờ)
        """
        if not os.path.exists(dataset_path):
            print("Chưa có dữ liệu khuôn mặt!")
            return False, 0

        image_paths = [os.path.join(dataset_path, f) for f in os.listdir(dataset_path) if f.endswith('.jpg')]
        
        face_samples = []
        ids = []
        current_id = 0
        label_map = {} 
        emp_id_to_int = {}
        skipped_count = 0  # Đếm ảnh bị loại bỏ do chất lượng kém

        for image_path in image_paths:
            # Lấy Mã NV từ tên file (Ví dụ: User.NV01.1.jpg -> NV01)
            filename = os.path.split(image_path)[-1]
            try:
                emp_id = filename.split('.')[1]
            except IndexError:
                continue
            
            # Vì AI chỉ hiểu số (1, 2, 3...) nên ta phải ép Mã NV (NV01) thành số nguyên
            if emp_id not in emp_id_to_int:
                emp_id_to_int[emp_id] = current_id
                label_map[current_id] = emp_id
                current_id += 1
                
            int_id = emp_id_to_int[emp_id]

            # Đọc ảnh trắng đen
            img_numpy = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img_numpy is None: 
                skipped_count += 1
                continue

            # ⚠️ SỬ DỤNG CÙNG THAM SỐ VỚI RECOGNIZE để ảnh huấn luyện khớp với nhận diện
            # Tìm vị trí khuôn mặt trong ảnh để học cho chuẩn
            faces = self.face_cascade.detectMultiScale(img_numpy, scaleFactor=1.35, minNeighbors=7, minSize=(90, 90))
            
            if len(faces) == 0:
                # Ảnh không tìm thấy mặt hoặc mặt quá nhỏ
                skipped_count += 1
                continue
            
            for (x, y, w, h) in faces:
                # Chỉ lấy ảnh mặt có kích thước tối thiểu
                if w >= 90 and h >= 90:
                    face_img = img_numpy[y:y+h, x:x+w]
                    face_samples.append(face_img)
                    ids.append(int_id)
                else:
                    skipped_count += 1

        # Tiến hành Train
        if len(face_samples) > 0:
            self.recognizer.train(face_samples, np.array(ids))
            
            # Lưu não AI
            if not os.path.exists('ai'):
                os.makedirs('ai')
            self.recognizer.write(self.model_path)
            
            # Lưu từ điển ID
            with open(self.label_map_path, 'w') as f:
                json.dump(label_map, f)
            
            print(f"[TRAIN] Lợi ích: {len(face_samples)} ảnh mặt từ {len(np.unique(ids))} nhân viên")
            print(f"[TRAIN] Loại bỏ: {skipped_count} ảnh (chất lượng kém/mặt quá nhỏ)")
            return True, len(np.unique(ids))
            
        return False, 0

    def load_model(self):
        """Tải mô hình AI lên để chuẩn bị điểm danh"""
        if os.path.exists(self.model_path) and os.path.exists(self.label_map_path):
            self.recognizer.read(self.model_path)
            with open(self.label_map_path, 'r') as f:
                loaded_map = json.load(f)
                # Đảm bảo key của dictionary là kiểu int để predict() đối chiếu được
                self.labels = {int(k): v for k, v in loaded_map.items()}
            return True
        return False

    def recognize(self, frame):
        """Hàm này sẽ được CameraThread gọi liên tục để quét khuôn mặt
        
        Độ tin cậy LBPH: 
        - < 50: Khớp rất cao ✅
        - 50-60: Khớp tốt ✅
        - 60-70: Khớp bình thường ⚠️
        - > 70: Nhận diện nhầm ❌
        
        Để tránh nhận diện nhầm nhân viên khác, đặt ngưỡng < 55 (siêu chặt)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Cắt giảm false positive: scaleFactor cao hơn, minNeighbors cao hơn = ít tìm mặt nhưng chính xác hơn
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.35, minNeighbors=7, minSize=(90, 90))
        
        locations = []
        names = []

        for (x, y, w, h) in faces:
            # Lưu tọa độ khung viền để vẽ lên UI (Top, Right, Bottom, Left)
            locations.append((y, x+w, y+h, x)) 
            
            if len(self.labels) > 0:
                # Dự đoán xem đây là ai
                int_id, confidence = self.recognizer.predict(gray[y:y+h, x:x+w])
                
                # ⚡ SỬ DỤNG NGƯỠNG TỪ CẤU HÌNH: confidence < ngưỡng mới chấp nhận
                if confidence < self.confidence_threshold:
                    emp_id = self.labels.get(int_id, "Unknown")
                else:
                    # Nếu confidence cao = không chắc chắn → coi như chưa nhận diện được
                    emp_id = "Unknown"
            else:
                emp_id = "Unknown"
                
            names.append(emp_id)

        return locations, names