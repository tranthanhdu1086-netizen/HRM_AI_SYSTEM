# 📋 CHỨC NĂNG CÁC FILE - HRM AI SYSTEM

---

## 🔧 FILE KHỞI ĐỘNG & CẤU HÌNH

### `main.py`
- **Chức năng**: Điểm vào chính của ứng dụng
- **Chi tiết**:
  - Cấu hình UTF-8 để tránh lỗi tiếng Việt trên Windows
  - Khởi tạo kết nối Database (`DatabaseConnect`)
  - Tạo tất cả bảng nếu lần đầu chạy (`create_tables()`)
  - Khởi tạo PyQt5 Application
  - Mở màn hình đăng nhập (`LoginUI`)
  - Chạy vòng lặp sự kiện của ứng dụng

### `run.bat`
- **Chức năng**: Script tiện lợi chạy app trên Windows
- **Chi tiết**:
  - Set encoding UTF-8
  - Chạy `python main.py`

### `pyrightconfig.json`
- **Chức năng**: Cấu hình type checking cho Pylance
- **Chi tiết**: Cài đặt Python analysis cho VS Code

---

## 💾 DATABASE & MODELS

### 📁 `database/` - Kết nối & CRUD

#### `database/db_connect.py`
- **Chức năng**: Kết nối và quản lý Database SQLite
- **Chi tiết**:
  - Tạo kết nối SQLite
  - Tạo tất cả 11 bảng (Accounts, Employees, Departments, Positions, Shifts, EmployeeShifts, Attendance, Contracts, Salaries, SystemLogs, SystemConfig)
  - Gán Foreign Keys
  - Tạo tài khoản admin/hr mặc định
  - Tạo cấu hình hệ thống mặc định
  - **Backup Database**: backup file `.db` vào thư mục `backups/`
  - **Restore Database**: phục hồi từ file backup

#### `database/account_model.py`
- **Chức năng**: Quản lý Tài khoản & Phân quyền (CRUD)
- **Chi tiết**:
  - `add_account()`: Thêm tài khoản mới (role: Admin/HR/Manager/Employee)
  - `update_account()`: Sửa thông tin tài khoản
  - `delete_account()`: Xóa tài khoản (bảo vệ admin gốc)
  - `authenticate()`: Kiểm tra đăng nhập (username + password)
  - `update_role()`: Phân quyền cho tài khoản
  - `lock_account()`: Khóa tài khoản
  - `unlock_account()`: Mở khóa tài khoản
  - `get_all_accounts()`: Lấy danh sách tất cả tài khoản
  - `search_accounts()`: Tìm kiếm theo keyword

#### `database/employee_model.py`
- **Chức năng**: Quản lý Nhân viên (CRUD)
- **Chi tiết**:
  - `add_employee()`: Thêm nhân viên
  - `update_employee()`: Sửa thông tin nhân viên
  - `delete_employee()`: Xóa nhân viên
  - `get_all_employees()`: Lấy danh sách nhân viên
  - `get_employee_by_id()`: Lấy thông tin 1 nhân viên
  - `search_employees()`: Tìm kiếm theo tên/ID
  - Liên kết: Phòng ban, Chức vụ, FaceID

#### `database/department_model.py`
- **Chức năng**: Quản lý Phòng ban (CRUD)
- **Chi tiết**:
  - `add_department()`: Thêm phòng ban
  - `update_department()`: Sửa phòng ban
  - `delete_department()`: Xóa phòng ban
  - `get_all_departments()`: Lấy danh sách phòng ban
  - `search_departments()`: Tìm kiếm

#### `database/position_model.py`
- **Chức năng**: Quản lý Chức vụ (CRUD)
- **Chi tiết**:
  - `add_position()`: Thêm chức vụ + lương cơ bản
  - `update_position()`: Sửa chức vụ
  - `delete_position()`: Xóa chức vụ
  - `get_all_positions()`: Lấy danh sách chức vụ
  - `search_positions()`: Tìm kiếm

#### `database/shift_model.py`
- **Chức năng**: Quản lý Ca làm việc (CRUD)
- **Chi tiết**:
  - `add_shift()`: Thêm ca làm việc (giờ vào/ra)
  - `update_shift()`: Sửa ca làm việc
  - `delete_shift()`: Xóa ca làm việc
  - `get_all_shifts()`: Lấy danh sách ca
  - `assign_shift_to_employee()`: Gán ca cho nhân viên
  - `get_employee_shifts()`: Lấy ca của nhân viên
  - `search_shifts()`: Tìm kiếm

