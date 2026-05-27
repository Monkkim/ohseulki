"""
lxml 기반 최소 .hwpx 생성기.
HWPX는 ZIP 컨테이너 + XML 파일들로 구성.
복잡한 서식(표, 수식)은 docx_builder로 폴백할 것.
"""
import zipfile
import io
from pathlib import Path

HWPX_NS = "http://www.hancom.co.kr/hwpml/2012/section"


def _make_minimal_hwpx(title: str, paragraphs: list[str]) -> bytes:
    """최소 유효한 .hwpx ZIP 바이트 생성."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(zipfile.ZipInfo("mimetype"), "application/hwp+zip")

        hpf_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<hpf:HWPMLPackageList xmlns:hpf="http://www.hancom.co.kr/hwpml/2012/core">'
            '<hpf:HWPMLPackage itemID="Contents/section0.xml" mediaType="application/xml"/>'
            '</hpf:HWPMLPackageList>'
        )
        zf.writestr("Contents/content.hpf", hpf_xml)

        para_xml_list = []
        for text in [title] + paragraphs:
            escaped = (
                text.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                    .replace('"', "&quot;")
            )
            para_xml_list.append(
                f'<hp:p xmlns:hp="{HWPX_NS}">'
                f'<hp:run><hp:t>{escaped}</hp:t></hp:run>'
                f'</hp:p>'
            )

        section_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            f'<hp:sec xmlns:hp="{HWPX_NS}">'
            + "".join(para_xml_list)
            + "</hp:sec>"
        )
        zf.writestr("Contents/section0.xml", section_xml)

    return buf.getvalue()


def build_hwpx(
    title: str,
    content: str,
    output_path: str,
    activity_box: str = "",
) -> str:
    """
    흑백 .hwpx 생성. 색상 미지정 (기본 검은색).
    [활동 정리] 박스는 텍스트로 마지막에 추가.
    """
    paragraphs = list(content.split("\n"))
    if activity_box:
        paragraphs += ["", "[활동 정리]", activity_box]

    hwpx_bytes = _make_minimal_hwpx(title, paragraphs)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_bytes(hwpx_bytes)
    return output_path


if __name__ == "__main__":
    import sys, argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--content-file", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--activity-box", default="")
    args = parser.parse_args()

    content = Path(args.content_file).read_text(encoding="utf-8")
    result = build_hwpx(args.title, content, args.output, args.activity_box)
    print(result)
