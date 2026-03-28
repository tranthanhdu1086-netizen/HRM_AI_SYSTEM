"""
Module gửi thông báo Email - Chức năng 72
Hỗ trợ gửi email thông báo chấm công, cảnh báo đi trễ, vắng mặt
Dùng SMTP (Gmail / Outlook / custom server)
"""
import smtplib
import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os


class EmailNotification:
    """Quản lý gửi email thông báo HRM"""

    def __init__(self, smtp_server="smtp.gmail.com", smtp_port=587,
                 sender_email="", sender_password=""):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password

    def _create_connection(self):
        """Tạo kết nối SMTP"""
        server = smtplib.SMTP(self.smtp_server, self.smtp_port)
        server.ehlo()
        server.starttls()
        server.login(self.sender_email, self.sender_password)
        return server

    def send_email(self, to_emails, subject, body_html, attachment_path=None):
        """
        Gửi email cơ bản
        Args:
            to_emails: list hoặc string email nhận
            subject: tiêu đề
            body_html: nội dung HTML
            attachment_path: đường dẫn file đính kèm (optional)
        Returns: (success: bool, message: str)
        """
        if not self.sender_email or not self.sender_password:
            return False, "Chưa cấu hình email! Vui lòng vào Cấu hình Hệ thống."

        if isinstance(to_emails, str):
            to_emails = [to_emails]

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = ", ".join(to_emails)

            # Nội dung HTML
            part = MIMEText(body_html, 'html', 'utf-8')
            msg.attach(part)

            # Đính kèm file (nếu có)
            if attachment_path and os.path.exists(attachment_path):
                with open(attachment_path, 'rb') as f:
                    attach = MIMEBase('application', 'octet-stream')
                    attach.set_payload(f.read())
                encoders.encode_base64(attach)
                filename = os.path.basename(attachment_path)
                attach.add_header('Content-Disposition', f'attachment; filename={filename}')
                msg.attach(attach)

            server = self._create_connection()
            server.sendmail(self.sender_email, to_emails, msg.as_string())
            server.quit()
            return True, f"Đã gửi email thành công đến: {', '.join(to_emails)}"
        except smtplib.SMTPAuthenticationError:
            return False, "Lỗi xác thực! Sai email/mật khẩu hoặc chưa bật 'App Password' (Gmail)."
        except smtplib.SMTPConnectError:
            return False, "Không thể kết nối đến máy chủ SMTP. Kiểm tra kết nối mạng."
        except Exception as e:
            return False, f"Lỗi gửi email: {str(e)}"

    def send_late_alert(self, to_emails, late_employees, check_date=None):
        """
        Gửi email cảnh báo nhân viên đi trễ
        Args:
            to_emails: email ban lãnh đạo / HR
            late_employees: list of (EmployeeID, FullName, CheckInTime, PhutTre)
            check_date: ngày kiểm tra (mặc định hôm nay)
        """
        if check_date is None:
            check_date = datetime.datetime.now().strftime("%d/%m/%Y")

        rows_html = ""
        for emp in late_employees:
            emp_id, full_name, check_in, phut_tre = emp[0], emp[1], emp[2], emp[3] or 0
            rows_html += f"""
            <tr>
                <td style="padding:8px; border:1px solid #dee2e6;">{emp_id}</td>
                <td style="padding:8px; border:1px solid #dee2e6;">{full_name}</td>
                <td style="padding:8px; border:1px solid #dee2e6; color:#e74c3c;"><b>{check_in}</b></td>
                <td style="padding:8px; border:1px solid #dee2e6; color:#e74c3c;"><b>{int(phut_tre)} phút</b></td>
            </tr>"""

        body = f"""
        <html><body style="font-family: Arial, sans-serif; color: #2c3e50;">
        <div style="max-width:700px; margin:auto; padding:20px;">
            <h2 style="color:#e74c3c; text-align:center;">⚠️ CẢNH BÁO: Nhân viên đi trễ</h2>
            <p>Ngày: <strong>{check_date}</strong> | Tổng số: <strong style="color:#e74c3c">{len(late_employees)} nhân viên</strong></p>
            <table style="border-collapse:collapse; width:100%; font-size:14px;">
                <thead>
                    <tr style="background:#0f3460; color:white;">
                        <th style="padding:10px; border:1px solid #dee2e6;">Mã NV</th>
                        <th style="padding:10px; border:1px solid #dee2e6;">Họ Tên</th>
                        <th style="padding:10px; border:1px solid #dee2e6;">Giờ Vào</th>
                        <th style="padding:10px; border:1px solid #dee2e6;">Số Phút Trễ</th>
                    </tr>
                </thead>
                <tbody>{rows_html}</tbody>
            </table>
            <br>
            <p style="color:#7f8c8d; font-size:12px;">Email tự động từ HRM AI System - {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
        </div></body></html>"""

        subject = f"[HRM] ⚠️ Cảnh báo: {len(late_employees)} NV đi trễ ngày {check_date}"
        return self.send_email(to_emails, subject, body)

    def send_absent_alert(self, to_emails, absent_employees, check_date=None):
        """Gửi email danh sách nhân viên vắng mặt"""
        if check_date is None:
            check_date = datetime.datetime.now().strftime("%d/%m/%Y")

        rows_html = ""
        for emp in absent_employees:
            emp_id, full_name = emp[0], emp[1]
            rows_html += f"""
            <tr>
                <td style="padding:8px; border:1px solid #dee2e6;">{emp_id}</td>
                <td style="padding:8px; border:1px solid #dee2e6; color:#e74c3c;">{full_name}</td>
            </tr>"""

        body = f"""
        <html><body style="font-family: Arial, sans-serif; color: #2c3e50;">
        <div style="max-width:700px; margin:auto; padding:20px;">
            <h2 style="color:#e74c3c; text-align:center;">❌ Thông báo: Nhân viên vắng mặt</h2>
            <p>Ngày: <strong>{check_date}</strong> | Tổng vắng: <strong style="color:#e74c3c">{len(absent_employees)} người</strong></p>
            <table style="border-collapse:collapse; width:100%; font-size:14px;">
                <thead>
                    <tr style="background:#0f3460; color:white;">
                        <th style="padding:10px; border:1px solid #dee2e6;">Mã NV</th>
                        <th style="padding:10px; border:1px solid #dee2e6;">Họ Tên</th>
                    </tr>
                </thead>
                <tbody>{rows_html}</tbody>
            </table>
            <br>
            <p style="color:#7f8c8d; font-size:12px;">Email tự động từ HRM AI System - {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
        </div></body></html>"""

        subject = f"[HRM] ❌ Báo cáo: {len(absent_employees)} NV vắng mặt ngày {check_date}"
        return self.send_email(to_emails, subject, body)

    def send_report_email(self, to_emails, summary_dict, check_date=None, attachment_path=None):
        """Gửi email báo cáo tổng hợp cuối ngày"""
        if check_date is None:
            check_date = datetime.datetime.now().strftime("%d/%m/%Y")

        body = f"""
        <html><body style="font-family: Arial, sans-serif; color: #2c3e50;">
        <div style="max-width:600px; margin:auto; padding:20px;">
            <h2 style="color:#0f3460; text-align:center;">📊 Báo cáo Điểm danh Hàng ngày</h2>
            <p style="text-align:center; color:#7f8c8d;">Ngày: <strong>{check_date}</strong></p>
            <table style="border-collapse:collapse; width:100%; font-size:15px; margin:20px 0;">
                <tr style="background:#f8f9fa;">
                    <td style="padding:12px 15px; border:1px solid #dee2e6;">👥 Tổng nhân viên</td>
                    <td style="padding:12px 15px; border:1px solid #dee2e6; text-align:right;"><b>{summary_dict.get('total', 0)}</b></td>
                </tr>
                <tr style="background:white;">
                    <td style="padding:12px 15px; border:1px solid #dee2e6; color:#27ae60;">✅ Có mặt</td>
                    <td style="padding:12px 15px; border:1px solid #dee2e6; text-align:right; color:#27ae60;"><b>{summary_dict.get('present', 0)}</b></td>
                </tr>
                <tr style="background:#f8f9fa;">
                    <td style="padding:12px 15px; border:1px solid #dee2e6; color:#2980b9;">🕐 Đúng giờ</td>
                    <td style="padding:12px 15px; border:1px solid #dee2e6; text-align:right; color:#2980b9;"><b>{summary_dict.get('on_time', 0)}</b></td>
                </tr>
                <tr style="background:white;">
                    <td style="padding:12px 15px; border:1px solid #dee2e6; color:#e67e22;">⚠️ Đi trễ</td>
                    <td style="padding:12px 15px; border:1px solid #dee2e6; text-align:right; color:#e67e22;"><b>{summary_dict.get('late', 0)}</b></td>
                </tr>
                <tr style="background:#f8f9fa;">
                    <td style="padding:12px 15px; border:1px solid #dee2e6; color:#e74c3c;">❌ Vắng mặt</td>
                    <td style="padding:12px 15px; border:1px solid #dee2e6; text-align:right; color:#e74c3c;"><b>{summary_dict.get('absent', 0)}</b></td>
                </tr>
            </table>
            <p style="color:#7f8c8d; font-size:12px; text-align:center;">
                Email tự động từ HRM AI System - {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}
            </p>
        </div></body></html>"""

        subject = f"[HRM] 📊 Báo cáo điểm danh ngày {check_date}"
        return self.send_email(to_emails, subject, body, attachment_path)

    def test_connection(self):
        """Kiểm tra kết nối SMTP"""
        try:
            server = self._create_connection()
            server.quit()
            return True, "Kết nối thành công!"
        except Exception as e:
            return False, str(e)

    def send_custom(self, to_emails, subject, body_text):
        """Gửi email tùy chỉnh (plain text → HTML)"""
        body_html = f"""
        <html><body style="font-family: Arial, sans-serif; color: #2c3e50;">
        <div style="max-width:600px; margin:auto; padding:20px;">
            <h2 style="color:#0f3460; text-align:center;">{subject}</h2>
            <div style="font-size:14px; line-height:1.8; white-space:pre-line;">{body_text}</div>
            <br>
            <p style="color:#7f8c8d; font-size:11px; text-align:center;">
                Email từ HRM AI System - {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}
            </p>
        </div></body></html>"""
        return self.send_email(to_emails, subject, body_html)

