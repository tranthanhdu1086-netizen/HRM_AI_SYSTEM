# 🔐 Luồng Đăng Nhập Admin - Chi Tiết Tương Tác Dữ Liệu

**Tài liệu này giải thích**: Từ khi Admin nhập username/password → tới khi giao diện sẵn sàng sử dụng  
**Hiển thị**: File chạy → Hàm gọi → Database query → Dữ liệu lấy từ đâu

---

## 📌 BƯỚC 1: Khởi Động Ứng Dụng

```
$ python main.py
```

| Bước | File Chạy | Hàm/Class | Mục Đích | Dữ Liệu Lấy Từ |
|------|-----------|-----------|---------|----------------|
| 1️⃣ | [main.py](main.py) | `if __name__ == "__main__"` | Entry point | Memory (khởi tạo) |
| 2️⃣ | main.py | `app = QApplication(sys.argv)` | Khởi tạo Qt Application | Memory |
| 3️⃣ | main.py | `login = LoginUI()` | Tạo form Login | Memory (UI layout) |
| 4️⃣ | main.py | `login.show()` | Hiển thị dialog đăng nhập | Screen |

---

## 📌 BƯỚC 2: Admin Nhập Username & Password

```
┌─────────────────────────────────┐
│  ĐĂNG NHẬP - HRM AI SYSTEM      │
│                                 │
│  [admin            ✓]  Username │
│  [••••••••         ✓]  Password │
│                                 │
│      [ Đăng nhập ]  [ Thoát ]    │
└─────────────────────────────────┘
```

**Dữ Liệu Input**:
- Username: `admin`
- Password: `admin` (input từ bàn phím)

---

## 📌 BƯỚC 3: Xử Lý Đăng Nhập

| Bước | File Chạy | Hàm/Class | Mục Đích | Dữ Liệu Lấy Từ | SQL Query |
|------|-----------|-----------|---------|----------------|-----------|
| 3️⃣.1️⃣ | [gui/login_ui.py](gui/login_ui.py) | `LoginUI.handle_login()` | Kiểm tra input, gọi xác thực | Input (keyboard) | - |
| 3️⃣.2️⃣ | [database/account_model.py](database/account_model.py) | `AccountModel.authenticate()` | Truy vấn DB kiểm tra account | **DATABASE** | `SELECT AccountID, Username, Role, IsLocked, EmployeeID FROM Accounts WHERE Username=?` |
| 3️⃣.3️⃣ | account_model.py | Kiểm tra hash password | So sánh MD5 | Database | - |
| 3️⃣.4️⃣ | account_model.py | Kiểm tra IsLocked | Nếu True → reject | Database | `IsLocked = 0` |
| 3️⃣.5️⃣ | login_ui.py | `authenticate()` return | Trả lại tuple: (AccountID, Username, Role, IsLocked, EmployeeID) | Từ DB result | - |

### **Chi Tiết SQL Query #1: Lấy Account Info**
```sql
-- File: database/account_model.py, Method: authenticate()
SELECT AccountID, Username, Role, IsLocked, EmployeeID 
FROM Accounts 
WHERE Username='admin'
```

**Database**: `database/hrm_system.db` (file SQLite)  
**Dữ Liệu Trả Về**:
```
(1, 'admin', 'Admin', 0, NULL)
   ↑   ↑      ↑      ↑    ↑
   ID  User  Role  Lock  EmpID
```

**Kiểm Tra**:
1. ✅ `IsLocked == 0` → Được phép
2. ✅ Password MD5 khớp → Chính xác
3. ✅ Role = "Admin" → Quyền cao

---

## 📌 BƯỚC 4: Tạo Dashboard

