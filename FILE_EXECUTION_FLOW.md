# 🔗 File Chạy Lấy Dữ Liệu Từ File Nào?

**Tài liệu này rõ ràng: File/Script nào được EXECUTE → Lấy dữ liệu từ FILE/SOURCE nào**

---

## 🎬 BƯỚC 1: Chạy Ứng Dụng

```bash
python main.py
```

**Luồng File Execute:**

```
[main.py] ← ENTRY POINT (File thực thi đầu tiên)
   ↓
[gui/login_ui.py] ← File được import và chạy
   ↓
[gui/dashboard_ui.py] ← File được import nếu login thành công
   ↓
[Các file khác theo menu] ← Import động khi click
```

---

## 📊 CHI TIẾT: File Chạy → Lấy Từ File Nào

### **1️⃣ KHỞI ĐỘNG**

```
┌─────────────────────────────────────┐
│ 🔴 CHẠY: main.py                    │
├─────────────────────────────────────┤
│ Nội dung:                           │
│  - Tạo QApplication                 │
│  - Tạo LoginUI()                    │
│  - app.exec_()                      │
├─────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ❌ Không lấy từ file nào            │
│  ✅ Chỉ tạo object, chưa truy cập DB│
└─────────────────────────────────────┘
```

---

### **2️⃣ BƯỚC ĐĂNG NHẬP**

```
┌─────────────────────────────────────┐
│ 🔴 CHẠY: gui/login_ui.py            │
├─────────────────────────────────────┤
│ Hàm quan trọng:                     │
│  - LoginUI.__init__()               │
│  - setup_ui() → tạo form đăng nhập  │
│  - handle_login() → khi click button│
├─────────────────────────────────────┤
│ handle_login() GỌI:                │
│  → AccountModel.authenticate()      │
├─────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: database/hrm_system.db    │
│  📋 TABLE: Accounts                 │
│  📛 SQL: SELECT * WHERE Username=?  │
└─────────────────────────────────────┘
```

**Chi tiết:**
- **File Python Chạy**: `gui/login_ui.py`
- **File Lấy Dữ Liệu**: `database/hrm_system.db` (SQLite)
- **Từ Table**: `Accounts` (Username, Password, Role)

---

### **3️⃣ BƯỚC DASHBOARD - ADMIN**

```
┌─────────────────────────────────────┐
│ 🔴 CHẠY: gui/dashboard_ui.py        │
├─────────────────────────────────────┤
│ Hàm quan trọng:                     │
│  - DashboardUI.__init__()           │
│  - setup_ui() → tạo menu            │
│  - Menu được create dựa vào:        │
│    if self.role == "Admin"          │
├─────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: Memory (Parameter)        │
│  📋 VARIABLE: self.role = "Admin"   │
│  ❌ Không query database lúc này    │
└─────────────────────────────────────┘
```

**Chi tiết:**
- **File Python Chạy**: `gui/dashboard_ui.py`
- **File Lấy Dữ Liệu**: Memory (parameter từ login_ui.py)
- **Biến**: `role = "Admin"`

---

### **4️⃣ CLICK MENU - VÍ DỤ: "Danh Sách Nhân Viên"**

```
┌─────────────────────────────────────┐
│ 🔴 CHẠY: gui/employee_ui.py         │
├─────────────────────────────────────┤
│ Hàm quan trọng:                     │
│  - EmployeeUI.__init__()            │
│  - setup_ui()                       │
│  - load_employees() ← GỌI ĐÂY       │
├─────────────────────────────────────┤
│ load_employees() GỌI:              │
│  → EmployeeModel.get_all()          │
├─────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: database/hrm_system.db    │
│  📋 TABLE: Employees (join Dept)    │
│  📛 SQL: SELECT * FROM Employees... │
└─────────────────────────────────────┘
```

**Chi tiết:**
- **File Python Chạy**: `gui/employee_ui.py`
- **File Model** (được gọi): `database/employee_model.py`
- **File Lấy Dữ Liệu**: `database/hrm_system.db`
- **Từ Table**: `Employees`, `Departments`, `Positions`

---

### **5️⃣ CLICK MENU - "Nhật Ký Hệ Thống"**

