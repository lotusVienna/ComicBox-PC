# ComicBox-PC

Windows 桌面客户端独立源码包。

## 包含
- `comicbox/`：桌面客户端 Python 源码
- `assets/`：桌面端图标资源
- `installer/`：Inno Setup 安装脚本
- `tests/`：桌面客户端测试
- `ComicBox.spec`、`build_windows.bat`：Windows 打包构建
- `run.py`、`reader_run.py`：桌面端启动入口
- `requirements.txt`：桌面端依赖
- `.github/`：原仓库 GitHub 工作流/配置（需迁移后检查触发条件）

## 排除
- `server/`：ComicBox Web / Docker 服务端源码
- `docker-compose.yml`：服务器部署配置

## 注意
本包从用户提供的 ComicBox-main 源码 ZIP 中拆分，未修改桌面端业务代码。
尚未执行 Windows 环境安装、打包或运行验收。
迁移到独立 GitHub 仓库后，请检查 `.github/workflows` 中是否存在服务器专用工作流，并按 PC 项目调整。