| Bước | File Chạy | Hàm/Class | Mục Đích | Dữ Liệu Lấy Từ | Nguồn |
|------|-----------|-----------|---------|----------------|-------|
| 4️⃣.1️⃣ | [gui/login_ui.py](gui/login_ui.py) | `handle_login()` kết thúc | `DashboardUI(role='Admin', current_user='admin')` | Từ authenticate result | Memory |
| 4️⃣.2️⃣ | [gui/dashboard_ui.py](gui/dashboard_ui.py) | `DashboardUI.__init__()` | Khởi tạo dashboard | Parameters (role, user) | Memory |
| 4️⃣.3️⃣ | dashboard_ui.py | `self.setup_ui()` | Tạo menu bên trái | Hardcoded trong code | Memory (logic) |
| 4️⃣.4️⃣ | dashboard_ui.py | Menu logic: `if self.role == "Admin"` | Kiểm tra role → thêm menu Admin | `self.role = "Admin"` | Memory (parameter) |
| 4️⃣.5️⃣ | dashboard_ui.py | `scroll_layout.addWidget(self.menu_btn(...))` | Thêm button "Tài khoản & Phân quyền" | Hardcoded text | Memory |
| 4️⃣.6️⃣ | dashboard_ui.py | `self.init_pages()` | Tạo tất cả các trang UI | Hardcoded import | Memory |
| 4️⃣.7️⃣ | dashboard_ui.py | `self.add_pages_to_stack()` | Thêm trang vào QStackedWidget | Từ init_pages() | Memory |

### **Code Flow - setup_ui() quando Admin**

```python
# File: gui/dashboard_ui.py, Method: setup_ui()

self.role = "Admin"  # ← Từ __init__ parameter
self.current_user = "admin"

# === MENU ADMIN ===
if self.role == "Admin":  # ← True vì Admin
    scroll_layout.addWidget(self.group_label("🔧 QUẢN TRỊ"))
    # Thêm các menu này:
    scroll_layout.addWidget(self.menu_btn("Tài khoản & Phân quyền", ...))
    scroll_layout.addWidget(self.menu_btn("Nhật ký hệ thống", ...))
    scroll_layout.addWidget(self.menu_btn("Backup Database", ...))
    # ... (5 menu admin khác)

# === MENU HR (Admin cũng có) ===
if self.role in ["Admin", "HR"]:  # ← True vì Admin
    scroll_layout.addWidget(self.group_label("👥 DIỄN ĐÀN NHÂN SỰ"))
    scroll_layout.addWidget(self.menu_btn("Danh sách Nhân viên", ...))
    # ... (7 menu HR khác)

# === MENU ĐIỂM DANH (Admin cũng có) ===
if self.role in ["Admin", "HR", "Manager"]:  # ← True vì Admin
    scroll_layout.addWidget(self.group_label("⏱️ ĐIỂM DANH & AI FACE"))
    scroll_layout.addWidget(self.menu_btn("Đăng ký & Huấn luyện", ...))
    # ... (4 menu điểm danh khác)
```

**Kết Quả**: Admin thấy **tất cả menu** (Admin + HR + Điểm Danh + Hệ Thống)

---

## 📌 BƯỚC 5: Hiển Thị Giao Diện Sẵn Sàng

```
┌────────────────────────────────────────────────────────────────┐
│ Hệ Thống Quản Lý Nhân Sự AI - ERP (Quyền: Admin)              │
├──────────────┬─────────────────────────────────────────────────┤
│   MENU       │ 🏠 CHÀO MỪNG ĐẾN HỆ THỐNG ERP                  │
│              │                                                 │
│  🔧 QUẢN TRỊ │    👤 ADMIN                                     │
│  ├─ Tài khoản│    🔑 Quyền: Admin                              │
│  ├─ Nhật ký  │                                                 │
│  ├─ Backup   │                                                 │
│  └─ Config   │                                                 │
│              │                                                 │
│  👥 NHÂN SỰ  │                                                 │
│  ├─ NV       │                                                 │
│  ├─ Phòng    │                                                 │
│  └─ Lương    │                                                 │
│              │                                                 │
│ 🚪 Đăng xuất │                                                 │
└──────────────┴─────────────────────────────────────────────────┘
```

| Bước | Thành Phần | Dữ Liệu Hiển Thị | Lấy Từ |
|------|-----------|------------------|----|
| 5️⃣.1️⃣ | Title Bar | "Quyền: Admin" | Memory (`self.role`) |
| 5️⃣.2️⃣ | User Info | "👤 ADMIN \| Admin" | Memory (`self.current_user`, `self.role`) |
| 5️⃣.3️⃣ | Home Page | "CHÀO MỪNG ĐẾN HỆ THỐNG ERP" | Hardcoded text |
| 5️⃣.4️⃣ | Menu Items | Tất cả menu admin | Hardcoded (if self.role == "Admin") |

