# ai_dental_vision_advanced/core/trend_analyzer.py
import json
import os
import matplotlib.pyplot as plt
from core.security_edge import LocalEdgeSecurity

class DentalTrendAnalyzer:
    def __init__(self):
        self.security = LocalEdgeSecurity()
        self.secure_json_path = "data/processed/dental_history.enc"
        self.output_graph_path = "data/processed/gum_trend_analysis.png"

    def generate_trend_chart(self):
        if not os.path.exists(self.secure_json_path): 
            return False
        try:
            p_key = self.security.read_key_file(self.security.patient_key_file)
            d_key = self.security.read_key_file(self.security.dentist_key_file)
            encrypted_data = open(self.secure_json_path, "rb").read()
            decrypted_data = self.security.decrypt_with_multi_key(encrypted_data, p_key, d_key)
            data = json.loads(decrypted_data.decode('utf-8'))
        except Exception: 
            return False

        dates, shrinkages, scores = [], [], []
        for record in data["tracking_history"]:
            dates.append(record["check_date"].split(" ")[0])
            shrinkages.append(record["gum_shrinkage_index_percentage"])
            scores.append(record["bio_regeneration_readiness_score"])

        fig, ax1 = plt.subplots(figsize=(10, 5))
        
        color = 'tab:orange'
        ax1.set_xlabel('Timeline Interval Records', fontsize=10, fontweight='bold')
        ax1.set_ylabel('Gum Atrophy Surface Metric (%)', color=color, fontsize=10, fontweight='bold')
        ax1.plot(dates, shrinkages, color=color, marker='o', linewidth=2, label='Atrophy Index')
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.grid(True, linestyle=':', alpha=0.6)

        ax2 = ax1.twinx()
        color = 'tab:green'
        ax2.set_ylabel('TRG035 Reactivation Readiness Score', color=color, fontsize=10, fontweight='bold')
        ax2.plot(dates, scores, color=color, marker='s', linestyle='--', linewidth=2, label='Regen Readiness')
        ax2.tick_params(axis='y', labelcolor=color)

        plt.title('LOCAL EDGE DENTAL DIAGNOSTIC ANALYTICS\n(Alveolar Structure Dynamic Trend Optimization)', fontsize=12, fontweight='bold')
        fig.tight_layout()
        plt.savefig(self.output_graph_path, dpi=200)
        plt.close()
        return True
