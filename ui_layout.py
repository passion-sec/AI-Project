# -*- coding: utf-8 -*-
"""
Upload-Vuln-Tester - UI 布局模块
使用 CustomTkinter 构建现代化的界面
作者：Claude
日期：2026-03-25
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
from core_logic import (
    generate_preview,
    send_raw_request,
    RawRequestBuilder
)


class UploadVulnTesterApp:
    """主应用类"""

    def __init__(self, root):
        self.root = root
        self.root.title("Upload-Vuln-Tester v1.0")
        self.root.geometry("1100x800")

        # 设置主题
        ctk.set_appearance_mode("System")  # System, Light, Dark
        ctk.set_default_color_theme("blue")  # blue, dark-blue, green

        # 状态变量
        self.file_path = ctk.StringVar(value="")
        self.url = ctk.StringVar(value="")
        self.method = ctk.StringVar(value="POST")
        self.mime_type = ctk.StringVar(value="image/jpeg")
        self.preview_content = ctk.StringVar(value="")
        self.response_content = ctk.StringVar(value="")
        self.is_sending = False

        # 构建界面
        self._build_ui()

        # 绑定事件：当 URL、方法、文件或 MIME 变化时自动更新预览
        self.url.trace_add("write", self._on_input_change)
        self.method.trace_add("write", self._on_input_change)
        self.file_path.trace_add("write", self._on_input_change)
        self.mime_type.trace_add("write", self._on_input_change)

    def _build_ui(self):
        """构建 UI 布局"""
        # 创建主容器
        main_frame = ctk.CTkFrame(self.root, corner_radius=10)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # === 左侧区域：配置区 ===
        left_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        left_frame.pack(side="left", fill="both", expand=False, padx=(0, 10), pady=0)
        left_frame.pack_propagate(False)
        left_frame.configure(width=350)

        # 标题
        title_label = ctk.CTkLabel(
            left_frame,
            text="📤 Upload-Vuln-Tester",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(20, 10))

        subtitle_label = ctk.CTkLabel(
            left_frame,
            text="文件上传漏洞检测工具",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        subtitle_label.pack(pady=(0, 20))

        # === 目标配置区 ===
        config_frame = ctk.CTkFrame(left_frame, corner_radius=8)
        config_frame.pack(fill="x", padx=15, pady=10)

        config_title = ctk.CTkLabel(
            config_frame,
            text="🎯 目标配置",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        config_title.pack(pady=(10, 10), padx=10, anchor="w")

        # URL 输入框
        url_label = ctk.CTkLabel(config_frame, text="目标 URL:", font=ctk.CTkFont(size=12))
        url_label.pack(padx=10, pady=(5, 2), anchor="w")

        self.url_entry = ctk.CTkEntry(
            config_frame,
            textvariable=self.url,
            placeholder_text="https://example.com/upload",
            height=35,
            corner_radius=6
        )
        self.url_entry.pack(fill="x", padx=10, pady=(0, 10))

        # 请求方法选择
        method_label = ctk.CTkLabel(config_frame, text="请求方法:", font=ctk.CTkFont(size=12))
        method_label.pack(padx=10, pady=(5, 2), anchor="w")

        method_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        method_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.method_combo = ctk.CTkComboBox(
            method_frame,
            values=["POST", "PUT"],
            variable=self.method,
            width=150,
            height=30,
            corner_radius=6
        )
        self.method_combo.pack(side="left")

        # === 文件与参数配置区 ===
        file_frame = ctk.CTkFrame(left_frame, corner_radius=8)
        file_frame.pack(fill="x", padx=15, pady=10)

        file_title = ctk.CTkLabel(
            file_frame,
            text="📁 文件与 MIME 配置",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        file_title.pack(pady=(10, 10), padx=10, anchor="w")

        # 文件选择
        file_label = ctk.CTkLabel(file_frame, text="选择文件:", font=ctk.CTkFont(size=12))
        file_label.pack(padx=10, pady=(5, 2), anchor="w")

        file_select_frame = ctk.CTkFrame(file_frame, fg_color="transparent")
        file_select_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.file_path_label = ctk.CTkLabel(
            file_select_frame,
            text="未选择文件",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            anchor="w"
        )
        self.file_path_label.pack(side="left", fill="x", expand=True)

        self.browse_button = ctk.CTkButton(
            file_select_frame,
            text="浏览...",
            width=80,
            height=30,
            corner_radius=6,
            command=self._browse_file
        )
        self.browse_button.pack(side="right")

        # MIME 类型选择
        mime_label = ctk.CTkLabel(file_frame, text="MIME 类型 (可伪造):", font=ctk.CTkFont(size=12))
        mime_label.pack(padx=10, pady=(5, 2), anchor="w")

        self.mime_combo = ctk.CTkComboBox(
            file_frame,
            values=RawRequestBuilder.COMMON_MIME_TYPES,
            variable=self.mime_type,
            height=35,
            corner_radius=6
        )
        self.mime_combo.pack(fill="x", padx=10, pady=(0, 15))

        # === 操作按钮区 ===
        action_frame = ctk.CTkFrame(left_frame, corner_radius=8)
        action_frame.pack(fill="x", padx=15, pady=10)

        self.send_button = ctk.CTkButton(
            action_frame,
            text="🚀 发送请求",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            corner_radius=8,
            fg_color="#1f6aa5",
            hover_color="#155280",
            command=self._send_request
        )
        self.send_button.pack(fill="x", padx=15, pady=15)

        # === 右侧区域：请求和响应展示区 ===
        right_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0), pady=0)

        # 请求预览区
        request_frame = ctk.CTkFrame(right_frame, corner_radius=8)
        request_frame.pack(fill="both", expand=True, padx=10, pady=(10, 5))

        request_title = ctk.CTkLabel(
            request_frame,
            text="📤 请求包预览 (可编辑) - 所见即所发",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        request_title.pack(fill="x", padx=10, pady=(10, 5))

        request_hint = ctk.CTkLabel(
            request_frame,
            text="💡 提示：下方内容可直接编辑，修改后的报文将被原样发送",
            font=ctk.CTkFont(size=10),
            text_color="gray",
            anchor="w"
        )
        request_hint.pack(fill="x", padx=10, pady=(0, 5))

        # 使用 Scrollable Textbox 代替 Textbox 以支持滚动
        self.request_text = ctk.CTkTextbox(
            request_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            corner_radius=6,
            wrap="word"
        )
        self.request_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.request_text.insert("0.0", "# 请填写 URL、选择文件并配置 MIME 后，此处将显示请求报文预览\n# 您可以直接修改此处的报文内容，修改后的内容将被原样发送")
        self.request_text.configure(state="normal")  # 保持可编辑状态

        # 响应展示区
        response_frame = ctk.CTkFrame(right_frame, corner_radius=8)
        response_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        response_title = ctk.CTkLabel(
            response_frame,
            text="📥 响应包展示",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        response_title.pack(fill="x", padx=10, pady=(10, 5))

        self.response_text = ctk.CTkTextbox(
            response_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            corner_radius=6,
            wrap="word"
        )
        self.response_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.response_text.insert("0.0", "# 等待发送请求...\n# 响应内容将显示在这里")
        self.response_text.configure(state="normal")

        # === 状态栏 ===
        self.status_label = ctk.CTkLabel(
            main_frame,
            text="✓ 就绪",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            anchor="w"
        )
        self.status_label.pack(side="bottom", fill="x", padx=15, pady=(10, 10))

    def _browse_file(self):
        """打开文件选择对话框"""
        file_path = filedialog.askopenfilename(
            title="选择要上传的文件",
            filetypes=[
                ("所有文件", "*.*"),
                ("文本文件", "*.txt"),
                ("HTML 文件", "*.html;*.htm"),
                ("图片文件", "*.jpg;*.jpeg;*.png;*.gif;*.svg"),
                ("PHP 文件", "*.php"),
                ("JSP 文件", "*.jsp"),
                ("ASP 文件", "*.asp;*.aspx")
            ]
        )

        if file_path:
            self.file_path.set(file_path)
            file_name = os.path.basename(file_path)
            self.file_path_label.configure(
                text=f"✅ {file_name}",
                text_color="#2cc985"
            )
            self._update_status(f"已选择文件: {file_name}")
            self._update_preview()

    def _on_input_change(self, *args):
        """当输入变化时触发"""
        # 更新文件路径标签状态
        file_path = self.file_path.get()
        if file_path and os.path.exists(file_path):
            file_name = os.path.basename(file_path)
            self.file_path_label.configure(
                text=f"✅ {file_name}",
                text_color="#2cc985"
            )
        else:
            self.file_path_label.configure(
                text="未选择文件",
                text_color="gray"
            )

        # 延迟更新预览（避免频繁触发）
        self.root.after(300, self._update_preview)

    def _update_preview(self):
        """更新请求报文预览"""
        url = self.url.get().strip()
        method = self.method.get()
        file_path = self.file_path.get()
        mime_type = self.mime_type.get().strip()

        if not url or not file_path or not os.path.exists(file_path):
            return

        try:
            preview = generate_preview(url, method, file_path, mime_type)
            self.request_text.delete("0.0", "end")
            self.request_text.insert("0.0", preview)
            self._update_status("✓ 预览已更新")
        except Exception as e:
            self.request_text.delete("0.0", "end")
            self.request_text.insert("0.0", f"[生成预览失败] {str(e)}")
            self._update_status(f"⚠ 预览生成失败: {str(e)}")

    def _send_request(self):
        """发送请求（在独立线程中执行）"""
        if self.is_sending:
            return

        # 验证输入
        url = self.url.get().strip()
        file_path = self.file_path.get()

        if not url:
            messagebox.showerror("错误", "请填写目标 URL")
            return

        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("错误", "请选择有效的文件")
            return

        # 获取用户编辑后的 Raw 报文
        raw_request = self.request_text.get("0.0", "end").strip()

        if not raw_request or raw_request.startswith("#"):
            messagebox.showerror("错误", "请先生成有效的请求报文")
            return

        # 更新 UI 状态
        self.is_sending = True
        self.send_button.configure(text="⏳ 发送中...", state="disabled")
        self._update_status("🔄 正在发送请求...")

        # 在独立线程中执行网络请求
        thread = threading.Thread(
            target=self._send_request_thread,
            args=(raw_request,),
            daemon=True
        )
        thread.start()

    def _send_request_thread(self, raw_request: str):
        """
        在子线程中执行网络请求（强约束：不直接操作 UI）

        Args:
            raw_request: 用户编辑后的 Raw HTTP 报文
        """
        try:
            # 发送请求
            result = send_raw_request(raw_request)

            # 【关键】使用 after 回调将结果传回主线程
            # 绝对不能在子线程中直接操作 UI 组件
            self.root.after(0, self._handle_response, result)

        except Exception as e:
            # 异常情况也要通过 after 回调处理
            error_result = {
                'success': False,
                'error': f'请求异常: {str(e)}'
            }
            self.root.after(0, self._handle_response, error_result)

    def _handle_response(self, result: dict):
        """
        处理请求响应（在主线程中执行）

        Args:
            result: 请求结果字典
        """
        # 恢复按钮状态
        self.is_sending = False
        self.send_button.configure(text="🚀 发送请求", state="normal")

        if result['success']:
            # 显示成功响应
            response_text = f"""# 请求成功 ✓
Status Code: {result['status_code']}

=== 响应头 ===
"""
            for key, value in result['response_headers'].items():
                response_text += f"{key}: {value}\n"

            response_text += f"""
=== 响应体 ===
{result['response_body']}
"""

            self.response_text.delete("0.0", "end")
            self.response_text.insert("0.0", response_text)

            self._update_status(f"✓ 请求完成 | 状态码: {result['status_code']}")
        else:
            # 显示错误信息
            error_text = f"""# 请求失败 ✗

错误信息: {result['error']}

请检查：
1. 目标 URL 是否正确
2. 网络连接是否正常
3. 目标服务器是否在线
"""
            self.response_text.delete("0.0", "end")
            self.response_text.insert("0.0", error_text)

            self._update_status(f"✗ 请求失败: {result['error']}")

    def _update_status(self, message: str):
        """更新状态栏（必须在主线程中调用）"""
        self.status_label.configure(text=message)


def create_app(root):
    """创建应用实例的工厂函数"""
    return UploadVulnTesterApp(root)