---

## 🔍 TƯƠNG TÁC DỮ LIỆU - Sơ Đồ Luồng

```
┌─────────────────────────────────────────────────────────────────┐
│  KEYBOARD INPUT: admin / admin                                  │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  [gui/login_ui.py] handle_login()                               │
│  - Kiểm tra input không rỗng                                    │
│  - Gọi: AccountModel.authenticate(username, password)           │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  [database/account_model.py] authenticate()                     │
│  - SQL: SELECT * FROM Accounts WHERE Username='admin'           │
│  - DATABASE: hrm_system.db                                      │
│  - RESULT: (1, 'admin', 'Admin', 0, NULL)                       │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Password Verification                                          │
│  - Lấy: Password từ DB (MD5 hash)                              │
│  - So sánh: MD5('admin') == Database password hash              │
│  - Kết quả: ✅ MATCH                                             │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Lock Status Check                                              │
│  - Lấy: IsLocked từ DB (= 0)                                   │
│  - Kiểm tra: 0 = Mở khóa, 1 = Khóa                         │
│  - Kết quả: ✅ CÓ QUY TRUY CẬP                                   │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Return: (AccountID=1, Username='admin', Role='Admin', ...)     │
│  Store in MEMORY (not database anymore)                         │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  [gui/dashboard_ui.py] DashboardUI(__init__)                    │
│  - self.role = 'Admin' (từ parameter)                           │
│  - self.current_user = 'admin' (từ parameter)                   │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  setup_ui() - Menu Generation                                   │
│  - Check: if self.role == "Admin" → True                        │
│  - Thêm: Tài khoản, Nhật ký, Backup, Config, Test Webcam       │
│  - Check: if self.role in [..., HR] → True                      │
│  - Thêm: Danh sách NV, Phòng ban, Chức vụ, Lương, ...         │
│  - Check: if self.role in [..., Manager] → True                │
│  - Thêm: Điểm danh Camera, Thống kê, Manager Dashboard        │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  init_pages() - Khởi Tạo Tất Cả UI Pages                        │
│  - self.account_page = AccountUI()                              │
│  - self.employee_page = EmployeeUI()                            │
│  - self.attendance_page = AttendanceUI(role='Admin')            │
│  - ... (30+ pages initialize)                                   │
│  - DỮ LIỆU: Memory (không truy cập DB cho đến khi click)       │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  add_pages_to_stack() - Hiển Thị Dashboard                      │
│  - Hiển thị Home Page (trang chủ)                              │
│  - Tất cả menu sẵn sàng để click                               │
│  - DỮ LIỆU: Home page text (hardcoded)                         │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│  DASHBOARD READY ✅                                              │
│  (Chưa truy cập DB cho đến khi click menu)                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📊 VÍ DỤ 2: Admin Click "Danh Sách Nhân Viên"

**Lúc này điều gì xảy ra?**

| Bước | File Chạy | Hàm/Class | Mục Đích | SQL Query | Dữ Liệu Lấy Từ |
|------|-----------|-----------|---------|-----------|----------------|
| 1️⃣ | [gui/dashboard_ui.py](gui/dashboard_ui.py) | `menu_btn(...clicked)` | Trigger click event | - | User click |
| 2️⃣ | dashboard_ui.py | `lambda: self.go(self.employee_page)` | Gọi go() function | - | Parameter |
| 3️⃣ | dashboard_ui.py | `def go()` | Switch trang trong QStackedWidget | - | Memory |
| 4️⃣ | [gui/employee_ui.py](gui/employee_ui.py) | `EmployeeUI __init__()` (đã tạo ở init_pages) | Hiển thị page Employee | - | - |
| 5️⃣ | employee_ui.py | `load_employees()` | Tải dữ liệu nhân viên | `SELECT * FROM Employees ORDER BY EmployeeID` | **DATABASE** |
| 6️⃣ | [database/employee_model.py](database/employee_model.py) | `EmployeeModel.get_all()` | Query tất cả NV | (xem bên dưới) | **hrm_system.db** |

### **Chi Tiết SQL Query #2: Lấy Danh Sách Nhân Viên**

```sql
-- File: database/employee_model.py, Method: get_all()
SELECT e.EmployeeID, e.FullName, e.DOB, e.Gender, e.Phone, 
       e.Email, e.DepartmentID, d.DepartmentName, 
       e.PositionID, p.PositionName, e.JoinDate, e.Status
