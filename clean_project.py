# clean_project.py
import os
import shutil

def purge_junk_files():
    print("="*65)
    print("      🔬 AI DENTAL VISION ADVANCED - PROJECT CLEANER SUITE")
    print("="*65)
    
    # 1. Danh sách các thư mục chứa file tạm/file test sinh ra trong quá trình chạy
    dirs_to_clean = ["data/uploads", "data/samples/test_batch", "data/samples/test_tracker_batch"]
    
    # 2. Xóa các file tạm thời đuôi .tmp hoặc ảnh thử nghiệm client trong data/processed/
    files_to_delete = [
        "data/samples/client_past.jpg",
        "data/samples/client_current.jpg"
    ]
    
    # Tiến hành xóa thư mục rác
    for folder in dirs_to_clean:
        if os.path.exists(folder):
            try:
                shutil.rmtree(folder)
                print(f"[ CLEANED ] Đã dọn dẹp và xóa thư mục rác: {folder}")
            except Exception as e:
                print(f"[ ERROR ] Không thể xóa thư mục {folder}: {e}")
                
    # Tiến hành xóa file rác lẻ
    for file_path in files_to_delete:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"[ DELETED ] Đã xóa file thử nghiệm dư thừa: {file_path}")
            
    # Quét dọn các file .tmp cứng đầu trong thư mục báo cáo
    report_dir = "data/reports"
    if os.path.exists(report_dir):
        for filename in os.listdir(report_dir):
            if filename.endswith(".tmp"):
                os.remove(os.path.join(report_dir, filename))
                print(f"[ DELETED ] Đã dọn sạch file tạm của PDF: {filename}")
                
    print("="*65)
    print(" ✔ [ SUCCESS ] Thư mục dự án đã được quét sạch sẽ và chuẩn hóa!")
    print("="*65)

if __name__ == "__main__":
    purge_junk_files()
