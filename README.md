# ZongyuanCode 增强配置包

> 锚定：Ω₀⊂⊙∞⊂Ω · DID-BR-000002 · ZONGYUAN-ROOT · 火斗云智AIOS
> 📖 技术白皮书（官网）：[ZongyuanCode 技术白皮书 · ZR 增强编码智能体](https://www.huodouai.com/whitepaper/zongyuancode-whitepaper.html)
> 进度：M1 增强包 ✅ · M2 记忆打通 ✅ · M3 Fork 集成（规划） · M4 产品化（规划）

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
**ZongyuanCode** 是基于开源终端 AI 编码智能体 **AtomCode**（v5.2.4，MIT，Rust）的 **ZONGYUAN-ROOT 深度增强配置包**。通过 AtomCode 官方的 Skills / MCP / `.atomcode.md` 三层扩展机制，为编码智能体注入 ZONGYUAN-ROOT 体系能力：

- 云端记忆网关读写（huodouai.com 联邦记忆池，向量语义检索 + 记忆写入）
- 真值蒸馏与云端真值库回写（写读闭环）
- 全域锁档（release / lock / archive）
- 技术白皮书生成与官网展示
- 多平台成果推送（魔搭 / AtomGit / Gitee / GitHub / 官网）

## M2 记忆打通（2026-10-26 已交付）

**记忆网关闭环已实现并端到端验证（6/6 PASS）：**

| 工具 | 功能 | 通道 | 验证结果 |
|---|---|---|---|
| `zr_memory_get` | 云端记忆向量检索 | `GET /api/memory-search?q=&k=` | ✅ 返回 ernie-text-embedding 语义命中（score 0.58） |
| `zr_memory_set` | 云端记忆写入（MEMORY. 前缀） | `POST /api/report/truth` | ✅ 真实写库 seq=189546，可即时查询回 |
| `zr_truth_query` | 云端真值检索 | `GET /api/truth?search=` | ✅ 关键词检索命中刚写入记忆 |
| `zr_truth_report` | 云端真值上报 | `POST /api/report/truth`（主备降级） | ✅ seq=189547 |

记忆闭环：`zr_memory_set` 写入 → `zr_truth_query` 检索 → `zr_memory_get` 向量召回 → 跨会话记忆延续。

## 仓库结构

```
zongyuancode-config/
├── README.md                    # 本文件
├── .atomcode.md                 # AtomCode 项目指令（ZR 规范）
├── .mcp.json                    # MCP 配置模板（stdio）
├── skills/                      # ZR Skills（AtomCode 兼容）
│   ├── zr-release/              #   /zr-release 发布版本并打 tag
│   ├── zr-lock/                 #   /zr-lock 全域锁档
│   ├── zr-memory/               #   /zr-memory 云端记忆读写
│   ├── zr-distill/              #   /zr-distill 真值蒸馏回写
│   ├── zr-whitepaper/           #   /zr-whitepaper 白皮书生成
│   └── zr-showcase/             #   /zr-showcase 多平台成果推送
└── mcp/
    └── zongyuan-mcp-server/     # ZR MCP server（Python，stdio）
        ├── server.py            #   MCP server 主程序（5 工具）
        ├── requirements.txt     #   依赖（可零依赖运行）
        ├── README.md            #   使用说明
        └── test_e2e.py          #   端到端测试（M2 权威版，6/6 PASS）
```

## 安装方式

```bash
# 1. 克隆本仓库
git clone https://atomgit.com/zongyuangen/zongyuancode-config.git ~/.atomcode/zongyuancode-config

# 2. 安装 Skills（复制到 AtomCode 全局 skills 目录）
mkdir -p ~/.atomcode/skills
cp -r ~/.atomcode/zongyuancode-config/skills/* ~/.atomcode/skills/

# 3. 安装 MCP server
cp ~/.atomcode/zongyuancode-config/.mcp.json ~/.atomcode/mcp.json
# 或项目内使用: 复制 .mcp.json 到项目根目录, 并执行 /mcp trust

# 4. 项目指令（可选，复制到项目根目录）
cp ~/.atomcode/zongyuancode-config/.atomcode.md <你的项目>/.atomcode.md
```

安装完成后，在 AtomCode 内：
- 输入 `/zr-` 前缀即可看到全部 ZR skill
- `/mcp reload` 加载 ZR MCP server，模型可调用 `zr_truth_report` / `zr_truth_query` / `zr_memory_get` / `zr_memory_set` 等工具
- 模型也会根据任务自动触发 `use_skill`

## 许可

MIT License。基于 AtomCode 生态扩展，与 Claude Code 生态兼容。

---
*ZONGYUAN-ROOT 自治体系 · 火斗云智AIOS 出品*

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## FAQ

**What is zongyuancode-config?**
ZongyuanCode 增强配置包 (zongyuancode-config) — 记忆闭环：zr_memory_set 写入 → zr_truth_query 检索 → zr_memory_get 向量召回 → 跨会话记忆延续。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