FROM Employees e
LEFT JOIN Departments d ON e.DepartmentID = d.DepartmentID
LEFT JOIN Positions p ON e.PositionID = p.PositionID
ORDER BY e.EmployeeID
```

**Dữ Liệu Trả Về** (ví dụ):
```
[
  (1, 'Trần Thanh Dương', '1990-05-15', 'Nam', '0987654321', 'duong@gmail.com', 1, 'IT', 2, 'Developer', '2023-01-10', 'Active'),
  (2, 'Lê Văn B', '1995-03-20', 'Nam', '0912345678', 'vanb@gmail.com', 2, 'HR', 3, 'Officer', '2023-06-01', 'Active'),
  ...
]
```

**Hiển Thị trên UI**:
```
┌─────────────────────────────────────────────────────────┐
│ DANH SÁCH NHÂN VIÊN                                     │
├─────┬──────────────┬──────────┬─────────┬──────────────┤
│ ID  │ Họ Tên       │ Phòng Ban│ Chức vụ │ Trạng thái   │
├─────┼──────────────┼──────────┼─────────┼──────────────┤
│ 1   │ Trần Thanh   │ IT       │ Dev     │ Active       │
│ 2   │ Lê Văn B     │ HR       │ Officer │ Active       │
└─────┴──────────────┴──────────┴─────────┴──────────────┘
```

---

## 📊 VÍ DỤ 3: Admin Click "Nhật Ký Hệ Thống"

| Bước | File Chạy | Hàm/Class | Mục Đích | SQL Query | Dữ Liệu Lấy Từ |
|------|-----------|-----------|---------|-----------|----------------|
| 1️⃣ | [gui/system_log_ui.py](gui/system_log_ui.py) | `SystemLogUI __init__()` | Hiển thị log page | - | - |
| 2️⃣ | system_log_ui.py | `load_logs()` | Tải nhật ký | `SELECT * FROM SystemLogs ORDER BY Timestamp DESC` | **DATABASE** |
| 3️⃣ | [database/system_log_model.py](database/system_log_model.py) | `SystemLogModel.get_all()` | Query tất cả log | (xem bên dưới) | **hrm_system.db** |

### **Chi Tiết SQL Query #3: Lấy Nhật Ký Hệ Thống**

```sql
-- File: database/system_log_model.py, Method: get_all()
SELECT LogID, Username, Action, TableName, Details, Timestamp
FROM SystemLogs
ORDER BY Timestamp DESC
LIMIT 1000
```

**Dữ Liệu Trả Về** (ví dụ):
```
[
  (1, 'admin', 'CREATE', 'Employees', 'Added EmpID=10', '2026-03-19 10:30:45'),
  (2, 'hr01', 'UPDATE', 'Salaries', 'SalaryID=5, new amount=15000000', '2026-03-19 09:15:20'),
  (3, 'admin', 'DELETE', 'Accounts', 'AccountID=8 deleted', '2026-03-19 08:45:10'),
  ...
]
```

**Hiển Thị trên UI**:
```
┌──────────────────────────────────────────────────────────────┐
│ NHẬT KÝ HỆ THỐNG                                             │
├─────┬──────┬────────┬─────────┬──────────────┬──────────────┤
│ STT │ User │ Action │ Table   │ Details      │ Thời Gian    │
├─────┼──────┼────────┼─────────┼──────────────┼──────────────┤
│ 1   │ admin│ CREATE │Employees│ Added EmpID=1│ 10:30:45     │
│ 2   │ hr01 │ UPDATE │ Salaries│ Amount change│ 09:15:20     │
└─────┴──────┴────────┴─────────┴──────────────┴──────────────┘
```

---

## 📊 VÍ DỤ 4: Admin Click "Điểm Danh Camera"

| Bước | File Chạy | Hàm/Class | Mục Đích | Dữ Liệu Lấy Từ | Chi Tiết |
|------|-----------|-----------|---------|----------------|---------|
| 1️⃣ | [gui/attendance_ui.py](gui/attendance_ui.py) | `AttendanceUI.__init__(role='Admin')` | Tạo attendance page | Parameter | role check: role != 'Employee' ✅ |
| 2️⃣ | attendance_ui.py | `setup_ui()` | Tạo camera UI | Hardcoded | Camera label, buttons, checkboxes |
| 3️⃣ | attendance_ui.py | `load_today_history()` | Tải lịch sử hôm nay | **DATABASE** | SQL |
| 4️⃣ | [database/attendance_model.py](database/attendance_model.py) | `AttendanceModel.get_attendance_by_date()` | Query attendance | **hrm_system.db** | Xem SQL bên dưới |

### **Chi Tiết SQL Query #4: Lấy Điểm Danh Hôm Nay**

```sql
-- File: database/attendance_model.py, Method: get_attendance_by_date()
SELECT a.AttendanceID, a.EmployeeID, e.FullName, a.CheckDate, 
       a.CheckInTime, a.CheckOutTime, a.Status
