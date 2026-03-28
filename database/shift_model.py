from database.db_connect import DatabaseConnect

class ShiftModel:
    """Model quản lý ca làm việc - Chức năng 21-22"""
    def __init__(self):
        self.db = DatabaseConnect()

    def add_shift(self, shift_id, name, start_time, end_time, description=""):
        conn = self.db.create_connection()
        sql = '''INSERT INTO Shifts(ShiftID, ShiftName, StartTime, EndTime, Description) VALUES(?,?,?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (shift_id, name, start_time, end_time, description))
            conn.commit()
            return True, "Thêm ca làm thành công!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Mã ca đã tồn tại!"
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_shift(self, shift_id, name, start_time, end_time, description=""):
        conn = self.db.create_connection()
        sql = '''UPDATE Shifts SET ShiftName=?, StartTime=?, EndTime=?, Description=? WHERE ShiftID=?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (name, start_time, end_time, description, shift_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật ca làm thành công!"
            return False, "Không tìm thấy ca làm!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def delete_shift(self, shift_id):
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM Shifts WHERE ShiftID=?", (shift_id,))
            conn.commit()
            return True, "Xóa ca làm thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_all_shifts(self):
        conn = self.db.create_connection()
        sql = "SELECT ShiftID, ShiftName, StartTime, EndTime, Description FROM Shifts"
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def assign_shift(self, emp_id, shift_id, effective_date):
        conn = self.db.create_connection()
        sql = '''INSERT INTO EmployeeShifts(EmployeeID, ShiftID, EffectiveDate) VALUES(?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (emp_id, shift_id, effective_date))
            conn.commit()
            return True, "Gán ca làm thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_employee_shifts(self):
        conn = self.db.create_connection()
        sql = """SELECT es.ID, es.EmployeeID, e.FullName, s.ShiftName, s.StartTime, s.EndTime, es.EffectiveDate
                 FROM EmployeeShifts es
                 JOIN Employees e ON es.EmployeeID = e.EmployeeID
                 JOIN Shifts s ON es.ShiftID = s.ShiftID
                 ORDER BY es.EffectiveDate DESC"""
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def delete_assignment(self, assignment_id):
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM EmployeeShifts WHERE ID=?", (assignment_id,))
            conn.commit()
            return True, "Xóa gán ca thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()