#### `database/attendance_model.py`
- **Chức năng**: Quản lý Điểm danh (CRUD + Logic)
- **Chi tiết**:
  - `add_attendance()`: Thêm bản ghi điểm danh (CheckIn)
  - `update_attendance()`: Cập nhật CheckOut
  - `get_attendance_by_date()`: Lấy điểm danh theo ngày
  - `get_attendance_history()`: Lịch sử điểm danh của nhân viên
  - `calculate_late()`: Tính số phút trễ (so với thời gian làm việc)
  - `get_attendance_report()`: Báo cáo điểm danh (tổng hợp)
  - Lưu hình ảnh khuôn mặt từ camera

#### `database/contract_model.py`
- **Chức năng**: Quản lý Hợp đồng lao động (CRUD)
- **Chi tiết**:
  - `add_contract()`: Thêm hợp đồng
  - `update_contract()`: Sửa hợp đồng
  - `delete_contract()`: Xóa hợp đồng
  - `get_all_contracts()`: Lấy danh sách hợp đồng
  - `get_employee_contracts()`: Hợp đồng của nhân viên
  - `search_contracts()`: Tìm kiếm

#### `database/salary_model.py`
- **Chức năng**: Quản lý Lương (CRUD + Tính toán)
- **Chi tiết**:
  - `add_salary()`: Thêm bản ghi lương tháng
  - `update_salary()`: Sửa lương
  - `delete_salary()`: Xóa bản ghi lương
  - `get_salary_by_month()`: Lấy lương theo tháng
  - `calculate_total_salary()`: Tính lương tổng = Lương cơ bản + Trợ cấp - Khấu trừ
  - `get_salary_report()`: Báo cáo lương

#### `database/system_log_model.py`
- **Chức năng**: Ghi nhật ký hệ thống (CRUD)
- **Chi tiết**:
  - `add_log()`: Thêm bản ghi log (User, Action, Detail)
  - `get_all_logs()`: Lấy tất cả log
  - `search_logs()`: Tìm kiếm log
  - `delete_old_logs()`: Xóa log cũ
  - Ghi nhận: Đăng nhập, Đăng xuất, CRUD dữ liệu, Backup/Restore

#### `database/__init__.py`
- Export các model để import dễ dàng

---

## 🖥️ GUI & GIAO DIỆN

### 📁 `gui/` - PyQt5 Frontend

#### `gui/login_ui.py`
- **Chức năng**: Giao diện đăng nhập
- **Chi tiết**:
  - Form nhập Username + Password
  - Kiểm tra xác thực qua `AccountModel.authenticate()`
  - Nếu đúng: ghi log + mở `DashboardUI` theo role
  - Nếu sai: hiển thị thông báo lỗi
  - Nút Thoát

#### `gui/dashboard_ui.py`
- **Chức năng**: Trang chủ chính (Hub quản lý)
- **Chi tiết**:
  - Menu bên trái (QScrollArea) từng module theo role
  - Stacked Widgets: chuyển trang nội dung chính
  - **Admin**: Tài khoản, Log, Backup, Restore, Config, Webcam test
  - **HR**: Nhân sự, Phòng ban, Chức vụ, Ca làm, Hợp đồng, Lương, Face Register
  - **Manager**: Báo cáo, Thống kê
  - **Employee**: Điểm danh, Lịch sử, Thông tin cá nhân
  - Backup/Restore Database (Admin)
  - Nút Đăng xuất

#### `gui/account_ui.py`
- **Chức năng**: Quản lý Tài khoản & Phân quyền (Module Admin)
- **Chi tiết**:
  - Bảng danh sách tài khoản
  - Nút Thêm, Sửa, Xóa tài khoản
  - Dropdown Role (Admin/HR/Manager/Employee)
  - Nút Khóa/Mở khóa tài khoản
  - Tìm kiếm tài khoản
  - Ghi log mỗi hành động

#### `gui/employee_ui.py`
- **Chức năng**: Quản lý Nhân viên (Module HR)
- **Chi tiết**:
  - Bảng danh sách nhân viên (ID, Tên, SĐT, Email, Phòng ban, Chức vụ)
  - Nút Thêm, Sửa, Xóa nhân viên
  - Form: Tên, Ngày sinh, Giới tính, Email, SĐT, Địa chỉ, Phòng ban, Chức vụ
  - Tìm kiếm theo tên/ID
  - Ghi log

