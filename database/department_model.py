from database.db_connect import DatabaseConnect

class DepartmentModel:
    """Model quản lý phòng ban - Chức năng 16-19"""
    def __init__(self):
        self.db = DatabaseConnect()

    def add_department(self, dept_id, name, manager_id=None, description=""):
        conn = self.db.create_connection()
        sql = '''INSERT INTO Departments(DepartmentID, DepartmentName, ManagerID, Description) VALUES(?,?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (dept_id, name, manager_id, description))
            conn.commit()
            return True, "Thêm phòng ban thành công!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Mã phòng ban đã tồn tại!"
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_department(self, dept_id, name, manager_id=None, description=""):
        conn = self.db.create_connection()
        sql = '''UPDATE Departments SET DepartmentName=?, ManagerID=?, Description=? WHERE DepartmentID=?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (name, manager_id, description, dept_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật phòng ban thành công!"
            return False, "Không tìm thấy phòng ban!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def delete_department(self, dept_id):
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Kiểm tra xem có nhân viên nào thuộc phòng này không
            cur.execute("SELECT COUNT(*) FROM Employees WHERE DepartmentID=?", (dept_id,))
            employee_count = cur.fetchone()[0]
            
            if employee_count > 0:
                return False, f"Không thể xóa phòng ban! Còn {employee_count} nhân viên thuộc phòng này. Vui lòng cập nhật công tác của họ trước."
            
            cur.execute("DELETE FROM Departments WHERE DepartmentID=?", (dept_id,))
            conn.commit()
            return True, "Xóa phòng ban thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_all_departments(self):
        conn = self.db.create_connection()
        sql = "SELECT DepartmentID, DepartmentName, ManagerID, Description FROM Departments"
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_department_names(self):
        """Lấy danh sách tên phòng ban cho ComboBox"""
        departments = self.get_all_departments()
        return [d[1] for d in departments]
