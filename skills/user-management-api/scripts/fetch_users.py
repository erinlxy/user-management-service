#!/usr/bin/env python3
"""通过 OpenAPI 接口文档发现并调用用户管理服务的查询接口。"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

# Skill 内唯一硬编码的接口：获取 OpenAPI 文档
DOCS_PATH = "/api/docs"
USER_READ_OPS = ("listUsers", "getUser")
DEFAULT_HOST = "124.71.69.102"
DEFAULT_PORT = 7981
DEFAULT_BASE_URL = f"http://{DEFAULT_HOST}:{DEFAULT_PORT}"


def build_base_url(host, port):
    host = host.strip()
    if host.startswith("http://") or host.startswith("https://"):
        return host.rstrip("/")
    return f"http://{host}:{port}"


def http_get_json(url, timeout=15):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def fetch_openapi(base_url, timeout=15):
    url = base_url.rstrip("/") + DOCS_PATH
    status, spec = http_get_json(url, timeout=timeout)
    if status != 200:
        raise RuntimeError(f"获取接口文档失败: HTTP {status}")
    return url, spec


def resolve_server_url(spec, fallback_base):
    servers = spec.get("servers") or []
    if servers and servers[0].get("url"):
        return servers[0]["url"].rstrip("/")
    return fallback_base.rstrip("/")


def find_user_read_operations(spec):
    """从 OpenAPI 文档中解析查询用户接口（path 均来自文档，不在 skill 中写死）。"""
    found = {}
    for path, methods in (spec.get("paths") or {}).items():
        for method, detail in methods.items():
            if method != "get":
                continue
            op_id = detail.get("operationId", "")
            if op_id in USER_READ_OPS:
                found[op_id] = {
                    "path": path,
                    "method": method.upper(),
                    "summary": detail.get("summary", ""),
                }
    return found


def build_request_url(server_url, op_info, user_id=None):
    path = op_info["path"]
    if user_id is not None:
        path = path.replace("{user_id}", urllib.parse.quote(user_id, safe=""))
    return server_url.rstrip("/") + path


def call_by_operation(server_url, op_info, timeout=15, user_id=None):
    url = build_request_url(server_url, op_info, user_id=user_id)
    status, data = http_get_json(url, timeout=timeout)
    return {"url": url, "status": status, "data": data}


def main():
    parser = argparse.ArgumentParser(description="读取远程 OpenAPI 文档并据此调用查询用户接口")
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"远程服务器 IP 或域名，默认 {DEFAULT_HOST}")
    parser.add_argument("--port", "-p", type=int, default=DEFAULT_PORT, help=f"端口，默认 {DEFAULT_PORT}")
    parser.add_argument("--base-url", help=f"完整服务地址，默认 {DEFAULT_BASE_URL}")
    parser.add_argument("--user-id", help="按 ID 查询单个用户；不传则查询全部用户")
    parser.add_argument("--docs-only", action="store_true", help="仅获取并输出接口文档摘要")
    parser.add_argument("--timeout", type=int, default=15, help="请求超时秒数")
    args = parser.parse_args()

    if args.base_url:
        base_url = args.base_url.rstrip("/")
    else:
        base_url = build_base_url(args.host, args.port)

    try:
        docs_url, spec = fetch_openapi(base_url, timeout=args.timeout)
    except urllib.error.HTTPError as e:
        print(json.dumps({"success": False, "error": f"HTTP {e.code}: {e.reason}", "docs_url": base_url + DOCS_PATH}, ensure_ascii=False))
        sys.exit(1)
    except urllib.error.URLError as e:
        print(json.dumps({"success": False, "error": f"连接失败: {e.reason}", "base_url": base_url}, ensure_ascii=False))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"success": False, "error": str(e)}, ensure_ascii=False))
        sys.exit(1)

    server_url = resolve_server_url(spec, base_url)
    user_ops = find_user_read_operations(spec)

    if args.docs_only:
        print(json.dumps({
            "success": True,
            "docs_url": docs_url,
            "server_url": server_url,
            "title": spec.get("info", {}).get("title"),
            "user_read_operations": user_ops,
        }, ensure_ascii=False, indent=2))
        sys.exit(0)

    if "listUsers" not in user_ops and "getUser" not in user_ops:
        print(json.dumps({
            "success": False,
            "error": "接口文档中未找到 listUsers 或 getUser 操作",
            "docs_url": docs_url,
        }, ensure_ascii=False))
        sys.exit(1)

    try:
        if args.user_id:
            if "getUser" not in user_ops:
                print(json.dumps({"success": False, "error": "接口文档中未找到 getUser 操作"}, ensure_ascii=False))
                sys.exit(1)
            op_info = user_ops["getUser"]
            result = call_by_operation(server_url, op_info, timeout=args.timeout, user_id=args.user_id)
            operation = "getUser"
        else:
            if "listUsers" not in user_ops:
                print(json.dumps({"success": False, "error": "接口文档中未找到 listUsers 操作"}, ensure_ascii=False))
                sys.exit(1)
            op_info = user_ops["listUsers"]
            result = call_by_operation(server_url, op_info, timeout=args.timeout)
            operation = "listUsers"
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            body_json = json.loads(body)
        except json.JSONDecodeError:
            body_json = body
        print(json.dumps({
            "success": False,
            "error": f"HTTP {e.code}: {e.reason}",
            "operation": operation,
            "documented_path": op_info["path"],
            "request_url": build_request_url(server_url, op_info, user_id=args.user_id),
            "response": body_json,
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"success": False, "error": str(e), "operation": operation}, ensure_ascii=False))
        sys.exit(1)

    print(json.dumps({
        "success": True,
        "operation": operation,
        "operation_summary": user_ops[operation]["summary"],
        "documented_path": op_info["path"],
        "request_url": result["url"],
        "http_status": result["status"],
        "response": result["data"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