FROM Attendance a
JOIN Employees e ON a.EmployeeID = e.EmployeeID
WHERE a.CheckDate = '2026-03-19'
ORDER BY a.AttendanceID DESC
```

**Dữ Liệu Trả Về** (ví dụ):
```
[
  (1, 1, 'Trần Thanh Dương', '2026-03-19', '08:00:30', '17:30:45', 'Có mặt'),
  (2, 2, 'Lê Văn B', '2026-03-19', '08:05:15', '17:35:20', 'Trễ'),
  ...
]
```

**Hiển Thị trên UI - PHẢI CAMERA**:

| Bước | Dữ Liệu | Lấy Từ |
|------|---------|--------|
| 1️⃣ | Camera stream | Webcam (real-time) |
| 2️⃣ | Face recognition model | `ai/trainer.yml` (file bộ nhớ AI) |
| 3️⃣ | Face encoding | `ai/label_map.json` (mapping ID) |
| 4️⃣ | Khi nhận diện → check-in/out | **DATABASE** (insert/update Attendance) |

### **Chi Tiết SQL Query #4b: Khi Quét Mặt**

```sql
-- File: database/attendance_model.py, Method: process_attendance()

--- LẦN ĐẦU (Check-IN):
INSERT INTO Attendance (EmployeeID, CheckDate, CheckInTime, Status)
VALUES (1, '2026-03-19', '08:00:30', 'Có mặt')

--- LẦN SAU (Check-OUT - sau 60 giây):
UPDATE Attendance 
SET CheckOutTime = '17:30:45'
WHERE EmployeeID=1 AND CheckDate='2026-03-19' AND CheckOutTime IS NULL

--- CA TIẾP THEO (Check-IN - sau 60 giây từ check-out):
INSERT INTO Attendance (EmployeeID, CheckDate, CheckInTime, Status)
VALUES (1, '2026-03-19', '13:01:00', 'Có mặt')  ← Ca 2 (hừng, nếu có)
```

---

## 🎯 TÓM TẮT - LƯỚI DỮ LIỆU

| Giai Đoạn | File Chạy | Lấy Dữ Liệu Từ | Loại Dữ Liệu | Ví Dụ |
|-----------|-----------|----------------|--------------|--------|
| **1. Đăng nhập** | login_ui.py | Keyboard | Input | "admin" |
| **2. Xác thực** | account_model.py | **DATABASE** | Query SELECT | Username, Role, IsLocked |
| **3. Tạo Dashboard** | dashboard_ui.py | Memory (parameter) | Variable | role='Admin' |
| **4. Hiển thị Menu** | dashboard_ui.py | Memory (logic) | Hardcoded if/else | Menu theo role |
| **5. Click Danh Sách NV** | employee_ui.py | **DATABASE** | Query SELECT | Tất cả nhân viên |
| **6. Click Nhật Ký** | system_log_ui.py | **DATABASE** | Query SELECT | Tất cả log records |
| **7. Click Điểm Danh** | attendance_ui.py | **DATABASE** + Webcam | Query + Camera | Lịch sử hôm nay + Video |
| **8. Quét mặt** | attendance_model.py | Webcam + AI + **DATABASE** | Camera frame + Model | Recognize → insert/update |

---

## 🔄 FLOW - TỪ DATABASE VỀ MEMORY

```
┌────────────────────────────────────────────────────────────┐
│ DATABASE (Persistent Storage)                              │
│ ├─ hrm_system.db (SQLite file on disk)                     │
│ │  ├─ Accounts table (username, password, role)            │
│ │  ├─ Employees table (NV info)                            │
│ │  ├─ SystemLogs table (audit logs)                        │
│ │  ├─ Attendance table (check-in/out)                      │
│ │  └─ ... 7 other tables                                   │
│ └─ dataset/ folder (Face images)                           │
│ └─ ai/ folder (trainer.yml, label_map.json)               │
└────────────┬──────────────────────────────────────────────┘
             │ (SQL Query via cursor)
             ▼
