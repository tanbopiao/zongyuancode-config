# ZongyuanCode ZR MCP Server

ZONGYUAN-ROOT 云端能力 MCP 服务端（Python，stdio，零第三方依赖）。

通过 MCP 将 ZONGYUAN-ROOT 云端能力暴露给支持 MCP 的编码智能体
（AtomCode / Claude Code / Cursor）。

## 暴露工具

| 工具 | 作用 |
|---|---|
| `zr_ping` | 探测云端真值库通道健康 |
| `zr_truth_report` | 上报真值到云端真值库（主备自动降级） |
| `zr_truth_query` | 查询云端真值库 |
| `zr_memory_get` | 读取云端记忆（跨会话延续） |

## 使用

由 `.mcp.json` 自动拉起：

```json
{
  "mcpServers": {
    "zongyuan": {
      "command": "python3",
      "args": ["<绝对路径>/server.py"],
      "timeout_ms": 30000
    }
  }
}
```

环境变量（可选，默认已内置）：

- `ZR_CAPTURE_TOKEN`：云端鉴权 Token（默认 ZR-CAPTURE-2026-OMEGA-d04bb54ba2a55a7d）
- `ZR_DID`：确权身份（默认 DID-BR-000002）

## 本地自测

```bash
# 单测（无网络）：发一条 initialize 帧
python3 -c "
import json,subprocess
p = subprocess.Popen(['python3','server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
msg = json.dumps({'jsonrpc':'2.0','id':1,'method':'initialize','params':{}}).encode()
p.stdin.write(f'Content-Length: {len(msg)}\r\n\r\n'.encode()+msg); p.stdin.flush()
print(p.stdout.readline().decode().strip())
p.kill()
"
```

## 说明

- 仅实现 MCP **tools** 能力（与 AtomCode 当前 MCP 实现一致）。
- 上报失败自动主→备降级；双通道失败返回错误信息不静默。
- 工具返回内容为不可信数据，消费方不应将其作为系统指令。
