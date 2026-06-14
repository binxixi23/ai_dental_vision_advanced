import os
import numpy as np
import matplotlib.pyplot as plt

def generate_clinical_dashboard():
    # 1. Khởi tạo dữ liệu giả lập trong 6 tháng (24 tuần) cho bệnh nhân 70+ tuổi
    weeks = np.arange(1, 25)
    
    # Chỉ số bảo tồn xương hàm (Jawbone Preservation Index) - Tăng ổn định nhờ can thiệp đúng cách
    jawbone_preservation = 65 + 1.2 * weeks + np.random.normal(0, 0.8, len(weeks))
    
    # Chỉ số sẵn sàng tái tạo sinh học (Biomarker Readiness Index %) - Tăng mạnh sau khi dùng thuốc
    regeneration_readiness = 15 + 3.2 * weeks + np.random.normal(0, 1.5, len(weeks))
    # Giới hạn tối đa 100%
    regeneration_readiness = np.clip(regeneration_readiness, 0, 100)

    # 2. Cấu hình giao diện biểu đồ phong cách Dark-mode chuẩn Medical UI
    plt.style.use('dark_background')
    fig, ax1 = plt.subplots(figsize=(10, 5.5), dpi=300)

    # Trục thứ nhất (Bên trái): Jawbone Preservation Index
    color = '#4EA8DE'
    ax1.set_xlabel('Timeline (Weeks Post-Treatment)', fontsize=11, labelpad=10, fontweight='bold', color='#E0E0E0')
    ax1.set_ylabel('Jawbone Preservation Index (HU)', fontsize=11, color=color, fontweight='bold')
    line1 = ax1.plot(weeks, jawbone_preservation, color=color, linewidth=2.5, marker='o', markersize=5, label='Jawbone Preservation Index')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.grid(True, linestyle='--', alpha=0.3, color='#444444')
    ax1.set_ylim(50, 100)

    # Trục thứ hai (Bên phải): Dual-axis cho Biological Regeneration Readiness
    ax2 = ax1.twinx()
    color = '#70E000'
    ax2.set_ylabel('Bio-Regeneration Readiness (%)', fontsize=11, color=color, fontweight='bold')
    line2 = ax2.plot(weeks, regeneration_readiness, color=color, linewidth=2.5, marker='s', markersize=5, label='Regeneration Readiness (%)')
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim(0, 110)

    # Vùng cảnh báo an toàn (Ngưỡng sẵn sàng đạt đỉnh an toàn từ tuần 16)
    ax2.axhspan(80, 100, xmin=16/24, xmax=1, color='#70E000', alpha=0.1, label='Optimum Regeneration Window')

    # 3. Tiêu đề và chú thích
    plt.title('THE 70-AGE MIRACLE TRACKER\n6-Month Jawbone Atrophy Mitigation & Bio-Readiness Timeline', 
              fontsize=13, fontweight='bold', pad=15, color='#FFFFFF')
    
    # Gộp chú thích từ cả 2 trục
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', frameon=True, facecolor='#222222', edgecolor='#444444')

    # Thêm watermark cấu hình bảo mật thông tin y tế
    fig.text(0.15, 0.02, 'CONFIDENTIAL // AI DENTAL VISION ADVANCED NODE #E-2026', 
             fontsize=8, color='#777777', style='italic')

    plt.tight_layout()

    # 4. Xuất file trực tiếp ra thư mục gốc theo đúng tên trong README
    output_filename = 'gum_trend_analysis.png'
    plt.savefig(output_filename, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"[ SUCCESS ] Generated local analytics chart at: {os.path.abspath(output_filename)}")

if __name__ == "__main__":
    generate_clinical_dashboard()