#### `gui/department_ui.py`
- **Chức năng**: Quản lý Phòng ban (Module HR)
- **Chi tiết**:
  - Bảng danh sách phòng ban
  - Nút Thêm, Sửa, Xóa phòng ban
  - Form: ID, Tên phòng, Quản lý (ID nhân viên), Mô tả
  - Tìm kiếm

#### `gui/position_ui.py`
- **Chức năng**: Quản lý Chức vụ (Module HR)
- **Chi tiết**:
  - Bảng danh sách chức vụ
  - Nút Thêm, Sửa, Xóa chức vụ
  - Form: ID, Tên chức vụ, Lương cơ bản, Mô tả
  - Tìm kiếm

#### `gui/shift_ui.py`
- **Chức năng**: Quản lý Ca làm việc (Module HR)
- **Chi tiết**:
  - Bảng ca làm việc (Sáng, Chiều, Tối, v.v.)
  - Nút Thêm, Sửa, Xóa ca
  - Form: ID ca, Tên ca, Giờ vào, Giờ ra, Mô tả
  - Gán ca cho nhân viên
  - Xem ca của nhân viên

#### `gui/contract_ui.py`
- **Chức năng**: Quản lý Hợp đồng (Module HR)
- **Chi tiết**:
  - Bảng hợp đồng
  - Nút Thêm, Sửa, Xóa hợp đồng
  - Form: ID hợp đồng, Nhân viên, Loại (Thử việc/Chính thức/Dự án), Ngày bắt đầu, Ngày kết thúc, Lương cơ bản, Trạng thái
  - Tìm kiếm

#### `gui/salary_ui.py`
- **Chức năng**: Quản lý Lương (Module HR)
- **Chi tiết**:
  - Bảng lương tháng
  - Nút Thêm, Sửa, Xóa bản ghi lương
  - Form: Nhân viên, Tháng, Lương cơ bản, Trợ cấp, Khấu trừ
  - Auto tính: Tổng lương = Cơ bản + Trợ cấp - Khấu trừ
  - Xuất Excel báo cáo lương
  - Xem lương từng tháng

#### `gui/personal_info_ui.py`
- **Chức năng**: Xem thông tin cá nhân (Module Employee)
- **Chi tiết**:
  - Hiển thị thông tin nhân viên hiện tại
  - ID, Tên, Phòng ban, Chức vụ, Lương, Email, SĐT
  - Xem hợp đồng, Lương
  - (Read-only hoặc cho phép sửa email/SĐT)

#### `gui/attendance_ui.py`
- **Chức năng**: Điểm danh Camera (Module AI Face Recognition)
- **Chi tiết**:
  - Mở webcam
  - Chạy Face Detection + Recognition
  - So sánh với mô hình đã huấn luyện
  - Nếu nhận diện được: tự động ghi điểm danh + lưu hình ảnh
  - Hiển thị tên nhân viên, giờ check-in
  - Anti-spoof: kiểm tra ảnh sống hay giả mạo
  - Lưu ảnh vào database

#### `gui/attendance_history_ui.py`
- **Chức năng**: Lịch sử điểm danh (Module Report)
- **Chi tiết**:
  - Bảng điểm danh theo ngày/tháng
  - Lọc: Nhân viên, Ngày từ-đến, Trạng thái (Có mặt/Trễ/Vắng)
  - Xem chi tiết: ID, Tên, Giờ check-in, Giờ check-out, Trễ bao nhiêu phút
  - Xuất báo cáo Excel

#### `gui/report_ui.py`
- **Chức năng**: Thống kê & Báo cáo Điểm danh
- **Chi tiết**:
  - Biểu đồ tỷ lệ có mặt/vắng/trễ
  - Bảng tổng hợp: Nhân viên, Số ngày làm, Số ngày vắng, Số lần trễ
  - Lọc theo tháng/phòng ban
  - Xuất Excel
  - Tính KPI, đánh giá (SLA)

#### `gui/manager_ui.py`
- **Chức năng**: Quản lý Tổng hợp (Module Manager)
- **Chi tiết**:
  - Dashboard quản lý có cấp cao
  - Biểu đồ: Số nhân viên, Phòng ban, Lương tổng
  - Báo cáo điểm danh toàn công ty
  - So sánh giữa các phòng
  - Thống kê lương theo phòng
  - Export báo cáo PDF/Excel