┌────────────────────────────────────────────────────────────┐
│ DATABASE MODELS (Python layer)                             │
│ ├─ [database/account_model.py] authenticate()              │
│ ├─ [database/employee_model.py] get_all()                  │
│ ├─ [database/system_log_model.py] get_all()               │
│ ├─ [database/attendance_model.py] process_attendance()     │
│ └─ ... other models                                        │
└────────────┬──────────────────────────────────────────────┘
             │ (Return tuple/list)
             ▼
┌────────────────────────────────────────────────────────────┐
│ GUI LAYER (PyQt5)                                          │
│ ├─ [gui/login_ui.py] LoginUI                               │
│ ├─ [gui/dashboard_ui.py] DashboardUI                       │
│ ├─ [gui/employee_ui.py] EmployeeUI                         │
│ ├─ [gui/system_log_ui.py] SystemLogUI                      │
│ ├─ [gui/attendance_ui.py] AttendanceUI                     │
│ └─ ... other UIs                                           │
└────────────┬──────────────────────────────────────────────┘
             │ (Display to screen)
             ▼
┌────────────────────────────────────────────────────────────┐
│ MEMORY (Runtime Storage)                                   │
│ ├─ User login info (username, role in memory)              │
│ ├─ QTableWidget rows (nhân viên list in table)            │
│ ├─ QLabel text (log entries on screen)                     │
│ ├─ Camera frame (OpenCV Mat object)                        │
│ └─ Face recognition model (trainer.yml loaded)            │
└────────────────────────────────────────────────────────────┘
```

---

## 📁 TÓM TẮT CẤU TRÚC FILE

```
HRM_AI_SYSTEM/
│
├── main.py  ← Entry point, tạo LoginUI
│
├── gui/  ← Giao diện người dùng
│   ├── login_ui.py  
│   │   └─ File này gọi: AccountModel.authenticate()
│   │   └─ Tạo: DashboardUI(role, current_user)
│   │
│   ├── dashboard_ui.py  ← Màn hình chính
│   │   ├─ Tạo menu dựa trên: role parameter
│   │   ├─ Gọi init_pages(): tạo tất cả UI pages
│   │   ├─ Gọi add_pages_to_stack(): thêm vào stack
│   │   └─ Quy định menu theo role:
│   │       ├─ Admin: Tài khoản + HR + Điểm danh + Hệ thống
│   │       ├─ HR: HR + Điểm danh
│   │       ├─ Manager: Điểm danh
│   │       └─ Employee: Thông tin cá nhân
│   │
│   ├── employee_ui.py  ← Danh sách nhân viên
│   │   └─ Gọi: EmployeeModel.get_all()
│   │   └─ Lấy từ: DATABASE (Employees table)
│   │
│   ├── system_log_ui.py  ← Nhật ký hệ thống
│   │   └─ Gọi: SystemLogModel.get_all()
│   │   └─ Lấy từ: DATABASE (SystemLogs table)
│   │
│   ├── account_ui.py  ← Quản lý tài khoản
│   │   └─ Gọi: AccountModel.get_all()
│   │   └─ Lấy từ: DATABASE (Accounts table)
│   │
│   ├── attendance_ui.py  ← Điểm danh camera
│   │   ├─ Kiểm tra: if role == "Employee" → BLOCKED
│   │   ├─ Gọi: AttendanceModel.get_attendance_by_date()
│   │   ├─ Lấy từ: DATABASE (history) + Webcam (camera)
│   │   └─ Gọi: FaceRecognizer.recognize(frame)
│   │       └─ Lấy từ: AI model (trainer.yml, label_map.json)
│   │
│   ├── attendance_history_ui.py
│   │   ├─ Kiểm tra: if role == "Employee" → BLOCKED
│   │   └─ Gọi: AttendanceModel.get_attendance_history()
│   │       └─ Lấy từ: DATABASE (Attendance table join Employees)
│   │
│   └── ... (30+ other UIs)
│
├── database/  ← Tầng dữ liệu
│   ├── db_connect.py  ← Kết nối SQLite
│   │   └─ File: hrm_system.db (database chính)
│   │
│   ├── account_model.py
│   │   └─ authenticate(username, password)
│   │       └─ SQL: SELECT * FROM Accounts WHERE Username=?
│   │       └─ Lấy từ: hrm_system.db
│   │
│   ├── employee_model.py
│   │   └─ get_all()
│   │       └─ SQL: SELECT * FROM Employees JOIN Departments...
│   │       └─ Lấy từ: hrm_system.db
│   │
│   ├── system_log_model.py
│   │   └─ get_all()
│   │       └─ SQL: SELECT * FROM SystemLogs ORDER BY Timestamp DESC
│   │       └─ Lấy từ: hrm_system.db
│   │
│   ├── attendance_model.py
│   │   ├─ get_attendance_by_date()
│   │   │   └─ SQL: SELECT * FROM Attendance WHERE CheckDate=?
│   │   │   └─ Lấy từ: hrm_system.db
│   │   └─ process_attendance(emp_id)
│   │       └─ INSERT/UPDATE Attendance
│   │       └─ Ghi vào: hrm_system.db
│   │
│   └─ ... (8 other models)
│
├── ai/  ← AI & Face Recognition
│   ├── face_recognizer.py
│   │   ├─ load_model()
│   │   │   └─ Load từ: ai/trainer.yml, ai/label_map.json
│   │   ├─ recognize(frame)
│   │   │   └─ Input: camera frame (OpenCV Mat)
│   │   │   └─ Output: predicted faces + confidence
│   │   └─ train_model()
│   │       └─ Train từ: dataset/ folder images
│   │       └─ Lưu vào: ai/trainer.yml, ai/label_map.json
│   │
│   ├── trainer.yml  ← Face model (binary)
│   ├── label_map.json  ← ID mapping (NV01 → 0, NV02 → 1)
│   └─ face_anti_spoof.py
│
├── dataset/  ← Ảnh khuôn mặt
│   ├── User.NV01.1.jpg
│   ├── User.NV01.2.jpg
│   └─ ... (50+ images per employee)
│
├── database/
│   └─ hrm_system.db  ← Main SQLite database
│
└── backups/  ← Database backups
    └─ hrm_backup_20260319_103045.db
