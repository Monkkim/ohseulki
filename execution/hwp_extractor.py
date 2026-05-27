import subprocess
import tempfile
from pathlib import Path


def extract_hwp_text(hwp_path: str) -> str:
    """LibreOffice를 통해 .hwp 파일을 텍스트로 변환 후 내용 반환."""
    hwp_path = Path(hwp_path)
    if not hwp_path.exists():
        raise FileNotFoundError(f".hwp 파일 없음: {hwp_path}")

    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            [
                "libreoffice",
                "--headless",
                "--convert-to", "txt:Text",
                "--outdir", tmpdir,
                str(hwp_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            raise RuntimeError(f"LibreOffice 변환 실패: {result.stderr[:500]}")

        txt_file = Path(tmpdir) / hwp_path.with_suffix(".txt").name
        if not txt_file.exists():
            raise RuntimeError("변환된 .txt 파일을 찾을 수 없음")

        return txt_file.read_text(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python scripts/hwp_extractor.py <hwp_path>")
        sys.exit(1)
    print(extract_hwp_text(sys.argv[1]))