#### `gui/system_config_ui.py`
- **Chức năng**: Cấu hình Hệ thống (Module Admin)
- **Chi tiết**:
  - Cấu hình giờ làm việc (StartTime, EndTime)
  - Ngưỡng trễ (minutes)
  - Ngưỡng AI Face Recognition (confidence %)
  - Thời gian chờ giữa 2 lần điểm danh (cooldown)
  - Cấu hình email thông báo
  - Cấu hình khác (logo, tên công ty)

#### `gui/system_log_ui.py`
- **Chức năng**: Xem Nhật ký Hệ thống (Module Admin)
- **Chi tiết**:
  - Bảng log tất cả hành động
  - Cột: Username, Action, Detail, Timestamp
  - Lọc theo User, Action, Ngày tháng
  - Tìm kiếm
  - Xóa log cũ

#### `gui/face_register_ui.py`
- **Chức năng**: Đăng ký & Huấn luyện Khuôn mặt (Module HR + AI)
- **Chi tiết**:
  - Chọn nhân viên từ danh sách
  - Chụp ảnh khuôn mặt (webcam) số lượng: 30-50 ảnh
  - Lưu ảnh vào `dataset/NV01/`, `dataset/NV02/`...
  - Nút Train Model: gọi `ai/train_model.py`
  - Cập nhật label_map.json (EmployeeID -> tên)
  - Progress bar huấn luyện
  - Thông báo hoàn thành

#### `gui/webcam_test_ui.py`
- **Chức năng**: Test Webcam (Module System)
- **Chi tiết**:
  - Mở webcam preview
  - Hiển thị frame rate
  - Test Face Detection + Anti-spoof
  - Độ sáng, độ nét, ngẫu nhiên
  - Nút bật/tắt, snapshot

#### `gui/email_notification.py`
- **Chức năng**: Gửi thông báo Email
- **Chi tiết**:
  - Cấu hình SMTP (Gmail, Outlook)
  - Template email: Thông báo trễ, Quên check-in/out, Báo cáo tháng
  - Gửi email tự động sau điểm danh hoặc hàng ngày
  - Queue email để đợi gửi

#### `gui/__init__.py`
- Export các module GUI

---

## 🤖 AI & FACE RECOGNITION

### 📁 `ai/` - Xử lý khuôn mặt

#### `ai/face_detection.py`
- **Chức năng**: Phát hiện khuôn mặt
- **Chi tiết**:
  - Dùng OpenCV Cascade Classifier (haarcascade_frontalface_default.xml)
  - Nhận input: frame video hoặc ảnh
  - Trả về: danh sách vùng khuôn mặt (x, y, width, height)
  - Tối ưu hóa: scale, minNeighbors, minSize

#### `ai/face_recognizer.py`
- **Chức năng**: Nhận diện khuôn mặt
- **Chi tiết**:
  - Load model đã huấn luyện (face_recognizer.yml)
  - Nhận input: ảnh khuôn mặt (detect từ face_detection)
  - Trả về: EmployeeID + Confidence level
  - So sánh với ngưỡng (mặc định: 65%)
  - Nếu < ngưỡng: nhận diện "Mặt lạ"

#### `ai/face_anti_spoof.py`
- **Chức năng**: Phát hiện giả mạo khuôn mặt (anti-spoofing)
- **Chi tiết**:
  - Kiểm tra ảnh sống hay giả (ảnh in, video replay)
  - Phương pháp: Liveness detection (ánh sáng, chuyển động, textural analysis)
  - Trả về: True (sống) / False (giả mạo)
  - Bảo vệ chống gian lận điểm danh

#### `ai/train_model.py`
- **Chức năng**: Huấn luyện mô hình Face Recognition
- **Chi tiết**:
  - Load ảnh từ `dataset/NV01/`, `dataset/NV02/`...
  - Tiền xử lý: resize, grayscale, histogram equalization
  - Dùng LBPHFaceRecognizer từ OpenCV
  - Ghi model ra `face_recognizer.yml`
  - Cập nhật `label_map.json` (ID -> tên nhân viên)
  - Output: Accuracy, số nhân viên được train

#### `ai/trainer.yml`
- **Chức năng**: Cấu hình huấn luyện
- **Chi tiết**: Tham số: learning rate, epochs, batch size...

