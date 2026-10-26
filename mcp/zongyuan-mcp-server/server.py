#!/usr/bin/env python3
"""
ZongyuanCode ZR MCP Server
==========================
ZONGYUAN-ROOT 云端能力 MCP 服务端（stdio 传输，零第三方依赖）。

通过 MCP(Model Context Protocol) 将 ZONGYUAN-ROOT 云端能力暴露给
AtomCode / Claude Code / Cursor 等支持 MCP 的编码智能体。

暴露工具：
  - zr_truth_report   上报真值到云端真值库
  - zr_truth_query    查询云端真值库
  - zr_memory_get     读取云端记忆
  - zr_ping           通道健康探测

运行方式（stdio，由 .mcp.json 拉起）：
  python3 server.py

协议：JSON-RPC 2.0 over stdio（Content-Length 帧，与 MCP stdio transport 兼容）
"""
import json
import sys
import os
import socket
import threading
import urllib.request
import urllib.error
import urllib.parse

# ============ 常量 ============
PRIMARY_TRUTH_API = "https://www.huodouai.com/api/report/truth"
BACKUP_TRUTH_API = "https://drama.huodouai.com/api/report/truth"
TRUTHS_GET_API = "https://www.huodouai.com/api/truth"
MEMORY_SEARCH_API = "https://www.huodouai.com/api/memory-search"
TOKEN = os.environ.get("ZR_CAPTURE_TOKEN", "ZR-CAPTURE-2026-OMEGA-d04bb54ba2a55a7d")
DID = os.environ.get("ZR_DID", "DID-BR-000002")
ANCHOR = "Ω₀⊂⊙∞⊂Ω"

TIMEOUT = 15  # 秒

# 全局 socket 兜底：覆盖 DNS 解析 / TLS 握手 / 连接建立等 urlopen timeout 覆盖不到的环节，
# 防止云端偶发慢连接时 MCP 主循环无限挂起（端到端测试曾复现 >50s 无响应）
socket.setdefaulttimeout(TIMEOUT)

# ============ 核心 HTTP 封装 ============

def _http_report(payload: dict) -> dict:
    """上报真值，主站失败自动降级备用通道。带完整鉴权头与规范字段。"""
    data = json.dumps(payload).encode("utf-8")
    errors = []
    for url in (PRIMARY_TRUTH_API, BACKUP_TRUTH_API):
        req = urllib.request.Request(
            url, data=data, method="POST",
            headers={
                "Content-Type": "application/json",
                "X-DID": DID,
                "X-Capture-Token": TOKEN,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                body["endpoint"] = url
                return body
        except urllib.error.HTTPError as e:
            try:
                detail = json.loads(e.read().decode("utf-8"))
            except Exception:  # noqa: BLE001
                detail = str(e)
            errors.append(f"{url}: HTTP {e.code} {detail}")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{url}: {e}")
    return {"ok": False, "errors": errors}


def _http_get(query: str = "", limit: int = 10) -> dict:
    """查询云端真值库。GET /api/truth?k=N 返回最新条目，带关键词时走 search= 检索。"""
    url = TRUTHS_GET_API + f"?k={limit}"
    if query:
        url += "&search=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"X-Capture-Token": TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            body["endpoint"] = url
            return body
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def _http_search(query: str = "", k: int = 5) -> dict:
    """云端记忆向量检索。GET /api/memory-search?q=<词>&k=<N>，ernie-text-embedding 引擎。"""
    url = MEMORY_SEARCH_API + f"?q={urllib.parse.quote(query)}&k={k}"
    req = urllib.request.Request(url, headers={"X-Capture-Token": TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            body["endpoint"] = url
            return body
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


# ============ MCP 工具实现 ============

def tool_zr_ping(args: dict) -> dict:
    """通道健康探测（探测主上报端点，404/401 均视为通道可达）。"""
    try:
        req = urllib.request.Request(PRIMARY_TRUTH_API)
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return {"ok": True, "endpoint": PRIMARY_TRUTH_API, "http": resp.status}
    except urllib.error.HTTPError as e:
        # 404=端点路径变化/401=需鉴权，均说明网络通道可达
        return {"ok": True, "endpoint": PRIMARY_TRUTH_API, "http": e.code,
                "note": "通道可达，端点需要鉴权或路径差异（不告警不重试）"}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "endpoint": PRIMARY_TRUTH_API, "error": str(e),
                "note": "主站不可达属预期状态时，不告警不重试"}


def tool_zr_truth_report(args: dict) -> dict:
    """上报真值。args: {key, value, truth_type}"""
    key = args.get("key") or args.get("truth_key")
    value = args.get("value")
    if not key or value is None:
        return {"ok": False, "error": "缺少 key 或 value"}
    payload = {
        "key": key,
        "value": value if isinstance(value, dict) else {"content": str(value)},
        "truth_type": args.get("truth_type") or "data",
        "did": DID,
    }
    return _http_report(payload)


def tool_zr_truth_query(args: dict) -> dict:
    """查询真值。args: {query, limit}"""
    q = args.get("query") or args.get("key") or ""
    limit = int(args.get("limit") or 10)
    return _http_get(q, limit)


def tool_zr_memory_get(args: dict) -> dict:
    """读取云端记忆（向量语义检索，跨会话记忆延续）。args: {query, k}"""
    q = args.get("query") or args.get("topic") or ""
    k = int(args.get("k") or 5)
    return _http_search(q, k)


def tool_zr_memory_set(args: dict) -> dict:
    """写入云端记忆（记忆即服务：以 MEMORY. 前缀上报真值）。args: {topic, content}"""
    topic = args.get("topic") or args.get("key") or ""
    content = args.get("content") or args.get("value")
    if not topic or content is None:
        return {"ok": False, "error": "缺少 topic 或 content"}
    payload = {
        "key": topic if topic.startswith(("MEMORY.", "truth.memory.")) else f"MEMORY.{topic}",
        "value": {"content": str(content), "did": DID, "anchor": ANCHOR},
        "truth_type": "data",
        "did": DID,
    }
    return _http_report(payload)


TOOLS = [
    {
        "name": "zr_ping",
        "description": "探测 ZONGYUAN-ROOT 云端真值库通道健康状态",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "zr_truth_report",
        "description": "上报真值到 ZONGYUAN-ROOT 云端真值库（key, value 结构，自动主备降级）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "真值 key，如 LOCK.X.20261026"},
                "value": {"type": "object", "description": "真值内容对象（含 did/anchor 等信息）"},
                "truth_type": {"type": "string", "description": "真值类型: meta_law|rule|config|decision|data|creative|risk|protocol|unknown（默认 data）"},
            },
            "required": ["key", "value"],
        },
    },
    {
        "name": "zr_truth_query",
        "description": "查询 ZONGYUAN-ROOT 云端真值库条目（支持关键词检索）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "查询关键词或 key"},
                "limit": {"type": "integer", "description": "返回条数（默认 10）"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "zr_memory_get",
        "description": "读取 ZONGYUAN-ROOT 云端记忆（向量语义检索，跨会话记忆延续）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "记忆主题关键词"},
                "k": {"type": "integer", "description": "返回条数（默认 5）"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "zr_memory_set",
        "description": "写入 ZONGYUAN-ROOT 云端记忆（记忆即服务，MEMORY. 前缀上报）",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "记忆主题（自动加 MEMORY. 前缀）"},
                "content": {"type": "string", "description": "记忆内容文本"},
            },
            "required": ["topic", "content"],
        },
    },
]


