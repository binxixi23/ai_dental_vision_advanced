import sqlite3
import os

class DentalDatabaseManager:
    def __init__(self, db_path="data/dental_vision.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_tables()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_tables(self):
        """Khởi tạo cấu trúc các bảng lưu trữ chuẩn dữ liệu y tế."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Bảng lưu trữ thông tin bệnh nhân (Mã hóa bất đối xứng các trường nhạy cảm bên ngoài)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    patient_id TEXT PRIMARY KEY,
                    encrypted_name TEXT NOT NULL,
                    birth_year INTEGER,
                    treatment_start_date TEXT,
                    assigned_doctor_id TEXT,
                    status TEXT DEFAULT 'Active'
                )
            ''')
            
            # 2. Bảng lưu vết lịch sử quét răng hàng ngày/tuần tại nhà
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scan_records (
                    scan_id TEXT PRIMARY KEY,
                    patient_id TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    raw_image_path TEXT,
                    processed_image_path TEXT,
                    jawbone_preservation_index REAL, -- Chỉ số HU đo từ xương hàm
                    regeneration_readiness_index REAL, -- Phần trăm sẵn sàng mọc răng
                    FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
                )
            ''')
            
            # 3. Bảng log cảnh báo an toàn chuyên sâu (Dành cho việc phát hiện răng mọc lạc chỗ)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS safety_alerts (
                    alert_id TEXT PRIMARY KEY,
                    scan_id TEXT,
                    patient_id TEXT,
                    anomaly_type TEXT, -- E.g., 'Ectopic Eruption', 'Severe Atrophy'
                    deviation_mm REAL, -- Độ lệch tính bằng milimet
                    severity_level TEXT, -- 'LOW', 'MEDIUM', 'CRITICAL'
                    is_resolved INTEGER DEFAULT 0,
                    FOREIGN KEY(scan_id) REFERENCES scan_records(scan_id),
                    FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
                )
            ''')
            conn.commit()
            print("[ SUCCESS ] Khởi tạo thành công cơ sở dữ liệu hệ thống.")

if __name__ == "__main__":
    db = DentalDatabaseManager()
