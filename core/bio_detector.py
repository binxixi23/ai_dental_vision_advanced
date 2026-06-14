# core/bio_detector.py
import cv2
import numpy as np
import os
import sys

# Đảm bảo hệ thống nhận diện đúng cấu trúc thư mục cha khi import chéo
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

class JawAsymmetryAnalyzer:
    def __init__(self, threshold_percentage=15.0):
        """
        threshold_percentage: Ngưỡng phần trăm lệch đối xứng cung hàm quy định cảnh báo lâm sàng.
        """
        self.threshold_percentage = threshold_percentage

    def analyze_symmetry(self, enhanced_gray_image):
        """Phân tích độ đối xứng của xương hàm bằng thuật toán lật gương ma trận."""
        if enhanced_gray_image is None or len(enhanced_gray_image.shape) != 2:
            raise ValueError("Đầu vào phải là một ma trận ảnh xám đơn kênh hợp lệ.")

        height, width = enhanced_gray_image.shape[:2]
        mid_x = width // 2

        # Trích xuất 2 nửa cung hàm trái và phải (Cắt ma trận cân bằng kích thước)
        left_half = enhanced_gray_image[:, :mid_x]
        right_half = enhanced_gray_image[:, mid_x:mid_x * 2]

        # Lật ngược ma trận nửa bên phải theo chiều ngang (Flip Horizontal)
        right_half_flipped = cv2.flip(right_half, 1)

        # Tính toán ma trận sai biệt tuyệt đối (Absolute Difference) giữa hai nửa
        diff = cv2.absdiff(left_half, right_half_flipped)
        
        # Đo lường tổng cường độ sáng pixel (Mật độ HU xương hàm giả lập)
        total_intensity = np.sum(left_half)
        if total_intensity == 0:
            return 0.0, False
            
        diff_sum = np.sum(diff)
        asymmetry_index = (diff_sum / total_intensity) * 100.0
        
        is_anomaly = asymmetry_index > self.threshold_percentage
        return round(asymmetry_index, 2), is_anomaly

if __name__ == "__main__":
    print("[ INFO ] Module phân tích cung hàm JawAsymmetryAnalyzer đã sẵn sàng.")
