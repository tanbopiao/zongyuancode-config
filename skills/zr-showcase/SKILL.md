---
name: zr-showcase
description: 多平台成果推送：将新技术白皮书/成果同步推送魔搭(ModelScope)、AtomGit、Gitee、GitHub、官网，完成对外展示
---

## 何时使用

当用户说"对外展示"、"推送魔搭"、"同步AtomGit"、"发布到官网"、"分享成果"、"zr-showcase"时使用。

## 步骤

1. 明确展示对象：确认要推送的成果（白皮书/项目/数据资产）与目标平台。
2. 逐平台推送：
   - **官网**：SSH 部署 HTML 展示页到 huodouai.com（密钥 zr_cloud_ed25519 → 123.207.202.158）。
   - **魔搭(ModelScope)**：创建/更新数据集或模型卡片，系列主题合并增量更新不新开。
   - **AtomGit**：推送代码/文档到 zongyuangen 账号仓库（git@atomgit.com:zongyuangen/...）。
   - **Gitee / GitHub**：按既有 remote 推送。
3. 验证每个平台的访问链接（HTTP 200 / 页面可达）。
4. 调用 ZR MCP 工具 `zr_truth_report` 上报展示同步真值（key: `SHOWCASE.<平台>.<日期>`）。
5. 交付：各平台链接清单 + 验证结果 + 上报回执。

## 规则

- 海外不可达平台（Hugging Face / Kaggle）跳过并说明原因，聚焦国内可达平台。
- 每个平台链接必须实际验证，不提供未验证的"假链接"。
- 推送失败快速跳过不重试，如实报告失败平台。
