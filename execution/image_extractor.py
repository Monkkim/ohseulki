"""
과제 양식 이미지 파일을 로컬에 저장하고 경로를 반환한다.
AI 판독은 Claude Code의 Read 도구가 직접 수행한다.
"""
from __future__ import annotations

from pathlib import Path


def save_form_image(image_path: str) -> str:
    """이미지 경로를 그대로 반환 (Claude Code가 Read로 직접 판독)."""
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"이미지 파일 없음: {image_path}")
    return str(path.resolve())


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python scripts/image_extractor.py <image_path>")
        sys.exit(1)
    print(save_form_image(sys.argv[1]))
