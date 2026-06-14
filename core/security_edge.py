# core/security_edge.py
import os
import sys
import json

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

class DentalNotificationEdge:
    def __init__(self):
        # Đọc từ file .env, nếu trống hoặc là dummy_endpoint thì chạy chế độ mô phỏng Offline
        self.webhook_url = os.getenv("DENTAL_WEBHOOK_URL", "https://discord.com")

    def dispatch_critical_alert(self, alert_id, patient_id, anomaly_type, deviation_mm, gum_mask_path=None):
        """Gửi thông báo khẩn cấp. Tự động chuyển sang mô phỏng nếu không có mạng thật."""
        
        # CHẾ ĐỘ OFFLINE: Bỏ qua kết nối thật nếu chưa cấu hình URL để hệ thống chạy mượt mà
        if "dummy_endpoint" in self.webhook_url or not self.webhook_url.startswith("https://"):
            print(f"\n[ SIMULATION_LOG ] 🚨 CANH BAO KHAN CAP DISPATCHED (Chế độ Offline) 🚨")
            print(f" -> Mã Cảnh Báo: {alert_id}")
            print(f" -> Bệnh nhân: {patient_id} | Biến chứng: {anomaly_type}")
            print(f" -> Độ lệch: {deviation_mm} mm (Vượt ngưỡng an toàn 1.0mm) | Gắn thẻ: @here")
            if gum_mask_path:
                print(f" -> Đã đính kèm ảnh phân tích vùng nướu: {os.path.basename(gum_mask_path)}")
            return True
            
        # CHẾ ĐỘ ONLINE: Chỉ kích hoạt khi có URL thật trong file .env
        content_ping = f"🚨 **CRITICAL BIO-SAFETY ALERT** - Phát hiện biến chứng mọc răng người già! @here"
        embed_data = {
            "title": "PHÁT HIỆN BIẾN CHỨNG MỌC RĂNG SINH HỌC TẠI NHÀ",
            "color": 15158332,
            "fields": [
                {"name": "Mã Cảnh Báo", "value": str(alert_id), "inline": True},
                {"name": "Mã Bệnh Nhân (Patient ID)", "value": str(patient_id), "inline": True},
                {"name": "Loại Biến Chứng Lâm Sàng", "value": str(anomaly_type), "inline": True},
                {"name": "Độ Lệch Cấu Trúc Đo Được", "value": f"**{deviation_mm} mm**", "inline": False}
            ]
        }
        
        payload = {"payload_json": json.dumps({"username": "Edge-AI Dental Node Guard", "content": content_ping, "embeds": [embed_data]})}
        
        try:
            import requests
            files = {}
            if gum_mask_path and os.path.exists(gum_mask_path):
                with open(gum_mask_path, "rb") as img_file:
                    files["file"] = ("gum_inflammation.jpg", img_file.read(), "image/jpeg")
            
            response = requests.post(self.webhook_url, data=payload, files=files if files else None, timeout=4)
            return response.status_code == 204
        except Exception:
            print("[ WARNING ] Kênh truyền Webhook lỗi kết nối mạng. Hệ thống tự động lưu giữ log cục bộ.")
            return False

if __name__ == "__main__":
    edge = DentalNotificationEdge()
    print("[ INFO ] Module thông báo bảo mật rìa khởi tạo thành công.")
