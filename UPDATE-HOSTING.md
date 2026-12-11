# ComicBox-PC 自动更新托管说明

## 目标架构

- GitHub `lotusVienna/ComicBox-PC`：Private，只保存源码和内部 Release。
- 公共 HTTPS 更新托管：只保存 `latest.json` 和 `ComicBox-Setup.exe`。
- Windows 客户端：匿名读取公开清单和安装包，不包含 GitHub Token。

客户端通过 `comicbox/config.py` 中的 `UPDATE_MANIFEST_URL` 读取清单。该值必须是公开可访问的 HTTPS URL。未配置时，客户端会明确提示更新服务尚未配置，不会错误地报告“当前已是最新版本”。

## latest.json 格式

```json
{
  "version": "0.3.58",
  "url": "https://updates.example.com/comicbox/pc/ComicBox-Setup.exe",
  "sha256": "将安装包的 SHA-256 小写十六进制值填在这里",
  "size": 123456789,
  "notes": "本次更新说明"
}
```

`size` 必须是安装包的精确字节数。`sha256` 必须是 64 位 SHA-256。客户端要求清单和安装包均为 HTTPS，并在运行安装程序前验证文件大小及 SHA-256。

## 发布流程（托管服务配置完成后）

1. 在 Private GitHub 仓库推送版本标签，例如 `v0.3.58`。
2. GitHub Actions 构建 `ComicBox-Setup.exe` 并生成内部 Release。
3. 由受保护的发布流程将安装包上传到公共对象存储（建议 Cloudflare R2 + 自定义 HTTPS 域名）。
4. 生成并上传 `latest.json`，其中包含真实版本号、公开下载 URL、SHA-256 和文件大小。
5. 客户端检查该清单，只有版本高于本机版本时才提示更新。

## 安全边界

- 绝对不要把 GitHub PAT、R2 Secret Access Key 或其他密钥写入客户端源码、EXE、公开 JSON 或仓库。
- 发布凭据只放在 GitHub Actions Secrets 或服务器端密钥存储中。
- 不要将 Private GitHub Release 的 `browser_download_url` 直接作为公开下载地址；匿名客户端无法下载私有资产。
- SHA-256 用于检测下载损坏或清单与文件不匹配。生产环境还应保护更新托管账号、发布流程和 DNS；如需抵御托管端被攻陷，下一阶段应增加签名清单与客户端内置公钥验签。

## 当前状态

客户端代码已切换为公开 JSON 清单模式，但 `UPDATE_MANIFEST_URL` 尚未配置，公开托管和发布上传流程也尚未部署。因此本次源码包完成后，自动更新仍不会真正可用；部署公开更新端点后才能启用。普通阅读功能不受影响。
