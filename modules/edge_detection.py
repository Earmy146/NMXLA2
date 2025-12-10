"""
Phát hiện cạnh - 7 thuật toán khác nhau với tham số điều chỉnh
"""
import cv2
import numpy as np


class EdgeDetection:
    """Class chứa các thuật toán phát hiện cạnh"""
    
    @staticmethod
    def canny(image, threshold1=50, threshold2=150, aperture_size=3, **kwargs):
        """
        Thuật toán Canny Edge Detection
        
        Args:
            image: Ảnh đầu vào
            threshold1: Ngưỡng thấp (0-255)
            threshold2: Ngưỡng cao (0-255)
            aperture_size: Kích thước Sobel kernel (3, 5, 7)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        aperture_size = int(aperture_size)
        # Đảm bảo aperture_size là 3, 5, hoặc 7
        if aperture_size not in [3, 5, 7]:
            aperture_size = 3
        edges = cv2.Canny(gray, int(threshold1), int(threshold2), apertureSize=aperture_size)
        return edges
    
    @staticmethod
    def sobel(image, ksize=5, scale=1.0, **kwargs):
        """
        Thuật toán Sobel
        
        Args:
            ksize: Kích thước kernel (1, 3, 5, 7)
            scale: Hệ số scale kết quả (0.1-3.0)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        ksize = int(ksize)
        # Đảm bảo ksize là số lẻ từ 1-7
        if ksize % 2 == 0:
            ksize += 1
        ksize = max(1, min(ksize, 7))
        
        sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=ksize)
        sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=ksize)
        magnitude = np.hypot(sobel_x, sobel_y)
        magnitude = magnitude * scale
        magnitude = np.clip(magnitude, 0, 255)
        magnitude = (255 * magnitude / np.max(magnitude)).astype(np.uint8)
        return magnitude
    
    @staticmethod
    def laplacian(image, ksize=3, scale=1.0, **kwargs):
        """
        Thuật toán Laplacian
        
        Args:
            ksize: Kích thước kernel (1, 3, 5, 7)
            scale: Hệ số scale (0.1-3.0)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        ksize = int(ksize)
        if ksize % 2 == 0:
            ksize += 1
        ksize = max(1, min(ksize, 7))
        
        laplacian = cv2.Laplacian(gray, cv2.CV_64F, ksize=ksize)
        laplacian = np.abs(laplacian) * scale
        laplacian = np.clip(laplacian, 0, 255)
        laplacian = np.uint8(laplacian)
        return laplacian
    
    @staticmethod
    def prewitt(image, scale=1.0, **kwargs):
        """
        Thuật toán Prewitt
        
        Args:
            scale: Hệ số scale (0.1-3.0)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        prewitt_x = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], dtype=np.float32)
        prewitt_y = np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]], dtype=np.float32)
        
        prewitt_x_edges = cv2.filter2D(gray, cv2.CV_64F, prewitt_x)
        prewitt_y_edges = cv2.filter2D(gray, cv2.CV_64F, prewitt_y)
        magnitude = np.sqrt(prewitt_x_edges**2 + prewitt_y_edges**2)
        magnitude = magnitude * scale
        magnitude = np.clip(magnitude, 0, 255)
        magnitude = (255 * magnitude / np.max(magnitude)).astype(np.uint8)
        return magnitude
    
    @staticmethod
    def roberts(image, scale=1.0, **kwargs):
        """
        Thuật toán Roberts Cross
        
        Args:
            scale: Hệ số scale (0.1-3.0)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        roberts_x = np.array([[1, 0], [0, -1]], dtype=np.float32)
        roberts_y = np.array([[0, 1], [-1, 0]], dtype=np.float32)
        
        roberts_x_edges = cv2.filter2D(gray, cv2.CV_64F, roberts_x)
        roberts_y_edges = cv2.filter2D(gray, cv2.CV_64F, roberts_y)
        magnitude = np.sqrt(roberts_x_edges**2 + roberts_y_edges**2)
        magnitude = magnitude * scale
        magnitude = np.clip(magnitude, 0, 255)
        roberts_edges = np.uint8(magnitude)
        return roberts_edges
    
    @staticmethod
    def kirsch(image, scale=1.0, direction=0, **kwargs):
        """
        Thuật toán Kirsch
        
        Args:
            scale: Hệ số scale (0.1-3.0)
            direction: Hướng detect (0-7 cho 8 hướng, hoặc -1 cho tất cả)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        direction = int(direction)
        
        # 8 kernel cho 8 hướng
        kirsch_kernels = [
            np.array([[5, 5, 5], [-3, 0, -3], [-3, -3, -3]]),     # N
            np.array([[5, 5, -3], [5, 0, -3], [-3, -3, -3]]),     # NE
            np.array([[5, -3, -3], [5, 0, -3], [5, -3, -3]]),     # E
            np.array([[-3, -3, -3], [5, 0, -3], [5, 5, -3]]),     # SE
            np.array([[-3, -3, -3], [-3, 0, -3], [5, 5, 5]]),     # S
            np.array([[-3, -3, -3], [-3, 0, 5], [-3, 5, 5]]),     # SW
            np.array([[-3, -3, 5], [-3, 0, 5], [-3, -3, 5]]),     # W
            np.array([[-3, 5, 5], [-3, 0, 5], [-3, -3, -3]])      # NW
        ]
        
        if direction == -1:  # Tất cả hướng
            responses = []
            for kernel in kirsch_kernels:
                response = cv2.filter2D(gray, cv2.CV_64F, kernel)
                responses.append(response)
            kirsch_edges = np.max(responses, axis=0)
        else:
            direction = direction % 8
            kirsch_edges = cv2.filter2D(gray, cv2.CV_64F, kirsch_kernels[direction])
        
        kirsch_edges = np.abs(kirsch_edges) * scale
        kirsch_edges = np.clip(kirsch_edges, 0, 255)
        kirsch_edges = np.uint8(kirsch_edges)
        return kirsch_edges
    
    @staticmethod
    def robinson(image, scale=1.0, direction=0, **kwargs):
        """
        Thuật toán Robinson (Compass Masks)
        
        Args:
            scale: Hệ số scale (0.1-3.0)
            direction: Hướng detect (0-7 cho 8 hướng, hoặc -1 cho tất cả)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        direction = int(direction)
        
        # 8 kernel cho 8 hướng
        robinson_kernels = [
            np.array([[1, 2, 1], [0, 0, 0], [-1, -2, -1]]),       # N
            np.array([[2, 1, 0], [1, 0, -1], [0, -1, -2]]),       # NE
            np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]]),       # E
            np.array([[0, -1, -2], [1, 0, -1], [2, 1, 0]]),       # SE
            np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]]),       # S
            np.array([[-2, -1, 0], [-1, 0, 1], [0, 1, 2]]),       # SW
            np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]),       # W
            np.array([[0, 1, 2], [-1, 0, 1], [-2, -1, 0]])        # NW
        ]
        
        if direction == -1:  # Tất cả hướng
            responses = []
            for kernel in robinson_kernels:
                response = cv2.filter2D(gray, cv2.CV_64F, kernel)
                responses.append(response)
            robinson_edges = np.max(responses, axis=0)
        else:
            direction = direction % 8
            robinson_edges = cv2.filter2D(gray, cv2.CV_64F, robinson_kernels[direction])
        
        robinson_edges = np.abs(robinson_edges) * scale
        robinson_edges = np.clip(robinson_edges, 0, 255)
        robinson_edges = np.uint8(robinson_edges)
        return robinson_edges
    
    @classmethod
    def get_all_methods(cls):
        """
        Trả về danh sách tất cả thuật toán với thông tin tham số
        
        Returns:
            dict: Dictionary với key là tên method, value là dict chứa hàm và tham số
        """
        return {
            'Canny': {
                'func': cls.canny,
                'params': {
                    'threshold1': {'min': 0, 'max': 255, 'default': 50, 'label': 'Ngưỡng thấp'},
                    'threshold2': {'min': 0, 'max': 255, 'default': 150, 'label': 'Ngưỡng cao'},
                    'aperture_size': {'min': 3, 'max': 7, 'default': 3, 'step': 2, 'label': 'Kích thước kernel'}
                }
            },
            'Sobel': {
                'func': cls.sobel,
                'params': {
                    'ksize': {'min': 1, 'max': 7, 'default': 5, 'step': 2, 'label': 'Kích thước kernel'},
                    'scale': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'step': 0.1, 'label': 'Độ nhạy'}
                }
            },
            'Laplacian': {
                'func': cls.laplacian,
                'params': {
                    'ksize': {'min': 1, 'max': 7, 'default': 3, 'step': 2, 'label': 'Kích thước kernel'},
                    'scale': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'step': 0.1, 'label': 'Độ nhạy'}
                }
            },
            'Prewitt': {
                'func': cls.prewitt,
                'params': {
                    'scale': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'step': 0.1, 'label': 'Độ nhạy'}
                }
            },
            'Roberts': {
                'func': cls.roberts,
                'params': {
                    'scale': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'step': 0.1, 'label': 'Độ nhạy'}
                }
            },
            'Kirsch': {
                'func': cls.kirsch,
                'params': {
                    'scale': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'step': 0.1, 'label': 'Độ nhạy'},
                    'direction': {'min': -1, 'max': 7, 'default': -1, 'step': 1, 'label': 'Hướng (-1: tất cả)'}
                }
            },
            'Robinson': {
                'func': cls.robinson,
                'params': {
                    'scale': {'min': 0.1, 'max': 3.0, 'default': 1.0, 'step': 0.1, 'label': 'Độ nhạy'},
                    'direction': {'min': -1, 'max': 7, 'default': -1, 'step': 1, 'label': 'Hướng (-1: tất cả)'}
                }
            }
        }