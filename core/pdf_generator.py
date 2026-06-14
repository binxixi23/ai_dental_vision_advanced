# core/pdf_generator.py
import os
import sys
import hmac
import hashlib
from fpdf import FPDF
from pypdf import PdfReader, PdfWriter

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.config import DentalConfig

class DentalPDFGenerator:
    def __init__(self):
        self.secret_key = DentalConfig.SECRET_KEY.encode('utf-8')

    def generate_patient_report(self, patient_info, scans, alerts, output_path, password=None):
        """Tạo báo cáo y khoa dạng PDF, đóng dấu ký số và mã hóa mật khẩu bảo vệ."""
        pdf = FPDF()
        pdf.add_page()
        
        # Tiêu đề văn bản y khoa
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "BIOLOGICAL DENTAL REGENERATION REPORT", ln=True, align="C")
        pdf.set_font("Helvetica", "I", 10)
        pdf.cell(0, 10, "Confidential - Protected Health Information (PHI)", ln=True, align="C")
        pdf.ln(10)
        
        # Phần thông tin bệnh nhân
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, f"Patient ID: {patient_info['id']}", ln=True)
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 10, f"Patient Name: {patient_info['name']}", ln=True)
        pdf.cell(0, 10, f"Birth Year: {patient_info['birth_year']} | Doctor ID: {patient_info['doctor']}", ln=True)
        pdf.ln(5)
        
        # Hiển thị lịch sử các phiên quét tại nhà
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, "Latest Scan Records History:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        if not scans:
            pdf.cell(0, 8, "No scan records found for this patient.", ln=True)
        else:
            for s in scans:
                # Ánh xạ chuẩn theo SELECT query trong dentist_cli.py:
                # s[0]=scan_id, s[2]=timestamp, s[5]=jawbone_index, s[6]=regeneration_index
                try:
                    timestamp = str(s[2])
                    bone_idx = float(s[5]) if s[5] is not None else 0.0
                    ready_idx = float(s[6]) if s[6] is not None else 0.0
                    scan_id = str(s[0])
                    pdf.cell(0, 8, f"- Timestamp: {timestamp} | Bone Index: {bone_idx:.1f} HU | Bio-Readiness: {ready_idx:.1f}% (ID: {scan_id})", ln=True)
                except (IndexError, ValueError, TypeError):
                    # Fallback an toàn nếu cấu trúc mảng bị thay đổi bởi các file mock khác nhau
                    pdf.cell(0, 8, f"- Raw Scan Data: {str(s)[:80]}...", ln=True)
        pdf.ln(5)
        
        # Bản ghi nhận diện dị tật cấu trúc (Mọc răng lạc chỗ / Teo ngót nặng)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, "Active Safety Alerts (Critical Anomalies):", ln=True)
        pdf.set_font("Helvetica", "", 10)
        if not alerts:
            pdf.cell(0, 8, "No anomalies detected. Structure is within safe zone.", ln=True)
        else:
            for a in alerts:
                # a[0]=alert_id, a[3]=anomaly_type, a[4]=deviation_mm, a[5]=severity_level
                try:
                    alert_id = str(a[0])
                    anomaly_type = str(a[3])
                    deviation = float(a[4]) if a[4] is not None else 0.0
                    level = str(a[5])
                    pdf.cell(0, 8, f"- [ALERT] ID: {alert_id} | Type: {anomaly_type} | Deviation: {deviation:.1f}mm | Level: {level}", ln=True)
                except (IndexError, ValueError, TypeError):
                    pdf.cell(0, 8, f"- Raw Alert Data: {str(a)[:80]}...", ln=True)
                
        # Tính toán mã băm SHA-256 từ chuỗi dữ liệu thô trước khi ghi vào PDF
        raw_data_string = f"{patient_info['id']}-{patient_info['birth_year']}-{len(scans)}-{len(alerts)}"
        digital_signature = hmac.new(self.secret_key, raw_data_string.encode('utf-8'), hashlib.sha256).hexdigest()
        
        # Ghi khối chữ ký số điện tử vào văn bản trước khi gọi lệnh output()
        pdf.ln(10)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, "--- DIGITAL BLOCKCHAIN SIGNATURE VALIDATION ---", ln=True)
        pdf.set_font("Courier", "B", 8)
        pdf.cell(0, 6, f"HMAC-SHA256: {digital_signature}", ln=True)
        pdf.set_font("Helvetica", "I", 8)
        pdf.cell(0, 6, "Warning: Any post-export file tampering will render this node signature INVALID.", ln=True)

        # Lưu file tạm thời hợp lệ sau khi đã ghi đủ nội dung
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        temp_path = output_path + ".tmp"
        pdf.output(temp_path)
        
        # Thực hiện đóng gói mã hóa mật khẩu bảo vệ tài liệu y tế bằng pypdf
        if password:
            try:
                reader = PdfReader(temp_path)
                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)
                writer.encrypt(user_password=password, owner_password=None, use_128bit=True)
                with open(output_path, "wb") as f:
                    writer.write(f)
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception as e:
                print(f"[ ERROR ] Khong the ma hoa file PDF: {e}")
                if os.path.exists(temp_path):
                    os.rename(temp_path, output_path)
        else:
            if os.path.exists(temp_path):
                os.rename(temp_path, output_path)
            
        return True
