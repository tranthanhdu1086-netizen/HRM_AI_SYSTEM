from database.db_connect import DatabaseConnect

class EmployeeModel:
    def __init__(self):
        self.db = DatabaseConnect()

    def add_employee(self, emp_id, name, dob, gender, phone, email, dept_id, pos_id):
        """Thêm nhân viên mới vào CSDL"""
        conn = self.db.create_connection()
        sql = '''INSERT INTO Employees(EmployeeID, FullName, DOB, Gender, Phone, Email, DepartmentID, PositionID)
                 VALUES(?,?,?,?,?,?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (emp_id, name, dob, gender, phone, email, dept_id, pos_id))
            conn.commit()
            return True, "Thêm nhân viên thành công!"
        except Exception as e:
            return False, f"Lỗi thêm nhân viên: {e}"
        finally:
            self.db.close_connection()

    def get_all_employees(self):
        """Lấy danh sách tất cả nhân viên"""
        conn = self.db.create_connection()
        sql = "SELECT EmployeeID, FullName, DOB, Gender, Phone, Email, DepartmentID, PositionID FROM Employees"
        try:
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchall()
            return rows
        except Exception as e:
            print(f"Lỗi lấy danh sách NV: {e}")
            return []
        finally:
            self.db.close_connection()

    def update_employee(self, emp_id, name, dob, gender, phone, email, dept_id, pos_id):
        """Cập nhật thông tin nhân viên (Đã vá đủ 8 trường dữ liệu)"""
        conn = self.db.create_connection()
        sql = '''UPDATE Employees 
                 SET FullName = ?, DOB = ?, Gender = ?, Phone = ?, Email = ?, DepartmentID = ?, PositionID = ?
                 WHERE EmployeeID = ?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (name, dob, gender, phone, email, dept_id, pos_id, emp_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật thành công!"
            else:
                return False, "Không tìm thấy nhân viên để cập nhật!"
        except Exception as e:
            return False, f"Lỗi cập nhật: {e}"
        finally:
            self.db.close_connection()

    def delete_employee(self, emp_id):
        """Xóa nhân viên theo ID (xóa cascade tất cả liên kết)"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Xóa cascade: tài khoản, hợp đồng, lương, điểm danh, ca làm việc
            cur.execute("DELETE FROM Accounts WHERE EmployeeID=?", (emp_id,))
            cur.execute("DELETE FROM Contracts WHERE EmployeeID=?", (emp_id,))
            cur.execute("DELETE FROM Salaries WHERE EmployeeID=?", (emp_id,))
            cur.execute("DELETE FROM Attendance WHERE EmployeeID=?", (emp_id,))
            cur.execute("DELETE FROM EmployeeShifts WHERE EmployeeID=?", (emp_id,))
            cur.execute("DELETE FROM Employees WHERE EmployeeID=?", (emp_id,))
            conn.commit()
            return True, "Xóa nhân viên và tất cả dữ liệu liên kết thành công!"
        except Exception as e:
            return False, f"Lỗi xóa nhân viên: {e}"
        finally:
            self.db.close_connection()

    def get_employee_by_id(self, emp_id):
        """Lấy thông tin của một nhân viên dựa vào Mã NV"""
        conn = self.db.create_connection()
        sql = "SELECT EmployeeID, FullName, DOB, Gender, Phone, Email, DepartmentID, PositionID FROM Employees WHERE EmployeeID = ?"
        try:
            cur = conn.cursor()
            cur.execute(sql, (emp_id,))
            row = cur.fetchone()
            return row
        except Exception as e:
            print(f"Lỗi khi lấy thông tin NV: {e}")
            return None
        finally:
            self.db.close_connection()