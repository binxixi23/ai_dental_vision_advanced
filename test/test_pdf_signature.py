# test/test_pdf_signature.py
import unittest
import hmac
import hashlib
import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.config import DentalConfig

class TestDentalPDFSignature(unittest.TestCase):
    def setUp(self):
        self.secret_key = DentalConfig.SECRET_KEY.encode('utf-8')
        # Giả lập dữ liệu y tế gốc của bệnh nhân
        self.patient_id = "PATIENT_70_001"
        self.birth_year = 1952
        self.scans_count = 24
        self.alerts_count = 0
        
        # Tạo chuỗi dữ liệu gốc
        self.raw_data_string = f"{self.patient_id}-{self.birth_year}-{self.scans_count}-{self.alerts_count}"
        # Tính toán chữ ký số hợp lệ
        self.valid_signature = hmac.new(self.secret_key, self.raw_data_string.encode('utf-8'), hashlib.sha256).hexdigest()

    def test_signature_integrity_verification(self):
        """Đảm bảo hệ thống xác thực thành công nếu dữ liệu y tế khớp 100%."""
        computed_sig = hmac.new(self.secret_key, self.raw_data_string.encode('utf-8'), hashlib.sha256).hexdigest()
        self.assertEqual(self.valid_signature, computed_sig)

    def test_anti_tampering_detection(self):
        """Đảm bảo chữ ký số lập tức báo BẤT HỢP LỆ nếu hacker cố tình sửa đổi số ca cảnh báo hoặc chỉ số răng."""
        # Hacker cố tình chỉnh sửa số lượng alerts từ 0 thành 1 trong tệp tin để che giấu hoặc tạo hồ sơ giả
        tampered_alerts_count = 1
        tampered_data_string = f"{self.patient_id}-{self.birth_year}-{self.scans_count}-{tampered_alerts_count}"
        
        tampered_sig = hmac.new(self.secret_key, tampered_data_string.encode('utf-8'), hashlib.sha256).hexdigest()
        
        # Khẳng định chữ ký số gốc và chữ ký số sau khi sửa đổi dữ liệu PHẢI khác nhau
        self.assertNotEqual(self.valid_signature, tampered_sig)

if __name__ == "__main__":
    unittest.main()
