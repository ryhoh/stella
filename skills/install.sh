#!/usr/bin/env bash
# install.sh — ~/stella/skills の library から ~/.claude/skills/ へスキルを配置する。
# 使い方:
#   ./install.sh <skill-name>    # 指定スキルを install (or update)
#   ./install.sh --all           # library にある全スキルを install
#
# 設計:
# - library は git管理の source-of-truth。~/.claude/skills/ は使い捨ての作業コピー
# - 毎回書き込むとOSユーザー共通ディレクトリで同時実行時に壊れるリスクがあるため、
#   (1) 内容が同一ならスキップ、(2) 違う場合はステージング+renameでアトミック置換

set -euo pipefail

LIBRARY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${HOME}/.claude/skills"

install_one() {
  local name="$1"
  local src="${LIBRARY_DIR}/${name}"
  local dst="${TARGET_DIR}/${name}"

  if [[ ! -d "${src}" ]]; then
    echo "error: skill '${name}' not found in library (${src})" >&2
    return 1
  fi

  mkdir -p "${TARGET_DIR}"

  # (1) skip if content is already identical (1ファイル単位の差分も検知する)
  if [[ -d "${dst}" ]] && diff -rq "${src}" "${dst}" >/dev/null 2>&1; then
    echo "up-to-date: ${name}"
    return 0
  fi

  # (2) stage + rename for atomic-ish replacement
  local staging="${TARGET_DIR}/.${name}.new.$$"
  local retired="${TARGET_DIR}/.${name}.old.$$"
  rm -rf "${staging}" "${retired}"
  cp -R "${src}" "${staging}"

  if [[ -d "${dst}" ]]; then
    mv "${dst}" "${retired}"
  fi
  mv "${staging}" "${dst}"
  rm -rf "${retired}"

  echo "installed: ${name}"
}

if [[ $# -eq 0 ]]; then
  echo "usage: $0 <skill-name> | --all" >&2
  exit 1
fi

if [[ "$1" == "--all" ]]; then
  for dir in "${LIBRARY_DIR}"/*/; do
    [[ -f "${dir}/SKILL.md" ]] || continue
    install_one "$(basename "${dir}")"
  done
else
  install_one "$1"
fi
