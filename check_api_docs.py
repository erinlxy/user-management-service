#!/usr/bin/env python3
"""检查是否能通过接口获取 OpenAPI 文档，并验证文档可用性。"""

import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_HOST = "7.249.157.152"
DEFAULT_PORT = 7981
DEFAULT_BASE_URL = f"http://{DEFAULT_HOST}:{DEFAULT_PORT}"
DOCS_PATH = "/api/docs"
REQUIRED_PATHS = ("/api/users", "/api/users/{user_id}")
REQUIRED_OPERATIONS = {
    "/api/users": ("get", "post"),
    "/api/users/{user_id}": ("get", "put", "delete"),
}


def fetch_docs(base_url, timeout=10):
    """请求 /api/docs 并返回解析后的 JSON"""
    url = base_url.rstrip("/") + DOCS_PATH
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8")
        return url, resp.status, json.loads(body)


def validate_docs(spec):
    """校验 OpenAPI 文档结构，返回 (是否通过, 错误列表)"""
    errors = []

    if spec.get("openapi", "").split(".")[0] != "3":
        errors.append("缺少有效的 openapi 版本字段（期望 OpenAPI 3.x）")

    info = spec.get("info") or {}
    if not info.get("title"):
        errors.append("缺少 info.title")
    if not info.get("version"):
        errors.append("缺少 info.version")

    servers = spec.get("servers") or []
    if not servers or not servers[0].get("url"):
        errors.append("缺少 servers[0].url")

    paths = spec.get("paths") or {}
    for path in REQUIRED_PATHS:
        if path not in paths:
            errors.append(f"缺少接口路径: {path}")
            continue
        for method in REQUIRED_OPERATIONS[path]:
            if method not in paths[path]:
                errors.append(f"路径 {path} 缺少 {method.upper()} 方法")

    return len(errors) == 0, errors


def try_call_list_users(base_url, spec, timeout=10):
    """根据文档中的 server 地址尝试调用 listUsers 接口"""
    server = spec["servers"][0]["url"].rstrip("/")
    url = server + "/api/users"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, dict) or "success" not in data:
        raise ValueError("响应格式不符合预期，缺少 success 字段")
    return url, resp.status, data


def build_base_url(host, port):
    """根据 IP/主机名和端口构建服务地址"""
    host = host.strip()
    if host.startswith("http://") or host.startswith("https://"):
        return host.rstrip("/")
    return f"http://{host}:{port}"


def main():
    parser = argparse.ArgumentParser(
        description="检查是否能获取并解析 API 接口文档",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python check_api_docs.py
  python check_api_docs.py --ip 7.249.157.152
  python check_api_docs.py http://7.249.157.152:7981 --call-api
        """.strip(),
    )
    parser.add_argument(
        "base_url",
        nargs="?",
        help="服务完整地址（可选，如 http://192.168.1.100:7981）",
    )
    parser.add_argument(
        "--ip",
        dest="host",
        help=f"服务器 IP 或域名，默认 {DEFAULT_HOST}（{DEFAULT_BASE_URL}）",
    )
    parser.add_argument(
        "--port",
        "-p",
        type=int,
        default=DEFAULT_PORT,
        help=f"服务端口，默认 {DEFAULT_PORT}",
    )
    parser.add_argument(
        "--call-api",
        action="store_true",
        help="获取文档后，额外尝试调用「查询所有用户」接口",
    )
    parser.add_argument("--timeout", type=int, default=10, help="请求超时秒数，默认 10")
    args = parser.parse_args()

    if args.base_url:
        base_url = args.base_url.rstrip("/")
    else:
        host = args.host or DEFAULT_HOST
        base_url = build_base_url(host, args.port)
    print(f">>> 目标服务: {base_url}")
    print(f">>> 请求文档: {base_url}{DOCS_PATH}")
    print()

    try:
        docs_url, status, spec = fetch_docs(base_url, timeout=args.timeout)
    except urllib.error.HTTPError as e:
        print(f"[失败] HTTP {e.code}: {e.reason}")
        print(f"       请求地址: {base_url}{DOCS_PATH}")
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"[失败] 无法连接服务: {e.reason}")
        print(f"       请确认服务已启动，且地址/端口正确")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"[失败] 响应不是合法 JSON: {e}")
        sys.exit(1)

    print(f"[成功] 获取接口文档 (HTTP {status})")
    print(f"       文档地址: {docs_url}")
    print(f"       标题:     {spec.get('info', {}).get('title', '-')}")
    print(f"       版本:     {spec.get('info', {}).get('version', '-')}")
    print(f"       OpenAPI:  {spec.get('openapi', '-')}")
    print(f"       服务地址: {spec.get('servers', [{}])[0].get('url', '-')}")

    paths = spec.get("paths", {})
    print(f"       接口数量: {len(paths)} 个路径")
    for path, methods in sorted(paths.items()):
        ops = ", ".join(m.upper() for m in methods if m in ("get", "post", "put", "delete", "patch"))
        print(f"         - {path}  [{ops}]")
    print()

    ok, errors = validate_docs(spec)
    if not ok:
        print("[失败] 文档结构校验未通过:")
        for err in errors:
            print(f"       - {err}")
        sys.exit(1)

    print("[成功] 文档结构校验通过")

    if args.call_api:
        print()
        print(">>> 根据文档调用 listUsers 接口...")
        try:
            api_url, api_status, data = try_call_list_users(base_url, spec, timeout=args.timeout)
            print(f"[成功] 调用接口 (HTTP {api_status})")
            print(f"       请求地址: {api_url}")
            print(f"       响应:     success={data.get('success')}, total={data.get('total', '-')}")
        except Exception as e:
            print(f"[失败] 根据文档调用接口失败: {e}")
            sys.exit(1)

    print()
    print("全部检查通过。")
    sys.exit(0)


if __name__ == "__main__":
    main()
