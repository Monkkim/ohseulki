"""
Obsidian 볼트의 작업이력.md에 완료된 작업을 기록한다.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

STUDENTS_DIR = Path(__file__).parent.parent / "students"


def append_work_history(
    student_name: str,
    job_type: str,
    concept: str,
    output_type: str,
    drive_link: str,
    note: str = "",
) -> str:
    """
    students/{이름}/작업이력.md 에 작업 완료 항목을 추가.
    파일 없으면 새로 생성.
    """
    folder = STUDENTS_DIR / student_name
    folder.mkdir(parents=True, exist_ok=True)
    history_path = folder / "작업이력.md"

    today = datetime.now().strftime("%Y-%m-%d")
    time_str = datetime.now().strftime("%H:%M")

    entry_lines = [
        f"",
        f"## {today} {time_str} | {job_type}",
        f"",
        f"- **컨셉/방향:** {concept or '(미입력)'}",
        f"- **출력 형식:** {output_type}",
        f"- **결과물:** [{drive_link}]({drive_link})",
    ]
    if note:
        entry_lines.append(f"- **참고:** {note}")

    entry_lines.append("")

    if not history_path.exists():
        history_path.write_text(
            "# 작업 이력\n\n> 완료된 모든 작업이 자동으로 여기에 누적됩니다.\n> 새 보고서 작성 시 이 파일을 먼저 읽어 맥락을 파악합니다.\n",
            encoding="utf-8",
        )

    with history_path.open("a", encoding="utf-8") as f:
        f.write("\n".join(entry_lines))

    return str(history_path)


if __name__ == "__main__":
    import sys, argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--student", required=True)
    parser.add_argument("--job-type", required=True)
    parser.add_argument("--concept", default="")
    parser.add_argument("--output-type", required=True)
    parser.add_argument("--drive-link", required=True)
    parser.add_argument("--note", default="")
    args = parser.parse_args()

    path = append_work_history(
        args.student, args.job_type, args.concept,
        args.output_type, args.drive_link, args.note,
    )
    print(f"기록됨: {path}")
