# 입시보고서 자동화 시스템 — 핸드오프 문서

> **작성일:** 2026-05-23  
> **작성자:** Michael (Davenport AI)  
> **클라이언트:** 오슬기 대표 (입시해커 컨설팅)  
> **프로젝트 루트:** `/Users/user/My Workspace/ohseulki/입시보고서-자동화/`

---

## 1. 세션 요약

이번 세션에서 완료된 작업:

1. **gstack v1.43.3.0 업그레이드** (v0.16.2.0 → v1.43.3.0)
2. **PRD 분석 및 구현 계획 수립** (`/Users/user/.claude/plans/prd-floofy-candle.md`)
3. **입시보고서 자동화 시스템 전체 구현** (14개 태스크, 14개 커밋)
4. **아키텍처 리팩토링** — Anthropic API 직접 호출 제거, Claude Code 자체 추론으로 전환

---

## 2. 시스템 개요

학생이 Google Form을 제출하면 **Claude Code 자체가** 보고서를 생성해서 Google Drive에 저장하고 클라이언트(슬기쌤)에게 이메일을 보내는 자동화 시스템.

> **핵심 아키텍처:** Python 스크립트는 문서 생성·Drive 업로드·Sheet 조작 등 기계적 작업만 담당. AI 추론(보고서 작성, 휴머나이즈, 이미지 판독)은 Claude Code 자체 인텔리전스가 수행 → **별도 Anthropic API 키 불필요**

### 핵심 플로우

```
Google Form 제출
       ↓
Google Sheet 누적 (상태열=빈칸)
       ↓
scheduler.py 5분마다 폴링
       ↓
미처리 행 발견 → 상태 "처리중"으로 잠금
       ↓
students/{이름}/ Obsidian 볼트 읽기
       ↓
과제 양식 파일 처리 (.hwp → LibreOffice, 사진 → Claude Vision)
       ↓
Claude API로 보고서 생성 (작업 종류에 따라 분기)
       ↓
휴머나이저 처리 (AI 탐지 회피)
       ↓
문서 파일 생성 (.hwpx/.docx/.pptx/.txt)
       ↓
Google Drive 학생 폴더에 업로드
       ↓
Gmail로 완료 알림 + 폴더 링크 발송
       ↓
Sheet 상태 "완료" + 링크 기록
```

---

## 3. 구현된 파일 목록

### 핵심 파일

| 파일 | 역할 |
|------|------|
| `CLAUDE.md` | 두뇌: 13단계 자동 처리 절차 + 핵심 규칙 |
| `run_claude.sh` | Claude Code CLI 실행 진입점 (launchd 호출) |
| `run.sh` | 수동 실행 진입점 |
| `scripts/sheet_manager.py` | Sheets 폴링·잠금·완료·오류 (CLI 지원) |
| `scripts/student_reader.py` | Obsidian 볼트 파일 읽기 |
| `scripts/hwp_extractor.py` | LibreOffice로 .hwp → 텍스트 (CLI 지원) |
| `scripts/image_extractor.py` | 이미지 경로 반환 (Claude Code가 직접 Read) |
| `scripts/docx_builder.py` | 흑백 .docx 생성 (CLI 지원) |
| `scripts/hwpx_builder.py` | 최소 .hwpx 생성 (CLI 지원) |
| `scripts/pptx_builder.py` | 흑백 .pptx 생성 (CLI 지원) |
| `scripts/drive_manager.py` | Drive 폴더 찾기 + 업로드 (CLI 지원) |
| `scripts/mail_sender.py` | Gmail 완료 알림 (CLI 지원) |
| `.claude/skills/수행평가.md` | 탐구보고서 작성 스킬 |
| `.claude/skills/생기부.md` | 세특 작성 스킬 |
| `.claude/skills/ppt.md` | PPT 내용 생성 스킬 (JSON 출력) |
| `.claude/skills/카드뉴스.md` | 카드뉴스 프롬프트 생성 스킬 |
| `.mcp.json` | Google Workspace CLI + filesystem MCP |
| `launchd/com.ohseulki.report-scheduler.plist` | macOS 5분 간격 자동 실행 |

> **삭제된 파일:** `scripts/report_generator.py`, `scripts/humanizer.py`, `scripts/scheduler.py` — Claude Code 자체가 담당

### 지원 파일

| 파일 | 역할 |
|------|------|
| `requirements.txt` | Python 의존성 |
| `.env.example` | 환경변수 템플릿 |
| `run.sh` | 수동 1회 실행 진입점 |
| `students/_템플릿/` | 학생 Obsidian 볼트 템플릿 4개 파일 |

---

## 4. 작업 종류별 출력 형식

| 작업 종류 | Form 드롭다운 값 | 출력 파일 | 폴백 |
|---------|--------------|---------|------|
| 수행평가 | `수행평가` | `{이름}_수행평가.hwpx` | `.docx` |
| 생기부 | `생기부` | `{이름}_생기부.docx` | — |
| PPT | `PPT` | `{이름}_PPT.pptx` | — |
| 카드뉴스 | `카드뉴스` | `{이름}_카드뉴스_프롬프트.txt` | — |

