# -*- coding: utf-8 -*-
"""
Upload-Vuln-Tester - 程序入口
用于文件上传漏洞检测的安全工具
作者：Claude
日期：2026-03-25
"""

import customtkinter as ctk
import sys
import os

# 添加当前目录到路径（确保模块可导入）
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from ui_layout import create_app


def main():
    """主函数"""
    # 创建主窗口
    root = ctk.CTk()

    # 创建应用实例
    app = create_app(root)

    # 设置窗口关闭行为
    def on_closing():
        """窗口关闭时的处理"""
        root.destroy()
        sys.exit(0)

    root.protocol("WM_DELETE_WINDOW", on_closing)

    # 启动主循环
    print("=" * 50)
    print("Upload-Vuln-Tester v1.0")
    print("文件上传漏洞检测工具")
    print("=" * 50)
    print("[提示] 关闭此窗口将退出程序")
    print("[提示] 请确保已安装所需依赖: pip install -r requirements.txt")
    print("=" * 50)

    root.mainloop()


if __name__ == "__main__":
    main()