```
┌─────────────────────────────────────┐
│ 🔴 CHẠY: gui/system_log_ui.py       │
├─────────────────────────────────────┤
│ Hàm quan trọng:                     │
│  - SystemLogUI.__init__()           │
│  - load_logs() ← GỌI ĐÂY            │
├─────────────────────────────────────┤
│ load_logs() GỌI:                   │
│  → SystemLogModel.get_all()         │
├─────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: database/hrm_system.db    │
│  📋 TABLE: SystemLogs               │
│  📛 SQL: SELECT * FROM SystemLogs...|
└─────────────────────────────────────┘
```

**Chi tiết:**
- **File Python Chạy**: `gui/system_log_ui.py`
- **File Model**: `database/system_log_model.py`
- **File Lấy Dữ Liệu**: `database/hrm_system.db`
- **Từ Table**: `SystemLogs`

---

### **6️⃣ CLICK MENU - "Điểm Danh Camera"**

```
┌──────────────────────────────────────┐
│ 🔴 CHẠY: gui/attendance_ui.py        │
├──────────────────────────────────────┤
│ Hàm quan trọng:                      │
│  - AttendanceUI.__init__()           │
│  - setup_ui()                        │
│  - load_today_history() ← GỌI LẦN 1 │
│  - toggle_camera() ← Mở camera      │
│  - update_frame() ← Chạy liên tục   │
├──────────────────────────────────────┤
│ load_today_history() GỌI:           │
│  → AttendanceModel.get_attendance_by│
│     _date(today)                    │
├──────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: database/hrm_system.db    │
│  📋 TABLE: Attendance (join Emp)    │
│  📛 SQL: SELECT * WHERE CheckDate...│
└──────────────────────────────────────┘
```

**Chi tiết**:
- **File Python Chạy**: `gui/attendance_ui.py`
- **File Model**: `database/attendance_model.py`
- **File Lấy Dữ Liệu**: `database/hrm_system.db`
- **Từ Table**: `Attendance`, `Employees`

```
┌──────────────────────────────────────┐
│ 🔴 CHẠY: ai/face_recognizer.py      │
├──────────────────────────────────────┤
│ Hàm quan trọng:                      │
│  - recognize(frame) ← Chạy mỗi frame│
├──────────────────────────────────────┤
│ recognize() GỌI:                    │
│  - self.recognizer.predict()        │
│  - So sánh confidence vs threshold   │
├──────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: ai/trainer.yml (file)     │
│  ✅ FROM: ai/label_map.json (file)  │
│  ✅ FROM: Webcam (camera)           │
└──────────────────────────────────────┘
```

**Chi tiết**:
- **File Python Chạy**: `ai/face_recognizer.py`
- **File Lấy Dữ Liệu #1**: `ai/trainer.yml` (Face model)
- **File Lấy Dữ Liệu #2**: `ai/label_map.json` (ID mapping)
- **File Lấy Dữ Liệu #3**: Webcam (real-time)

```
┌──────────────────────────────────────┐
│ 🔴 CHẠY: database/attendance_model.py│
├──────────────────────────────────────┤
│ Hàm quan trọng:                      │
│  - process_attendance(emp_id)        │
├──────────────────────────────────────┤
│ Khi nhận diện → INSERT/UPDATE:      │
│  INSERT INTO Attendance(...)         │
│  UPDATE Attendance SET ...           │
├──────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: database/hrm_system.db    │
│  📋 TABLE: Attendance (insert/update)│
└──────────────────────────────────────┘
```

**Chi tiết**:
- **File Python Chạy**: `database/attendance_model.py`
- **File Lấy DỮ LIỆU**: `database/hrm_system.db`
- **Loại Hành Động**: INSERT (check-in lần 1) hoặc UPDATE (check-out)

---

### **7️⃣ CLICK MENU - "Lịch Sử Điểm Danh"**

```
┌──────────────────────────────────────┐
│ 🔴 CHẠY: gui/attendance_history_ui.py│
├──────────────────────────────────────┤
│ Hàm quan trọng:                      │
│  - AttendanceHistoryUI.__init__()    │
│  - search() ← GỌI ĐÂY                │
├──────────────────────────────────────┤
│ search() GỌI:                       │
│  → AttendanceModel.get_attendance_   │
│     history(from_date, to_date, emp) │
├──────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: database/hrm_system.db    │
│  📋 TABLE: Attendance (filter)       │
│  📛 SQL: SELECT * WHERE ...          │
│  📛 AND: from_date: to_date          │
└──────────────────────────────────────┘
```

