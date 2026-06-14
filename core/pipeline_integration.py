# core/pipeline_integration.py
import os
import sys
import uuid
from datetime import datetime
import numpy as np
import cv2
from cryptography.fernet import Fernet

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.config import DentalConfig
from core.image_preprocessor import DentalImagePreprocessor
from core.database_manager import DentalDatabaseManager
from core.security_edge import DentalNotificationEdge  # Import module Webhook

class AdvancedDentalPipeline:
    def __init__(self):
        self.db_manager = DentalDatabaseManager()
        self.preprocessor = DentalImagePreprocessor()
        self.notifier = DentalNotificationEdge()  # Khởi tạo bộ truyền gói tin khẩn cấp
        
        self.key = DentalConfig.SECRET_KEY.encode('utf-8')
        self.cipher_suite = Fernet(self.key)
        print("[ SECURITY ] Khoa ma hoa Node da duoc nap thanh cong.")

    def encrypt_data(self, plain_text: str) -> str:
        if not plain_text:
            return ""
        return self.cipher_suite.encrypt(plain_text.encode('utf-8')).decode('utf-8')

    def decrypt_data(self, encrypted_text: str) -> str:
        if not encrypted_text:
            return ""
        return self.cipher_suite.decrypt(encrypted_text.encode('utf-8')).decode('utf-8')

    def register_new_scan(self, patient_id: str, raw_img_path: str):
        """Đường ống xử lý ảnh thông minh, đo lường chỉ số sinh học và kích hoạt cảnh báo Webhook."""
        print(f"\n[ PIPELINE ] Nhan anh quet moi cho benh nhan: {patient_id}")
        
        processed_dir = DentalConfig.PROCESSED_DIR
        try:
            enhanced_bone, gum_mask = self.preprocessor.process_pipeline(raw_img_path, output_dir=processed_dir)
            base_name = os.path.basename(raw_img_path)
            processed_path = os.path.join(processed_dir, f"enhanced_{base_name}")
        except Exception as e:
            print(f"[ ERROR ] Loi xu ly hinh anh qua OpenCV: {e}")
            return None

        # Giả lập kết quả trích xuất cấu trúc mầm răng sinh học
        jawbone_index = round(72.5, 2)
        regeneration_index = round(85.0, 2)
        detected_deviation_mm = 1.5  # Độ lệch mô cứng ngoài khu vực chỉ định

        scan_id = f"SCAN_{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO scan_records (scan_id, patient_id, timestamp, raw_image_path, processed_image_path, jawbone_preservation_index, regeneration_readiness_index)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (scan_id, patient_id, timestamp, raw_img_path, processed_path, jawbone_index, regeneration_index))
            
            # Kích hoạt cảnh báo tự động nếu độ sai lệch vượt ngưỡng quy định (1.0mm)
            if detected_deviation_mm > DentalConfig.MAX_DEVIATION_MM:
                alert_id = f"ALERT_{uuid.uuid4().hex[:8].upper()}"
                anomaly_type = "Ectopic Eruption"
                severity_level = "CRITICAL"
                
                cursor.execute('''
                    INSERT INTO safety_alerts (alert_id, scan_id, patient_id, anomaly_type, deviation_mm, severity_level, is_resolved)
                    VALUES (?, ?, ?, ?, ?, ?, 0)
                ''', (alert_id, scan_id, patient_id, anomaly_type, detected_deviation_mm, severity_level))
                print(f"[ 🔥 ALERT ] KICH HOAT CANH BAO KHAN CAP VET RANG LAC CHO: {alert_id}")
                
                # 🚀 TÍCH HỢP TRỰC TIẾP WEBHOOK: Bắn tín hiệu SOS thời gian thực về kênh liên lạc phòng khám
                self.notifier.dispatch_critical_alert(alert_id, patient_id, anomaly_type, detected_deviation_mm)
            
            conn.commit()
            return scan_id

    def inject_clinical_mock_data(self):
        """Khởi tạo kho dữ liệu lâm sàng giả lập mẫu người cao tuổi (74yo)."""
        print("\n[ MOCK ] Khởi tạo dữ liệu thử nghiệm lâm sàng tại nhà...")
        os.makedirs("data/samples", exist_ok=True)
        dummy_image_path = "data/samples/sample_tooth_xray.jpg"
        if not os.path.exists(dummy_image_path):
            cv2.imwrite(dummy_image_path, np.zeros((600, 800, 3), dtype=np.uint8))

        raw_patient_name = "Nguyen Van A (Geriatric Patient 74yo)"
        encrypted_name = self.encrypt_data(raw_patient_name)
        patient_id = "PATIENT_70_001"

        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM safety_alerts")
            cursor.execute("DELETE FROM scan_records")
            cursor.execute("DELETE FROM patients")
            
            cursor.execute('''
                INSERT INTO patients (patient_id, encrypted_name, birth_year, treatment_start_date, assigned_doctor_id, status)
                VALUES (?, ?, ?, ?, ?, 'Active')
            ''', (patient_id, encrypted_name, 1952, "2026-01-15", "DOC_CLINIC_XYZ"))
            conn.commit()

        self.register_new_scan(patient_id, dummy_image_path)
        print("[ MOCK ] Nap thanh cong chuoi thong tin lam sang mau.")
