"""
Cấu hình chung cho ứng dụng
"""
import os

# Đường dẫn thư mục
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')

# Tạo thư mục nếu chưa có
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Định dạng ảnh hỗ trợ
SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']

# Kích thước ảnh tối đa (pixels)S
MAX_IMAGE_SIZE = (4000, 4000)