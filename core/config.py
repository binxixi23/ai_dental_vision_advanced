# core/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class DentalConfig:
    # Bảo mật & Mã hóa
    SECRET_KEY = os.getenv("DENTAL_SECRET_KEY", "uG8_X7p2N9zA5mQ1sK4vT8jB3fE6eR7wY9xZ2vN3mQ4=")
    
    # Đường dẫn tệp tin hệ thống
    DB_PATH = os.getenv("DATABASE_PATH", "data/dental_vision.db")
    PROCESSED_DIR = "data/processed"
    REPORT_DIR = "data/reports"
    MODEL_DIR = "models/checkpoints"
    
    # Ngưỡng an toàn lâm sàng (Clinical Safety Thresholds)
    MAX_DEVIATION_MM = 1.0  # Vượt quá 1mm ngoài vùng chỉ định sẽ kích hoạt báo động
    OPTIMAL_BIO_READINESS = 80.0  # Ngưỡng phần trăm đạt điều kiện kích hoạt mọc răng
    
    # Thiết lập ảnh đầu vào
    IMAGE_SIZE = (800, 600)

    @classmethod
    def setup_directories(cls):
        """Tự động tạo các thư mục lưu trữ nếu chưa tồn tại."""
        for path in [cls.PROCESSED_DIR, cls.REPORT_DIR, cls.MODEL_DIR]:
            os.makedirs(path, exist_ok=True)

DentalConfig.setup_directories()
