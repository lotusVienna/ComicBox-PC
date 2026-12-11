# ComicBox-PC 原版 GitHub Releases 更新机制

本版本保留原客户端更新流程：
1. `GET https://api.github.com/repos/lotusVienna/ComicBox-PC-Updates/releases/latest`
2. 比较 `tag_name` 与客户端 `VERSION`
3. 从 Release assets 中查找 `ComicBox-Setup.exe`
4. 下载并调用 Inno Setup 静默安装

## 仓库分工
- `ComicBox-PC`：Private，存放客户端源码。
- `ComicBox-PC-Updates`：Public，只存放版本 Release 和构建产物。

客户端不包含 GitHub Token。公开更新仓库只发布安装包和可分发构建产物，不放源码。

## 首次配置
1. 在 GitHub 创建 `lotusVienna/ComicBox-PC-Updates`，设为 Public。
2. 创建 Fine-grained Personal Access Token：Resource owner 选 `lotusVienna`；Repository access 只选 `ComicBox-PC-Updates`；Repository permissions 中 Contents 设为 Read and write。
3. 在 Private `ComicBox-PC` 仓库打开 Settings -> Secrets and variables -> Actions，新建 Repository secret：`UPDATES_REPO_TOKEN`，填入上一步 Token。
4. 推送本源码到 `ComicBox-PC`。
5. 推送版本标签（例如 `v0.3.58`）触发 Windows 构建，并将 Release 发布到公开更新仓库。

## 安全说明
- Token 仅保存在 GitHub Actions Secret，不写入源码、EXE 或客户端配置。
- 不要把 Token 贴到聊天、提交到 Git 或写进 workflow。
- 不要把 `ComicBox-PC` 源码复制到公开更新仓库。
- 客户端检查更新和下载 Release 资产均为匿名公开访问。

## 验证
公开更新仓库发布正式 Release，确保包含 `ComicBox-Setup.exe`。客户端即可通过原有更新流程检查新版本。
