from database.db_connect import DatabaseConnect
import datetime

class SystemLogModel:
    def __init__(self):
        self.db = DatabaseConnect()

    def add_log(self, username, action, detail=""):
        """Ghi nhật ký hệ thống (Chức năng 8)"""
        conn = self.db.create_connection()
        sql = '''INSERT INTO SystemLogs(Username, Action, Detail, Timestamp) VALUES(?,?,?,?)'''
        try:
            cur = conn.cursor()
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute(sql, (username, action, detail, now))
            conn.commit()
        except Exception as e:
            print(f"Lỗi ghi log: {e}")
        finally:
            self.db.close_connection()

    def get_all_logs(self, limit=200):
        """Lấy danh sách nhật ký"""
        conn = self.db.create_connection()
        sql = "SELECT LogID, Username, Action, Detail, Timestamp FROM SystemLogs ORDER BY LogID DESC LIMIT ?"
        try:
            cur = conn.cursor()
            cur.execute(sql, (limit,))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def search_logs(self, keyword):
        """Tìm kiếm nhật ký"""
        conn = self.db.create_connection()
        sql = """SELECT LogID, Username, Action, Detail, Timestamp FROM SystemLogs 
                 WHERE Username LIKE ? OR Action LIKE ? OR Detail LIKE ?
                 ORDER BY LogID DESC LIMIT 200"""
        try:
            cur = conn.cursor()
            k = f"%{keyword}%"
            cur.execute(sql, (k, k, k))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_logs_by_date(self, date_str):
        """Lấy nhật ký theo ngày"""
        conn = self.db.create_connection()
        sql = """SELECT LogID, Username, Action, Detail, Timestamp FROM SystemLogs 
                 WHERE Timestamp LIKE ? ORDER BY LogID DESC"""
        try:
            cur = conn.cursor()
            cur.execute(sql, (f"{date_str}%",))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi: {e}")
            return []
        finally:
            self.db.close_connection()
