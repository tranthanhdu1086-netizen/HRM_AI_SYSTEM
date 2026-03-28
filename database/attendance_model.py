from database.db_connect import DatabaseConnect
import datetime

class AttendanceModel:
    """Model xử lý điểm danh chuyên sâu - Chức năng 38-45"""
    def __init__(self):
        self.db = DatabaseConnect()

    def get_employee_shift_time(self, emp_id, check_date):
        """Lấy giờ bắt đầu ca làm việc của nhân viên"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Lấy ca làm việc hiện hành của nhân viên
            cur.execute("""
                SELECT s.StartTime FROM Shifts s
                JOIN EmployeeShifts es ON s.ShiftID = es.ShiftID
                WHERE es.EmployeeID = ? 
                AND (es.EffectiveDate IS NULL OR es.EffectiveDate <= ?)
                ORDER BY es.EffectiveDate DESC
                LIMIT 1
            """, (emp_id, check_date))
            result = cur.fetchone()
            return result[0] if result else "08:00:00"
        except Exception as e:
            print(f"Lỗi lấy ca làm: {e}")
            return "08:00:00"
        finally:
            self.db.close_connection()

    def process_attendance(self, emp_id):
        """Xử lý điểm danh - Hỗ trợ nhiều ca làm việc trong 1 ngày:
        - Lần đầu trong ngày: Check-in (ca sáng).
        - Sau khi check-out: Chờ 1 phút, có thể check-in lần tiếp theo (ca chiều) → tạo bản ghi mới
        - Lần tiếp theo không có check-out: Check-out lần đó
        Trả về: (Success: bool, Message: str, Type: str 'IN'|'OUT'|'WAIT'|'IN_NEXT_SHIFT')
        """
        conn = self.db.create_connection()
        now = datetime.datetime.now()
        check_date = now.strftime("%Y-%m-%d")
        check_time = now.strftime("%H:%M:%S")

        try:
            cur = conn.cursor()
            # Lấy giờ bắt đầu ca làm việc
            work_start = self.get_employee_shift_time(emp_id, check_date)
            
            # Tìm bản ghi CUỐI CÙNG (mới nhất) trong ngày
            cur.execute("""
                SELECT AttendanceID, CheckInTime, CheckOutTime 
                FROM Attendance 
                WHERE EmployeeID=? AND CheckDate=?
                ORDER BY AttendanceID DESC
                LIMIT 1
            """, (emp_id, check_date))
            record = cur.fetchone()

            if not record:
                # ══════════════════════════════════════════════════════════
                # TRƯỜNG HỢP 1: Chưa có bản ghi nào trong ngày → CHECK-IN
                # ══════════════════════════════════════════════════════════
                status = "Trễ" if check_time > work_start else "Có mặt"
                sql = '''INSERT INTO Attendance(EmployeeID, CheckDate, CheckInTime, Status) VALUES(?,?,?,?)'''
                cur.execute(sql, (emp_id, check_date, check_time, status))
                conn.commit()
                return True, f"✅ Check-IN ca 1 lúc {check_time}", "IN"
            
            else:
                # Có bản ghi trong ngày
                att_id = record[0]
                in_time_str = record[1]
                out_time_str = record[2]
                
                # ══════════════════════════════════════════════════════════
                # TRƯỜNG HỢP 2: Bản ghi chưa có CheckOutTime → CHECK-OUT
                # ══════════════════════════════════════════════════════════
                if not out_time_str:
                    # Kiểm tra đã cách check-in >= 1 phút chưa
                    in_time_dt = datetime.datetime.strptime(f"{check_date} {in_time_str}", "%Y-%m-%d %H:%M:%S")
                    time_diff = (now - in_time_dt).total_seconds()

                    if time_diff < 60:
                        remaining = int(60 - time_diff)
                        return False, f"⏳ Chờ {remaining}s nữa để Check-OUT!", "WAIT"
                    
                    # Check-out
                    sql = '''UPDATE Attendance SET CheckOutTime=? WHERE AttendanceID=?'''
                    cur.execute(sql, (check_time, att_id))
                    conn.commit()
                    return True, f"✅ Check-OUT ca 1 lúc {check_time}", "OUT"
                
                else:
                    # ══════════════════════════════════════════════════════════
                    # TRƯỜNG HỢP 3: Bản ghi đã đủ cả CheckIn & CheckOut 
                    #              → CHECK-IN CA TIẾP THEO (tạo bản ghi mới)
                    # ══════════════════════════════════════════════════════════
                    # Kiểm tra đã cách checkout >= 1 phút chưa
                    out_time_dt = datetime.datetime.strptime(f"{check_date} {out_time_str}", "%Y-%m-%d %H:%M:%S")
                    time_diff_out = (now - out_time_dt).total_seconds()

                    if time_diff_out < 60:
                        remaining = int(60 - time_diff_out)
                        return False, f"⏳ Chờ {remaining}s nữa để Check-IN ca tiếp theo!", "WAIT"
                    
                    # Tạo bản ghi mới cho ca tiếp theo
                    status = "Trễ" if check_time > work_start else "Có mặt"
                    sql = '''INSERT INTO Attendance(EmployeeID, CheckDate, CheckInTime, Status) VALUES(?,?,?,?)'''
                    cur.execute(sql, (emp_id, check_date, check_time, status))
                    conn.commit()
                    
                    # Đếm số ca trong ngày để báo chính xác
                    cur.execute("SELECT COUNT(*) FROM Attendance WHERE EmployeeID=? AND CheckDate=?", (emp_id, check_date))
                    shift_num = cur.fetchone()[0]
                    
                    return True, f"✅ Check-IN ca {shift_num} lúc {check_time}", "IN_NEXT_SHIFT"

        except Exception as e:
            return False, f"❌ Lỗi CSDL: {e}", "ERROR"
        finally:
            self.db.close_connection()

    def get_attendance_history(self, start_date=None, end_date=None, emp_id=None):
        """Lọc lịch sử điểm danh - Chức năng 44-45"""
        conn = self.db.create_connection()
        sql = '''SELECT a.AttendanceID, a.EmployeeID, e.FullName, a.CheckDate, a.CheckInTime, a.CheckOutTime, a.Status 
                 FROM Attendance a
                 JOIN Employees e ON a.EmployeeID = e.EmployeeID'''
        
        conditions = []
        params = []
        
        if start_date:
            conditions.append("a.CheckDate >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("a.CheckDate <= ?")
            params.append(end_date)
        if emp_id:
            conditions.append("a.EmployeeID LIKE ?")
            params.append(f"%{emp_id}%")
            
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
            
        sql += " ORDER BY a.CheckDate DESC, a.CheckInTime DESC"
        
        try:
            cur = conn.cursor()
            cur.execute(sql, tuple(params))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi truy vấn lịch sử: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_attendance_by_date(self, check_date):
        """Lấy điểm danh hôm nay cho tab Báo cáo"""
        return self.get_attendance_history(start_date=check_date, end_date=check_date)

    def get_monthly_stats(self, year, month):
        """Thống kê điểm danh theo tháng - trả về list (EmployeeID, FullName, SoNgayDiLam, SoNgayTre, TongGioLam)"""
        conn = self.db.create_connection()
        month_str = f"{year}-{month:02d}"
        sql = """
            SELECT
                e.EmployeeID,
                e.FullName,
                COUNT(a.AttendanceID) AS SoNgayDiLam,
                SUM(CASE WHEN a.CheckInTime > '08:00:00' THEN 1 ELSE 0 END) AS SoNgayTre,
                ROUND(SUM(
                    CASE
                        WHEN a.CheckInTime IS NOT NULL AND a.CheckOutTime IS NOT NULL THEN
                            (strftime('%s', a.CheckDate || ' ' || a.CheckOutTime) -
                             strftime('%s', a.CheckDate || ' ' || a.CheckInTime)) / 3600.0
                        ELSE 0
                    END
                ), 2) AS TongGioLam
            FROM Employees e
            LEFT JOIN Attendance a ON e.EmployeeID = a.EmployeeID
                AND strftime('%Y-%m', a.CheckDate) = ?
            GROUP BY e.EmployeeID, e.FullName
            ORDER BY e.FullName
        """
        try:
            cur = conn.cursor()
            cur.execute(sql, (month_str,))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi get_monthly_stats: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_absent_employees(self, check_date):
        """Trả về danh sách nhân viên vắng mặt trong ngày (không có bản ghi điểm danh)"""
        conn = self.db.create_connection()
        sql = """
            SELECT e.EmployeeID, e.FullName
            FROM Employees e
            WHERE e.EmployeeID NOT IN (
                SELECT a.EmployeeID FROM Attendance a WHERE a.CheckDate = ?
            )
            ORDER BY e.FullName
        """
        try:
            cur = conn.cursor()
            cur.execute(sql, (check_date,))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi get_absent_employees: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_late_employees(self, check_date, work_start=None):
        """Trả về danh sách NV đi trễ trong ngày (dựa trên ca làm việc)"""
        conn = self.db.create_connection()
        # Nếu không chỉ định, lấy giờ mặc định
        if work_start is None:
            work_start = "08:00:00"
        
        sql = """
            SELECT a.EmployeeID, e.FullName, a.CheckInTime,
                ROUND((strftime('%s', a.CheckDate || ' ' || a.CheckInTime) -
                       strftime('%s', a.CheckDate || ' ' || ?)) / 60.0, 0) AS PhutTre
            FROM Attendance a
            JOIN Employees e ON a.EmployeeID = e.EmployeeID
            WHERE a.CheckDate = ? AND a.CheckInTime > ?
            ORDER BY a.CheckInTime DESC
        """
        try:
            cur = conn.cursor()
            cur.execute(sql, (work_start, check_date, work_start))
            return cur.fetchall()
        except Exception as e:
            print(f"Lỗi get_late_employees: {e}")
            return []
        finally:
            self.db.close_connection()

    def get_daily_summary(self, check_date):
        """Thống kê tổng hợp 1 ngày: tổng điểm danh, đúng giờ, trễ, vắng mặt"""
        conn = self.db.create_connection()
        try:
            cur = conn.cursor()
            # Tổng nhân viên
            cur.execute("SELECT COUNT(*) FROM Employees")
            total_emp = cur.fetchone()[0]
            # Đâ điểm danh
            cur.execute("SELECT COUNT(*) FROM Attendance WHERE CheckDate=?", (check_date,))
            present = cur.fetchone()[0]
            # Trễ
            cur.execute("SELECT COUNT(*) FROM Attendance WHERE CheckDate=? AND CheckInTime > '08:00:00'", (check_date,))
            late = cur.fetchone()[0]
            absent = total_emp - present
            return {
                "total": total_emp,
                "present": present,
                "on_time": present - late,
                "late": late,
                "absent": absent
            }
        except Exception as e:
            print(f"Lỗi get_daily_summary: {e}")
            return {"total": 0, "present": 0, "on_time": 0, "late": 0, "absent": 0}
        finally:
            self.db.close_connection()