---

## 5. 커밋 이력

```
d444ce0 refactor: Claude Code 직접 추론으로 아키텍처 변경 (anthropic API 제거)
704158e docs: 세션 핸드오프 문서 작성 (2026-05-23)
be75989 chore: launchd 스케줄러 (5분 간격 자동 실행)
dd35973 chore: MCP 설정 (Google Workspace CLI + filesystem)
9610d55 docs: CLAUDE.md 두뇌 파일 (규칙, 작업 종류, 실행법)
0598025 feat: 메인 스케줄러 (폴링, 잠금, 오류 격리)
a73e434 feat: Google Drive 업로드 + Gmail 완료 알림
c554f26 feat: 4가지 작업 종류별 보고서 생성 엔진 + 스킬 파일
efb1c46 feat: 흑백 .pptx 빌더 (발표자 노트, 출처)
44ede89 feat: lxml 기반 최소 .hwpx 빌더 (docx 폴백 경고 포함)
6f334ed feat: 흑백 .docx 빌더 (활동정리 박스, 참고자료)
de0654d feat: .hwp LibreOffice 추출 + 이미지 Vision 판독
4c26a2f feat: Obsidian 볼트 학생 데이터 읽기
e772e1c feat: Google Sheets 연동 (상태 잠금 포함)
099dd09 chore: project skeleton for 입시보고서 자동화
```

---

## 6. 클라이언트 착수 전 체크리스트

### 필수 제공 항목

- [ ] **Google Service Account JSON** → `credentials/service_account.json` 배치
- [ ] **Google Sheet ID** → `.env`의 `SHEET_ID`
- [ ] **Google Drive 메인 폴더 ID** → `.env`의 `DRIVE_MAIN_FOLDER_ID` (현재: `1eqOnM9ZZr5JxMlLwt9ngombjkeh6Ks4E`)
- [ ] **클라이언트 이메일** → `.env`의 `CLIENT_EMAIL`
- [ ] **Google Sheet에 상태 열(I), 결과폴더링크 열(J) 수동 추가**
- [ ] **Form 드롭다운 옵션을 정확히** `수행평가`, `생기부`, `PPT`, `카드뉴스` **로 설정**

> **Anthropic API 키 불필요** — Claude Code 자체 구독 요금제로 처리

### 선택 항목

- [ ] **Gmail Sender** → `.env`의 `GMAIL_SENDER` (미설정 시 CLIENT_EMAIL 사용)

---

## 7. 초기 실행 절차

```bash
# 1. 프로젝트로 이동
cd "/Users/user/My Workspace/ohseulki/입시보고서-자동화"

# 2. .env 파일 생성 및 값 입력
cp .env.example .env
# .env 파일을 열어서 실제 값으로 채우기

# 3. Google Service Account JSON 파일 배치
# credentials/service_account.json

# 4. 테스트 실행 (1회)
./run.sh

# 5. launchd 자동 등록 (5분 간격)
cp launchd/com.ohseulki.report-scheduler.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.ohseulki.report-scheduler.plist

# 6. 동작 확인
tail -f /tmp/report-scheduler.log
```

---

## 8. 학생 데이터 추가 방법

```bash
# 새 학생 폴더 생성 (템플릿 복사)
cp -r students/_템플릿 "students/김규빈"

# 파일 채우기
# students/김규빈/프로필.md  ← 학교, 학년, 성별, 희망학과/대학, 내신
# students/김규빈/생기부.md  ← 기존 세특 이력, 주요 탐구
# students/김규빈/상담내역.md ← 최근 상담 기록
# students/김규빈/말투.md    ← 자주 쓰는 표현, 어투
```

> Form의 **학생 이름** 입력값이 `students/` 폴더명과 **정확히 일치**해야 합니다.

---

## 9. 알려진 제약사항 및 향후 과제

### 현재 제약

| 항목 | 상태 | 비고 |
|------|------|------|
| .hwpx 서식 | 최소 구현 (텍스트만) | 표/이미지 삽입은 미지원, docx 폴백 |
| 복잡 LaTeX 수식 렌더 | UNVERIFIED | 실측 필요, 실패 시 이탤릭 텍스트로 표시 |
| 학교 양식 100% 복제 | 범위 밖 | 참조 .hwpx 파일 필요 (후속 과제) |
| PPT 파일 (.pptx) | 기본 구현 | 프리텐다드 폰트 미설치 시 시스템 폰트로 대체 |

### 후속 과제 (2차 범위)

- PPT / 카드뉴스 실제 제작 (현재 카드뉴스는 프롬프트만)
- 학생 개인 전담 AI 비서
- 주간 브리핑 자동화
- 학교 양식 hwpx 복제 (클라이언트에서 참조 .hwpx 제공 시)

---

## 10. 구현 계획서 위치

전체 구현 계획서: `/Users/user/.claude/plans/prd-floofy-candle.md`

PRD 원문: 이번 세션 대화에서 제공된 `입시해커_컨설팅_운영매뉴얼.md` 기반
