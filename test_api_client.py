# test_api_client.py
import requests
import os
import numpy as np
import cv2

def run_api_client_test():
    server_url = "http://127.0.0.1:8000"
    print("[ CLIENT ] Đang khởi tạo luồng truyền dữ liệu ảnh lên Server...")

    # 1. Tạo ảnh giả lập quá khứ và hiện tại để gửi test
    os.makedirs("data/samples", exist_ok=True)
    past_img_path = "data/samples/client_past.jpg"
    current_img_path = "data/samples/client_current.jpg"

    # Ảnh quá khứ nền đen hoàn toàn
    cv2.imwrite(past_path := past_img_path, np.zeros((600, 800, 3), dtype=np.uint8))
    
    # Ảnh hiện tại vẽ một khối hộp màu trắng lớn (Gây ra độ lệch >15% để ép hệ thống bắn Webhook Discord thử nghiệm)
    current_img = np.zeros((600, 800, 3), dtype=np.uint8)
    cv2.rectangle(current_img, (50, 50), (450, 450), (255, 255, 255), -1)
    cv2.imwrite(current_img_path, current_img)

    # 2. Đóng gói tệp nhị phân truyền qua giao thức HTTP Multipart Form-Data
    try:
        with open(past_img_path, "rb") as p_file, open(current_img_path, "rb") as c_file:
            files = {
                "file_past": ("past.jpg", p_file, "image/jpeg"),
                "file_current": ("current.jpg", c_file, "image/jpeg")
            }
            print(f"[ CLIENT ] Đang gửi yêu cầu POST tới: {server_url}")
            response = requests.post(server_url, files=files, timeout=10)
            
        # 3. Phân tích phản hồi từ Web Server
        if response.status_code == 200:
            print("\n" + "="*65)
            print(" ✔ [ SUCCESS ] MÁY CHỦ EDGE-AI PHẢN HỒI KẾT QUẢ THÀNH CÔNG!")
            print("="*65)
            print(response.json())
            print("="*65 + "\n")
        else:
            print(f"[ FAIL ] Máy chủ báo lỗi hệ thống: {response.status_code} | {response.text}")
            
    except Exception as e:
        print(f"[ CONNECTION_ERROR ] Không thể kết nối tới Server FastAPI (Hãy đảm bảo đã chạy main_server.py): {e}")

if __name__ == "__main__":
    run_api_client_test()