**Chi tiết**:
- **File Python Chạy**: `gui/attendance_history_ui.py`
- **File Model**: `database/attendance_model.py`
- **File Lấy Dữ Liệu**: `database/hrm_system.db`
- **Từ Table**: `Attendance`, `Employees`

---

### **8️⃣ CLICK MENU - "Huấn Luyện AI"**

```
┌──────────────────────────────────────┐
│ 🔴 CHẠY: gui/face_register_ui.py     │
├──────────────────────────────────────┤
│ Hàm quan trọng:                      │
│  - train_ai_model() ← Click button   │
├──────────────────────────────────────┤
│ train_ai_model() GỌI:               │
│  → AI_FaceRecognizer.train_model()  │
├──────────────────────────────────────┤
│ train_model() PROCESS:              │
│  1. Đọc ảnh từ dataset/             │
│  2. Tìm khuôn mặt trong mỗi ảnh     │
│  3. Train LBPH model                │
│  4. Lưu model vào ai/trainer.yml    │
│  5. Lưu mapping vào ai/label_map.json│
├──────────────────────────────────────┤
│ LẤY DỮ LIỆU TỪ:                    │
│  ✅ FROM: dataset/*.jpg (ảnh)       │
│  📝 Ghi Vào: ai/trainer.yml (model) │
│  📝 Ghi Vào: ai/label_map.json      │
└──────────────────────────────────────┘
```

**Chi tiết**:
- **File Python Chạy**: `gui/face_register_ui.py`
- **File Model Chạy**: `ai/face_recognizer.py`
- **File Lấy Dữ Liệu**: `dataset/User.NV01.*.jpg`, `dataset/User.NV02.*.jpg`, ...
- **File Ghi Dữ Liệu**: 
  - `ai/trainer.yml` (Face model)
  - `ai/label_map.json` (ID mapping)

---

## 🎯 TỔNG HỢP: BẢNG FILE CHẠY → LẤY TỪ FILE

| File Python Chạy | Hàm Gọi | Lấy Dữ Liệu Từ | Loại |
|------------------|---------|-----------------|------|
| **main.py** | Entry point | Memory | - |
| **gui/login_ui.py** | handle_login() | `database/hrm_system.db` (Accounts) | Database |
| **gui/dashboard_ui.py** | setup_ui() | Memory (role parameter) | Memory |
| **gui/employee_ui.py** | load_employees() | `database/hrm_system.db` (Employees) | Database |
| **gui/system_log_ui.py** | load_logs() | `database/hrm_system.db` (SystemLogs) | Database |
| **gui/attendance_ui.py** | load_today_history() | `database/hrm_system.db` (Attendance) | Database |
| **ai/face_recognizer.py** | recognize() | `ai/trainer.yml`, `ai/label_map.json` | File AI |
| **ai/face_recognizer.py** | recognize() | Webcam | Camera |
| **database/attendance_model.py** | process_attendance() | `database/hrm_system.db` | Database (INSERT/UPDATE) |
| **gui/attendance_history_ui.py** | search() | `database/hrm_system.db` (Attendance) | Database |
| **ai/face_recognizer.py** | train_model() | `dataset/*.jpg` | Image Files |
| **ai/face_recognizer.py** | train_model() → Ghi | `ai/trainer.yml`, `ai/label_map.json` | Write Model |
| **gui/employee_ui.py** | add_employee() | Memory (input) → `database/hrm_system.db` | Database (INSERT) |
| **gui/account_ui.py** | get_accounts() | `database/hrm_system.db` (Accounts) | Database |
| **gui/salary_ui.py** | load_salary() | `database/hrm_system.db` (Salaries, Contracts) | Database |
| **gui/report_ui.py** | load_report() | `database/hrm_system.db` (Attendance) | Database |

---

## 📁 SƠ ĐỒ TỔNG THỂ: FILE CHẠY → FILE LẤDỮ LIỆU

