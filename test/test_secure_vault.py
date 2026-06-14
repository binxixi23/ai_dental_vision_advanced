# test/test_secure_vault.py
import unittest
import os
import sys
from cryptography.fernet import Fernet

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.config import DentalConfig

class TestSecureVaultIntegrity(unittest.TestCase):
    def setUp(self):
        # Đọc khóa bí mật từ cấu hình Node an toàn
        self.key = DentalConfig.SECRET_KEY.encode('utf-8')
        self.cipher_suite = Fernet(self.key)
        self.test_patient_name = "Ba cu Tran Thi B (81yo Geriatric)"

    def test_aes_encryption_scrambling(self):
        """Đảm bảo chuỗi sau khi mã hóa phải bị xáo trộn hoàn toàn, không lộ text gốc."""
        encrypted_bytes = self.cipher_suite.encrypt(self.test_patient_name.encode('utf-8'))
        encrypted_text = encrypted_bytes.decode('utf-8')
        
        self.assertNotEqual(self.test_patient_name, encrypted_text)
        self.assertNotIn("Tran Thi B", encrypted_text)

    def test_decryption_recovery(self):
        """Đảm bảo quá trình giải mã bằng đúng khóa bí mật phục hồi 100% văn bản gốc."""
        encrypted_text = self.cipher_suite.encrypt(self.test_patient_name.encode('utf-8')).decode('utf-8')
        decrypted_text = self.cipher_suite.decrypt(encrypted_text.encode('utf-8')).decode('utf-8')
        
        self.assertEqual(self.test_patient_name, decrypted_text)

if __name__ == "__main__":
    unittest.main()
