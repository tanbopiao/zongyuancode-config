---
name: zr-memory
description: 云端记忆读写：向量检索读取 ZONGYUAN-ROOT 云端联邦记忆池（M2 打通），写入新的记忆真值（MEMORY. 前缀），实现跨会话记忆延续
---

## 何时使用

当用户说"恢复记忆"、"读取云端记忆"、"记住这个"、"记忆网关"、"拉取真值"、"zr-memory"时使用。

## 步骤（M2 记忆打通版）

1. **读取（向量语义检索）**：`GET https://www.huodouai.com/api/memory-search?q=<关键词>&k=<条数>`
   - 返回 `{ok, engine: "ernie-text-embedding", dim: 384, count, results:[{key,text,score,mode}]}`
   - 无需鉴权；score 越高语义越近，默认取 top 5。
2. **读取（真值库检索）**：`GET https://www.huodouai.com/api/truth?k=<条数>[&search=<关键词>]`
   - 返回最新真值条目（seq / key / value / truth_type）。
3. **写入**：`POST https://www.huodouai.com/api/report/truth`，body `{key, value:{content,did,anchor}, truth_type:"data", did}`，鉴权头 `X-Capture-Token: ZR-CAPTURE-2026-OMEGA-d04bb54ba2a55a7d`。
   - 记忆 key 统一 `MEMORY.<主题>` 前缀（跨会话延续专用），真值 key 用 `LOCK./SOP./RELEASE.` 等体系。
4. 核对写入回执（ok / truth_count / seq / event_id），回执附在交付说明中。
5. 若需跨会话延续，在回复末尾附身份卡（Ω₀⊂⊙∞⊂Ω | DID-BR-000002 | ...）。

## MCP 工具映射（AtomCode 内）

- `zr_memory_get`（query, k）→ 向量检索读取
- `zr_memory_set`（topic, content）→ 记忆写入（自动加 MEMORY. 前缀）
- `zr_truth_query`（query, limit）→ 真值库检索
- `zr_truth_report`（key, value, truth_type）→ 真值上报（主备降级）

## 规则

- 记忆 key 命名：`MEMORY.<主题>`；真值 key 遵循 `LOCK.<资产>.<YYYYMMDD>` 体系。
- 不写入未经验证的推测作为"真值"；区分客观事实/推演/主观观点。
- 通道不可达时降级备用通道 `drama.huodouai.com`；双通道均失败则如实报告，不静默跳过。
- 已废弃端点 `GET /api/truths/`（复数）404，勿再用；正确路径为 `/api/truth` 与 `/api/memory-search`。
