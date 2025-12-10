"""
Image Transformation Module
===========================
Xử lý các phép biến đổi hình học: xoay, lật, đảo chiều ảnh
"""
import cv2
import numpy as np


class ImageTransform:
    """Class xử lý biến đổi hình học ảnh"""
    
    @staticmethod
    def rotate(image, angle=0):
        """
        Xoay ảnh theo góc chỉ định
        
        Args:
            image: Ảnh đầu vào
            angle: Góc xoay (0-360 độ)
            
        Returns:
            Ảnh đã xoay
        """
        angle = int(angle) % 360
        if angle == 0:
            return image
        
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        
        # Ma trận xoay
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Tính kích thước mới để chứa toàn bộ ảnh
        cos = np.abs(rotation_matrix[0, 0])
        sin = np.abs(rotation_matrix[0, 1])
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        
        # Điều chỉnh ma trận để giữ ảnh ở giữa
        rotation_matrix[0, 2] += (new_w / 2) - center[0]
        rotation_matrix[1, 2] += (new_h / 2) - center[1]
        
        # Xoay ảnh
        rotated = cv2.warpAffine(
            image, 
            rotation_matrix, 
            (new_w, new_h),
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(255, 255, 255)
        )
        
        return rotated
    
    @staticmethod
    def rotate_90_clockwise(image):
        """Xoay ảnh 90 độ theo chiều kim đồng hồ"""
        return cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
    
    @staticmethod
    def rotate_90_counterclockwise(image):
        """Xoay ảnh 90 độ ngược chiều kim đồng hồ"""
        return cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)
    
    @staticmethod
    def rotate_180(image):
        """Xoay ảnh 180 độ"""
        return cv2.rotate(image, cv2.ROTATE_180)
    
    @staticmethod
    def flip_horizontal(image):
        """
        Lật ảnh theo chiều ngang (trái <-> phải)
        
        Args:
            image: Ảnh đầu vào
            
        Returns:
            Ảnh đã lật ngang
        """
        return cv2.flip(image, 1)
    
    @staticmethod
    def flip_vertical(image):
        """
        Lật ảnh theo chiều dọc (trên <-> dưới)
        
        Args:
            image: Ảnh đầu vào
            
        Returns:
            Ảnh đã lật dọc
        """
        return cv2.flip(image, 0)
    
    @staticmethod
    def flip_both(image):
        """
        Lật ảnh theo cả 2 chiều (ngang + dọc)
        
        Args:
            image: Ảnh đầu vào
            
        Returns:
            Ảnh đã lật cả 2 chiều
        """
        return cv2.flip(image, -1)
    
    @staticmethod
    def crop(image, x, y, width, height):
        """
        Cắt ảnh theo vùng chỉ định
        
        Args:
            image: Ảnh đầu vào
            x, y: Tọa độ góc trên trái
            width, height: Chiều rộng và cao vùng cắt
            
        Returns:
            Ảnh đã cắt
        """
        h, w = image.shape[:2]
        
        # Validate coordinates
        x = max(0, min(x, w))
        y = max(0, min(y, h))
        width = max(1, min(width, w - x))
        height = max(1, min(height, h - y))
        
        return image[y:y+height, x:x+width]
    
    @staticmethod
    def resize(image, width=None, height=None, maintain_aspect=True):
        """
        Thay đổi kích thước ảnh
        
        Args:
            image: Ảnh đầu vào
            width: Chiều rộng mới (None = giữ nguyên)
            height: Chiều cao mới (None = giữ nguyên)
            maintain_aspect: Giữ tỷ lệ khung hình
            
        Returns:
            Ảnh đã resize
        """
        h, w = image.shape[:2]
        
        if width is None and height is None:
            return image
        
        if maintain_aspect:
            if width is not None and height is None:
                # Tính height dựa trên width
                ratio = width / w
                height = int(h * ratio)
            elif height is not None and width is None:
                # Tính width dựa trên height
                ratio = height / h
                width = int(w * ratio)
            else:
                # Chọn ratio nhỏ nhất để fit cả width và height
                ratio = min(width / w, height / h)
                width = int(w * ratio)
                height = int(h * ratio)
        else:
            if width is None:
                width = w
            if height is None:
                height = h
        
        return cv2.resize(image, (width, height), interpolation=cv2.INTER_LANCZOS4)
    
    @staticmethod
    def resize_by_percentage(image, scale_percent):
        """
        Thay đổi kích thước theo phần trăm
        
        Args:
            image: Ảnh đầu vào
            scale_percent: Tỷ lệ % (ví dụ: 50 = 50%, 200 = 200%)
            
        Returns:
            Ảnh đã resize
        """
        if scale_percent <= 0:
            scale_percent = 100
        
        h, w = image.shape[:2]
        new_width = int(w * scale_percent / 100)
        new_height = int(h * scale_percent / 100)
        
        return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
    
    @staticmethod
    def transpose(image):
        """
        Chuyển vị ảnh (hoán đổi chiều rộng và chiều cao)
        
        Args:
            image: Ảnh đầu vào
            
        Returns:
            Ảnh đã chuyển vị
        """
        return cv2.transpose(image)
    
    @staticmethod
    def get_all_transforms():
        """
        Trả về danh sách tất cả phép biến đổi
        
        Returns:
            dict: Dictionary với key là tên, value là dict chứa hàm và mô tả
        """
        return {
            'Rotate Custom': {
                'func': ImageTransform.rotate,
                'params': {
                    'angle': {'min': 0, 'max': 360, 'default': 0, 'label': 'Góc xoay (độ)'}
                },
                'description': 'Xoay ảnh theo góc tùy chỉnh'
            },
            'Rotate 90° CW': {
                'func': ImageTransform.rotate_90_clockwise,
                'params': {},
                'description': 'Xoay 90° theo chiều kim đồng hồ'
            },
            'Rotate 90° CCW': {
                'func': ImageTransform.rotate_90_counterclockwise,
                'params': {},
                'description': 'Xoay 90° ngược chiều kim đồng hồ'
            },
            'Rotate 180°': {
                'func': ImageTransform.rotate_180,
                'params': {},
                'description': 'Xoay 180°'
            },
            'Flip Horizontal': {
                'func': ImageTransform.flip_horizontal,
                'params': {},
                'description': 'Lật ngang (trái ↔ phải)'
            },
            'Flip Vertical': {
                'func': ImageTransform.flip_vertical,
                'params': {},
                'description': 'Lật dọc (trên ↔ dưới)'
            },
            'Flip Both': {
                'func': ImageTransform.flip_both,
                'params': {},
                'description': 'Lật cả 2 chiều'
            },
            'Resize by %': {
                'func': ImageTransform.resize_by_percentage,
                'params': {
                    'scale_percent': {'min': 10, 'max': 200, 'default': 100, 'label': 'Tỷ lệ %'}
                },
                'description': 'Thay đổi kích thước theo %'
            },
            'Transpose': {
                'func': ImageTransform.transpose,
                'params': {},
                'description': 'Chuyển vị (hoán đổi W ↔ H)'
            }
        }