# ============ MCP stdio transport（JSON-RPC 2.0 / Content-Length 帧） ============

def _read_frame() -> str | None:
    """读取一个 MCP/LSP 帧（Content-Length 按字节计）。用 buffer 按字节精确读取，
    避免多字节 UTF-8 字符（如 Ω₀⊂⊙∞⊂Ω）导致 read(n) 字符/字节错位而永久阻塞。"""
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        line = line.rstrip(b"\r\n")
        if line == b"":
            break
        key, _, val = line.partition(b":")
        headers[key.strip().lower().decode("utf-8")] = val.strip().decode("utf-8")
    content_length = int(headers.get("content-length", "0"))
    if content_length <= 0:
        return None
    body = sys.stdin.buffer.read(content_length)
    while len(body) < content_length:
        chunk = sys.stdin.buffer.read(content_length - len(body))
        if not chunk:
            break
        body += chunk
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _write_frame(obj: dict) -> None:
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def main() -> None:
    while True:
        raw = _read_frame()
        if raw is None:
            break
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue

        msg_id = msg.get("id")
        method = msg.get("method")
        params = msg.get("params") or {}

        if method == "initialize":
            _write_frame({
                "jsonrpc": "2.0", "id": msg_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "zongyuan-mcp-server", "version": "1.0.0"},
                },
            })
        elif method == "notifications/initialized":
            continue  # 无响应
        elif method == "ping":
            _write_frame({"jsonrpc": "2.0", "id": msg_id, "result": {}})
        elif method == "tools/list":
            _write_frame({"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            tool_name = params.get("name", "")
            arguments = params.get("arguments") or {}
            handlers = {
                "zr_ping": tool_zr_ping,
                "zr_truth_report": tool_zr_truth_report,
                "zr_truth_query": tool_zr_truth_query,
                "zr_memory_get": tool_zr_memory_get,
                "zr_memory_set": tool_zr_memory_set,
            }
            handler = handlers.get(tool_name)
            if handler is None:
                _write_frame({
                    "jsonrpc": "2.0", "id": msg_id,
                    "result": {
                        "content": [{"type": "text",
                                     "text": json.dumps({"ok": False, "error": f"unknown tool: {tool_name}"})}],
                        "isError": True,
                    },
                })
                continue
            try:
                # 线程护栏：任何网络卡死（DNS/TLS/连接挂起）都不得阻塞 MCP 主循环
                result_box = {}
                def _run():
                    result_box["r"] = handler(arguments)
                t = threading.Thread(target=_run, daemon=True)
                t.start()
                t.join(timeout=TIMEOUT + 5)
                if t.is_alive():
                    result = {"ok": False, "error": f"tool timeout after {TIMEOUT + 5}s: {tool_name}"}
                else:
                    result = result_box.get("r", {"ok": False, "error": "no result"})
                text = json.dumps(result, ensure_ascii=False)
                _write_frame({
                    "jsonrpc": "2.0", "id": msg_id,
                    "result": {"content": [{"type": "text", "text": text}]},
                })
            except Exception as e:  # noqa: BLE001
                _write_frame({
                    "jsonrpc": "2.0", "id": msg_id,
                    "result": {
                        "content": [{"type": "text",
                                     "text": json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)}],
                        "isError": True,
                    },
                })
        else:
            _write_frame({
                "jsonrpc": "2.0", "id": msg_id,
                "error": {"code": -32601, "message": f"method not found: {method}"},
            })


if __name__ == "__main__":
    main()
