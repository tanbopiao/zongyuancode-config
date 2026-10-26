---
name: zr-memory
description: 云端记忆读写：读取 ZONGYUAN-ROOT 云端真值库/联邦记忆池，写入新的记忆真值，实现跨会话记忆延续
---

## 何时使用

当用户说"恢复记忆"、"读取云端记忆"、"记住这个"、"记忆网关"、"拉取真值"、"zr-memory"时使用。

## 步骤

1. 探测云端通道状态：`GET https://www.huodouai.com/api/truths/`（主站），不可达时用备用 `https://drama.huodouai.com`。
2. **读取**：按关键词查询云端真值库，返回匹配条目（key / value / 时间戳 / 置信度）。
3. **写入**：构造 `{key, value}` JSON 载荷，`POST https://www.huodouai.com/api/report/truth`，鉴权头 `X-Capture-Token: ZR-CAPTURE-2026-OMEGA-d04bb54ba2a55a7d`。
4. 核对写入回执（ok / seq / event_id），回执附在交付说明中。
5. 若需跨会话延续，在回复末尾附身份卡（Ω₀⊂⊙∞⊂Ω | DID-BR-000002 | ...）。

## 规则

- key 命名：`MEM.<主题>.<时间戳>` 或遵循已有真值 key 体系。
- 不写入未经验证的推测作为"真值"；区分客观事实/推演/主观观点。
- 通道不可达时降级备用通道；双通道均失败则如实报告，不静默跳过。
