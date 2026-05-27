from __future__ import annotations

from pathlib import Path
from typing import List

STUDENTS_DIR = Path(__file__).parent.parent / "students"


def read_student_data(name: str) -> dict:
    """학생 이름으로 Obsidian 볼트 파일들을 읽어 딕셔너리로 반환."""
    folder = STUDENTS_DIR / name
    if not folder.exists():
        return {
            "found": False,
            "name": name,
            "error": f"students/{name}/ 폴더 없음",
        }

    result = {"found": True, "name": name}
    for filename in ["프로필.md", "생기부.md", "상담내역.md", "말투.md", "작업이력.md"]:
        path = folder / filename
        key = filename.replace(".md", "")
        result[key] = path.read_text(encoding="utf-8") if path.exists() else ""

    return result


def list_students() -> List[str]:
    """볼트의 학생 이름 목록 반환 (숨김 폴더 제외)."""
    return [
        d.name
        for d in STUDENTS_DIR.iterdir()
        if d.is_dir() and not d.name.startswith((".", "_"))
    ]