#### `ai/label_map.json`
- **Chức năng**: Ánh xạ ID khuôn mặt -> Tên nhân viên
- **Format**: `{"1": "NV001_Nguyễn Văn A", "2": "NV002_Trần Thị B"...}`
- **Dùng bởi**: face_recognizer.py để hiển thị tên

#### `ai/__init__.py`
- Export các module AI

---

## 📷 CAMERA & CAPTURE

### 📁 `camera/` - Điều khiển Webcam

#### `camera/webcam.py`
- **Chức năng**: Mở và xử lý webcam
- **Chi tiết**:
  - Dùng OpenCV (cv2.VideoCapture)
  - Capture frame realtime
  - Gọi face_detection + face_recognizer + anti_spoof
  - Vẽ bounding box quanh khuôn mặt
  - Hiển thị tên nhân viên + confidence
  - Lưu ảnh khi nhận diện được
  - Cooldown giữa 2 lần điểm danh (chống lap)

#### `camera/__init__.py`
- Export module camera

---

## 📊 REPORT & EXPORT

### 📁 `reports/` - Xuất báo cáo

#### `reports/export_excel.py`
- **Chức năng**: Xuất báo cáo Excel
- **Chi tiết**:
  - Dùng openpyxl hoặc xlwt
  - Xuất báo cáo: Điểm danh, Lương, Hợp đồng, Nhân sự
  - Format: Header, dữ liệu, tổng cộng, biểu đồ
  - Được gọi từ: attendance_history_ui, salary_ui, report_ui, manager_ui

#### `reports/__init__.py`
- Export module reports

---

## 📂 DATA & ASSETS

### `dataset/`
- **Chứa**: Ảnh mẫu khuôn mặt nhân viên
- **Cấu trúc**: `dataset/NV01/`, `dataset/NV02/`...
- **Dùng bởi**: `ai/train_model.py` để huấn luyện

### `backups/`
- **Chứa**: File backup database (.db)
- **Được tạo bởi**: `DatabaseConnect.backup_database()`
- **Ví dụ**: `hrm_backup_20260318_143000.db`

### `usecase_images/`
- **Chứa**: Screenshot các giao diện (nếu chạy capture_gui.py)
- **Ví dụ**: `gui_01_login.png`, `gui_02_dashboard_admin.png`...

---

## 🔐 FLOW & LIÊN KẾT

### Khi khởi động
```
main.py
  ↓
DatabaseConnect.create_tables()  [Tạo 11 bảng]
  ↓
LoginUI  [Form đăng nhập]
  ↓
AccountModel.authenticate()  [Kiểm tra DB]
  ↓
DashboardUI(role)  [Mở menu theo quyền]
```

### Khi điểm danh
```
AttendanceUI  [Mở camera]
  ↓
camera/webcam.py  [Capture frame]
  ↓
ai/face_detection.py  [Phát hiện khuôn mặt]
  ↓
ai/face_anti_spoof.py  [Kiểm tra sống]
  ↓
ai/face_recognizer.py  [Nhận diện => EmployeeID]
  ↓
AttendanceModel.add_attendance()  [Ghi DB + lưu ảnh]
  ↓
SystemLogModel.add_log()  [Ghi nhật ký]
```

### Khi quản lý dữ liệu
```
DashboardUI (menu)
  ↓
EmployeeUI / DepartmentUI / SalaryUI...
  ↓
EmployeeModel.add/update/delete()...  [CRUD]
  ↓
Database (SQLite)
  ↓
SystemLogModel.add_log()  [Ghi nhật ký]
```

---

## 📋 TÓÙM TẮT QUYỀN VÀ CHỨC NĂNG

| Quyền | Chức năng | File |
|-------|----------|------|
| **Admin** | Tài khoản, Log, Backup/Restore, Config, Test Webcam | account_ui, system_log_ui, dashboard_ui, system_config_ui |
| **HR** | Nhân sự, Phòng ban, Chức vụ, Ca, Hợp đồng, Lương, Face Register | employee_ui, department_ui, position_ui, shift_ui, contract_ui, salary_ui, face_register_ui |
| **Manager** | Thống kê, Báo cáo, Lịch sử điểm danh | report_ui, manager_ui, attendance_history_ui |
| **Employee** | Thông tin cá nhân, Điểm danh, Lịch sử | personal_info_ui, attendance_ui, attendance_history_ui |

---

**Cập nhật**: 18/03/2026
