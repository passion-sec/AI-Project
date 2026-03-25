# 📤 Upload-Vuln-Tester

一个用于文件上传漏洞检测的专业桌面工具，支持自定义 HTTP 报文、MIME 类型伪造和 Raw 报文编辑。

## ✨ 功能特性

- **🎯 目标配置**：支持 POST/PUT 方法，灵活配置目标 URL
- **📁 文件选择**：支持任意格式文件上传（txt, html, php, svg, jpg 等）
- **🎭 MIME 伪造**：预设常见 MIME 类型，支持手动输入自定义类型
- **📝 Raw 报文编辑**：**所见即所发**，可实时编辑请求报文
- **🚀 多线程设计**：网络请求不阻塞 UI，响应迅速
- **📥 完整响应**：展示完整的 HTTP 响应头和响应体

## 📦 安装步骤

### 1. 克隆或下载项目

```bash
cd Upload-Vuln-Tester
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行程序

```bash
python main.py
```

## 🎯 使用流程

### 基础使用

1. **填写目标 URL**
   - 在"目标配置"区域输入上传接口的 URL
   - 选择请求方法（默认 POST）

2. **选择文件**
   - 点击"浏览..."按钮选择要上传的测试文件
   - 支持任意格式文件

3. **配置 MIME 类型**
   - 从下拉框选择预设的 MIME 类型
   - 或直接输入自定义类型（如将 `.php` 文件伪装为 `image/jpeg`）

4. **预览/编辑请求报文**
   - 右侧自动生成的请求报文预览
   - **可直接编辑**此处的报文内容（插入 Payload、修改 Header 等）
   - 编辑后的内容将被**原样发送**

5. **发送请求**
   - 点击"🚀 发送请求"按钮
   - 下方"响应包展示"区域将显示完整响应

### 高级技巧

#### MIME 伪造绕过

```
文件: shell.php
MIME: image/jpeg
结果: 将 PHP 文件伪装成 JPEG 图片上传
```

#### 自定义 Header 注入

在请求预览区手动添加 Header：

```
X-Forwarded-For: 127.0.0.1
User-Agent: Mozilla/5.0 (Custom)
```

#### 文件名注入

选择文件后，在预览区修改 filename 字段：

```
Content-Disposition: form-data; name="file"; filename="test.php\x00.jpg"
```

## 📁 项目结构

```
Upload-Vuln-Tester/
├── main.py           # 程序入口
├── ui_layout.py      # UI 布局和交互逻辑
├── core_logic.py     # 核心业务逻辑（报文构建/解析/发送）
├── requirements.txt  # 依赖列表
└── README.md         # 说明文档
```

## 🔧 技术栈

- **Python 3.10+**
- **CustomTkinter** - 现代 UI 框架
- **Requests** - HTTP 请求库
- **Threading** - 多线程处理

## ⚠️ 免责声明

本工具仅供安全研究和授权渗透测试使用。使用本工具进行未授权测试属于违法行为，作者不承担任何责任。

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**作者**: Claude
**版本**: v1.0
**更新日期**: 2026-03-25
