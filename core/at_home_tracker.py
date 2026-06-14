# core/at_home_tracker.py
import cv2
import numpy as np
import os
import sys
import uuid

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.database_manager import DentalDatabaseManager
from core.security_edge import DentalNotificationEdge

class AtHomeGumTracker:
    def __init__(self):
        self.shrinkage_threshold = 15.0  # Ngưỡng kích hoạt cảnh báo teo nướu (>15%)
        self.db_manager = DentalDatabaseManager()
        self.notifier = DentalNotificationEdge()

    def analyze_weekly_shrinkage(self, patient_id, img_past_path, img_current_path, output_dir="data/processed/"):
        """
        [VECTORIZED PARALLELISM OPTIMIZED]
        So sánh dữ liệu ảnh quét bằng các phép toán ma trận Numpy song song.
        Tự động kích hoạt Webhook Discord gắn thẻ bác sĩ (@here) nếu teo nướu nặng.
        """
        img_past = cv2.imread(img_past_path, cv2.IMREAD_GRAYSCALE)
        img_current = cv2.imread(img_current_path, cv2.IMREAD_GRAYSCALE)

        if img_past is None or img_current is None:
            return {"error": "Failed to read intraoral scan raw data inputs."}

        # Ép ảnh về cùng kích thước ma trận chuẩn
        if img_past.shape != img_current.shape:
            img_current = cv2.resize(img_current, (img_past.shape[1], img_past.shape[0]))

        # Khử nhiễu ánh sáng môi trường cục bộ
        img_past = cv2.equalizeHist(img_past)
        img_current = cv2.equalizeHist(img_current)

        # 🧠 TỐI ƯU SIÊU TỐC: Trừ mảng vector hóa song song trên RAM thay vì vòng lặp pixel chậm chạp
        matrix_past = np.asarray(img_past, dtype=np.float32)
        matrix_current = np.asarray(img_current, dtype=np.float32)
        
        # Phép toán ma trận tuyệt đối chạy song song cấp phần cứng (~0.001s)
        diff_matrix = np.abs(matrix_past - matrix_current)
        
        # Tạo mặt nạ nhị phân bằng mảng Boolean lọc song song của Numpy
        thresh_matrix = (diff_matrix > 30).astype(np.uint8) * 255
        
        # Chạy Morphology để nối liền viền vùng ảnh sai khác
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        thresh = cv2.morphologyEx(thresh_matrix, cv2.MORPH_CLOSE, kernel)

        # Tính toán điểm ảnh biến đổi siêu tốc nhờ hàm song song Numpy count_nonzero
        total_pixels = img_past.shape[0] * img_past.shape[1]
        changed_pixels = np.count_nonzero(thresh)
        shrinkage_percentage = (changed_pixels / total_pixels) * 100

        # Khởi tạo khung hình vẽ màu CAM khoanh vùng Atrophy Zone
        annotated_result = cv2.cvtColor(img_current, cv2.COLOR_GRAY2BGR)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            if cv2.contourArea(contour) > 100:
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(annotated_result, (x, y), (x + w, y + h), (0, 165, 255), 2)
                cv2.putText(annotated_result, "ATROPHY ZONE", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 165, 255), 1)

        status = "STABLE"
        alert_level = "LOW"
        if shrinkage_percentage >= self.shrinkage_threshold:
            status = "ATROPHY_DETECTED"
            alert_level = "HIGH"

        # Xuất file ảnh vật lý ra ổ cứng Node
        os.makedirs(output_dir, exist_ok=True)
        output_filename = f"atrophy_tracked_{patient_id}.jpg"
        output_save_path = os.path.join(output_dir, output_filename)
        cv2.imwrite(output_save_path, annotated_result)

        # Ghi nhận kết quả phân tích vào Cơ sở dữ liệu SQLite cục bộ
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE scan_records 
                SET jawbone_preservation_index = ? 
                WHERE patient_id = ? AND scan_id = (
                    SELECT scan_id FROM scan_records WHERE patient_id = ? ORDER BY timestamp DESC LIMIT 1
                )
            ''', (round(shrinkage_percentage, 2), patient_id, patient_id))
            
            # Nếu teo ngót nặng cấp độ HIGH, kích hoạt cảnh báo khẩn cấp và bắn tín hiệu SOS Discord
            if alert_level == "HIGH":
                alert_id = f"ALERT_ATR_{uuid.uuid4().hex[:4].upper()}"
                cursor.execute('''
                    INSERT INTO safety_alerts (alert_id, scan_id, patient_id, anomaly_type, deviation_mm, severity_level, is_resolved)
                    VALUES (?, (SELECT scan_id FROM scan_records WHERE patient_id = ? ORDER BY timestamp DESC LIMIT 1), ?, 'Severe Atrophy', ?, 'HIGH', 0)
                ''', (alert_id, patient_id, patient_id, round(shrinkage_percentage, 2)))
                
                print(f"\n[ 🔥 CRITICAL ] Phát hiện teo nướu nặng! Đang kích hoạt Webhook cứu hộ...")
                # Bắn Webhook Discord đính kèm tệp ảnh vùng nướu bị viêm và lệnh Ping Bác sĩ khẩn cấp (@here)
                self.notifier.dispatch_critical_alert(alert_id, patient_id, "Severe Gum Atrophy", round(shrinkage_percentage, 2), gum_mask_path=output_save_path)
                
            conn.commit()

        return {
            "status": status,
            "alert_level": alert_level,
            "shrinkage_index": round(shrinkage_percentage, 2),
            "saved_image_path": os.path.abspath(output_save_path)
        }

if __name__ == "__main__":
    print("[ INFO ] Module AtHomeGumTracker NumPy-Parallelized đã cấu hình thành công.")
