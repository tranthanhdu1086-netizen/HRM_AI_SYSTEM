import os
import cv2
import pickle
import face_recognition

class FaceTrainer:
    def __init__(self, dataset_path="dataset", encodings_file="ai/encodings.pickle"):
        self.dataset_path = dataset_path
        self.encodings_file = encodings_file

    def train(self):
        print("[INFO] Bắt đầu quá trình trích xuất đặc trưng khuôn mặt...")
        known_encodings = []
        known_names = []

        if not os.path.exists(self.dataset_path):
            print("[ERROR] Thư mục dataset không tồn tại. Vui lòng chụp ảnh nhân viên trước.")
            return False

        # Duyệt qua tất cả các thư mục con trong dataset (mỗi thư mục là 1 Mã NV)
        for root, dirs, files in os.walk(self.dataset_path):
            for file in files:
                if file.endswith("jpg") or file.endswith("png"):
                    image_path = os.path.join(root, file)
                    
                    # Lấy tên thư mục chứa ảnh làm ID nhân viên (VD: thư mục NV01 -> name = NV01)
                    name = os.path.basename(root)

                    # Đọc ảnh bằng OpenCV và chuyển sang hệ màu RGB (yêu cầu của face_recognition)
                    image = cv2.imread(image_path)
                    if image is None:
                        continue
                        
                    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

                    # Xác định vị trí khuôn mặt trong ảnh và trích xuất đặc trưng (128 điểm)
                    boxes = face_recognition.face_locations(rgb_image, model="hog")
                    encodings = face_recognition.face_encodings(rgb_image, boxes)

                    # Lưu đặc trưng và tên tương ứng vào mảng
                    for encoding in encodings:
                        known_encodings.append(encoding)
                        known_names.append(name)

        # Đóng gói dữ liệu và lưu vào file pickle để dùng cho lúc Điểm danh
        data = {"encodings": known_encodings, "names": known_names}
        
        # Đảm bảo thư mục ai đã tồn tại để lưu file
        os.makedirs(os.path.dirname(self.encodings_file), exist_ok=True)
        
        with open(self.encodings_file, "wb") as f:
            pickle.dump(data, f)
            
        print(f"[SUCCESS] Đã huấn luyện xong! Lưu bộ nhớ AI tại: {self.encodings_file}")
        return True

# Cho phép chạy file này độc lập để test
if __name__ == "__main__":
    trainer = FaceTrainer()
    trainer.train()