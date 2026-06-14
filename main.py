# main.py
import os
import sys

# 🛠 SỬA LỖI ĐƯỜNG DẪN: Ép Python tìm kiếm module ở cả thư mục gốc và thư mục core
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CORE_DIR = os.path.join(CURRENT_DIR, "core")

if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)

# Import các cấu hình và module từ hệ thống
from core.config import DentalConfig
from core.pipeline_integration import AdvancedDentalPipeline
from core.model_loader import DentalModelLoader
from core.cloud_sync import DentalCloudSync

class AdvancedDentalSystem:
    def __init__(self):
        print("\n" + "="*75)
        print("     🔬 INITIALIZING AI DENTAL VISION ADVANCED SYSTEM (HOME EDITION)")
        print("="*75)
        
        # 1. Khởi tạo cấu hình và thư mục hệ thống bảo mật
        DentalConfig.setup_directories()
        
        # 2. Nạp bộ quản lý mô hình AI & Pipeline tích hợp bảo mật mã hóa
        self.model_loader = DentalModelLoader()
        self.pipeline = AdvancedDentalPipeline()
        self.cloud_sync = DentalCloudSync()

    def bootstrap_system(self):
        """Khởi chạy và nạp các thành phần Edge-AI Node lâm sàng tại nhà."""
        print(f"\n[ STEP 1 ] Kiem tra tep tin co so du lieu: {DentalConfig.DB_PATH}")
        
        # 2. Nạp mô hình AI vào bộ nhớ đệm RAM/GPU giả lập
        print("\n[ STEP 2 ] Dang nap cac mo hinh mang no-ron cuc bo...")
        self.model_loader.load_tooth_germ_detector()
        
        # 3. Khởi tạo dữ liệu lâm sàng thử nghiệm (Mock Data)
        print("\n[ STEP 3 ] Kich hoat kich ban gia lap du lieu lam sang nguoi cao tuoi...")
        self.pipeline.inject_clinical_mock_data()
        
        # 4. Giả lập luồng đồng bộ hóa dữ liệu an toàn lên Cloud Clinic
        print("\n[ STEP 4 ] Kiem tra ket noi kenh truyen bao mat dam may...")
        patient_id = "PATIENT_70_001"
        sample_payload = {
            "node_id": os.getenv("CLINIC_ID", "NODE_LOCAL_TEST"),
            "patient_id": patient_id,
            "status": "Monitoring Active",
            "alert_triggered": True
        }
        self.cloud_sync.sync_record_to_cloud("SCAN_INITIAL_TEST", sample_payload)
        
        print("\n" + "="*75)
        print(f" ✔ [ SUCCESS ] HE THONG DA SAN SANG KHOI CHAY LAM SANG TAI NHA!")
        print(f" Khuyen nghi: Hay chay tiep file 'dentist_cli.py' de mo giao dien Bac si.")
        print("="*75 + "\n")

if __name__ == "__main__":
    system = AdvancedDentalSystem()
    system.bootstrap_system()
