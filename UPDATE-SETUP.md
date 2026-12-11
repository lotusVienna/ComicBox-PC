# ComicBox-PC：单仓库 GitHub Releases 更新

本方案使用一个公开 GitHub 仓库 `lotusVienna/ComicBox-PC`，保留原有 GitHub Releases 更新机制。

- `comicbox/updater.py`：保留原有 GitHub Releases API 检查、版本比较、安装包下载和 Inno Setup 静默安装逻辑。
- `comicbox/config.py`：更新检查目标设为 `lotusVienna/ComicBox-PC`。
- `.github/workflows/release.yml`：保留原有工作流，在向本仓库推送 `v*` 标签时构建并发布 GitHub Release。
- 不需要第二个更新仓库、R2、跨仓库 Token 或公开更新 JSON。

## 使用方法

1. 将本源码上传到公开仓库 `lotusVienna/ComicBox-PC`。
2. 确认 GitHub Actions 已启用。
3. 推送一个版本标签（例如 `v0.3.58`）。
4. Actions 构建成功后，在同一仓库的 Releases 中发布 `ComicBox-Setup.exe`。
5. 客户端通过同一仓库的 GitHub API 检查最新 Release 并下载安装包。

注意：公开仓库意味着仓库中的源码和历史提交对所有人可见。客户端在线更新是否成功，仍需在 GitHub 上完成一次 Release 发布并进行 Windows 实机测试。
