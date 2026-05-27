import os
import gspread
from googleapiclient.discovery import build
from dotenv import load_dotenv
try:
    from execution.auth_helper import get_credentials
except ImportError:
    from auth_helper import get_credentials

load_dotenv()

STATUS_COL = 9   # I열 (1-indexed)
LINK_COL = 10    # J열
STATUS_HEADER = "상태"
LINK_HEADER = "결과폴더링크"


def _get_sheet():
    creds = get_credentials()
    client = gspread.authorize(creds)
    return client.open_by_key(os.environ["SHEET_ID"]).worksheet(
        os.environ.get("SHEET_NAME", "설문지 응답 시트1")
    )


def _get_sheets_service():
    return build("sheets", "v4", credentials=get_credentials())


def _ensure_status_columns(sheet) -> None:
    """
    I열(상태), J열(결과폴더링크) 헤더가 없으면 자동 추가.
    폼 응답이 처음 들어올 때 이 열들이 없는 경우를 대비.
    """
    header_row = sheet.row_values(1)
    # 헤더 길이를 9, 10열까지 확장
    if len(header_row) < STATUS_COL or header_row[STATUS_COL - 1] != STATUS_HEADER:
        sheet.update_cell(1, STATUS_COL, STATUS_HEADER)
    if len(header_row) < LINK_COL or header_row[LINK_COL - 1] != LINK_HEADER:
        sheet.update_cell(1, LINK_COL, LINK_HEADER)


def _add_checkboxes(sheet, row_indices: list[int]) -> None:
    """
    주어진 행들의 I열(상태)에 체크박스 데이터 검증을 추가.
    폼 응답 새 행에 체크박스가 없을 때 자동 삽입.
    """
    if not row_indices:
        return
    spreadsheet_id = os.environ["SHEET_ID"]
    sheet_id = sheet.id  # 워크시트 내부 숫자 ID
    service = _get_sheets_service()

    requests = []
    for row_idx in row_indices:
        requests.append({
            "setDataValidation": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": row_idx - 1,   # 0-based
                    "endRowIndex": row_idx,
                    "startColumnIndex": STATUS_COL - 1,  # 0-based
                    "endColumnIndex": STATUS_COL,
                },
                "rule": {
                    "condition": {"type": "BOOLEAN"},
                    "showCustomUi": True,
                }
            }
        })

    service.spreadsheets().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body={"requests": requests},
    ).execute()


def get_pending_rows() -> list[dict]:
    """
    상태 열이 비어있는 행을 반환 (row_idx는 1-based).
    - 상태/링크 헤더가 없으면 자동 추가
    - 새 행에 체크박스가 없으면 자동 삽입
    """
    sheet = _get_sheet()
    _ensure_status_columns(sheet)

    all_values = sheet.get_all_values()
    if not all_values:
        return []

    headers = all_values[0]

    # 헤더 인덱스 동적 탐색 (열 순서 변경에 대비)
    def col_idx(name: str) -> int:
        try:
            return headers.index(name)
        except ValueError:
            return -1

    status_idx = col_idx(STATUS_HEADER)
    pending = []
    new_row_indices = []  # 체크박스 삽입이 필요한 행

    for i, row in enumerate(all_values[1:], start=2):
        # 행이 짧아서 상태 열이 없는 경우도 pending으로 처리
        status_val = row[status_idx].strip() if status_idx >= 0 and status_idx < len(row) else ""
        if status_val == "" or status_val == "FALSE":  # FALSE = 체크박스 미체크 상태
            row_dict = {}
            for j, h in enumerate(headers):
                row_dict[h] = row[j] if j < len(row) else ""
            row_dict["_row_idx"] = i
            # 학생이름이 비어있는 빈 행 스킵
            if not row_dict.get("학생 이름", "").strip():
                continue
            pending.append(row_dict)
            new_row_indices.append(i)

    # 새 행에 체크박스 자동 삽입
    if new_row_indices:
        try:
            _add_checkboxes(sheet, new_row_indices)
        except Exception:
            pass  # 체크박스 삽입 실패해도 처리는 계속

    return pending


def lock_row(row_idx: int) -> bool:
    """상태를 '처리중'으로 업데이트. 이미 다른 상태면 False 반환."""
    sheet = _get_sheet()
    current = sheet.cell(row_idx, STATUS_COL).value
    # FALSE = 체크박스 미체크 상태 → 대기로 취급
    if current and current.strip() not in ("", "FALSE"):
        return False
    sheet.update_cell(row_idx, STATUS_COL, "처리중")
    return True


def complete_row(row_idx: int, drive_link: str):
    """상태를 '완료'로, 결과폴더링크를 기록."""
    sheet = _get_sheet()
    sheet.update_cell(row_idx, STATUS_COL, "완료")
    sheet.update_cell(row_idx, LINK_COL, drive_link)


def error_row(row_idx: int, msg: str):
    """상태를 '오류'로 기록 (100자 이내)."""
    sheet = _get_sheet()
    sheet.update_cell(row_idx, STATUS_COL, f"오류: {msg[:100]}")


if __name__ == "__main__":
    import sys, json

    cmd = sys.argv[1] if len(sys.argv) > 1 else ""

    if cmd == "get_pending":
        rows = get_pending_rows()
        print(json.dumps(rows, ensure_ascii=False))

    elif cmd == "lock":
        row_idx = int(sys.argv[2])
        result = lock_row(row_idx)
        print("true" if result else "false")

    elif cmd == "complete":
        row_idx = int(sys.argv[2])
        drive_link = sys.argv[3]
        complete_row(row_idx, drive_link)
        print("ok")

    elif cmd == "error":
        row_idx = int(sys.argv[2])
        msg = sys.argv[3] if len(sys.argv) > 3 else "오류"
        error_row(row_idx, msg)
        print("ok")

    else:
        print("Commands: get_pending | lock <row_idx> | complete <row_idx> <drive_link> | error <row_idx> <msg>")
        sys.exit(1)
