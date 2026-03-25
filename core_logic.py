# -*- coding: utf-8 -*-
"""
Upload-Vuln-Tester - 核心业务逻辑模块
功能：构造 Multipart 报文、解析 Raw 报文、发送 HTTP 请求
作者：Claude
日期：2026-03-25
"""

import os
import uuid
import requests
from urllib.parse import urlparse
import urllib3

# 禁用 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class RawRequestBuilder:
    """Raw HTTP 报文构建器"""

    # 常用 MIME 类型预设
    COMMON_MIME_TYPES = [
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/svg+xml",
        "text/html",
        "text/plain",
        "application/pdf",
        "application/x-php",
        "application/octet-stream",
        "multipart/form-data"
    ]

    @staticmethod
    def generate_boundary():
        """生成随机边界字符串"""
        return f"----WebKitFormBoundary{uuid.uuid4().hex[:16]}"

    @staticmethod
    def build_multipart_request(
        url: str,
        method: str,
        file_path: str,
        mime_type: str,
        custom_headers: dict = None
    ) -> str:
        """
        构建 Multipart/form-data 格式的 Raw HTTP 请求报文
        """
        try:
            # 解析 URL
            parsed = urlparse(url)
            host = parsed.netloc
            path = parsed.path if parsed.path else "/"
            if parsed.query:
                path = f"{path}?{parsed.query}"

            # 生成边界
            boundary = RawRequestBuilder.generate_boundary()

            # 检查文件是否存在
            if not file_path or not os.path.exists(file_path):
                return f"[错误] 文件不存在: {file_path}"

            # 读取文件内容
            file_name = os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                file_content = f.read()

            # 构建 Multipart Body
            # 使用 CRLF (\r\n) 作为换行符
            body_lines = []
            body_lines.append(f"--{boundary}\r\n")
            body_lines.append(f'Content-Disposition: form-data; name="file"; filename="{file_name}"\r\n')
            body_lines.append(f"Content-Type: {mime_type}\r\n")
            body_lines.append("\r\n")

            # 将文本部分转为字节
            body_text = "".join(body_lines)
            body_bytes = body_text.encode('utf-8')

            # 添加文件内容
            body_bytes += file_content
            body_bytes += f"\r\n--{boundary}--\r\n".encode('utf-8')

            # 计算实际 Body 长度
            content_length = len(body_bytes)

            # 构建完整的 HTTP 请求报文
            request_lines = []
            request_lines.append(f"{method.upper()} {path} HTTP/1.1\r\n")
            request_lines.append(f"Host: {host}\r\n")
            request_lines.append(f"Content-Type: multipart/form-data; boundary={boundary}\r\n")
            request_lines.append(f"Content-Length: {content_length}\r\n")
            request_lines.append("Connection: close\r\n")
            request_lines.append("User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36\r\n")
            request_lines.append("Accept: */*\r\n")

            # 添加自定义头部
            if custom_headers:
                for key, value in custom_headers.items():
                    request_lines.append(f"{key}: {value}\r\n")

            request_lines.append("\r\n")  # Headers 结束

            # 将 Header 部分转为字节
            header_bytes = "".join(request_lines).encode('utf-8')

            # 合并 Header 和 Body
            complete_request = header_bytes + body_bytes

            # 尝试解码为字符串用于显示
            try:
                # 对于可打印部分正常显示
                result = []
                for b in complete_request:
                    if 32 <= b <= 126:  # 可打印 ASCII
                        result.append(chr(b))
                    elif b == ord('\r'):
                        result.append('\r')
                    elif b == ord('\n'):
                        result.append('\n')
                    elif b == ord('\t'):
                        result.append('\t')
                    else:
                        # 二进制数据显示为 [XX]
                        result.append(f"[{b:02x}]")
                return "".join(result)
            except:
                return complete_request.decode('utf-8', errors='replace')

        except Exception as e:
            return f"[错误] 生成请求失败: {str(e)}"