```

---

## 🎯 KẾT LUẬN

**Khi Admin Đăng Nhập:**

1. **[login_ui.py]** Nhận input → Gọi AccountModel
2. **[account_model.py]** Query DATABASE → Lấy username, role
3. **[dashboard_ui.py]** Nhận role parameter → Tạo menu động
4. **[Menu Logic]** `if self.role == "Admin"` → Thêm 15+ menu
5. **[init_pages()]** Tạo tất cả UI pages (memory, chưa load dữ liệu)
6. **[Khi click button]** Gọi page tương ứng → Query DATABASE

**Dữ Liệu Lấy Từ:**
- **DATABASE**: Lúc đăng nhập, click menu, tìm kiếm
- **MEMORY**: Role, username, QTableWidget rows
- **FILE**: Ảnh face (dataset/), model AI (ai/trainer.yml)
- **WEBCAM**: Camera stream (real-time)
- **HARDCODED**: Menu text, UI layout (cơ bản)

---

**📌 TÓMT TẮT LỆNH SQL CHÍNH**

| Chức Năng | SQL |
|-----------|-----|
| Đăng nhập | `SELECT ... FROM Accounts WHERE Username=?` |
| Danh sách NV | `SELECT ... FROM Employees JOIN Departments...` |
| Nhật ký | `SELECT ... FROM SystemLogs ORDER BY Timestamp DESC` |
| Điểm danh | `SELECT ... FROM Attendance WHERE CheckDate=?` |
| Lương | `SELECT ... FROM Salaries WHERE YearMonth=?` |

