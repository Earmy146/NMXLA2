"""
Bộ lọc ảnh - Chỉ các hiệu ứng quan trọng và hữu dụng
"""
import cv2
import numpy as np


class ImageFilters:
    """Class chứa các bộ lọc ảnh quan trọng"""
    
    # ===== BỘ LỌC CƠ BẢN =====
    
    @staticmethod
    def apply_grayscale(image, **kwargs):
        """Chuyển sang ảnh xám"""
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    @staticmethod
    def apply_blur(image, kernel_size=15, **kwargs):
        """Làm mờ ảnh với Gaussian Blur"""
        kernel_size = int(max(1, kernel_size))
        if kernel_size % 2 == 0:
            kernel_size += 1
        return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)
    
    @staticmethod
    def apply_sharpen(image, intensity=1.0, **kwargs):
        """Làm sắc nét ảnh"""
        kernel = np.array([[-1, -1, -1],
                          [-1, 8 + intensity, -1],
                          [-1, -1, -1]])
        return cv2.filter2D(image, -1, kernel)
    
    @staticmethod
    def apply_invert(image, **kwargs):
        """Đảo màu ảnh"""
        return cv2.bitwise_not(image)
    
    # ===== ĐIỀU CHỈNH MÀU SẮC & ÁNH SÁNG =====
    
    @staticmethod
    def apply_brightness(image, brightness=0, **kwargs):
        """Điều chỉnh độ sáng (-100 đến 100)"""
        brightness = int(brightness)
        if brightness == 0:
            return image
        
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        if brightness > 0:
            v = cv2.add(v, brightness)
        else:
            v = cv2.subtract(v, abs(brightness))
        
        hsv = cv2.merge([h, s, v])
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    @staticmethod
    def apply_contrast(image, contrast=1.0, **kwargs):
        """Điều chỉnh độ tương phản (0.5 - 3.0)"""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.convertScaleAbs(l, alpha=contrast, beta=0)
        lab = cv2.merge([l, a, b])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    
    @staticmethod
    def apply_saturation(image, saturation=1.0, **kwargs):
        """Điều chỉnh độ bão hòa màu (0.0 - 2.0)"""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = hsv[:, :, 1] * saturation
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    # ===== HIỆU ỨNG NGHỆ THUẬT =====
    
    @staticmethod
    def apply_cartoonize(image, bilateral_d=9, edge_block_size=9, **kwargs):
        """Hiệu ứng hoạt hình"""
        bilateral_d = int(max(1, bilateral_d))
        edge_block_size = int(max(3, edge_block_size))
        
        if edge_block_size % 2 == 0:
            edge_block_size += 1
            
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                      cv2.THRESH_BINARY, edge_block_size, 9)
        color = cv2.bilateralFilter(image, bilateral_d, 300, 300)
        return cv2.bitwise_and(color, color, mask=edges)
    
    @staticmethod
    def apply_pixelate(image, scale=10, **kwargs):
        """Hiệu ứng pixel hóa"""
        scale = max(2, int(scale))
        h, w = image.shape[:2]
        small = cv2.resize(image, (w // scale, h // scale), interpolation=cv2.INTER_LINEAR)
        return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    
    @staticmethod
    def apply_sepia(image, **kwargs):
        """Hiệu ứng Sepia (màu nâu cổ điển)"""
        kernel = np.array([[0.272, 0.534, 0.131],
                          [0.349, 0.686, 0.168],
                          [0.393, 0.769, 0.189]])
        sepia = cv2.transform(image, kernel)
        return np.clip(sepia, 0, 255).astype(np.uint8)
    
    @staticmethod
    def apply_vintage(image, **kwargs):
        """Hiệu ứng cổ điển"""
        return cv2.applyColorMap(image, cv2.COLORMAP_PINK)
    
    @staticmethod
    def apply_warm(image, **kwargs):
        """Hiệu ứng ấm (tăng tông màu vàng/cam)"""
        warm = image.copy().astype(np.float32)
        warm[:, :, 0] = warm[:, :, 0] * 0.9  # Giảm Blue
        warm[:, :, 1] = warm[:, :, 1] * 1.0  # Giữ Green
        warm[:, :, 2] = warm[:, :, 2] * 1.1  # Tăng Red
        return np.clip(warm, 0, 255).astype(np.uint8)
    
    @staticmethod
    def apply_cool(image, **kwargs):
        """Hiệu ứng lạnh (tăng tông màu xanh)"""
        cool = image.copy().astype(np.float32)
        cool[:, :, 0] = cool[:, :, 0] * 1.1  # Tăng Blue
        cool[:, :, 1] = cool[:, :, 1] * 1.0  # Giữ Green
        cool[:, :, 2] = cool[:, :, 2] * 0.9  # Giảm Red
        return np.clip(cool, 0, 255).astype(np.uint8)
    
    @staticmethod
    def apply_dramatic(image, contrast=1.5, **kwargs):
        """Hiệu ứng kịch tính (tăng contrast mạnh)"""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.convertScaleAbs(l, alpha=contrast, beta=0)
        lab = cv2.merge([l, a, b])
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        # Tăng saturation nhẹ
        hsv = cv2.cvtColor(result, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = hsv[:, :, 1] * 1.2
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    @classmethod
    def get_all_filters(cls):
        """Trả về danh sách tất cả bộ lọc với thông tin tham số"""
        return {
            # CƠ BẢN
            'Grayscale': {
                'func': cls.apply_grayscale,
                'params': {},
                'category': 'Cơ bản'
            },
            'Blur': {
                'func': cls.apply_blur,
                'params': {
                    'kernel_size': {'min': 1, 'max': 50, 'default': 15, 'label': 'Độ mờ'}
                },
                'category': 'Cơ bản'
            },
            'Sharpen': {
                'func': cls.apply_sharpen,
                'params': {
                    'intensity': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'label': 'Cường độ', 'step': 0.1}
                },
                'category': 'Cơ bản'
            },
            'Invert': {
                'func': cls.apply_invert,
                'params': {},
                'category': 'Cơ bản'
            },
            
            # ĐIỀU CHỈNH
            'Brightness': {
                'func': cls.apply_brightness,
                'params': {
                    'brightness': {'min': -100, 'max': 100, 'default': 0, 'label': 'Độ sáng'}
                },
                'category': 'Điều chỉnh'
            },
            'Contrast': {
                'func': cls.apply_contrast,
                'params': {
                    'contrast': {'min': 0.5, 'max': 3.0, 'default': 1.0, 'label': 'Độ tương phản', 'step': 0.1}
                },
                'category': 'Điều chỉnh'
            },
            'Saturation': {
                'func': cls.apply_saturation,
                'params': {
                    'saturation': {'min': 0.0, 'max': 2.0, 'default': 1.0, 'label': 'Độ bão hòa', 'step': 0.1}
                },
                'category': 'Điều chỉnh'
            },
            
            # HIỆU ỨNG
            'Cartoonize': {
                'func': cls.apply_cartoonize,
                'params': {
                    'bilateral_d': {'min': 1, 'max': 20, 'default': 9, 'label': 'Độ mịn màu'},
                    'edge_block_size': {'min': 3, 'max': 15, 'default': 9, 'label': 'Độ chi tiết'}
                },
                'category': 'Hiệu ứng'
            },
            'Pixelate': {
                'func': cls.apply_pixelate,
                'params': {
                    'scale': {'min': 2, 'max': 50, 'default': 10, 'label': 'Kích thước pixel'}
                },
                'category': 'Hiệu ứng'
            },
            'Sepia': {
                'func': cls.apply_sepia,
                'params': {},
                'category': 'Hiệu ứng'
            },
            'Vintage': {
                'func': cls.apply_vintage,
                'params': {},
                'category': 'Hiệu ứng'
            },
            'Warm Tone': {
                'func': cls.apply_warm,
                'params': {},
                'category': 'Hiệu ứng'
            },
            'Cool Tone': {
                'func': cls.apply_cool,
                'params': {},
                'category': 'Hiệu ứng'
            },
            'Dramatic': {
                'func': cls.apply_dramatic,
                'params': {
                    'contrast': {'min': 1.0, 'max': 3.0, 'default': 1.5, 'label': 'Độ mạnh', 'step': 0.1}
                },
                'category': 'Hiệu ứng'
            }
        }