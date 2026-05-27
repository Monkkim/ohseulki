#!/bin/bash
# Claude Code CLI로 입시보고서 자동화 1회 실행
# launchd가 5분마다 이 스크립트를 호출한다.

set -e
cd "$(dirname "$0")"

# .env 로드
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

# venv 활성화 (Python 헬퍼 스크립트용)
source .venv/bin/activate

# Claude Code CLI 실행
# CLAUDE.md를 읽고 워크플로우를 자동 실행한다
claude --dangerously-skip-permissions \
  --print \
  "CLAUDE.md의 [자동 처리 절차]를 실행해서 Google Sheet의 미처리 보고서를 처리하세요. 처리할 행이 없으면 '미처리 없음'만 출력하고 종료하세요."
