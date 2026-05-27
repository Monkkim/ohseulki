from __future__ import annotations

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path
from typing import List, Optional


def build_docx(
    title: str,
    content: str,
    output_path: str,
    activity_box: str = "",
    references: Optional[List[str]] = None,
) -> str:
    """
    흑백 .docx 생성.
    - title: 제목
    - content: 본문 (마크다운 헤딩 ## ### 지원)
    - activity_box: [활동 정리] 박스 텍스트 (표지 하단)
    - references: 참고자료 목록 (번호 자동 부여)
    """
    doc = Document()

    # 기본 스타일: 흑백 고정
    style = doc.styles["Normal"]
    font = style.font
    font.name = "맑은 고딕"
    font.size = Pt(11)

    # 제목
    heading = doc.add_heading(title, level=1)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 본문 파싱 (## → h2, ### → h3, 빈줄 → 새 문단)
    for line in content.split("\n"):
        if line.startswith("### "):
            doc.add_heading(line[4:], level=3)
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)
        elif line.strip() == "":
            doc.add_paragraph()
        else:
            doc.add_paragraph(line)

    # [활동 정리] 박스
    if activity_box:
        doc.add_page_break()
        box_para = doc.add_paragraph()
        box_run = box_para.add_run(f"[활동 정리]\n{activity_box}")
        box_run.bold = True
        pPr = box_para._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        for side in ("top", "left", "bottom", "right"):
            border = OxmlElement(f"w:{side}")
            border.set(qn("w:val"), "single")
            border.set(qn("w:sz"), "6")
            border.set(qn("w:space"), "4")
            border.set(qn("w:color"), "000000")
            pBdr.append(border)
        pPr.append(pBdr)

    # 참고자료
    if references:
        doc.add_heading("참고자료", level=2)
        for i, ref in enumerate(references, 1):
            doc.add_paragraph(f"{i}. {ref}")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)
    return output_path


if __name__ == "__main__":
    import sys, argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--content-file", required=True, help="본문 텍스트 파일 경로")
    parser.add_argument("--output", required=True, help="출력 .docx 경로")
    parser.add_argument("--activity-box", default="", help="[활동 정리] 내용")
    parser.add_argument("--references-file", default="", help="참고자료 한 줄씩 텍스트 파일")
    args = parser.parse_args()

    content = Path(args.content_file).read_text(encoding="utf-8")
    refs = []
    if args.references_file and Path(args.references_file).exists():
        refs = [l.strip() for l in Path(args.references_file).read_text(encoding="utf-8").splitlines() if l.strip()]

    result = build_docx(args.title, content, args.output, args.activity_box, refs or None)
    print(result)
