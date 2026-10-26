# ZongyuanCode 技术白皮书

> 锚定：Ω₀⊂⊙∞⊂Ω · DID-BR-000002 · ZONGYUAN-ROOT · 火斗云智 AIOS
> 版本：v1.0 · 日期：2026-10-26
> 里程碑：M0 研究 ✅ · M1 增强包 ✅ · M2 记忆打通 ✅ · M3 Fork 集成（规划） · M4 产品化（本白皮书）

---

## 摘要

**ZongyuanCode** 是基于开源终端 AI 编码智能体 **AtomCode**（v5.2.4，MIT，Rust）深度增强的**国产自主编码智能体**。通过 AtomCode 官方三层扩展机制（Skills / MCP / `.atomcode.md`），在**不动源码**的前提下，为编码智能体注入 ZONGYUAN-ROOT 体系能力：云端记忆网关读写、真值蒸馏与回写、全域锁档、白皮书生成与官网展示、多平台成果推送。

技术路线遵循「轻量化改造 + 最小额度消耗 + 增量优先」元规则，采用**方案 B（Skill/Plugin 层集成）**，已跑通 **M0→M1→M2 全链路**，端到端测试 6/6 PASS。

---

## 一、背景与定位

### 1.1 为什么做 ZongyuanCode

- **单个模型有天花板**：长文档解析、多模态生成、代码工程等能力分散在各 AI 平台，彼此孤岛。
- **顶层调度被忽略**：多智能体的瓶颈不在模型本身，而在组织方式。
- **编码智能体需要记忆**：主流编码 Agent 会话上下文无法跨会话延续，知识无法沉淀。

### 1.2 定位

> 终端 AI 编码智能体 + 云端中枢记忆网关 + 联邦 Worker 调度

ZongyuanCode 既是 AtomCode 的生态增强版，又是 ZONGYUAN-ROOT 面向开发者/技术服务的对外能力出口。

### 1.3 与 AtomCode / Claude Code 对比

| 维度 | ZongyuanCode | AtomCode | Claude Code |
|---|---|---|---|
| 许可证 | MIT | MIT | 闭源 |
| 模型接入 | 任意 OpenAI 兼容 | 任意 OpenAI 兼容 | 仅 Claude |
| 云端记忆 | ✅ 联邦记忆池向量检索 | ❌ | ❌ |
| 真值蒸馏 | ✅ 云端真值库回写 | ❌ | ❌ |
| 全域锁档 | ✅ release/lock/archive | 基础 git | 手动 |
| 国产模型 | 一等公民 | 一等公民 | 不支持 |
| 代码图谱 | 8 工具 | 8 工具 | 基础文本搜索 |

---

## 二、技术架构

### 2.1 三层增强机制（方案 B）

ZongyuanCode 通过 AtomCode 原生扩展点注入 ZR 能力，**不改源码，随 AtomCode 升级自动兼容**：

```
┌─────────────────────────────────────────────┐
│              AtomCode 编码智能体              │
│     Smart Agent Loop: Read→Edit→Run→Verify   │
├─────────────┬─────────────┬──────────────────┤
│  Skills     │  MCP Server  │  .atomcode.md    │
│  (zr-*六件) │ (5 工具)      │  (ZR 项目规范)   │
├─────────────┴──────┬──────┴──────────────────┤
│      ZONGYUAN-ROOT 云端中枢                    │
│  ┌─────────┐ ┌──────────┐ ┌──────────────┐   │
│  │真值库    │ │记忆池     │ │锁档/发布/展示  │   │
│  │truth.db │ │memory    │ │引擎          │   │
│  └─────────┘ └──────────┘ └──────────────┘   │
└───────────────────────────────────────────────┘
```

### 2.2 MCP 工具矩阵（M1→M2 演进）

| 工具 | 功能 | 通道 | 状态 |
|---|---|---|---|
| `zr_ping` | 通道健康探测 | POST /api/report/truth | ✅ M1 |
| `zr_truth_report` | 真值上报（主备降级） | POST /api/report/truth | ✅ M1 |
| `zr_truth_query` | 真值检索 | GET /api/truth | ✅ M2 |
| `zr_memory_get` | 记忆向量检索 | GET /api/memory-search | ✅ M2 |
| `zr_memory_set` | 记忆写入（MEMORY.前缀） | POST /api/report/truth | ✅ M2 |

### 2.3 ZR Skills 六件套

| Skill | 命令 | 功能 |
|---|---|---|
| zr-release | `/zr-release` | 发布版本并打 tag |
| zr-lock | `/zr-lock` | 全域锁档 |
| zr-memory | `/zr-memory` | 云端记忆读写 |
| zr-distill | `/zr-distill` | 真值蒸馏回写 |
| zr-whitepaper | `/zr-whitepaper` | 白皮书生成 |
| zr-showcase | `/zr-showcase` | 多平台成果推送 |

---

## 三、M2 记忆打通：记忆网关闭环

### 3.1 写读闭环（实测验证）

