"""Secure updater using a public HTTPS JSON manifest.

The client never authenticates to GitHub and contains no private credentials.
The manifest and installer are hosted separately from the private source repo.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .config import (
    RELEASE_ASSET_NAME,
    UPDATE_CONNECT_TIMEOUT,
    UPDATE_DOWNLOAD_TIMEOUT,
    UPDATE_MANIFEST_URL,
    UPDATE_MAX_BYTES,
)
from .version import VERSION

USER_AGENT = "ComicBox-PC-Updater"


class UpdateError(RuntimeError):
    """An update service, manifest, or download error."""


def _version_tuple(value: str) -> tuple[int, ...]:
    match = re.match(r"^\s*v?(\d+(?:\.\d+)*)", value or "")
    if not match:
        return (0,)
    return tuple(int(part) for part in match.group(1).split("."))


def _require_https(url: str, field: str) -> None:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise UpdateError(f"更新配置无效：{field} 必须使用 HTTPS 地址。")


def _read_json(url: str) -> dict:
    _require_https(url, "manifest_url")
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=UPDATE_CONNECT_TIMEOUT) as response:
            raw = response.read(1024 * 1024 + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise UpdateError(f"无法连接更新服务：{exc}") from exc
    if len(raw) > 1024 * 1024:
        raise UpdateError("更新清单超过 1 MB，已拒绝读取。")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise UpdateError("更新服务返回的 JSON 清单无效。") from exc
    if not isinstance(data, dict):
        raise UpdateError("更新清单格式无效。")
    return data


def get_latest_release() -> dict:
    """Read and validate the latest public update manifest."""
    if not UPDATE_MANIFEST_URL.strip():
        raise UpdateError(
            "更新服务尚未配置。Private GitHub 仓库不能直接供客户端匿名检查更新；"
            "需要先部署公开 HTTPS 更新清单和安装包存储。"
        )
    manifest = _read_json(UPDATE_MANIFEST_URL.strip())
    required = ("version", "url", "sha256", "size")
    missing = [key for key in required if key not in manifest]
    if missing:
        raise UpdateError("更新清单缺少字段：" + ", ".join(missing))

    version = str(manifest["version"]).strip()
    if not version or _version_tuple(version) == (0,):
        raise UpdateError("更新清单中的版本号无效。")
    url = str(manifest["url"]).strip()
    _require_https(url, "url")
    sha256 = str(manifest["sha256"]).lower().strip()
    if not re.fullmatch(r"[0-9a-f]{64}", sha256):
        raise UpdateError("更新清单中的 SHA-256 校验值无效。")
    try:
        size = int(manifest["size"])
    except (TypeError, ValueError) as exc:
        raise UpdateError("更新清单中的文件大小无效。") from exc
    if size < 100_000 or size > UPDATE_MAX_BYTES:
        raise UpdateError("更新安装包大小超出允许范围。")

    manifest["version"] = version.lstrip("v")
    manifest["url"] = url
    manifest["sha256"] = sha256
    manifest["size"] = size
    return manifest


def find_update() -> dict | None:
    manifest = get_latest_release()
    if _version_tuple(manifest["version"]) <= _version_tuple(VERSION):
        return None
    return manifest


def download_and_install(update: dict) -> None:
    """Download, verify size and SHA-256, then launch the installer."""
    if not isinstance(update, dict):
        raise UpdateError("更新信息无效。")
    url = str(update.get("url", ""))
    _require_https(url, "url")
    expected_size = int(update.get("size", 0))
    expected_hash = str(update.get("sha256", "")).lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
        raise UpdateError("缺少有效的 SHA-256 校验值，已取消安装。")
    if expected_size < 100_000 or expected_size > UPDATE_MAX_BYTES:
        raise UpdateError("更新安装包大小无效，已取消安装。")

    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=UPDATE_DOWNLOAD_TIMEOUT) as response:
            data = response.read(UPDATE_MAX_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise UpdateError(f"更新文件下载失败：{exc}") from exc
    if len(data) != expected_size:
        raise UpdateError("更新文件大小与清单不一致，已取消安装。")
    actual_hash = hashlib.sha256(data).hexdigest()
    if actual_hash != expected_hash:
        raise UpdateError("更新文件 SHA-256 校验失败，已取消安装。")

    update_dir = Path(tempfile.gettempdir()) / "ComicBoxUpdate"
    update_dir.mkdir(parents=True, exist_ok=True)
    installer = update_dir / RELEASE_ASSET_NAME
    installer.write_bytes(data)

    subprocess.Popen(
        [str(installer), "/SILENT", "/CLOSEAPPLICATIONS", "/RESTARTAPPLICATIONS"],
        close_fds=True,
        cwd=str(update_dir),
    )
