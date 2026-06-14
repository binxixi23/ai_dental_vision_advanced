# main_server.py
import os
import sys
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from core.pipeline_integration import AdvancedDentalPipeline
from core.at_home_tracker import AtHomeGumTracker

app = FastAPI(
    title="🔬 AI Dental Vision Advanced - Web API Server",
    description="Máy chủ Edge-AI cục bộ xử lý ảnh nha khoa và theo dõi mọc răng tại nhà.",
    version="1.3.0"
)

pipeline = AdvancedDentalPipeline()
gum_tracker = AtHomeGumTracker()

@app.get("/")
def read_root():
    return {"status": "ONLINE", "node": "EDGE_AI_DENTAL_NODE_001", "api_version": "1.3.0"}

@app.post("/api/v1/scan/{patient_id}")
async def upload_dental_scan(patient_id: str, file: UploadFile = File(...)):
    """API Endpoint nhận ảnh quét thô từ thiết bị tại nhà, thực thi pipeline OpenCV."""
    os.makedirs("data/uploads", exist_ok=True)
    temp_file_path = f"data/uploads/{patient_id}_{file.filename}"
    
    try:
        content = await file.read()
        with open(temp_file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Không thể lưu ảnh tải lên: {e}")
        
    scan_id = pipeline.register_new_scan(patient_id, temp_file_path)
    if not scan_id:
        raise HTTPException(status_code=500, detail="Lỗi xử lý ảnh trong đường ống Edge-AI.")
        
    return {"status": "SUCCESS", "scan_id": scan_id, "patient_id": patient_id}

# 🚀 ENDPOINT MỚI TÍCH HỢP BỘ THEO DÕI TEO NGÓT NƯỚU RĂNG (GUM ATROPHY)
@app.post("/api/v1/tracker/atrophy/{patient_id}")
async def analyze_gum_atrophy(patient_id: str, file_past: UploadFile = File(...), file_current: UploadFile = File(...)):
    """API Endpoint nhận ảnh quét quá khứ và hiện tại để đo lường độ teo ngót mô nướu."""
    upload_dir = "data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    past_path = os.path.join(upload_dir, f"past_{patient_id}_{file_past.filename}")
    current_path = os.path.join(upload_dir, f"current_{patient_id}_{file_current.filename}")
    
    try:
        # Lưu file ảnh quá khứ
        content_past = await file_past.read()
        with open(past_path, "wb") as f:
            f.write(content_past)
            
        # Lưu file ảnh hiện tại
        content_current = await file_current.read()
        with open(current_path, "wb") as f:
            f.write(content_current)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi lưu trữ tệp tin ảnh đầu vào: {e}")
        
    print(f"[ WEB_SERVER ] Đang chạy giải thuật Trừ ảnh đo độ teo nướu cho bệnh nhân: {patient_id}")
    
    # Thực thi phân tích và đồng bộ lưu Cơ sở dữ liệu
    result = gum_tracker.analyze_weekly_shrinkage(patient_id, past_path, current_path)
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
        
    return JSONResponse(status_code=200, content=result)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
