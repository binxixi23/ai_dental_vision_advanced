# generate_mock_scans.py
import sqlite3
import os
import sys
import uuid
from datetime import datetime, timedelta

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from core.database_manager import DentalDatabaseManager

def generate_24_weeks_data():
    db_manager = DentalDatabaseManager()
    patient_id = "PATIENT_70_001"
    
    print(f"\n[ MOCK_GEN ] Dang khoi tao chuoi du lieu quet rang 24 tuan cho: {patient_id}")
    
    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        
        # Xóa dữ liệu quét cũ của bệnh nhân này để làm sạch đồ thị
        cursor.execute("DELETE FROM scan_records WHERE patient_id = ?", (patient_id,))
        
        start_date = datetime.now() - timedelta(weeks=24)
        
        for week in range(1, 25):
            scan_id = f"SCAN_W{week:02d}_{uuid.uuid4().hex[:4].upper()}"
            timestamp = (start_date + timedelta(weeks=week)).strftime("%Y-%m-%d %H:%M:%S")
            
            # Chỉ số bảo tồn xương hàm (Tăng dần ổn định từ 60 HU -> ~90 HU)
            jawbone_index = round(60.0 + (week * 1.25) + (week % 2 * 0.5), 2)
            
            # Chỉ số sẵn sàng mọc răng (Tăng mạnh từ 15% -> Đạt đỉnh trên 90% ở các tuần cuối)
            regeneration_index = round(15.0 + (week * 3.3) if week < 20 else 85.0 + (week * 0.4), 2)
            if regeneration_index > 100.0:
                regeneration_index = 100.0
                
            raw_path = f"data/samples/raw_w{week}.jpg"
            processed_path = f"data/processed/enhanced_w{week}.jpg"
            
            cursor.execute('''
                INSERT INTO scan_records (scan_id, patient_id, timestamp, raw_image_path, processed_image_path, jawbone_preservation_index, regeneration_readiness_index)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (scan_id, patient_id, timestamp, raw_path, processed_path, jawbone_index, regeneration_index))
            
        conn.commit()
    print(f"[ SUCCESS ] Da chen thanh cong 24 ban ghi quet rang post-treatment vao DB.")

if __name__ == "__main__":
    generate_24_weeks_data()
