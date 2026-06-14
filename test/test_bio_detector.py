# test/test_bio_detector.py
import unittest
import os
import sys
import shutil  # Thêm thư viện xóa thư mục chuyên dụng
import numpy as np
import cv2

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from core.image_preprocessor import DentalImagePreprocessor
from core.bio_detector import JawAsymmetryAnalyzer

class TestAdvancedBioDetector(unittest.TestCase):
    def setUp(self):
        self.preprocessor = DentalImagePreprocessor(target_size=(800, 600))
        self.analyzer = JawAsymmetryAnalyzer(threshold_percentage=15.0)
        self.test_dir = "data/samples/test_batch"
        os.makedirs(self.test_dir, exist_ok=True)
        
        # Khởi tạo chuỗi tệp tin ma trận kiểm thử song song
        self.img_paths = []
        for i in range(2):
            path = os.path.join(self.test_dir, f"mock_scan_{i}.jpg")
            # Tạo ma trận ảnh màu giả lập kích thước chuẩn 600x800
            dummy_img = np.zeros((600, 800, 3), dtype=np.uint8)
            cv2.imwrite(path, dummy_img)
            self.img_paths.append(path)

    def tearDown(self):
        """Dọn dẹp triệt để thư mục kiểm thử bao gồm cả các file kết quả sinh ra từ Multiprocessing."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)  # SỬA LỖI: Xóa đệ quy toàn bộ file cứng đầu bên trong thư mục

    def test_multiprocessing_execution(self):
        """Xác thực hệ thống xử lý song song Multiprocessing thực thi trơn tru."""
        results = self.preprocessor.batch_process_parallel(self.img_paths, output_dir=self.test_dir)
        self.assertEqual(len(results), 2)
        self.assertTrue(all(results))

    def test_image_matrix_dimensions(self):
        """Xác thực OpenCV trả đúng tỷ lệ ma trận ảnh (Height, Width) ứng với (600, 800)."""
        # Sử dụng phần tử đầu tiên trong danh sách ảnh đã tạo ở setUp để kiểm tra kích thước
        resized_img = self.preprocessor.load_and_resize(self.img_paths[0])
        self.assertEqual(resized_img.shape[0], 600)  # Chiều cao (Height)
        self.assertEqual(resized_img.shape[1], 800)  # Chiều rộng (Width)

    def test_jaw_symmetry_perfect_score(self):
        """Đảm bảo cung hàm đối xứng tuyệt đối (ma trận đồng nhất) có chỉ số lệch bằng 0%."""
        mock_bone_img = np.zeros((600, 800), dtype=np.uint8)
        asymmetry_index, is_anomaly = self.analyzer.analyze_symmetry(mock_bone_img)
        self.assertEqual(asymmetry_index, 0.0)
        self.assertFalse(is_anomaly)

if __name__ == "__main__":
    unittest.main()
