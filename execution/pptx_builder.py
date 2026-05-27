from __future__ import annotations

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pathlib import Path
from typing import List

BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(255, 255, 255)


def build_pptx(
    slides_data: List[dict],
    output_path: str,
    font_name: str = "프리텐다드",
) -> str:
    """
    slides_data 형식:
    [{"title": str, "body": str, "note": str, "source": str}, ...]
    흑백 고정, 발표자 노트 필수.
    """
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    slide_layout = prs.slide_layouts[1]  # Title and Content

    for slide_info in slides_data:
        slide = prs.slides.add_slide(slide_layout)

        # 흰 배경
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = WHITE

        # 제목
        title_shape = slide.shapes.title
        title_shape.text = slide_info.get("title", "")
        for para in title_shape.text_frame.paragraphs:
            for run in para.runs:
                run.font.name = font_name
                run.font.size = Pt(28)
                run.font.bold = True
                run.font.color.rgb = BLACK

        # 본문
        body_shape = slide.placeholders[1]
        tf = body_shape.text_frame
        tf.word_wrap = True
        tf.text = slide_info.get("body", "")
        for para in tf.paragraphs:
            for run in para.runs:
                run.font.name = font_name
                run.font.size = Pt(18)
                run.font.color.rgb = BLACK

        # 출처 (하단 텍스트박스)
        source = slide_info.get("source", "")
        if source:
            txBox = slide.shapes.add_textbox(
                Inches(0.5), Inches(6.8), Inches(12), Inches(0.4)
            )
            tf2 = txBox.text_frame
            tf2.text = source
            for para in tf2.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    run.font.color.rgb = BLACK

        # 발표자 노트
        note = slide_info.get("note", "")
        if note:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = note

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    prs.save(output_path)
    return output_path


if __name__ == "__main__":
    import sys, argparse, json

    parser = argparse.ArgumentParser()
    parser.add_argument("--slides-file", required=True, help="JSON 파일 경로")
    parser.add_argument("--output", required=True)
    parser.add_argument("--font", default="프리텐다드")
    args = parser.parse_args()

    slides_data = json.loads(Path(args.slides_file).read_text(encoding="utf-8"))
    result = build_pptx(slides_data, args.output, args.font)
    print(result)
