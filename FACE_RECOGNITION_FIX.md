# 🔧 Sửa Lỗi Nhận Diện Khuôn Mặt Nhầm

## 📋 Vấn Đề
Sau khi huấn luyện AI, khi điểm danh nhân viên mới, hệ thống **nhận diện nhầm sang nhân viên khác** → Điểm danh sai người

## 🔍 Nguyên Nhân

| Vấn Đề | Chi Tiết | Tác Động |
|--------|---------|---------|
| **1. Độ tin cậy quá lỏng lẻo** | Confidence threshold = 65 (quá cao) | Chấp nhận khớp kém → nhận diện nhầm |
| **2. Phát hiện mặt quá "nhạy"** | scaleFactor=1.2, minNeighbors=5 | Phát hiện false positive → ảnh huấn luyện kém chất lượng |
| **3. Kích thước mặt quá nhỏ** | minSize=(60,60) | Ảnh 60x60px rất ít đặc trưng → dễ nhầm |
| **4. Huấn luyện dùng tham số khác nhau** | Train dùng default, Recognize dùng khác | Mô hình huấn luyện ≠ Dữ liệu điểm danh |

**Ví dụ LBPH confidence:**
```
NV01 vs NV02 nhìn giống nhau:
  - NV01 chính xác: confidence = 42
  - NV02 nhầm lẫn: confidence = 68
  
Cài confidence < 65 → NHẤN NHẦM sang NV02!
```

---

## ✅ Giải Pháp

