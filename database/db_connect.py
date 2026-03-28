import sqlite3
from sqlite3 import Error, Connection
from typing import Optional
import shutil
import os
import datetime

class DatabaseConnect:
    def __init__(self, db_file: str = "hrm_system.db") -> None:
        self.db_file = db_file
        self.conn: Optional[Connection] = None

    def create_connection(self) -> Connection:
        """Tạo kết nối đến database SQLite"""
        try:
            conn = sqlite3.connect(self.db_file)
            if conn is None:
                raise ConnectionError("Không thể tạo kết nối database")
            conn.execute("PRAGMA foreign_keys = ON")
            self.conn = conn
            return conn
        except Error as e:
            raise ConnectionError(f"Lỗi kết nối database: {e}")

    def close_connection(self) -> None:
        """Đóng kết nối"""
        if self.conn:
            self.conn.close()
            self.conn = None

    def create_tables(self):
        """Khởi tạo tất cả các bảng cần thiết"""
        tables = [
            # === BẢNG TÀI KHOẢN (Module Admin) ===
            """CREATE TABLE IF NOT EXISTS Accounts (
                AccountID INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT UNIQUE NOT NULL,
                Password TEXT NOT NULL DEFAULT '123456',
                Role TEXT NOT NULL DEFAULT 'Employee',
                EmployeeID TEXT,
                IsLocked INTEGER DEFAULT 0,
                CreatedDate TEXT,
                FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID)
            );""",

            # === BẢNG NHÂN VIÊN (Giữ nguyên + mở rộng) ===
            """CREATE TABLE IF NOT EXISTS Employees (
                EmployeeID TEXT PRIMARY KEY,
                FullName TEXT NOT NULL,
                DOB TEXT,
                Gender TEXT,
                Phone TEXT,
                Email TEXT,
                DepartmentID TEXT,
                PositionID TEXT,
                FaceID TEXT,
                Address TEXT,
                FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID),
                FOREIGN KEY (PositionID) REFERENCES Positions(PositionID)
            );""",

            # === BẢNG PHÒNG BAN (Module HR) ===
            """CREATE TABLE IF NOT EXISTS Departments (
                DepartmentID TEXT PRIMARY KEY,
                DepartmentName TEXT NOT NULL,
                ManagerID TEXT,
                Description TEXT
            );""",

            # === BẢNG CHỨC VỤ ===
            """CREATE TABLE IF NOT EXISTS Positions (
                PositionID TEXT PRIMARY KEY,
                PositionName TEXT NOT NULL,
                BaseSalary REAL DEFAULT 0,
                Description TEXT
            );""",

            # === BẢNG CA LÀM VIỆC ===
            """CREATE TABLE IF NOT EXISTS Shifts (
                ShiftID TEXT PRIMARY KEY,
                ShiftName TEXT NOT NULL,
                StartTime TEXT NOT NULL,
                EndTime TEXT NOT NULL,
                Description TEXT
            );""",

            # === BẢNG GÁN CA CHO NHÂN VIÊN ===
            """CREATE TABLE IF NOT EXISTS EmployeeShifts (
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                EmployeeID TEXT NOT NULL,
                ShiftID TEXT NOT NULL,
                EffectiveDate TEXT,
                FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID),
                FOREIGN KEY (ShiftID) REFERENCES Shifts(ShiftID)
            );""",

            # === BẢNG ĐIỂM DANH (Mở rộng) ===
            """CREATE TABLE IF NOT EXISTS Attendance (
                AttendanceID INTEGER PRIMARY KEY AUTOINCREMENT,
                EmployeeID TEXT NOT NULL,
                Date TEXT,
                CheckDate TEXT,
                CheckInTime TEXT,
                CheckOutTime TEXT,
                Status TEXT,
                Image TEXT,
                FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID)
            );""",

            # === BẢNG HỢP ĐỒNG ===
            """CREATE TABLE IF NOT EXISTS Contracts (
                ContractID TEXT PRIMARY KEY,
                EmployeeID TEXT NOT NULL,
                ContractType TEXT,
                StartDate TEXT,
                EndDate TEXT,
                BaseSalary REAL DEFAULT 0,
                Status TEXT DEFAULT 'Active',
                FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID)
            );""",

            # === BẢNG LƯƠNG ===
            """CREATE TABLE IF NOT EXISTS Salaries (
                SalaryID INTEGER PRIMARY KEY AUTOINCREMENT,
                EmployeeID TEXT NOT NULL,
                Month TEXT,
                BaseSalary REAL DEFAULT 0,
                Allowance REAL DEFAULT 0,
                Deduction REAL DEFAULT 0,
                TotalSalary REAL DEFAULT 0,
                FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID)
            );""",

            # === BẢNG NHẬT KÝ HỆ THỐNG (Module Admin) ===
            """CREATE TABLE IF NOT EXISTS SystemLogs (
                LogID INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT,
                Action TEXT,
                Detail TEXT,
                Timestamp TEXT
            );""",

            # === BẢNG CẤU HÌNH HỆ THỐNG (Module System) ===
            """CREATE TABLE IF NOT EXISTS SystemConfig (
                ConfigKey TEXT PRIMARY KEY,
                ConfigValue TEXT,
                Description TEXT
            );"""
        ]

        try:
            conn = self.create_connection()
            cur = conn.cursor()
            for sql in tables:
                cur.execute(sql)
            
            # Tạo tài khoản admin mặc định nếu chưa có
            cur.execute("SELECT COUNT(*) FROM Accounts WHERE Username='admin'")
            if cur.fetchone()[0] == 0:
                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cur.execute("INSERT INTO Accounts(Username, Password, Role, CreatedDate) VALUES(?,?,?,?)",
                           ("admin", "123456", "Admin", now))
                cur.execute("INSERT INTO Accounts(Username, Password, Role, CreatedDate) VALUES(?,?,?,?)",
                           ("hr", "123456", "HR", now))
            
            # Tạo cấu hình mặc định
            defaults = [
                ("work_start_time", "08:00:00", "Giờ bắt đầu làm việc"),
                ("work_end_time", "17:00:00", "Giờ kết thúc làm việc"),
                ("late_threshold_minutes", "15", "Số phút cho phép trễ"),
                ("ai_confidence_threshold", "65", "Ngưỡng độ tin cậy AI"),
                ("cooldown_seconds", "60", "Thời gian chờ giữa 2 lần điểm danh"),
            ]
            for key, value, desc in defaults:
                cur.execute("INSERT OR IGNORE INTO SystemConfig(ConfigKey, ConfigValue, Description) VALUES(?,?,?)",
                           (key, value, desc))

            conn.commit()
            print("Đã khởi tạo Database và các bảng thành công.")
        except Error as e:
            print(f"Lỗi tạo bảng: {e}")
        finally:
            self.close_connection()

    def backup_database(self, backup_dir="backups"):
        """Backup database ra file"""
        try:
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = os.path.join(backup_dir, f"hrm_backup_{timestamp}.db")
            shutil.copy2(self.db_file, backup_path)
            return True, backup_path
        except Exception as e:
            return False, str(e)

    def restore_database(self, backup_path):
        """Restore database từ file backup"""
        try:
            if os.path.exists(backup_path):
                self.close_connection()
                shutil.copy2(backup_path, self.db_file)
                return True, "Khôi phục thành công!"
            return False, "File backup không tồn tại!"
        except Exception as e:
            return False, str(e)