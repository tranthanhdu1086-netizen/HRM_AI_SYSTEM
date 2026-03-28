from database.db_connect import DatabaseConnect
import datetime
import hashlib

class AccountModel:
    def __init__(self):
        self.db = DatabaseConnect()

    def add_account(self, username, password, role, employee_id=None):
        """Thêm tài khoản mới (Chức năng 2)"""
        conn = self.db.create_connection()
        sql = '''INSERT INTO Accounts(Username, Password, Role, EmployeeID, CreatedDate)
                 VALUES(?,?,?,?,?)'''
        try:
            cur = conn.cursor()
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute(sql, (username, password, role, employee_id, now))
            conn.commit()
            return True, "Thêm tài khoản thành công!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Tên đăng nhập đã tồn tại!"
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_account(self, account_id, username, password, role, employee_id=None):
        """Sửa tài khoản (Chức năng 3)"""
        conn = self.db.create_connection()
        sql = '''UPDATE Accounts SET Username=?, Password=?, Role=?, EmployeeID=?
                 WHERE AccountID=?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (username, password, role, employee_id, account_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật tài khoản thành công!"
            return False, "Không tìm thấy tài khoản!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def delete_account(self, account_id):
        """Xóa tài khoản (Chức năng 4)"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Không cho xóa admin gốc
            cur.execute("SELECT Username FROM Accounts WHERE AccountID=?", (account_id,))
            row = cur.fetchone()
            if row and row[0] == "admin":
                return False, "Không thể xóa tài khoản Admin gốc!"
            
            cur.execute("DELETE FROM Accounts WHERE AccountID=?", (account_id,))
            conn.commit()
            return True, "Xóa tài khoản thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_role(self, account_id, new_role):
        """Phân quyền (Chức năng 5)"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("UPDATE Accounts SET Role=? WHERE AccountID=?", (new_role, account_id))
            conn.commit()
            return True, f"Đã phân quyền thành {new_role}!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def lock_account(self, account_id):
        """Khóa tài khoản (Chức năng 6)"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT Username FROM Accounts WHERE AccountID=?", (account_id,))
            row = cur.fetchone()
            if row and row[0] == "admin":
                return False, "Không thể khóa tài khoản Admin gốc!"
            cur.execute("UPDATE Accounts SET IsLocked=1 WHERE AccountID=?", (account_id,))
            conn.commit()
            return True, "Đã khóa tài khoản!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def unlock_account(self, account_id):
        """Mở khóa tài khoản (Chức năng 7)"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("UPDATE Accounts SET IsLocked=0 WHERE AccountID=?", (account_id,))
            conn.commit()
            return True, "Đã mở khóa tài khoản!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_all_accounts(self):
        """Lấy danh sách tài khoản (Chức năng 1)"""
        conn = self.db.create_connection()
        sql = """SELECT AccountID, Username, Password, Role, EmployeeID, 
                 CASE WHEN IsLocked=1 THEN 'Đã khóa' ELSE 'Hoạt động' END as Status,
                 CreatedDate FROM Accounts"""
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def authenticate(self, username, password):
        """Xác thực đăng nhập"""
        conn = self.db.create_connection()
        sql = "SELECT AccountID, Username, Role, IsLocked, EmployeeID FROM Accounts WHERE Username=? AND Password=?"
        try:
            cur = conn.cursor()
            cur.execute(sql, (username, password))
            row = cur.fetchone()
            if row is None:
                return None, "Sai tên đăng nhập hoặc mật khẩu!"
            if row[3] == 1:
                return None, "Tài khoản đã bị khóa! Liên hệ Admin."
            return row, "Đăng nhập thành công!"
        except Exception as e:
            return None, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def search_accounts(self, keyword):
        """Tìm kiếm tài khoản"""
        conn = self.db.create_connection()
        sql = """SELECT AccountID, Username, Password, Role, EmployeeID,
                 CASE WHEN IsLocked=1 THEN 'Đã khóa' ELSE 'Hoạt động' END as Status,
                 CreatedDate FROM Accounts 
                 WHERE Username LIKE ? OR Role LIKE ?"""
        try:
            cur = conn.cursor()
            cur.execute(sql, (f"%{keyword}%", f"%{keyword}%"))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()
