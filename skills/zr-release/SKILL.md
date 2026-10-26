---
name: zr-release
description: 发布一个新的 ZR 版本：确认 semver、更新 CHANGELOG、打 git tag、生成 release 说明并上报云端
---

## 何时使用

当用户说"发布新版本"、"出一个 release"、"打 tag"、"zr-release"、"全域发布"时使用。

## 步骤

1. 用 `git log` 确认上次发布以来的改动，汇总变更点。
2. 让用户确认 semver 版本号（patch / minor / major）。
3. 更新 `CHANGELOG.md`，新增对应版本条目（格式：`## [版本号] - 日期` + 变更列表）。
4. 运行构建/测试（`cargo test` 或项目对应命令），确保通过。
5. 创建 git tag `v<version>` 并附发布说明。
6. 推送 tag 到远程：`git push origin v<version>`。
7. 生成 release 摘要（版本号 / 日期 / 变更点 / commit hash）。
8. 调用 ZR MCP 工具 `zr_truth_report` 上报 release 真值到云端（key: `RELEASE.<项目名>.<版本号>`）。

## 规则

- 版本号必须符合 semver（主版本.次版本.补丁）。
- 不允许绕过测试，任何失败都必须先修复。
- 发布失败时，回滚所有本地 tag 和 changelog 改动。
- 上报云端失败不阻塞本地发布，但必须在交付说明中标注。
