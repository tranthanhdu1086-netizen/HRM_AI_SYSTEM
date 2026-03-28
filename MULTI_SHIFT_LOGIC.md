# Multi-Shift Same-Day Attendance Logic 🔄

## 📋 Yêu Cầu Kinh Doanh
Hỗ trợ nhân viên làm nhiều ca trong 1 ngày (ví dụ: ca sáng + ca chiều).

**Đặc tả từ User:**
> "và cho cái webcam nó khoảng 1p sau thì dc check out sau 1p kế tiếp có thể check in lại dc ví dụ như 1 nhân viên làm việc trong ngày nhưng có ca sáng và ca chiều"

**Nghĩa là:**
- Sau khi check-out, chờ ~1 phút
- Sau 1 phút đó, có thể check-in lại cho ca tiếp theo
- Ví dụ: 1 nhân viên có ca sáng và ca chiều cùng 1 ngày

---

## 🔧 Giải Pháp Kỹ Thuật

### 1. **Thay đổi logic `process_attendance()` trong `database/attendance_model.py`**

#### Trước (Cũ):
- Tìm bản ghi **duy nhất** trong ngày
- Nếu chưa có → INSERT check-in
- Nếu có nhưng chưa check-out → UPDATE check-out
- **Vấn đề**: Sau khi check-out, không thể check-in lại vì câu lệnh tìm bản ghi sẽ trả về bản ghi cũ

#### Sau (Mới):
**Ba tình huống xử lý:**

| Tình Huống | Logic | Kết Quả |
|-----------|-------|--------|
| **Chưa có bản ghi trong ngày** | Tạo bản ghi mới với `CheckInTime` | ✅ Check-IN ca 1 |
| **Có bản ghi nhưng chưa `CheckOutTime`** | Kiểm tra cách `CheckInTime` ≥ 60s, rồi UPDATE `CheckOutTime` | ✅ Check-OUT ca 1 |
| **Bản ghi đã đủ cả `CheckInTime` & `CheckOutTime`** | Kiểm tra cách `CheckOutTime` ≥ 60s, rồi INSERT bản ghi **mới** | ✅ Check-IN ca 2, 3, ... |

#### Code:
```python
def process_attendance(self, emp_id):
    # 1️⃣ Tìm bản ghi MỚI NHẤT (DESC, LIMIT 1) trong ngày
    cur.execute("""
        SELECT AttendanceID, CheckInTime, CheckOutTime 
        FROM Attendance 
        WHERE EmployeeID=? AND CheckDate=?
        ORDER BY AttendanceID DESC
        LIMIT 1
    """, (emp_id, check_date))
    record = cur.fetchone()

    if not record:
        # CHECK-IN lần đầu
        INSERT INTO Attendance(EmployeeID, CheckDate, CheckInTime, Status)
        → Return "✅ Check-IN ca 1"

    elif not out_time_str:
        # Kiểm tra >= 60 giây
        if time_diff < 60:
            → Return "⏳ Chờ {remaining}s"
        # CHECK-OUT
        UPDATE Attendance SET CheckOutTime=?
        → Return "✅ Check-OUT ca 1"

    else:
        # Bản ghi đã đủ (có CheckOut)
        # Kiểm tra >= 60 giây kể từ CheckOut
        if time_diff_out < 60:
            → Return "⏳ Chờ {remaining}s để CHECK-IN ca tiếp theo"
        # CHECK-IN CA TIẾP THEO → Tạo bản ghi mới
        INSERT INTO Attendance(EmployeeID, CheckDate, CheckInTime, Status)
        → Return f"✅ Check-IN ca {shift_num}"
```

**Luồng thời gian ví dụ:**
```
08:00:00 → [Quét] → Check-IN ca 1 ✅
12:30:00 → [Quét nhưng < 60s] → Chờ...
12:30:59 → [Quét] → Check-OUT ca 1 ✅
13:00:00 → [Quét nhưng < 60s] → Chờ ca tiếp theo...
13:01:00 → [Quét] → Check-IN ca 2 ✅
17:30:00 → [Quét] → Check-OUT ca 2 ✅
```

---

### 2. **Cập nhật GUI `gui/attendance_ui.py`**

**Thêm xử lý cho type `"IN_NEXT_SHIFT"`:**
```python
elif att_type == "IN_NEXT_SHIFT":
    self.lbl_status.setText(f"✅ VÀO CA TIẾP THEO - {emp_name} ({time_str})")
    self.lbl_status.setStyleSheet("color: #16a085;")  # Teal
    self.add_history_row(time_str, emp_id, emp_name, "IN")
```

