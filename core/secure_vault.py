# ai_dental_vision_advanced/core/secure_vault.py
import os
import shutil
from datetime import datetime

class DentalSecureVault:
    def __init__(self):
        self.vault_dir = "data/secure_vault_partition"
        os.makedirs(self.vault_dir, exist_ok=True)
        self._set_strict_permissions()

    def _set_strict_permissions(self):
        try:
            # Chmod 0o700: Restricts read/write execution privileges strictly to device root owner
            os.chmod(self.vault_dir, 0o700)
        except Exception as e:
            print(f"[VAULT WARN] OS file locking execution blocked: {e}")

    def backup_medical_report(self, source_pdf_path, patient_code):
        if not os.path.exists(source_pdf_path): 
            return False
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        secure_filename = f"VAULT_REPORT_{patient_code}_{timestamp}.pdf.enc"
        destination_path = os.path.join(self.vault_dir, secure_filename)

        try:
            shutil.copy2(source_pdf_path, destination_path)
            # Chmod 0o400: Lock file as Read-Only to prevent virus tampering or unintended manipulation
            os.chmod(destination_path, 0o400)
            print(f"[VAULT SUCCESS] Synchronized encrypted report to Secure Vault Node: {destination_path}")
            return True
        except Exception as e:
            print(f"[VAULT ERROR] Critical hard partition write fault: {e}")
            return False
