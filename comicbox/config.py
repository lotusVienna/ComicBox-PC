"""Public application configuration (never place secrets in this file)."""

# Private source repository. These values are informational only; the updater
# deliberately does not call the GitHub API or embed a GitHub access token.
GITHUB_OWNER = "lotusVienna"
GITHUB_REPO = "ComicBox-PC"

# Public HTTPS endpoint serving the update manifest. Configure this after the
# update hosting endpoint (e.g. a Cloudflare R2 custom domain) is deployed.
# Example: https://updates.example.com/comicbox/pc/latest.json
UPDATE_MANIFEST_URL = ""

RELEASE_ASSET_NAME = "ComicBox-Setup.exe"
UPDATE_CONNECT_TIMEOUT = 10
UPDATE_DOWNLOAD_TIMEOUT = 60
UPDATE_MAX_BYTES = 500 * 1024 * 1024