```
┌─────────────────────────────────────────────────────────┐
│ FILE THỰC TỤC (.PY)                                     │
├─────────────────────────────────────────────────────────┤
│ main.py                                                 │
│  └─> gui/login_ui.py                                    │
│       └─> database/account_model.py ──> database/       │
│                                          hrm_system.db   │
│            └─> gui/dashboard_ui.py                       │
│                 ├─> gui/employee_ui.py ──> database/    │
│                 │                         hrm_system.db  │
│                 ├─> gui/attendance_ui.py                 │
│                 │    ├─> database/hrm_system.db          │
│                 │    └─> ai/face_recognizer.py           │
│                 │         ├─> ai/trainer.yml (model)    │
│                 │         ├─> ai/label_map.json         │
│                 │         └─> Webcam (camera)           │
│                 └─> [30+ other UIs]                     │
│                      └─> database/hrm_system.db         │
│                                                          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ FILE DỮ LIỆU (DATABASE, CONFIG, MODELS)                │
├─────────────────────────────────────────────────────────┤
│ database/hrm_system.db                                  │
│  ├─ Accounts table                                      │
│  ├─ Employees table                                     │
│  ├─ Departments table                                   │
│  ├─ Positions table                                     │
│  ├─ Shifts table                                        │
│  ├─ Attendance table ← Most frequently accessed         │
│  ├─ Contracts table                                     │
│  ├─ Salaries table                                      │
│  ├─ SystemLogs table                                    │
│  └─ ... (11 tables total)                              │
│                                                          │
│ ai/trainer.yml ← Face Recognition Model (LBPH)         │
│ ai/label_map.json ← Employee ID Mapping                │
│ ai/encodings.pickle ← Face Encodings (Optional)        │
│                                                          │
│ dataset/*.jpg ← Face Images (50 per employee)          │
│                                                          │
│ backups/hrm_backup_*.db ← Database Backups             │
│                                                          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ EXTERNAL SOURCES (Real-Time)                            │
├─────────────────────────────────────────────────────────┤
│ Webcam ← Camera Feed (attendance_ui.py)                │
│ Keyboard Input ← User Input (login_ui.py)              │
│ Mouse Click ← User Event (dashboard_ui.py)             │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## 🔑 NHỮNG FILE QUAN TRỌNG NHẤT (Most Frequently Accessed)

```
🥇 RANK 1: database/hrm_system.db
   - Mỗi khi click menu → query database
   - Mỗi khi điểm danh → INSERT/UPDATE
   - Tần suất: ⭐⭐⭐⭐⭐ (Rất hay)

🥈 RANK 2: ai/trainer.yml + ai/label_map.json
   - Load 1 lần khi mở camera
   - Mỗi frame quét mặt → predict()
   - Tần suất: ⭐⭐⭐⭐ (Rất hay)

🥉 RANK 3: dataset/*.jpg
   - Chỉ lấy khi huấn luyện AI
   - Tần suất: ⭐ (Hiếm)

4️⃣ RANK 4: backups/hrm_backup_*.db
   - Chỉ lấy khi restore database
   - Tần suất: ⭐ (Hiếm)

5️⃣ RANK 5: Webcam
   - Real-time mỗi lần attendance_ui mở
   - Tần suất: ⭐⭐⭐⭐ (Rất hay)
```

---

## 🎯 KẾT LUẬN

**Khi chạy HRM AI System:**

```
main.py
  │
  ├─→ [Đăng Nhập]
  │   └─→ login_ui.py ← lấy từ hrm_system.db (Accounts)
  │
  └─→ [Login Thành Công]
      └─→ dashboard_ui.py ← lấy từ Memory (role parameter)
          │
          ├─→ Click "Danh Sách NV"
          │   └─→ employee_ui.py ← lấy từ hrm_system.db (Employees)
          │
          ├─→ Click "Nhật Ký"
          │   └─→ system_log_ui.py ← lấy từ hrm_system.db (SystemLogs)
          │
          ├─→ Click "Điểm Danh Camera"
          │   ├─→ attendance_ui.py ← lấy từ hrm_system.db (Attendance)
          │   └─→ face_recognizer.py ← lấy từ ai/trainer.yml + Webcam
          │       └─→ Khi nhận diện → attendance_model.py ← INSERT vào hrm_system.db
          │
          └─→ Click "Lịch Sử Điểm Danh"
              └─→ attendance_history_ui.py ← lấy từ hrm_system.db (Attendance)
```

**File chính được truy cập:**
- ✅ `database/hrm_system.db` (mỗi menu click)
- ✅ `ai/trainer.yml` (khi mở camera)
- ✅ `ai/label_map.json` (khi mở camera)
- ✅ Webcam (khi mở camera)
- ✅ `dataset/*.jpg` (khi huấn luyện AI)
- ✅ Memory (role parameter)

