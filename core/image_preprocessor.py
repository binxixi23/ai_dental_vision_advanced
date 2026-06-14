# core/image_preprocessor.py
import cv2
import numpy as np
import os
import sys
from multiprocessing import Pool, cpu_count

# Đảm bảo hệ thống nhận diện đúng cấu trúc thư mục cha khi import chéo
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

class DentalImagePreprocessor:
    def __init__(self, target_size=(800, 600)):
        """
        target_size: (Width, Height) cấu hình đầu ra -> Định dạng ma trận OpenCV: (600, 800)
        """
        self.target_size = target_size

    def load_and_resize(self, image_path):
        """Tải dữ liệu và ép kích thước ảnh về độ phân giải chuẩn y khoa cục bộ."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Khong tim thay file anh tai: {image_path}")
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Tep tin khong phai anh hop le: {image_path}")
        return cv2.resize(image, self.target_size, interpolation=cv2.INTER_AREA)

    def enhance_xray_density(self, gray_image):
        """Khử nhiễu muối tiêu bằng Non-Local Means phối hợp cân bằng tương phản xương hàm CLAHE."""
        # Giải thuật lọc nhiễu y khoa DICOM cao cấp fastNlMeansDenoising
        denoised = cv2.fastNlMeansDenoising(gray_image, None, h=10, templateWindowSize=7, searchWindowSize=21)
        
        # Khởi tạo bộ cân bằng biểu đồ độ tương phản cục bộ thích ứng
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        return clahe.apply(denoised)

    def isolate_gingival_boundary(self, color_image):
        """Trích xuất tự động ranh giới nướu răng trong dải không gian màu HSV mẫu."""
        smoothed = cv2.bilateralFilter(color_image, d=9, sigmaColor=75, sigmaSpace=75)
        hsv = cv2.cvtColor(smoothed, cv2.COLOR_BGR2HSV)
        
        # Cấu hình dải màu HSV chuẩn y khoa nhận diện sắc tố nướu người khỏe mạnh
        lower_pink = np.array([0, 40, 40])
        upper_pink = np.array([20, 255, 255])
        lower_red = np.array([160, 40, 40])
        upper_red = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_pink, upper_pink)
        mask2 = cv2.inRange(hsv, lower_red, upper_red)
        gum_mask = cv2.bitwise_or(mask1, mask2)
        
        # Bộ lọc hình thái học dọn nhiễu điểm ảnh cô lập ngoài cấu trúc răng
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        gum_mask = cv2.morphologyEx(gum_mask, cv2.MORPH_CLOSE, kernel)
        gum_mask = cv2.morphologyEx(gum_mask, cv2.MORPH_OPEN, kernel)
        return gum_mask

    def _worker_process(self, task_args):
        """Xử lý đơn mục tiêu phân phối độc lập trên một nhân CPU biệt lập."""
        image_path, output_dir = task_args
        try:
            img = self.load_and_resize(image_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            enhanced_bone = self.enhance_xray_density(gray)
            gum_mask = self.isolate_gingival_boundary(img)
            
            base_name = os.path.basename(image_path)
            cv2.imwrite(os.path.join(output_dir, f"enhanced_{base_name}"), enhanced_bone)
            cv2.imwrite(os.path.join(output_dir, f"gum_mask_{base_name}"), gum_mask)
            return True
        except Exception as e:
            print(f"[ WORKER_ERROR ] {e}")
            return False

    def batch_process_parallel(self, image_paths, output_dir="data/processed/"):
        """TỐI ƯU MULTIPROCESSING: Phân tách luồng xử lý ảnh song song trên đa lõi CPU."""
        os.makedirs(output_dir, exist_ok=True)
        tasks = [(path, output_dir) for path in image_paths]
        
        num_workers = min(cpu_count(), len(image_paths)) if cpu_count() > 0 else 1
        print(f"[ PARALLEL ] Dang kich hoat {num_workers} loi CPU song song xu ly anh y khoa...")
        
        with Pool(processes=num_workers) as pool:
            results = pool.map(self._worker_process, tasks)
        return results

if __name__ == "__main__":
    print("[ INFO ] Module OpenCV xử lý ảnh song song khởi tạo thành công.")
