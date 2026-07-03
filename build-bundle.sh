#!/usr/bin/env bash
# Build the wiki-mixin v1.0 deliverable: a single self-extracting markdown file.
#
# Output: mix-in/dist/wiki-mixin-INSTALL.md
#
# This script stages the canonical files, zips them, base64-encodes
# the zip, and embeds it inside bundle-header.md between the
# `<!-- BASE64-ZIP-PAYLOAD-BEGIN -->` and `<!-- BASE64-ZIP-PAYLOAD-END -->`
# markers that the user's PowerShell snippet looks for.
#
# Requires: bash, zip, base64. All present by default on macOS and
# Linux. On Windows, run under WSL or Git Bash.

set -euo pipefail

MIXIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAGING="${MIXIN_DIR}/_staging"
DIST="${MIXIN_DIR}/dist"
OUT="${DIST}/wiki-mixin-INSTALL.md"
TMP_ZIP="$(mktemp -t wiki-mixin-bundle.XXXXXX).zip"

VERSION="v2.0"   # v2.0 emits OKF-S v0.2 (adds the .okf/ toolchain); v1.0 was the G3 Karpathy wiki

echo "wiki-mixin builder ${VERSION}"
echo "  source:  ${MIXIN_DIR}"
echo "  staging: ${STAGING}"
echo "  output:  ${OUT}"

# 1. Clean staging
rm -rf "${STAGING}"
mkdir -p "${STAGING}/schema/playbooks" \
         "${STAGING}/schema/templates" \
         "${STAGING}/.okf" \
         "${STAGING}/prompts" \
         "${STAGING}/commands"

# 2. Copy canonical content
echo "Staging schema..."
cp "${MIXIN_DIR}/schema/playbooks/"*.md "${STAGING}/schema/playbooks/"
cp "${MIXIN_DIR}/schema/templates/"*.md "${STAGING}/schema/templates/"

echo "Staging OKF-S v0.2 toolchain (.okf/)..."
cp "${MIXIN_DIR}/schema/okf-lint.py"     "${STAGING}/.okf/"
cp "${MIXIN_DIR}/schema/okf-scaffold.py" "${STAGING}/.okf/"
cp "${MIXIN_DIR}/schema/okf-render.py"   "${STAGING}/.okf/"
cp "${MIXIN_DIR}/schema/OKF-S-v0.2.md"   "${STAGING}/.okf/"

echo "Staging project-level files..."
cp "${MIXIN_DIR}/AGENTS-block.md"  "${STAGING}/"
cp "${MIXIN_DIR}/tags-starter.md"  "${STAGING}/"
cp "${MIXIN_DIR}/log-starter.md"   "${STAGING}/"
cp "${MIXIN_DIR}/MANIFEST.md"      "${STAGING}/"

echo "Staging Copilot shims..."
cp "${MIXIN_DIR}/harnesses/copilot/copilot-instructions-block.md" "${STAGING}/"
cp "${MIXIN_DIR}/harnesses/copilot/instructions-wiki.md"          "${STAGING}/"
cp "${MIXIN_DIR}/harnesses/copilot/prompts/"*.prompt.md           "${STAGING}/prompts/"

echo "Staging Claude Code shims..."
cp "${MIXIN_DIR}/harnesses/claude-code/CLAUDE-block.md"   "${STAGING}/"
cp "${MIXIN_DIR}/harnesses/claude-code/wiki-CLAUDE.md"    "${STAGING}/"
cp "${MIXIN_DIR}/harnesses/claude-code/commands/"*.md     "${STAGING}/commands/"

# 3. Zip the staging dir (contents only, no top-level dir)
echo "Zipping..."
( cd "${STAGING}" && zip -r -q "${TMP_ZIP}" . )

# 4. Compute size + sha256 for the manifest
ZIP_SIZE=$(wc -c <"${TMP_ZIP}" | tr -d ' ')
if command -v sha256sum >/dev/null 2>&1; then
  ZIP_SHA=$(sha256sum "${TMP_ZIP}" | awk '{print $1}')
elif command -v shasum >/dev/null 2>&1; then
  ZIP_SHA=$(shasum -a 256 "${TMP_ZIP}" | awk '{print $1}')
else
  ZIP_SHA="(sha256 unavailable on this system)"
fi
echo "  zip size: ${ZIP_SIZE} bytes"
echo "  zip sha256: ${ZIP_SHA}"

# 5. Base64 encode (line-wrapped at 76 cols for readability)
echo "Base64 encoding..."
B64_FILE="$(mktemp -t wiki-mixin-b64.XXXXXX)"
# macOS base64 requires -i for input file; GNU base64 accepts a positional arg.
# Pipe through stdin to work cross-platform.
base64 < "${TMP_ZIP}" > "${B64_FILE}"

# 6. Assemble final markdown
mkdir -p "${DIST}"
{
  cat "${MIXIN_DIR}/bundle-header.md"
  echo ""
  echo "## Payload"
  echo ""
  echo "Base64-encoded zip of the wiki-mixin files. Do not edit."
  echo ""
  echo "- size: ${ZIP_SIZE} bytes"
  echo "- sha256: ${ZIP_SHA}"
  echo ""
  echo "<!-- BASE64-ZIP-PAYLOAD-BEGIN -->"
  cat "${B64_FILE}"
  echo "<!-- BASE64-ZIP-PAYLOAD-END -->"
} > "${OUT}"

# 7. Cleanup tmp
rm -f "${TMP_ZIP}" "${B64_FILE}"

# Optionally also keep the zip for debugging
DEBUG_ZIP="${DIST}/wiki-mixin-${VERSION}-staging.zip"
( cd "${STAGING}" && zip -r -q "${DEBUG_ZIP}" . )

OUT_SIZE=$(wc -c <"${OUT}" | tr -d ' ')
echo ""
echo "Built: ${OUT} (${OUT_SIZE} bytes)"
echo "Debug zip: ${DEBUG_ZIP}"
echo ""
echo "Next: dry-run the install in a throwaway project."
echo "  - copy ${OUT} into the test project root"
echo "  - run the PowerShell extraction snippet (or 'unzip ${DEBUG_ZIP} -d _wiki-mixin-staging' on macOS/Linux)"
echo "  - paste the install prompt block into a Copilot/Claude Code chat"
