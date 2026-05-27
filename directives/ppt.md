# Directive: PPT 슬라이드 작성

## Goal
수행평가 발표용 PPT 슬라이드 내용과 발표자 노트를 작성한다.

## Inputs
- 학생 프로필 (`students/{학생이름}/프로필.md`)
- 말투 특징 (`students/{학생이름}/말투.md`)
- 작업이력 (`students/{학생이름}/작업이력.md`)
- 과제 양식 내용, 컨셉·방향, 과목명

## Tools
- `execution/pptx_builder.py`

## Output
- JSON을 `.tmp/{학생이름}_slides.json`에 저장 후 pptx_builder.py 호출
- 최종 파일: `.tmp/{학생이름}_PPT.pptx`

## Edge Cases
- JSON 형식 오류 시 pptx_builder.py 실패 → JSON 재생성 후 재시도

---

## 작성 규칙 (운영매뉴얼 16장)

- 흰 배경, 검은 글자, 모던·심플
- 발표자 노트: 모든 슬라이드, 학생 말투로 작성
- 슬라이드: 1인당 2~3장
- 슬라이드별 참고자료 하단 기재

## 출력 형식 (반드시 순수 JSON만, 마크다운 코드블록 없이)

```
[
  {
    "title": "슬라이드 제목",
    "body": "본문 내용",
    "note": "발표자 노트 (학생 말투)",
    "source": "출처"
  }
]
```