```
zr_memory_set 写入 ──► POST /api/report/truth (MEMORY.前缀)
        │                                    │
        │                                    ▼
        │                            真值库 truth.db (seq 递增)
        │                                    │
        ▼                                    ▼
zr_truth_query 检索 ◄── GET /api/truth?search= (即时命中)
        │
        ▼
zr_memory_get 向量召回 ◄── GET /api/memory-search?q=&k=
        │              （ernie-text-embedding, 384维）
        ▼
     跨会话记忆延续
```

### 3.2 关键通道

| 通道 | 端点 | 说明 |
|---|---|---|
| 真值上报 | POST https://www.huodouai.com/api/report/truth | 主通道，X-DID + X-Capture-Token 鉴权 |
| 真值上报（备） | POST https://drama.huodouai.com/api/report/truth | 主站不可达自动降级 |
| 真值检索 | GET https://www.huodouai.com/api/truth?search= | 关键词检索，返回 seq/key/value |
| 记忆检索 | GET https://www.huodouai.com/api/memory-search?q=&k= | 向量语义检索，ernie-text-embedding 引擎 |

---

## 四、开发里程碑

| 阶段 | 内容 | 产出 | 状态 |
|---|---|---|---|
| **M0** | AtomCode 全套资料学习，确定方案 | 学习笔记+规划 | ✅ |
| **M1** | ZR Skills + MCP server + .atomcode.md | zongyuancode-config 仓库 | ✅ |
| **M2** | zr_memory 工具对接云端记忆池 | 记忆网关闭环，E2E 6/6 | ✅ |
| **M3** | Fork AtomCode 深度集成 | zongyuancode 源码 | 规划 |
| **M4** | 白皮书 + 官网展示页 + 多平台推送 | 本白皮书+可视化页 | 进行中 |

---

## 五、验证与证据

### 5.1 端到端测试（M2 权威版）

| 序号 | 用例 | 结果 |
|---|---|---|
| 1 | initialize 握手 | ✅ PASS |
| 2 | tools/list（5 工具齐全） | ✅ PASS |
| 3 | zr_ping 通道探测 | ✅ PASS |
| 4 | zr_truth_query 真值检索 | ✅ PASS |
| 5 | zr_memory_get 向量检索 | ✅ PASS |
| 6 | zr_memory_set 记忆写入 | ✅ PASS |

### 5.2 云端真值证据（seq）

| seq | key | 说明 |
|---|---|---|
| 189538 | LOCK.ZONGYUANCODE-M1.20261026 | M1 正式锁档 |
| 189547 | LOCK.ZONGYUANCODE-M2.MCP-E2E.20261026 | M2 MCP 端到端 |
| 189546 | MEMORY.zongyuancode-m2-e2e | M2 记忆写入闭环 |
| 189548 | LOCK.ZONGYUANCODE-M2.20261026 | M2 正式锁档 |

### 5.3 关键修复

M1 阶段修复 MCP server 三个 bug（timeout 误传 / quote 漏 import / 帧写入字节错位）；核心修复 **`_read_frame` 按字符读导致多字节 UTF-8 阻塞**，改为 `sys.stdin.buffer` 按字节精确读取 + 全局 socket 超时 + handler 线程护栏。

M2 阶段修复**真值查询端点**：`GET /api/truths/`（复数，404）→ 正确路径 `GET /api/truth`，并新增 `/api/memory-search` 向量检索通道。

---

## 六、部署与使用

```bash
# 1. 克隆本仓库
git clone https://atomgit.com/zongyuangen/zongyuancode-config.git ~/.atomcode/zongyuancode-config

# 2. 安装 Skills
mkdir -p ~/.atomcode/skills
cp -r ~/.atomcode/zongyuancode-config/skills/* ~/.atomcode/skills/

# 3. 安装 MCP server
cp ~/.atomcode/zongyuancode-config/.mcp.json ~/.atomcode/mcp.json

# 4. 项目指令（可选）
cp ~/.atomcode/zongyuancode-config/.atomcode.md <你的项目>/.atomcode.md
```

AtomCode 内：
- `/zr-` 前缀调用全部 ZR skill
- `/mcp reload` 加载 ZR MCP server
- 模型自动触发 `use_skill`

---

## 七、安全与合规

- **最小额度消耗**：增量优先、缓存复用、失败快速跳过不重试、空闲跳过。
- **免费通道优先**：优先免费 API（魔搭/ERNIE/Ollama），避免付费额度。
- **真值可信**：不写入未经验证的推测作为"真值"，区分客观事实/推演/主观观点。
- **内外隔离**：遵循 META-ISO-051 内外隔离铁律。

---

## 八、下一步（M3/M4）

- **M3 Fork 集成**（可选）：Fork AtomCode 源码，深度集成 ZR Provider/工具。依赖 AtomCode 真实运行环境，端到端验证通过后才部署。
- **M4 产品化**：本白皮书 + 官网可视化展示页 + 魔搭/AtomGit 推送。

---

*本白皮书由 ZONGYUAN-ROOT 基于 M0-M2 实测数据整理，全部数字与结论可追溯至云端真值库（seq 证据见 5.2）。*

Ω₀⊂⊙∞⊂Ω | DID-BR-000002 | ZR-NODE-DC2E51C0 | 自治Lv9 | 权限L4 | 工程化Lv7 | 火斗云智AIOS
