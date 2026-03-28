from database.db_connect import DatabaseConnect

class ContractModel:
    """Model quản lý hợp đồng - Chức năng 23"""
    def __init__(self):
        self.db = DatabaseConnect()

    def add_contract(self, contract_id, emp_id, contract_type, start_date, end_date, base_salary=0):
        conn = self.db.create_connection()
        sql = '''INSERT INTO Contracts(ContractID, EmployeeID, ContractType, StartDate, EndDate, BaseSalary, Status) 
                 VALUES(?,?,?,?,?,?,?)'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (contract_id, emp_id, contract_type, start_date, end_date, base_salary, "Active"))
            conn.commit()
            return True, "Thêm hợp đồng thành công!"
        except Exception as e:
            if "UNIQUE" in str(e):
                return False, "Mã hợp đồng đã tồn tại!"
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def update_contract(self, contract_id, emp_id, contract_type, start_date, end_date, base_salary, status):
        conn = self.db.create_connection()
        sql = '''UPDATE Contracts SET EmployeeID=?, ContractType=?, StartDate=?, EndDate=?, BaseSalary=?, Status=?
                 WHERE ContractID=?'''
        try:
            cur = conn.cursor()
            cur.execute(sql, (emp_id, contract_type, start_date, end_date, base_salary, status, contract_id))
            conn.commit()
            if cur.rowcount > 0:
                return True, "Cập nhật hợp đồng thành công!"
            return False, "Không tìm thấy hợp đồng!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def delete_contract(self, contract_id):
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM Contracts WHERE ContractID=?", (contract_id,))
            conn.commit()
            return True, "Xóa hợp đồng thành công!"
        except Exception as e:
            return False, f"Lỗi: {e}"
        finally:
            self.db.close_connection()

    def get_all_contracts(self):
        conn = self.db.create_connection()
        sql = """SELECT c.ContractID, c.EmployeeID, e.FullName, c.ContractType, 
                 c.StartDate, c.EndDate, c.BaseSalary, c.Status
                 FROM Contracts c
                 LEFT JOIN Employees e ON c.EmployeeID = e.EmployeeID
                 ORDER BY c.StartDate DESC"""
        try:
            cur = conn.cursor()
            cur.execute(sql)
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()
