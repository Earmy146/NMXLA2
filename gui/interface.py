#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IMAGE PROCESSING GUI APPLICATION
=================================
Giao diện đồ họa với Tkinter và thanh kéo tham số động
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import os
from datetime import datetime

# Import các module xử lý
from modules.filters import ImageFilters
from modules.compression import ImageCompression
from modules.watermark import Watermark
from modules.transform import ImageTransform
from utils.image_handler import ImageHandler
from config.settings import UPLOAD_DIR, OUTPUT_DIR


class ImageProcessingGUI:
    """Giao diện chính của ứng dụng"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎨 Image Processing Toolkit")
        self.root.geometry("1400x800")
        self.root.configure(bg='#1e1e2e')
        
        # Biến lưu trữ
        self.current_image = None
        self.current_image_path = None
        self.processed_image = None
        self.processed_image_path = None
        
        # Dictionary lưu trữ các slider và giá trị tham số
        self.param_sliders = {}
        self.param_values = {}
        
        # Handler
        self.handler = ImageHandler()
        
        # Lấy danh sách filters và transform methods với tham số
        self.filters_info = ImageFilters.get_all_filters()
        self.transforms_info = ImageTransform.get_all_transforms()
        
        # Tạo giao diện
        self.create_widgets()
    
    def create_widgets(self):
        """Tạo các widget giao diện"""
        
        # ========== HEADER ==========
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=80)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🎨 IMAGE PROCESSING TOOLKIT",
            font=('Arial', 24, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        title_label.pack(pady=20)
        
        # ========== MAIN CONTAINER ==========
        main_container = tk.Frame(self.root, bg='#1e1e2e')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # ========== LEFT PANEL: CONTROLS ==========
        left_panel = tk.Frame(main_container, bg='#2d2d44', width=350)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Tạo canvas với scrollbar cho left panel
        canvas_container = tk.Frame(left_panel, bg='#2d2d44')
        canvas_container.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(canvas_container, orient="vertical")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.left_canvas = tk.Canvas(
            canvas_container,
            bg='#2d2d44',
            yscrollcommand=scrollbar.set,
            highlightthickness=0
        )
        self.left_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.left_canvas.yview)
        
        # Frame chứa nội dung trong canvas
        self.scrollable_frame = tk.Frame(self.left_canvas, bg='#2d2d44')
        self.canvas_window = self.left_canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )
        
        # Cập nhật scroll region khi frame thay đổi kích thước
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.left_canvas.configure(scrollregion=self.left_canvas.bbox("all"))
        )
        
        # Bind mousewheel
        self.left_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # Title
        control_title = tk.Label(
            self.scrollable_frame,
            text="⚙️ CHỨC NĂNG",
            font=('Arial', 16, 'bold'),
            bg='#2d2d44',
            fg='#ffffff'
        )
        control_title.pack(pady=15)
        
        # Upload Button
        self.upload_btn = tk.Button(
            self.scrollable_frame,
            text="📂 CHỌN ẢNH",
            font=('Arial', 12, 'bold'),
            bg='#00d9ff',
            fg='#1e1e2e',
            activebackground='#00b8d9',
            cursor='hand2',
            height=2,
            command=self.upload_image
        )
        self.upload_btn.pack(pady=10, padx=20, fill=tk.X)
        
        # Separator
        ttk.Separator(self.scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=15, padx=20)
        
        # Category Selection
        category_label = tk.Label(
            self.scrollable_frame,
            text="Chọn loại xử lý:",
            font=('Arial', 11),
            bg='#2d2d44',
            fg='#ffffff'
        )
        category_label.pack(pady=(0, 5))
        
        self.category_var = tk.StringVar(value="filters")
        
        categories = [
            ("🎨 Bộ lọc ảnh", "filters"),
            ("🔄 Xoay & Biến đổi", "transform"),
            ("💧 Watermark", "watermark")
        ]
        
        for text, value in categories:
            rb = tk.Radiobutton(
                self.scrollable_frame,
                text=text,
                variable=self.category_var,
                value=value,
                font=('Arial', 10),
                bg='#2d2d44',
                fg='#ffffff',
                selectcolor='#1e1e2e',
                activebackground='#2d2d44',
                activeforeground='#00d9ff',
                command=self.on_category_change
            )
            rb.pack(anchor=tk.W, padx=30, pady=5)
        
        # Separator
        ttk.Separator(self.scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=15, padx=20)
        
        # Options Frame (dynamic)
        self.options_frame = tk.Frame(self.scrollable_frame, bg='#2d2d44')
        self.options_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Separator
        ttk.Separator(self.scrollable_frame, orient='horizontal').pack(fill=tk.X, pady=15, padx=20)
        
        # Process Button
        self.process_btn = tk.Button(
            self.scrollable_frame,
            text="▶️ XỬ LÝ ẢNH",
            font=('Arial', 12, 'bold'),
            bg='#4ade80',
            fg='#1e1e2e',
            activebackground='#22c55e',
            cursor='hand2',
            height=2,
            state=tk.DISABLED,
            command=self.process_image
        )
        self.process_btn.pack(pady=10, padx=20, fill=tk.X)
        
        # Save Button
        self.save_btn = tk.Button(
            self.scrollable_frame,
            text="💾 LƯU ẢNH",
            font=('Arial', 12, 'bold'),
            bg='#f59e0b',
            fg='#1e1e2e',
            activebackground='#d97706',
            cursor='hand2',
            height=2,
            state=tk.DISABLED,
            command=self.save_image
        )
        self.save_btn.pack(pady=(0, 20), padx=20, fill=tk.X)
        
        # ========== RIGHT PANEL: IMAGE DISPLAY ==========
        right_panel = tk.Frame(main_container, bg='#2d2d44')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Image container
        image_container = tk.Frame(right_panel, bg='#2d2d44')
        image_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Original Image
        original_frame = tk.Frame(image_container, bg='#1e1e2e')
        original_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        original_label = tk.Label(
            original_frame,
            text="📷 ẢNH GỐC",
            font=('Arial', 12, 'bold'),
            bg='#1e1e2e',
            fg='#00d9ff'
        )
        original_label.pack(pady=10)
        
        self.original_canvas = tk.Canvas(
            original_frame,
            bg='#2d2d44',
            highlightthickness=2,
            highlightbackground='#00d9ff'
        )
        self.original_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Processed Image
        processed_frame = tk.Frame(image_container, bg='#1e1e2e')
        processed_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        processed_label = tk.Label(
            processed_frame,
            text="✨ KẾT QUẢ",
            font=('Arial', 12, 'bold'),
            bg='#1e1e2e',
            fg='#4ade80'
        )
        processed_label.pack(pady=10)
        
        self.processed_canvas = tk.Canvas(
            processed_frame,
            bg='#2d2d44',
            highlightthickness=2,
            highlightbackground='#4ade80'
        )
        self.processed_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status Bar
        self.status_bar = tk.Label(
            self.root,
            text="📌 Sẵn sàng - Vui lòng chọn ảnh để bắt đầu",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#ffffff',
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
        
        # Initialize options
        self.on_category_change()
    
    def _on_mousewheel(self, event):
        """Xử lý cuộn chuột"""
        self.left_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def on_category_change(self):
        """Thay đổi options khi chọn category khác"""
        # Clear old options
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        # Clear param storage
        self.param_sliders.clear()
        self.param_values.clear()
        
        category = self.category_var.get()
        
        if category == "filters":
            self.create_filter_options()
        elif category == "transform":
            self.create_transform_options()
        elif category == "compress":
            self.create_compress_options()
        elif category == "watermark":
            self.create_watermark_options()
    
    def create_filter_options(self):
        """Tạo options cho bộ lọc với thanh kéo tham số"""
        label = tk.Label(
            self.options_frame,
            text="Chọn bộ lọc:",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ffffff'
        )
        label.pack(anchor=tk.W, pady=(0, 5))
        
        filters = list(self.filters_info.keys())
        self.filter_var = tk.StringVar(value=filters[0])
        
        filter_menu = ttk.Combobox(
            self.options_frame,
            textvariable=self.filter_var,
            values=filters,
            state='readonly',
            font=('Arial', 10)
        )
        filter_menu.pack(fill=tk.X, pady=5)
        filter_menu.bind('<<ComboboxSelected>>', self.on_filter_change)
        
        # Frame chứa các tham số
        self.params_container = tk.Frame(self.options_frame, bg='#2d2d44')
        self.params_container.pack(fill=tk.X, pady=10)
        
        # Hiển thị tham số của filter đầu tiên
        self.update_filter_params()
    
    def on_filter_change(self, event=None):
        """Cập nhật tham số khi thay đổi filter"""
        self.update_filter_params()
    
    def update_filter_params(self):
        """Cập nhật các thanh kéo tham số cho filter hiện tại"""
        # Xóa các widget cũ
        for widget in self.params_container.winfo_children():
            widget.destroy()
        
        self.param_sliders.clear()
        self.param_values.clear()
        
        # Lấy thông tin filter hiện tại
        filter_name = self.filter_var.get()
        filter_info = self.filters_info.get(filter_name, {})
        params_info = filter_info.get('params', {})
        
        if not params_info:
            no_param_label = tk.Label(
                self.params_container,
                text="(Không có tham số điều chỉnh)",
                font=('Arial', 9, 'italic'),
                bg='#2d2d44',
                fg='#888888'
            )
            no_param_label.pack(pady=10)
            return
        
        # Tạo separator
        ttk.Separator(self.params_container, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Title
        params_title = tk.Label(
            self.params_container,
            text="⚙️ Tham số điều chỉnh:",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        params_title.pack(anchor=tk.W, pady=(5, 10))
        
        # Tạo slider cho mỗi tham số
        for param_name, param_config in params_info.items():
            self.create_parameter_slider(param_name, param_config)
    
    def create_transform_options(self):
        """Tạo options cho biến đổi hình học với thanh kéo tham số"""
        label = tk.Label(
            self.options_frame,
            text="Chọn phép biến đổi:",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ffffff'
        )
        label.pack(anchor=tk.W, pady=(0, 5))
        
        transforms = list(self.transforms_info.keys())
        self.transform_var = tk.StringVar(value=transforms[0])
        
        transform_menu = ttk.Combobox(
            self.options_frame,
            textvariable=self.transform_var,
            values=transforms,
            state='readonly',
            font=('Arial', 10)
        )
        transform_menu.pack(fill=tk.X, pady=5)
        transform_menu.bind('<<ComboboxSelected>>', self.on_transform_change)
        
        # Frame chứa các tham số
        self.transform_params_container = tk.Frame(self.options_frame, bg='#2d2d44')
        self.transform_params_container.pack(fill=tk.X, pady=10)
        
        # Hiển thị tham số của transform đầu tiên
        self.update_transform_params()
    
    def on_transform_change(self, event=None):
        """Cập nhật tham số khi thay đổi transform"""
        self.update_transform_params()
    
    def update_transform_params(self):
        """Cập nhật các thanh kéo tham số cho transform hiện tại"""
        # Xóa các widget cũ
        for widget in self.transform_params_container.winfo_children():
            widget.destroy()
        
        self.param_sliders.clear()
        self.param_values.clear()
        
        # Lấy thông tin transform hiện tại
        transform_name = self.transform_var.get()
        transform_info = self.transforms_info.get(transform_name, {})
        params_info = transform_info.get('params', {})
        
        if not params_info:
            no_param_label = tk.Label(
                self.transform_params_container,
                text="(Không có tham số điều chỉnh)",
                font=('Arial', 9, 'italic'),
                bg='#2d2d44',
                fg='#888888'
            )
            no_param_label.pack(pady=10)
            return
        
        # Tạo separator
        ttk.Separator(self.transform_params_container, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Title
        params_title = tk.Label(
            self.transform_params_container,
            text="⚙️ Tham số điều chỉnh:",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        params_title.pack(anchor=tk.W, pady=(5, 10))
        
        # Tạo slider cho mỗi tham số
        for param_name, param_config in params_info.items():
            self.create_parameter_slider(param_name, param_config)
    
    def create_parameter_slider(self, param_name, config):
        """Tạo một slider cho tham số (dùng chung cho filters và transform)"""
        # Xác định container phù hợp
        category = self.category_var.get()
        if category == "filters":
            container = self.params_container
        elif category == "transform":
            container = self.transform_params_container
        else:
            container = self.params_container
        
        frame = tk.Frame(container, bg='#2d2d44')
        frame.pack(fill=tk.X, pady=8)
        
        # Label với giá trị hiện tại
        label_text = config.get('label', param_name)
        default_val = config.get('default', config.get('min', 0))
        
        # Xác định kiểu dữ liệu: integer cho các tham số đặc biệt
        min_val = config.get('min', 0)
        max_val = config.get('max', 100)
        step = config.get('step', 1 if max_val - min_val > 10 else 0.1)
        
        # Nếu step >= 1 hoặc tên tham số chứa các từ khóa, dùng IntVar
        int_params = ['size', 'block', 'ksize', 'aperture', 'threshold', 'direction', 'd', 'frequency', 'angle', 'scale']
        is_int_param = any(keyword in param_name.lower() for keyword in int_params)
        
        if step >= 1 or is_int_param:
            value_var = tk.IntVar(value=int(default_val))
            step = max(1, int(step))
        else:
            value_var = tk.DoubleVar(value=default_val)
        
        self.param_values[param_name] = value_var
        
        label_frame = tk.Frame(frame, bg='#2d2d44')
        label_frame.pack(fill=tk.X)
        
        label = tk.Label(
            label_frame,
            text=label_text + ":",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        label.pack(side=tk.LEFT)
        
        value_label = tk.Label(
            label_frame,
            textvariable=value_var,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff',
            width=8
        )
        value_label.pack(side=tk.RIGHT)
        
        # Slider
        slider = tk.Scale(
            frame,
            from_=min_val,
            to=max_val,
            variable=value_var,
            orient=tk.HORIZONTAL,
            resolution=step,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            activebackground='#00d9ff',
            showvalue=False,
            command=lambda v: self.on_param_change(param_name, v)
        )
        slider.pack(fill=tk.X, pady=2)
        
        self.param_sliders[param_name] = slider
    
    def on_param_change(self, param_name, value):
        """Callback khi giá trị tham số thay đổi"""
        # Tự động xử lý lại nếu đã có ảnh xử lý
        if self.current_image is not None and hasattr(self, 'auto_update_var'):
            if self.auto_update_var.get():
                self.process_image()
        """Tạo options cho nén ảnh"""
        # Quality
        quality_label = tk.Label(
            self.options_frame,
            text="Chất lượng (0-100):",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#ffffff'
        )
        quality_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.quality_var = tk.IntVar(value=85)
        
        quality_value_label = tk.Label(
            self.options_frame,
            textvariable=self.quality_var,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        quality_value_label.pack(anchor=tk.E, pady=2)
        
        quality_scale = tk.Scale(
            self.options_frame,
            from_=0,
            to=100,
            variable=self.quality_var,
            orient=tk.HORIZONTAL,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            showvalue=False
        )
        quality_scale.pack(fill=tk.X, pady=5)
        
        # Format
        format_label = tk.Label(
            self.options_frame,
            text="Định dạng:",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#ffffff'
        )
        format_label.pack(anchor=tk.W, pady=(10, 5))
        
        self.format_var = tk.StringVar(value="JPEG")
        
        for fmt in ["JPEG", "PNG"]:
            rb = tk.Radiobutton(
                self.options_frame,
                text=fmt,
                variable=self.format_var,
                value=fmt,
                font=('Arial', 9),
                bg='#2d2d44',
                fg='#ffffff',
                selectcolor='#1e1e2e'
            )
            rb.pack(anchor=tk.W, padx=10)
    
    def create_watermark_options(self):
        """Tạo options cho watermark"""
        label = tk.Label(
            self.options_frame,
            text="Loại watermark:",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ffffff'
        )
        label.pack(anchor=tk.W, pady=(0, 5))
        
        self.watermark_type = tk.StringVar(value="text")
        
        rb1 = tk.Radiobutton(
            self.options_frame,
            text="Watermark chữ",
            variable=self.watermark_type,
            value="text",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff',
            selectcolor='#1e1e2e',
            command=self.toggle_watermark_input
        )
        rb1.pack(anchor=tk.W, padx=10, pady=3)
        
        rb2 = tk.Radiobutton(
            self.options_frame,
            text="Watermark ảnh",
            variable=self.watermark_type,
            value="image",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff',
            selectcolor='#1e1e2e',
            command=self.toggle_watermark_input
        )
        rb2.pack(anchor=tk.W, padx=10, pady=3)
        
        # Text input
        self.watermark_text_label = tk.Label(
            self.options_frame,
            text="Nội dung:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        self.watermark_text_label.pack(anchor=tk.W, pady=(10, 3))
        
        self.watermark_text_entry = tk.Entry(
            self.options_frame,
            font=('Arial', 9),
            bg='#1e1e2e',
            fg='#ffffff',
            insertbackground='#ffffff'
        )
        self.watermark_text_entry.pack(fill=tk.X, pady=3)
        self.watermark_text_entry.insert(0, "Copyright © 2024")
        
        # === VỊ TRÍ WATERMARK ===
        ttk.Separator(self.options_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        position_title = tk.Label(
            self.options_frame,
            text="📍 Vị trí Watermark:",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        position_title.pack(anchor=tk.W, pady=(0, 10))
        
        # Quick position buttons
        quick_pos_label = tk.Label(
            self.options_frame,
            text="Vị trí nhanh:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        quick_pos_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Grid 3x3 cho 9 vị trí
        quick_pos_frame = tk.Frame(self.options_frame, bg='#2d2d44')
        quick_pos_frame.pack(pady=5)
        
        positions = [
            ('↖', 'top-left'), ('↑', 'top-center'), ('↗', 'top-right'),
            ('←', 'middle-left'), ('⊙', 'center'), ('→', 'middle-right'),
            ('↙', 'bottom-left'), ('↓', 'bottom-center'), ('↘', 'bottom-right')
        ]
        
        self.watermark_position = tk.StringVar(value='bottom-right')
        
        for i, (symbol, pos) in enumerate(positions):
            btn = tk.Button(
                quick_pos_frame,
                text=symbol,
                font=('Arial', 12, 'bold'),
                width=3,
                height=1,
                bg='#444466',
                fg='#ffffff',
                activebackground='#00d9ff',
                command=lambda p=pos: self.set_watermark_position(p)
            )
            btn.grid(row=i//3, column=i%3, padx=2, pady=2)
        
        # Điều chỉnh vi tế bằng slider
        ttk.Separator(self.options_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        fine_tune_label = tk.Label(
            self.options_frame,
            text="Điều chỉnh vị trí chi tiết:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        fine_tune_label.pack(anchor=tk.W, pady=(0, 5))
        
        # X Position (Trái - Phải)
        x_frame = tk.Frame(self.options_frame, bg='#2d2d44')
        x_frame.pack(fill=tk.X, pady=5)
        
        x_label_frame = tk.Frame(x_frame, bg='#2d2d44')
        x_label_frame.pack(fill=tk.X)
        
        tk.Label(
            x_label_frame,
            text="← Trái / Phải →",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        ).pack(side=tk.LEFT)
        
        self.watermark_x_offset = tk.IntVar(value=0)
        
        tk.Label(
            x_label_frame,
            textvariable=self.watermark_x_offset,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff',
            width=6
        ).pack(side=tk.RIGHT)
        
        x_slider = tk.Scale(
            x_frame,
            from_=-500,
            to=500,
            variable=self.watermark_x_offset,
            orient=tk.HORIZONTAL,
            resolution=5,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            activebackground='#00d9ff',
            showvalue=False
        )
        x_slider.pack(fill=tk.X)
        
        # Y Position (Trên - Dưới)
        y_frame = tk.Frame(self.options_frame, bg='#2d2d44')
        y_frame.pack(fill=tk.X, pady=5)
        
        y_label_frame = tk.Frame(y_frame, bg='#2d2d44')
        y_label_frame.pack(fill=tk.X)
        
        tk.Label(
            y_label_frame,
            text="↑ Trên / Dưới ↓",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        ).pack(side=tk.LEFT)
        
        self.watermark_y_offset = tk.IntVar(value=0)
        
        tk.Label(
            y_label_frame,
            textvariable=self.watermark_y_offset,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff',
            width=6
        ).pack(side=tk.RIGHT)
        
        y_slider = tk.Scale(
            y_frame,
            from_=-500,
            to=500,
            variable=self.watermark_y_offset,
            orient=tk.HORIZONTAL,
            resolution=5,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            activebackground='#00d9ff',
            showvalue=False
        )
        y_slider.pack(fill=tk.X)
        
        # Reset button
        reset_btn = tk.Button(
            self.options_frame,
            text="⟲ Reset vị trí",
            font=('Arial', 9),
            bg='#666688',
            fg='#ffffff',
            command=self.reset_watermark_position
        )
        reset_btn.pack(pady=5)
        
        # === CÁC THAM SỐ KHÁC ===
        ttk.Separator(self.options_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Font scale
        font_label = tk.Label(
            self.options_frame,
            text="Kích thước chữ:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        font_label.pack(anchor=tk.W, pady=(0, 3))
        
        self.watermark_font_scale = tk.DoubleVar(value=2.0)
        
        font_value_label = tk.Label(
            self.options_frame,
            textvariable=self.watermark_font_scale,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        font_value_label.pack(anchor=tk.E)
        
        font_slider = tk.Scale(
            self.options_frame,
            from_=0.5,
            to=5.0,
            variable=self.watermark_font_scale,
            orient=tk.HORIZONTAL,
            resolution=0.1,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            showvalue=False
        )
        font_slider.pack(fill=tk.X, pady=3)
        
        # Thickness
        thickness_label = tk.Label(
            self.options_frame,
            text="Độ đậm nét:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        thickness_label.pack(anchor=tk.W, pady=(5, 3))
        
        self.watermark_thickness = tk.IntVar(value=3)
        
        thickness_value_label = tk.Label(
            self.options_frame,
            textvariable=self.watermark_thickness,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        thickness_value_label.pack(anchor=tk.E)
        
        thickness_slider = tk.Scale(
            self.options_frame,
            from_=1,
            to=10,
            variable=self.watermark_thickness,
            orient=tk.HORIZONTAL,
            resolution=1,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            showvalue=False
        )
        thickness_slider.pack(fill=tk.X, pady=3)
        
        # Color picker
        color_label = tk.Label(
            self.options_frame,
            text="Màu chữ:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        color_label.pack(anchor=tk.W, pady=(5, 3))
        
        color_frame = tk.Frame(self.options_frame, bg='#2d2d44')
        color_frame.pack(fill=tk.X)
        
        self.watermark_color = (255, 255, 255)  # Default white
        
        color_buttons = [
            ("⬜ Trắng", (255, 255, 255)),
            ("⬛ Đen", (0, 0, 0)),
            ("🟥 Đỏ", (0, 0, 255)),
            ("🟦 Xanh", (255, 0, 0)),
            ("🟨 Vàng", (0, 255, 255))
        ]
        
        for text, color in color_buttons:
            btn = tk.Button(
                color_frame,
                text=text,
                font=('Arial', 8),
                bg='#444466',
                fg='#ffffff',
                command=lambda c=color: self.set_watermark_color(c)
            )
            btn.pack(side=tk.LEFT, padx=2, pady=2)
        
        # Image input (ẩn mặc định)
        self.watermark_image_frame = tk.Frame(self.options_frame, bg='#2d2d44')
        
        self.watermark_image_btn = tk.Button(
            self.watermark_image_frame,
            text="📂 Chọn ảnh watermark",
            font=('Arial', 9),
            bg='#444466',
            fg='#ffffff',
            command=self.select_watermark_image
        )
        self.watermark_image_btn.pack(fill=tk.X, pady=10)
        
        self.watermark_image_path = None
        
        # Transparency for image watermark
        trans_label = tk.Label(
            self.watermark_image_frame,
            text="Độ trong suốt:",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ffffff'
        )
        trans_label.pack(anchor=tk.W, pady=(5, 3))
        
        self.watermark_transparency = tk.DoubleVar(value=0.6)
        
        trans_value_label = tk.Label(
            self.watermark_image_frame,
            textvariable=self.watermark_transparency,
            font=('Arial', 9, 'bold'),
            bg='#2d2d44',
            fg='#00d9ff'
        )
        trans_value_label.pack(anchor=tk.E)
        
        trans_slider = tk.Scale(
            self.watermark_image_frame,
            from_=0.1,
            to=1.0,
            variable=self.watermark_transparency,
            orient=tk.HORIZONTAL,
            resolution=0.05,
            bg='#2d2d44',
            fg='#ffffff',
            highlightthickness=0,
            troughcolor='#1e1e2e',
            showvalue=False
        )
        trans_slider.pack(fill=tk.X, pady=3)
        
        self.toggle_watermark_input()
    
    def set_watermark_position(self, position):
        """Thiết lập vị trí watermark nhanh"""
        self.watermark_position.set(position)
        # Reset offset khi chọn vị trí nhanh
        self.watermark_x_offset.set(0)
        self.watermark_y_offset.set(0)
        self.update_status(f"Đã chọn vị trí: {position}")
    
    def reset_watermark_position(self):
        """Reset vị trí watermark về mặc định"""
        self.watermark_position.set('bottom-right')
        self.watermark_x_offset.set(0)
        self.watermark_y_offset.set(0)
        self.update_status("Đã reset vị trí watermark")
    
    def set_watermark_color(self, color):
        """Thiết lập màu watermark"""
        self.watermark_color = color
        color_names = {
            (255, 255, 255): "Trắng",
            (0, 0, 0): "Đen",
            (0, 0, 255): "Đỏ",
            (255, 0, 0): "Xanh",
            (0, 255, 255): "Vàng"
        }
        self.update_status(f"Đã chọn màu: {color_names.get(color, 'Tùy chỉnh')}")
    
    def toggle_watermark_input(self):
        """Toggle watermark input"""
        if self.watermark_type.get() == "text":
            self.watermark_text_label.pack(anchor=tk.W, pady=(10, 3))
            self.watermark_text_entry.pack(fill=tk.X, pady=3)
            self.watermark_image_frame.pack_forget()
        else:
            self.watermark_text_label.pack_forget()
            self.watermark_text_entry.pack_forget()
            self.watermark_image_frame.pack(fill=tk.X, pady=10)
    
    def select_watermark_image(self):
        """Chọn ảnh watermark"""
        filepath = filedialog.askopenfilename(
            title="Chọn ảnh watermark",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
        )
        if filepath:
            self.watermark_image_path = filepath
            self.update_status(f"Đã chọn watermark: {os.path.basename(filepath)}")
    
    def upload_image(self):
        """Upload ảnh"""
        filepath = filedialog.askopenfilename(
            title="Chọn ảnh",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        
        if filepath:
            try:
                # Load image
                self.current_image = self.handler.load_image(filepath)
                self.current_image_path = filepath
                
                # Display original image
                self.display_image(self.current_image, self.original_canvas)
                
                # Clear processed image
                self.processed_canvas.delete("all")
                self.processed_image = None
                self.save_btn.config(state=tk.DISABLED)
                
                # Enable process button
                self.process_btn.config(state=tk.NORMAL)
                
                # Update status
                h, w = self.current_image.shape[:2]
                self.update_status(f"✅ Đã tải: {os.path.basename(filepath)} ({w}x{h}px)")
                
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể tải ảnh: {str(e)}")
    
    def display_image(self, cv_image, canvas):
        """Hiển thị ảnh lên canvas"""
        # Convert BGR to RGB
        if len(cv_image.shape) == 3:
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        else:
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_GRAY2RGB)
        
        # Convert to PIL
        pil_image = Image.fromarray(rgb_image)
        
        # Resize to fit canvas
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width = 500
            canvas_height = 600
        
        # Calculate scale
        img_width, img_height = pil_image.size
        scale = min(canvas_width / img_width, canvas_height / img_height) * 0.9
        
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(pil_image)
        
        # Display on canvas
        canvas.delete("all")
        canvas.create_image(
            canvas_width // 2,
            canvas_height // 2,
            image=photo,
            anchor=tk.CENTER
        )
        canvas.image = photo  # Keep reference
    
    def process_image(self):
        """Xử lý ảnh"""
        if self.current_image is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ảnh trước!")
            return
        
        try:
            category = self.category_var.get()
            
            self.update_status("⏳ Đang xử lý...")
            self.root.update()
            
            if category == "filters":
                self.process_filter()
            elif category == "transform":
                self.process_transform()
            elif category == "compress":
                self.process_compress()
            elif category == "watermark":
                self.process_watermark()
            
            if self.processed_image is not None:
                self.display_image(self.processed_image, self.processed_canvas)
                self.save_btn.config(state=tk.NORMAL)
                self.update_status("✅ Xử lý thành công!")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi xử lý: {str(e)}")
            self.update_status(f"❌ Lỗi: {str(e)}")
    
    def process_filter(self):
        """Xử lý bộ lọc"""
        filter_name = self.filter_var.get()
        filter_info = self.filters_info.get(filter_name)
        
        if not filter_info:
            raise Exception(f"Không tìm thấy filter: {filter_name}")
        
        # Lấy function và tham số
        filter_func = filter_info['func']
        
        # Thu thập giá trị tham số từ sliders
        params = {}
        for param_name, param_var in self.param_values.items():
            params[param_name] = param_var.get()
        
        # Áp dụng filter với tham số
        self.processed_image = filter_func(self.current_image.copy(), **params)
    
    def process_transform(self):
        """Xử lý biến đổi hình học"""
        transform_name = self.transform_var.get()
        transform_info = self.transforms_info.get(transform_name)
        
        if not transform_info:
            raise Exception(f"Không tìm thấy transform: {transform_name}")
        
        # Lấy function
        transform_func = transform_info['func']
        
        # Thu thập giá trị tham số từ sliders
        params = {}
        for param_name, param_var in self.param_values.items():
            params[param_name] = param_var.get()
        
        # Áp dụng transform với tham số
        self.processed_image = transform_func(self.current_image.copy(), **params)
    
        """Xử lý nén ảnh"""
        quality = self.quality_var.get()
        output_format = self.format_var.get()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = '.png' if output_format == 'PNG' else '.jpg'
        output_path = os.path.join(OUTPUT_DIR, f"compressed_{timestamp}{ext}")
        
        success, msg = ImageCompression.compress_image(
            self.current_image_path,
            output_path,
            quality,
            None,
            output_format
        )
        
        if success:
            self.processed_image = self.handler.load_image(output_path)
            self.processed_image_path = output_path
        else:
            raise Exception(msg)
    
    def process_watermark(self):
        """Xử lý watermark"""
        watermark_type = self.watermark_type.get()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(OUTPUT_DIR, f"watermarked_{timestamp}.jpg")
        
        if watermark_type == "text":
            text = self.watermark_text_entry.get().strip()
            if not text:
                raise Exception("Vui lòng nhập nội dung watermark")
            
            # Lấy tham số từ GUI
            position = self.watermark_position.get()
            x_offset = self.watermark_x_offset.get()
            y_offset = self.watermark_y_offset.get()
            font_scale = self.watermark_font_scale.get()
            thickness = self.watermark_thickness.get()
            color = self.watermark_color
            
            # Gọi hàm watermark tùy chỉnh
            success, msg = self.add_text_watermark_custom(
                self.current_image_path,
                text,
                output_path,
                position=position,
                x_offset=x_offset,
                y_offset=y_offset,
                font_scale=font_scale,
                color=color,
                thickness=thickness
            )
        else:  # image
            if not hasattr(self, 'watermark_image_path') or not self.watermark_image_path:
                raise Exception("Vui lòng chọn ảnh watermark")
            
            transparency = self.watermark_transparency.get()
            
            success, msg = Watermark.add_image_watermark(
                self.current_image_path,
                self.watermark_image_path,
                output_path,
                transparency=transparency
            )
        
        if success:
            self.processed_image = self.handler.load_image(output_path)
            self.processed_image_path = output_path
        else:
            raise Exception(msg)
    
    def add_text_watermark_custom(self, image_path, text, output_path, 
                                   position='bottom-right', x_offset=0, y_offset=0,
                                   font_scale=2, color=(255, 255, 255), thickness=3):
        """
        Thêm watermark chữ với vị trí tùy chỉnh
        
        Args:
            image_path: Đường dẫn ảnh
            text: Nội dung watermark
            output_path: Đường dẫn kết quả
            position: Vị trí cơ bản
            x_offset: Dịch chuyển theo trục X
            y_offset: Dịch chuyển theo trục Y
            font_scale: Kích thước chữ
            color: Màu chữ (B, G, R)
            thickness: Độ dày nét
        """
        try:
            image = cv2.imread(image_path)
            h, w = image.shape[:2]
            
            font = cv2.FONT_HERSHEY_SIMPLEX
            
            # Tính kích thước text
            (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, thickness)
            
            # Xác định vị trí cơ bản
            margin = 20
            
            if position == 'top-left':
                x, y = margin, text_h + margin
            elif position == 'top-center':
                x, y = (w - text_w) // 2, text_h + margin
            elif position == 'top-right':
                x, y = w - text_w - margin, text_h + margin
            elif position == 'middle-left':
                x, y = margin, (h + text_h) // 2
            elif position == 'center':
                x, y = (w - text_w) // 2, (h + text_h) // 2
            elif position == 'middle-right':
                x, y = w - text_w - margin, (h + text_h) // 2
            elif position == 'bottom-left':
                x, y = margin, h - margin
            elif position == 'bottom-center':
                x, y = (w - text_w) // 2, h - margin
            else:  # bottom-right
                x, y = w - text_w - margin, h - margin
            
            # Áp dụng offset
            x += x_offset
            y += y_offset
            
            # Đảm bảo không vượt khỏi ảnh
            x = max(0, min(x, w - text_w))
            y = max(text_h, min(y, h))
            
            # Vẽ bóng đổ (tạo độ nổi bật)
            cv2.putText(image, text, (x + 2, y + 2), font, font_scale, 
                       (0, 0, 0), thickness + 1)
            
            # Vẽ text chính
            cv2.putText(image, text, (x, y), font, font_scale, color, thickness)
            
            cv2.imwrite(output_path, image)
            return True, f"Đã thêm watermark text: {output_path}"
        except Exception as e:
            return False, f"Lỗi: {str(e)}"
    
    def save_image(self):
        """Lưu ảnh kết quả"""
        if self.processed_image is None:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh để lưu!")
            return
        
        # Chọn thư mục lưu
        initial_name = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        filepath = filedialog.asksaveasfilename(
            title="Lưu ảnh",
            initialfile=initial_name,
            defaultextension=".jpg",
            filetypes=[
                ("JPEG files", "*.jpg"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        
        if filepath:
            try:
                self.handler.save_image(self.processed_image, filepath)
                messagebox.showinfo("Thành công", f"Đã lưu ảnh: {os.path.basename(filepath)}")
                self.update_status(f"💾 Đã lưu: {os.path.basename(filepath)}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu ảnh: {str(e)}")
    
    def update_status(self, message):
        """Cập nhật status bar"""
        self.status_bar.config(text=f"📌 {message}")
        self.root.update()


# Chạy ứng dụng
if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessingGUI(root)
    root.mainloop()