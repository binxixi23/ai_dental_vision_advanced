#!/usr/bin/env python3
# dentist_cli.py
import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CORE_DIR = os.path.join(CURRENT_DIR, "core")

if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)

from dotenv import load_dotenv
from cryptography.fernet import Fernet

load_dotenv()

from core.database_manager import DentalDatabaseManager
from core.pdf_generator import DentalPDFGenerator

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class DentistCLI:
    def __init__(self):
        self.db_manager = DentalDatabaseManager()
        self.pdf_gen = DentalPDFGenerator()
        
        self.secret_key = os.getenv("DENTAL_SECRET_KEY")
        if not self.secret_key:
            print(f"{Colors.FAIL}[ ERROR ] Khong tim thay DENTAL_SECRET_KEY trong file .env!{Colors.ENDC}")
            sys.exit(1)
            
        try:
            self.cipher_suite = Fernet(self.secret_key.encode('utf-8'))
        except Exception as e:
            print(f"{Colors.FAIL}[ ERROR ] Khoa bi mat Fernet khong dung cau truc Base64: {e}{Colors.ENDC}")
            sys.exit(1)

    def decrypt_name(self, encrypted_text):
        try:
            return self.cipher_suite.decrypt(encrypted_text.encode('utf-8')).decode('utf-8')
        except Exception:
            return "[ LOI BAO MAT - SAI KHOA GIAI MA ]"

    def sanitize_id(self, raw_input_string):
        """BỘ LỌC NÂNG CAO: Tự động loại bỏ dấu ngoặc, khoảng trắng và ký tự lạ khi người dùng gõ nhầm."""
        if not raw_input_string:
            return ""
        junk_chars = ["(", ")", "[", "]", "{", "}", "'", '"', " ", "\t"]
        clean_string = raw_input_string.strip()
        for char in junk_chars:
            clean_string = clean_string.replace(char, "")
        return clean_string.upper()

    def generate_ascii_chart(self, scans):
        """CẢI TIẾN LỚN: Vẽ đồ thị ASCII 2 trục chỉ số song song (Mật độ xương hàm vs Mức độ mọc răng)."""
        if not scans:
            return "\n[ INFO ] Chua co du lieu lich su quet rang de phan tich xu huong."
            
        sorted_scans = sorted(scans, key=lambda x: x[2] if len(x) > 2 else x[0])
        chart_lines = []
        chart_lines.append(f"\n{Colors.BOLD}--- BIEU DO ASCII DUAL-AXIS THEO DOI TIEN TRINH TAI TAO RANG SINH HOC ---{Colors.ENDC}")
        chart_lines.append(f"{'Phien Quet':<10} | {'Ngay Thang':<10} | {'Mat do Xuong (█)'} | {'San Sang Moc Rang (▲)'} | {'Chiso HU / Tyle %'}")
        chart_lines.append("-" * 105)
        
        for idx, scan in enumerate(sorted_scans):
            if len(scan) >= 7:
                scan_id = scan[0]
                date_str = scan[2].split()[0] if len(scan[2].split()) > 0 else scan[2]
                bone_hu = scan[5]
                readiness = scan[6]
            else:
                scan_id = scan[0] if len(scan) > 0 else "N/A"
                date_str = scan[1].split()[0] if len(scan) > 1 and len(scan[1].split()) > 0 else "N/A"
                bone_hu = scan[2] if len(scan) > 2 else 0.0
                readiness = scan[3] if len(scan) > 3 else 0.0
            
            bone_bar_len = int(bone_hu / 10) if bone_hu > 0 else 0
            if bone_bar_len > 10: bone_bar_len = 10
            
            readiness_bar_len = int(readiness / 10) if readiness > 0 else 0
            if readiness_bar_len > 10: readiness_bar_len = 10
            
            bone_bar = f"{Colors.BLUE}" + "█" * bone_bar_len + " " * (10 - bone_bar_len) + f"{Colors.ENDC}"
            readiness_bar = f"{Colors.GREEN}" + "▲" * readiness_bar_len + " " * (10 - readiness_bar_len) + f"{Colors.ENDC}"
            
            chart_lines.append(f"Lan quet {idx+1:02d} | {date_str:<10} | [{bone_bar}]       | [{readiness_bar}]           | {bone_hu:.1f} HU / {readiness:.1f}%")
            
        chart_lines.append("-" * 105)
        chart_lines.append(f"Ghi chu truc: {Colors.BLUE}███ Mat do xuong ham (HU){Colors.ENDC} | {Colors.GREEN}▲▲▲ Ty le mam rang dat dinh an toan (>80%){Colors.ENDC}")
        return "\n".join(chart_lines)

    def menu(self):
        print(f"\n{Colors.HEADER}{Colors.BOLD}" + "="*75)
        print("    🔬 AI DENTAL VISION ADVANCED - CLINICAL CONTROL DASHBOARD v1.2")
        print("          [ AUTONOMOUS EDGE-AI NODE // SECURE HEALTHCARE INFRA ]")
        print("="*75 + f"{Colors.ENDC}")
        print(f"[{Colors.BLUE}1{Colors.ENDC}] Xem danh sach benh nhan va Giai ma dinh danh")
        print(f"[{Colors.BLUE}2{Colors.ENDC}] Xem bang canh bao rang moc lac cho nguy hiem")
        print(f"[{Colors.BLUE}3{Colors.ENDC}] Xu ly xoa/Tat canh bao khan cap (Resolve Alert)")
        print(f"[{Colors.BLUE}4{Colors.ENDC}] Tra cuu xu huong ASCII & Xuat bao cao PDF ma hoa")
        print(f"[{Colors.BLUE}5{Colors.ENDC}] Thoat he thong bao mat")
        print(f"{Colors.BOLD}" + "-"*75 + f"{Colors.ENDC}")

    def list_patients(self):
        print(f"\n{Colors.BOLD}{Colors.BLUE}--- CO SO DU LIEU BENH NHAN LAM SANG CUC BO ---{Colors.ENDC}")
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT patient_id, encrypted_name, birth_year, status FROM patients")
            rows = cursor.fetchall()
            if not rows:
                print("Khong tim thay du lieu benh nhan.")
                return
            print(f"{'Ma BN':<18} | {'Ten Benh Nhan (Sau Giai Ma)':<40} | {'Nam Sinh'}")
            print("-" * 75)
            for row in rows:
                print(f"{row[0]:<18} | {self.decrypt_name(row[1]):<40} | {row[2]}")

    def list_active_alerts(self):
        print(f"\n{Colors.BOLD}{Colors.FAIL}🚨 DANH SACH BANG CANH BAO AN TOAN SINH HOC CHUA XU LY 🚨{Colors.ENDC}")
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT a.alert_id, p.patient_id, p.encrypted_name, a.anomaly_type, a.deviation_mm, a.severity_level 
                FROM safety_alerts a JOIN patients p ON a.patient_id = p.patient_id WHERE a.is_resolved = 0
            ''')
            rows = cursor.fetchall()
            if not rows:
                print(f"{Colors.GREEN}✔ Tuyet voi! Khong co canh bao nguy hiem nao tren Node nay.{Colors.ENDC}")
                return rows
            print(f"{'Ma Canh Bao':<16} | {'Ma BN':<15} | {'Ten Benh Nhan':<25} | {'Loai Di Tat':<18} | {'Do Lech'}")
            print("-" * 90)
            for row in rows:
                decrypted_name = self.decrypt_name(row[2])
                print(f"{Colors.WARNING}{row[0]:<16}{Colors.ENDC} | {row[1]:<15} | {decrypted_name[:25]:<25} | {row[3]:<18} | {Colors.FAIL}{row[4]:<5} mm{Colors.ENDC}")
            return rows

    def resolve_alert(self):
        rows = self.list_active_alerts()
        if not rows:
            return
        raw_alert_id = input(f"\nNhap {Colors.BOLD}Ma Canh Bao{Colors.ENDC} bac si da xu ly can thiep lam sang xong: ")
        alert_id = self.sanitize_id(raw_alert_id)
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT alert_id FROM safety_alerts WHERE alert_id = ? AND is_resolved = 0", (alert_id,))
            if not cursor.fetchone():
                print(f"{Colors.FAIL}Ma canh bao '{alert_id}' khong ton tai hoac da duoc tat truoc do.{Colors.ENDC}")
                return
            cursor.execute("UPDATE safety_alerts SET is_resolved = 1 WHERE alert_id = ?", (alert_id,))
            conn.commit()
            print(f"{Colors.GREEN}✔ XAC NHAN SUA DOI THANH CONG: Canh bao {alert_id} da duoc an khoi bang theo doi.{Colors.ENDC}")

    def inspect_and_export_pdf(self):
        raw_patient_id = input("\nNhap Ma Benh Nhan (Patient ID) can tra cuu: ")
        patient_id = self.sanitize_id(raw_patient_id)
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT patient_id, encrypted_name, birth_year, assigned_doctor_id FROM patients WHERE patient_id = ?", (patient_id,))
            p_row = cursor.fetchone()
            if not p_row:
                print(f"{Colors.FAIL}Khong ton tai benh nhan: '{patient_id}'{Colors.ENDC}")
                return
                
            patient_info = {"id": p_row[0], "name": self.decrypt_name(p_row[1]), "birth_year": p_row[2], "doctor": p_row[3]}
            
            cursor.execute("SELECT scan_id, timestamp, jawbone_preservation_index, regeneration_readiness_index FROM scan_records WHERE patient_id = ?", (patient_id,))
            scans = cursor.fetchall()
            
            cursor.execute("SELECT alert_id, anomaly_type, deviation_mm, severity_level FROM safety_alerts WHERE patient_id = ? AND is_resolved = 0", (patient_id,))
            alerts = cursor.fetchall()

                # In biểu đồ song hành 2 trục ASCII ra màn hình Terminal
        print(self.generate_ascii_chart(scans))
        
        pdf_password = str(patient_info["birth_year"])
        pdf_output_path = f"data/reports/Protected_Report_{patient_id}.pdf"
        
        print(f"\n[ SECURITY ] Tien hanh dong goi va dat mat khau bao mat cho tep y khoa...")
        success = self.pdf_gen.generate_patient_report(patient_info, scans, alerts, pdf_output_path, password=pdf_password)
        if success:
            print(f"{Colors.GREEN}✔ XUAT FILE PDF AN TOAN THANH CONG!{Colors.ENDC}")
            print(f"📍 Vi tri luu tru: {Colors.BOLD}{os.path.abspath(pdf_output_path)}{Colors.ENDC}")
            print(f"🔒 Mat khau mo file PDF (Nam sinh): {Colors.WARNING}{pdf_password}{Colors.ENDC}")

    def run(self):
        """CĂN CHỈNH CHUẨN: Luồng điều khiển Menu chính của Nha sĩ."""
        while True:
            self.menu()
            choice = input("Lua chon bang dieu khien (1-5): ").strip()
            if choice == '1':
                self.list_patients()
            elif choice == '2':
                self.list_active_alerts()
            elif choice == '3':
                self.resolve_alert()
            elif choice == '4':
                self.inspect_and_export_pdf()
            elif choice == '5':
                print("[ SAFE EXIT ] Da ngat ket noi khoa bao mat cuc bo an toan.")
                break
            else:
                print(f"{Colors.FAIL}Lua chon sai muc, moi nhap lai tu 1 den 5.{Colors.ENDC}")

if __name__ == "__main__":
    cli = DentistCLI()
    cli.run()

