import hashlib

import pytest

from comicbox import updater
from comicbox.updater import UpdateError


def valid_manifest():
    payload = b"x" * 100_000
    return {
        "version": "0.3.58",
        "url": "https://updates.example.com/ComicBox-Setup.exe",
        "sha256": hashlib.sha256(payload).hexdigest(),
        "size": len(payload),
        "notes": "Bug fixes",
    }


def test_private_repo_does_not_use_github_api(monkeypatch):
    monkeypatch.setattr(updater, "UPDATE_MANIFEST_URL", "")
    with pytest.raises(UpdateError, match="更新服务尚未配置"):
        updater.get_latest_release()


def test_manifest_requires_https(monkeypatch):
    monkeypatch.setattr(updater, "UPDATE_MANIFEST_URL", "http://updates.example.com/latest.json")
    with pytest.raises(UpdateError, match="HTTPS"):
        updater.get_latest_release()


def test_manifest_validates_fields(monkeypatch):
    monkeypatch.setattr(updater, "UPDATE_MANIFEST_URL", "https://updates.example.com/latest.json")
    monkeypatch.setattr(updater, "_read_json", lambda _url: valid_manifest())
    manifest = updater.get_latest_release()
    assert manifest["version"] == "0.3.58"
    assert manifest["size"] == 100_000
    assert len(manifest["sha256"]) == 64


def test_manifest_rejects_bad_hash(monkeypatch):
    data = valid_manifest()
    data["sha256"] = "not-a-hash"
    monkeypatch.setattr(updater, "UPDATE_MANIFEST_URL", "https://updates.example.com/latest.json")
    monkeypatch.setattr(updater, "_read_json", lambda _url: data)
    with pytest.raises(UpdateError, match="SHA-256"):
        updater.get_latest_release()


def test_update_comparison(monkeypatch):
    monkeypatch.setattr(updater, "UPDATE_MANIFEST_URL", "https://updates.example.com/latest.json")
    monkeypatch.setattr(updater, "_read_json", lambda _url: valid_manifest())
    monkeypatch.setattr(updater, "VERSION", "0.3.57")
    assert updater.find_update()["version"] == "0.3.58"
    monkeypatch.setattr(updater, "VERSION", "0.3.58")
    assert updater.find_update() is None


def test_download_rejects_hash_mismatch(monkeypatch, tmp_path):
    data = b"x" * 100_000
    monkeypatch.setattr(updater.tempfile, "gettempdir", lambda: str(tmp_path))
    class Response:
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def read(self, _limit): return data
    monkeypatch.setattr(updater.urllib.request, "urlopen", lambda *_args, **_kwargs: Response())
    info = {
        "url": "https://updates.example.com/file.exe",
        "size": len(data),
        "sha256": "0" * 64,
    }
    with pytest.raises(UpdateError, match="校验失败"):
        updater.download_and_install(info)
