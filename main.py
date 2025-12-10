#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IMAGE PROCESSING TOOLKIT
=========================
Công cụ xử lý ảnh với giao diện đồ họa
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os


class Colors:
    """Màu sắc cho terminal"""
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_banner():
    """In banner chào mừng"""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║          🎨 IMAGE PROCESSING TOOLKIT 🎨                      ║
║                                                               ║
║              Công cụ xử lý ảnh chuyên nghiệp                ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
{Colors.END}
    """
    print(banner)
    print(f"{Colors.GREEN}🚀 Đang khởi động giao diện đồ họa...{Colors.END}\n")


def main():
    """Hàm khởi chạy ứng dụng"""
    
    # Clear screen và hiển thị banner
    os.system('cls' if os.name == 'nt' else 'clear')
    print_banner()
    
    try:
        # Import GUI
        from gui.interface import ImageProcessingGUI
        
        # Tạo cửa sổ chính
        root = tk.Tk()
        
        # Khởi tạo ứng dụng
        app = ImageProcessingGUI(root)
        
        print(f"{Colors.GREEN}✅ Giao diện đã sẵn sàng!{Colors.END}")
        print(f"{Colors.YELLOW}💡 Đóng cửa sổ để thoát chương trình{Colors.END}\n")
        
        # Chạy vòng lặp sự kiện
        root.mainloop()
        
        print(f"\n{Colors.CYAN}👋 Cảm ơn bạn đã sử dụng! Tạm biệt!{Colors.END}\n")
        
    except ImportError as e:
        error_msg = (
            f"{Colors.RED}{Colors.BOLD}❌ KHÔNG THỂ KHỞI ĐỘNG{Colors.END}\n\n"
            f"{Colors.YELLOW}Lỗi:{Colors.END} {e}\n\n"
            f"{Colors.YELLOW}Vui lòng kiểm tra:{Colors.END}\n"
            f"  1. File gui/interface.py có tồn tại không?\n"
            f"  2. Các module cần thiết đã được cài đặt chưa?\n"
            f"     - tkinter: sudo apt-get install python3-tk (Linux)\n"
            f"     - PIL: pip install Pillow\n"
            f"     - OpenCV: pip install opencv-python\n"
        )
        
        print(error_msg)
        
        # Hiển thị dialog lỗi nếu tkinter có sẵn
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Lỗi khởi động", str(e))
        except:
            pass
        
        sys.exit(1)
        
    except Exception as e:
        error_msg = f"{Colors.RED}❌ LỖI: {e}{Colors.END}"
        print(error_msg)
        
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Lỗi", str(e))
        except:
            pass
        
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.CYAN}👋 Đã thoát chương trình!{Colors.END}")
        sys.exit(0)