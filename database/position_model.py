from database.db_connect import DatabaseConnect

class PositionModel:
    """Model quản lý chức vụ - Chức năng 20"""
    def __init__(self):
        self.db = DatabaseConnect()

    def add_position(self, pos_id, name, base_salary=0, description=""):
        conn = self.db.create_connection()
        sql = '''INSERT INTO Positions(PositionID, PositionName, BaseSalary, Description) VALUES(?,?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (pos_id, name, base_salary, description))
            conn.commit()
            return True, "Thêm chức vụ thành công!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Mã chức vụ đã tồn tại!"
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_position(self, pos_id, name, base_salary=0, description=""):
        conn = self.db.create_connection()
        sql = '''UPDATE Positions SET PositionName=?, BaseSalary=?, Description=? WHERE PositionID=?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (name, base_salary, description, pos_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật chức vụ thành công!"
            return False, "Không tìm thấy chức vụ!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def delete_position(self, pos_id):
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Kiểm tra xem có nhân viên nào có chức vụ này không
            cur.execute("SELECT COUNT(*) FROM Employees WHERE PositionID=?", (pos_id,))
            employee_count = cur.fetchone()[0]
            
            if employee_count > 0:
                return False, f"Không thể xóa chức vụ! Còn {employee_count} nhân viên có chức vụ này. Vui lòng cập nhật chức vụ của họ trước."
            
            cur.execute("DELETE FROM Positions WHERE PositionID=?", (pos_id,))
            conn.commit()
            return True, "Xóa chức vụ thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_all_positions(self):
        conn = self.db.create_connection()
        sql = "SELECT PositionID, PositionName, BaseSalary, Description FROM Positions"
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_position_names(self):
        positions = self.get_all_positions()
        return [p[1] for p in positions]
