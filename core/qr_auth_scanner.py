# ai_dental_vision_advanced/core/qr_auth_scanner.py
import cv2
import time

class DentalQRAuthScanner:
    def __init__(self):
        self.detector = cv2.QRCodeDetector()

    def scan_dentist_license_key(self, camera_index=0):
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            print("[QR ERROR] Hardware interface timeout: Intraoral camera unavailable.")
            return None

        print("\n[SYSTEM] Local camera node active. Please position the Dentist QR Credential token...")
        print("--> Press 'q' on control console to interrupt scanning sequence.")

        start_time = time.time()
        timeout = 30  
        dentist_key_scanned = None

        while True:
            ret, frame = cap.read()
            if not ret: 
                break

            data, bbox, _ = self.detector.detectAndDecode(frame)
            if data:
                print("[QR SUCCESS] Clinician identity verification parsed from optic array.")
                dentist_key_scanned = data.encode('utf-8')
                break

            cv2.putText(frame, "AWAITING SECURE CLINICIAN QR TOKEN...", (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)
            cv2.imshow("Edge Node Optical Scanner Array", frame)

            if cv2.waitKey(1) & 0xFF == ord('q') or (time.time() - start_time) > timeout:
                break

        cap.release()
        cv2.destroyAllWindows()
        return dentist_key_scanned