class RawRequestParser:
    """Raw HTTP 报文解析器"""

    @staticmethod
    def parse_and_send(raw_request: str, timeout: int = 10) -> dict:
        """
        解析 Raw HTTP 报文并发送请求
        """
        try:
            # 将字符串中的 [XX] 格式还原为字节
            request_bytes = RawRequestParser._decode_raw_string(raw_request)

            # 解析 Request Line
            first_line_end = request_bytes.find(b"\r\n")
            if first_line_end == -1:
                return {'success': False, 'error': '无效的 HTTP 报文格式：缺少换行符'}

            request_line = request_bytes[:first_line_end].decode('utf-8', errors='replace')
            parts = request_line.split(' ')
            if len(parts) < 2:
                return {'success': False, 'error': f'无效的 Request Line: {request_line}'}

            method = parts[0].upper()
            # 从第一个空格后到 "HTTP/" 之间的是路径
            http_pos = request_line.find("HTTP/")
            if http_pos > 0:
                path = request_line[len(method)+1:http_pos-1].strip()
            else:
                path = parts[1]

            # 解析 Headers
            headers_end = request_bytes.find(b"\r\n\r\n")
            if headers_end == -1:
                return {'success': False, 'error': '无效的 HTTP 报文格式：缺少分隔符'}

            headers_bytes = request_bytes[first_line_end + 2:headers_end]
            body_bytes = request_bytes[headers_end + 4:]

            # 解析 Headers 为字典
            headers = {}
            for line in headers_bytes.decode('utf-8', errors='replace').split('\r\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip()] = value.strip()

            # 自动修正 Content-Length
            headers['Content-Length'] = str(len(body_bytes))

            # 提取 Host
            host = headers.get('Host', '')
            if not host:
                return {'success': False, 'error': '缺少 Host 头部'}

            # 构建完整 URL
            # 判断原始 URL 是否使用 https
            url_lower = raw_request.lower()
            scheme = 'https' if 'https://' in url_lower else 'http'
            url = f"{scheme}://{host}{path}"

            # 发送请求
            session = requests.Session()

            # 使用 PreparedRequest 精确控制
            req = requests.Request(
                method=method,
                url=url,
                headers=headers,
                data=body_bytes
            )

            prepared = session.prepare_request(req)

            # 确保使用我们指定的内容
            prepared.headers = headers
            prepared.body = body_bytes

            # 发送
            response = session.send(
                prepared,
                timeout=timeout,
                verify=False,
                allow_redirects=True
            )

            # 构建响应
            response_text = f"""HTTP/1.1 {response.status_code} {response.reason}
"""
            for key, value in response.headers.items():
                response_text += f"{key}: {value}\r\n"

            response_text += f"\r\n{response.text}"

            return {
                'success': True,
                'status_code': response.status_code,
                'response_headers': dict(response.headers),
                'response_body': response.text,
                'response_raw': response_text
            }

        except requests.exceptions.Timeout:
            return {'success': False, 'error': f'请求超时（{timeout}秒）'}
        except requests.exceptions.ConnectionError as e:
            return {'success': False, 'error': f'连接错误: {str(e)}'}
        except Exception as e:
            return {'success': False, 'error': f'未知错误: {str(e)}'}

    @staticmethod
    def _decode_raw_string(raw_string: str) -> bytes:
        """
        将包含 [XX] 格式的字符串还原为字节
        """
        result = bytearray()
        i = 0

        while i < len(raw_string):
            # 检查是否是 [XX] 格式
            if raw_string[i] == '[' and i + 3 < len(raw_string):
                try:
                    # 尝试解析两位十六进制
                    hex_str = raw_string[i + 1:i + 3]
                    if raw_string[i + 3] == ']':
                        byte_val = int(hex_str, 16)
                        result.append(byte_val)
                        i += 4
                        continue
                except ValueError:
                    pass

            # 普通字符
            result.append(ord(raw_string[i]))
            i += 1

        return bytes(result)


def generate_preview(url: str, method: str, file_path: str, mime_type: str) -> str:
    """生成请求报文预览"""
    if not url:
        return "[错误] 请先填写目标 URL"

    if not file_path:
        return "[错误] 请选择文件"

    if not os.path.exists(file_path):
        return "[错误] 文件不存在"

    try:
        return RawRequestBuilder.build_multipart_request(
            url=url,
            method=method,
            file_path=file_path,
            mime_type=mime_type
        )
    except Exception as e:
        return f"[错误] 生成预览失败: {str(e)}"


def send_raw_request(raw_request: str) -> dict:
    """发送 Raw 请求"""
    return RawRequestParser.parse_and_send(raw_request)