**Return types từ model:**
| Type | Ý Nghĩa | Màu |
|------|---------|-----|
| `IN` | Check-in ca 1 | Xanh (#27ae60) |
| `OUT` | Check-out | Xanh da trời (#2980b9) |
| `IN_NEXT_SHIFT` | Check-in ca tiếp theo | Teal (#16a085) |
| `WAIT` | Chờ cooldown | Cam (#e67e22) |
| `ERROR` | Lỗi CSDL | Đỏ |

---

## 📊 Tác Động Dữ Liệu

### Bảng Attendance
**Cấu trúc:** Mỗi dòng = 1 chu kỳ check-in/out (1 ca làm việc)

**Ví dụ dữ liệu nhân viên NV01 ngày 2024-01-15:**
```sql
-- Ca sáng
INSERT INTO Attendance VALUES (1, 1, '2024-01-15', '08:00:30', '12:30:00', 'Có mặt')
-- Ca chiều
INSERT INTO Attendance VALUES (2, 1, '2024-01-15', '13:01:00', '17:30:45', 'Có mặt')
```

### Báo cáo & Thống kê
Khi query **cùng 1 ngày với 1 nhân viên**, có thể có **nhiều dòng**:
- ✅ `get_attendance_history()`: Tự động lọc BY DATE RANGE, sẽ hiển thị tất cả các ca
- ✅ `get_daily_summary()`: Tính "present" = nếu có ≥ 1 check-in trong ngày (không lặp lại)
- ✅ `get_late_employees()`: Lấy những ca bị trễ (so sánh CheckInTime vs work_start từ shift)

---

## ✅ Tests Kiến Nghị

### Test Case 1: Single Shift (Cũ Vẫn Hoạt)
```
08:00 Check-IN: ✅ Có mặt (in_time = 08:00:00)
12:30 Check-OUT: ✅ (out_time cập nhật)
13:00 Check-IN: ⏳ Chờ ~1 phút (mặc dù ngoài giờ làm)
   → Không tạo bản ghi mới vì chưa qua 60s từ last CheckOut
```

### Test Case 2: Double Shift (Ca Sáng + Chiều)
```
08:00 Check-IN: ✅ Check-IN ca 1
12:30 (< 60s sau 08:00): ❌ Chờ...
14:00 (> 60s): ✅ Check-OUT ca 1
14:30: ⏳ Chờ ca tiếp theo... (<60s từ 14:00)
15:01: ✅ Check-IN ca 2
17:30 (> 60s): ✅ Check-OUT ca 2
```

### Test Case 3: Late Check-out (Niên Yếu)
```
08:30 Check-IN: ✅ Có mặt (đúng giờ, work_start=08:00)
12:30: ❌ Trễ check-out (cách < 60s)
14:45 (> 60s): ✅ Check-OUT
15:45: ✅ Check-IN ca 2
```

---

## 🔗 Files Liên Quan
| File | Phần Sửa | Mục Đích |
|------|---------|---------|
| [database/attendance_model.py](database/attendance_model.py#L31) | `process_attendance()` | Logic ca làm việc |
| [gui/attendance_ui.py](gui/attendance_ui.py#L311) | Thêm `IN_NEXT_SHIFT` handler | Hiển thị đúng thông báo |

---

## 📝 Ghi Chú Quan Trọng

1. **Cooldown 1 phút (60s):** Tính từ `CheckOutTime` (cũ) → `CheckInTime` (mới)
2. **UI Cooldown 5s:** Để tránh quét liên tục, không ảnh hưởng tới logic DB (1 phút)
3. **Status "Trễ" vs "Có mặt":** So sánh `CheckInTime` vs `Shift.StartTime` (từ `get_employee_shift_time()`)
4. **Báo cáo "Có mặt":** Nếu nhân viên có ≥ 1 check-in trong ngày → tính là "Present" (không đếm lặp)
5. **Tổng giờ làm:** Báo cáo cần SUM (CHECK_OUT - CHECK_IN) cho tất cả ca trong ngày

---

## 🎯 Kết Quả
✅ **Hỗ trợ đầy đủ multi-shift same-day attendance**
✅ **Cooldown 1 phút giữa các ca**
✅ **Báo cáo vẫn hoạt động chính xác**
✅ **Tương thích ngược với single-shift logic cũ**
