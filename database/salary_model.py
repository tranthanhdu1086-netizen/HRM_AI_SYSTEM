from database.db_connect import DatabaseConnect

class SalaryModel:
    """Model quản lý lương - Chức năng 24"""
    def __init__(self):
        self.db = DatabaseConnect()

    def get_employee_base_salary(self, emp_id):
        """Lấy lương cơ bản từ chức vụ hoặc hợp đồng hoạt động"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Ưu tiên lấy từ hợp đồng hiện hành (Status='Active')
            cur.execute("""SELECT BaseSalary FROM Contracts 
                          WHERE EmployeeID=? AND Status='Active' 
                          ORDER BY StartDate DESC LIMIT 1""", (emp_id,))
            contract = cur.fetchone()
            if contract and contract[0]:
                return contract[0]
            
            # Nếu không có hợp đồng, lấy từ chức vụ
            cur.execute("""SELECT p.BaseSalary FROM Employees e
                          LEFT JOIN Positions p ON e.PositionID = p.PositionID
                          WHERE e.EmployeeID=?""", (emp_id,))
            position = cur.fetchone()
            if position and position[0]:
                return position[0]
            
            return 0
        except Exception as e:
            print(f"Lỗi lấy lương: {e}")
            return 0
        finally:
            self.db.close_connection()

    def add_salary(self, emp_id, month, base_salary=None, allowance=0, deduction=0):
        conn = self.db.create_connection()
        # Nếu không nhập lương, auto-fill từ hợp đồng/chức vụ
        if base_salary is None or base_salary == 0:
            base_salary = self.get_employee_base_salary(emp_id)
        
        total = base_salary + allowance - deduction
        sql = '''INSERT INTO Salaries(EmployeeID, Month, BaseSalary, Allowance, Deduction, TotalSalary) 
                 VALUES(?,?,?,?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (emp_id, month, base_salary, allowance, deduction, total))
            conn.commit()
            return True, "Thêm bảng lương thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_salary(self, salary_id, emp_id, month, base_salary=None, allowance=0, deduction=0):
        conn = self.db.create_connection()
        # Nếu không nhập lương, auto-fill từ hợp đồng/chức vụ
        if base_salary is None or base_salary == 0:
            base_salary = self.get_employee_base_salary(emp_id)
        
        total = base_salary + allowance - deduction
        sql = '''UPDATE Salaries SET EmployeeID=?, Month=?, BaseSalary=?, Allowance=?, Deduction=?, TotalSalary=?
                 WHERE SalaryID=?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (emp_id, month, base_salary, allowance, deduction, total, salary_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật lương thành công!"
            return False, "Không tìm thấy bản ghi!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def delete_salary(self, salary_id):
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM Salaries WHERE SalaryID=?", (salary_id,))
            conn.commit()
            return True, "Xóa bản ghi lương thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_all_salaries(self):
        conn = self.db.create_connection()
        sql = """SELECT s.SalaryID, s.EmployeeID, e.FullName, s.Month, 
                 s.BaseSalary, s.Allowance, s.Deduction, s.TotalSalary
                 FROM Salaries s
                 LEFT JOIN Employees e ON s.EmployeeID = e.EmployeeID
                 ORDER BY s.Month DESC"""
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_salaries_by_month(self, month):
        conn = self.db.create_connection()
        sql = """SELECT s.SalaryID, s.EmployeeID, e.FullName, s.Month,
                 s.BaseSalary, s.Allowance, s.Deduction, s.TotalSalary
                 FROM Salaries s
                 LEFT JOIN Employees e ON s.EmployeeID = e.EmployeeID
                 WHERE s.Month = ?
                 ORDER BY e.FullName"""
        try:
            cur = conn.cursor()
            cur.execute(sql, (month,))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()
