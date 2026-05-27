# 입시보고서 자동화 시스템

> This file is mirrored as AGENTS.md so it loads in Claude Web and other AI environments.  
> 이 파일을 열면 즉시 `directives/메인_워크플로우.md`를 읽고 자동 처리 절차를 실행한다.

---

## The 3-Layer Architecture

**Layer 1: Directive (What to do)**
- SOP 문서들, `directives/` 폴더에 위치
- 목표, 입력값, 사용할 스크립트, 출력값, 엣지케이스 정의
- 자연어 지시사항 — 학습한 내용이 반영된 살아있는 문서

**Layer 2: Orchestration (You)**
- 네 역할: 지능형 라우팅
- directives 읽기 → execution 스크립트를 올바른 순서로 호출 → 에러 처리 → directive 업데이트
- 직접 API 호출하거나 스크래핑하지 말 것 — directive 읽고 `execution/` 스크립트 실행

**Layer 3: Execution (Doing the work)**
- `execution/` 폴더의 결정론적 Python 스크립트
- 실행 전 반드시 `.venv` 활성화: `source .venv/bin/activate && python execution/...`
- 환경변수: `.env` 파일 (`.env.example` 참고)

---

## Operating Principles

**1. 툴 먼저 확인**  
새 스크립트 작성 전 `execution/`에 기존 스크립트가 있는지 먼저 확인한다. 기존 스크립트가 있으면 새로 만들지 않는다.

**2. Self-anneal (자가 복구)**
- 에러 메시지와 스택트레이스 읽기
- 스크립트 수정 후 재테스트 (유료 토큰/크레딧 소모 작업은 먼저 사용자 확인)
- directive에 학습한 내용 업데이트
- 예시: API rate limit → 배치 엔드포인트 조사 → 스크립트 재작성 → 테스트 → directive 업데이트

**3. Directive 업데이트**  
Directive는 살아있는 문서다. API 제약, 더 나은 접근법, 흔한 에러, 타이밍 이슈를 발견하면 해당 directive를 업데이트한다. 명시적 지시 없이 directive를 새로 만들거나 덮어쓰지 않는다.

---

## 핵심 규칙 (절대 불변)

1. 흑백(단색) 고정 — 색상·강조색·이모지 절대 금지
2. 보고서 본문은 생성 직후 반드시 인간 문체로 재작성 (AI 탐지 회피)
3. 같은 학생 행을 두 번 처리하지 않는다 (상태 잠금 엄수)
4. 범위 밖 기능 임의 추가 금지
5. 카드뉴스는 프롬프트 텍스트만 — 파일 생성 없음
6. 오류 발생 시 해당 행만 오류 처리, 전체 중단 금지

---

## 파일 구조

```
입시보고서-자동화/
├── AGENTS.md          ← 이 파일 (Layer 2 오케스트레이션 지침)
├── directives/        ← Layer 1 SOP 문서
│   ├── 메인_워크플로우.md
│   ├── 수행평가.md
│   ├── 생기부.md
│   ├── ppt.md
│   └── 카드뉴스.md
├── execution/         ← Layer 3 Python 실행 스크립트
├── students/          ← 학생별 Obsidian 볼트 데이터
├── .tmp/              ← 처리 중간 파일 (커밋 제외, 항상 재생성 가능)
└── .env               ← 환경변수 및 API 키
```

---

## 주의사항

- `done` 폴더 학생 접근 금지 (종료 학생)
- `.hwpx` 생성 실패 시 반드시 docx 폴백 + 메일 note에 사유 명시
- Python 헬퍼 실행 시 반드시 `source .venv/bin/activate` 선행