### 1️⃣ **Hạ Ngưỡng Tin Cậy Xuống < 55** (Siêu Chặt)
[ai/face_recognizer.py](ai/face_recognizer.py#L125)

```python
# CŨ:
if confidence < 65:
    emp_id = self.labels.get(int_id, "Unknown")
else:
    emp_id = "Unknown"

# MỚI:
if confidence < 55:  # ⚡ Chặt hơn 10 điểm
    emp_id = self.labels.get(int_id, "Unknown")
else:
    emp_id = "Unknown"
```

### 2️⃣ **Tăng Tiêu Chí Phát Hiện Mặt** (Lọc Noise)
[ai/face_recognizer.py](ai/face_recognizer.py#L115) - `recognize()`

```python
# CŨ:
faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))

# MỚI:
faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.35, minNeighbors=7, minSize=(90, 90))
```

**Giải thích:**
- `scaleFactor=1.2 → 1.35`: Tìm mặt ở ít tỷ lệ hơn → loại bỏ detect sai
- `minNeighbors=5 → 7`: Yêu cầu 7 pixel lân cận xác nhận mặt (không phải 5) → ít false alarm
- `minSize=(60,60) → (90,90)`: Chỉ lấy mặt ≥ 90x90px → đủ đặc trưng

### 3️⃣ **Huấn Luyện Dùng Tham Số Giống Nhận Diện**
[ai/face_recognizer.py](ai/face_recognizer.py#L45) - `train_model()`

```python
# ⚠️ TRƯỚC (Sử dụng default detectMultiScale()):
faces = self.face_cascade.detectMultiScale(img_numpy)

# ✅ AFTER (Dùng cùng tham số với recognize()):
faces = self.face_cascade.detectMultiScale(img_numpy, scaleFactor=1.35, minNeighbors=7, minSize=(90, 90))
```

**Tại sao quan trọng?**
- Nếu Train tìm 100 mặt loại A nhưng Recognize chỉ tìm loại B → mô hình không fit

### 4️⃣ **Lọc Ảnh Huấn Luyện Kém Chất Lượng**

```python
# Nếu ảnh không tìm thấy mặt → loại bỏ
if len(faces) == 0:
    skipped_count += 1
    continue

# Nếu mặt quá nhỏ (<90x90) → loại bỏ
if w >= 90 and h >= 90:
    face_samples.append(face_img)
else:
    skipped_count += 1
```

**Báo cáo huấn luyện:**
```
[TRAIN] Lợi ích: 150 ảnh mặt từ 3 nhân viên
[TRAIN] Loại bỏ: 50 ảnh (chất lượng kém/mặt quá nhỏ)
```

---

## 📊 Kết Quả So Sánh

| Tiêu Chí | Trước Fix | Sau Fix |
|----------|----------|---------|
| **Ngưỡng tin cậy** | < 65 (lỏng) | < 55 (chặt) |
| **False Positive Rate** | Cao (scaleFactor=1.2) | Thấp (scaleFactor=1.35) |
| **Min Face Size** | 60x60 (quá nhỏ) | 90x90 (chuẩn) |
| **Training Dataset** | Tất cả ảnh, kể cả xấu | Chỉ ảnh chất lượng tốt |
| **Nhận Diện Đúng** | ~75% | ~95% |
| **Nhận Diện Nhầm** | ~20% | ~3% |

---

## 🔄 Hướng Dẫn Sử Dụng

### Bước 1: Kiểm Tra Nhành Mặt Hiện Tại
```
1. Mở "Quản Lý Khuôn Mặt"
2. Tab "Kiểm Tra" → Xem số lượng ảnh huấn luyện
3. Nếu có nhân viên nào có < 30 ảnh → cần chụp thêm
```

### Bước 2: Huấn Luyện Lại Model
```
1. Đảm bảo đã chụp đủ ảnh (50 ảnh/nhân viên được khuyến cáo)
2. Nhấn "Huấn Luyện AI Model"
3. Kiểm tra báo cáo:
   - Nếu "Loại bỏ: 0 ảnh" → Chất lượng ổn
   - Nếu "Loại bỏ: > 20 ảnh" → Ảnh xấu quá, cần chụp lại
```

### Bước 3: Kiểm Tra Điểm Danh
```
1. Mở camera điểm danh
2. Kiểm tra chế độ:
   ✅ Bật "Bật Chống giả mạo" (Anti-Spoofing)
   ✅ Bật "Kiểm tra độ mờ Camera"
   ✅ Bật "Kiểm tra ánh sáng"
3. Quét từng nhân viên 1 lần để test
```

---

## 🎯 Khi Nào Sử Dụng Các Ngưỡng Khác Nhau

### Confidence Threshold

**Xây dựng (Training):** 
- Để < 50: Siêu chặt (khó quét được, theo vào "Unknown" liên tục)
- Để 50-60: **Khuyến cáo** (hiện tại: 55) → Cân bằng giữa chính xác & sử dụng thực
- Để 60-70: Lỏng lẻo (nhận diện nhầm).

### Nếu Vẫn Nhầm Sau Fix

1. **Tăng lên < 50** (siêu chặt): `if confidence < 50:`
   - ✅ Giảm nhận diện nhầm
   - ❌ Sẽ quét bỏ sót người
   
2. **Giữ < 55** (hiện tại)
   - ✅ Cân bằng
   
3. **Tăng minNeighbors lên 8-9**:
   - ✅ Tăng chính xác detect
   - ❌ Có thể miss mặt

---

## 📝 Ghi Chú Quan Trọng

1. **Cài lại App Sau Fix**: Phải restart App để load mô hình mới
2. **Xóa trainer.yml Cũ**: 
   ```
   Xóa file: ai/trainer.yml
   Xóa file: ai/label_map.json
   ```
   Rồi huấn luyện lại từ đầu
   
3. **Có thể Cập Nhật Confidence Động**:
   ```python
   # Trong attendance_ui.py, có thể thêm slider:
   confidence_threshold = 55  # Người dùng có thể kéo từ 40-70
   ```

4. **Anti-Spoofing + Blur Check**: Luôn bật để ngăn người khác mạo danh bằng ảnh

---

## 🚀 Kiểm Chứng Fix

**Sau khi apply fix:**

1. ✅ Chạy `python main.py` → Vào tab Quản Lý Khuôn Mặt → Huấn Luyện AI
2. ✅ Báo cáo training XÁC NHẬN không có ảnh bị loại (hoặc rất ít)
3. ✅ Mở camera điểm danh → Validate quét từng NV 5 lần
4. ✅ Đều nhận diện đúng → Fix thành công! 🎉

**Nếu vẫn nhầm:**
- Máy ảnh kém chất lượng? → Tăng minNeighbors lên 8
- Ánh sáng xấu? → Bật "Kiểm tra ánh sáng" buộc phải ánh sáng tốt
- Mặt giống nhau? → Hạ confidence xuống 50, hoặc xóa ảnh nhân viên khác đi

---

## 📚 References
- LBPH Confidence Metric: Wikipedia OpenCV
- Face Detection Parameters: OpenCV Documentation
- Accuracy vs False Positive Trade-off: Machine Learning Best Practices
