# test/test_at_home_tracker.py
import unittest
import os
import sys
import shutil
import numpy as np
import cv2

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.at_home_tracker import AtHomeGumTracker

class TestAtHomeGumTracker(unittest.TestCase):
    def setUp(self):
        self.tracker = AtHomeGumTracker()
        self.test_dir = "data/samples/test_tracker_batch"
        os.makedirs(self.test_dir, exist_ok=True)
        self.patient_id = "PATIENT_TEST_99"
        
        # 1. Tạo ảnh quá khứ (Ảnh nền đen hoàn toàn kích thước 600x800)
        self.past_path = os.path.join(self.test_dir, "past.jpg")
        past_img = np.zeros((600, 800, 3), dtype=np.uint8)
        cv2.imwrite(self.past_path, past_img)
        
        # 2. Tạo ảnh hiện tại (Ảnh có thêm một khối hộp màu trắng đại diện cho vùng mô biến đổi)
        self.current_path = os.path.join(self.test_dir, "current.jpg")
        current_img = np.zeros((600, 800, 3), dtype=np.uint8)
        # Vẽ một hình chữ nhật trắng kích thước 200x200 pixel ở góc ảnh
        cv2.rectangle(current_img, (100, 100), (300, 300), (255, 255, 255), -1)
        cv2.imwrite(self.current_path, current_img)

    def tearDown(self):
        """Xóa sạch các tệp tin sinh ra sau khi hoàn thành kiểm thử."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
        processed_img_path = f"data/processed/atrophy_tracked_{self.patient_id}.jpg"
        if os.path.exists(processed_img_path):
            os.remove(processed_img_path)

    def test_shrinkage_calculation_logic(self):
        """Kiểm tra xem thuật toán trừ ảnh có tính toán ra tỷ lệ co ngót lớn hơn 0% không."""
        result = self.tracker.analyze_weekly_shrinkage(self.patient_id, self.past_path, self.current_path, output_dir=self.test_dir)
        
        self.assertIn("status", result)
        self.assertIn("shrinkage_index", result)
        # Vì ảnh hiện tại có vùng màu trắng sai khác, chỉ số shrinkage_index bắt buộc phải > 0
        self.assertGreater(result["shrinkage_index"], 0.0)
        
    def test_stable_images_score(self):
        """Đảm bảo nếu so sánh 2 ảnh giống hệt nhau, tỷ lệ co ngót phải bằng 0% (Trạng thái STABLE)."""
        result = self.tracker.analyze_weekly_shrinkage(self.patient_id, self.past_path, self.past_path, output_dir=self.test_dir)
        self.assertEqual(result["shrinkage_index"], 0.0)
        self.assertEqual(result["status"], "STABLE")
        self.assertEqual(result["alert_level"], "LOW")

if __name__ == "__main__":
    unittest.main()
