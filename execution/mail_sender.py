from __future__ import annotations

import os
import base64
from email.mime.text import MIMEText
from googleapiclient.discovery import build
from dotenv import load_dotenv
try:
    from execution.auth_helper import get_credentials
except ImportError:
    from auth_helper import get_credentials

load_dotenv()


def _get_gmail_service():
    return build("gmail", "v1", credentials=get_credentials())


def send_completion_email(
    student_name: str,
    job_type: str,
    drive_link: str,
    note: str = "",
) -> None:
    """클라이언트에게 보고서 완료 알림 이메일 발송."""
    to_email = os.environ["CLIENT_EMAIL"]
    from_email = os.environ.get("GMAIL_SENDER", to_email)

    subject = f"[완료] {student_name} {job_type} 보고서가 생성되었습니다"
    body_lines = [
        "안녕하세요, 슬기쌤!",
        "",
        f"{student_name} 학생의 {job_type} 보고서가 완성되었습니다.",
        "",
        f"결과물 링크: {drive_link}",
    ]
    if note:
        body_lines += ["", f"참고 사항: {note}"]

    body = "\n".join(body_lines)
    message = MIMEText(body, "plain", "utf-8")
    message["to"] = to_email
    message["from"] = from_email
    message["subject"] = subject

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service = _get_gmail_service()
    service.users().messages().send(
        userId="me", body={"raw": raw}
    ).execute()


def send_notification_email(row: dict) -> None:
    """세특 등 수동 처리 필요 항목 알림 이메일."""
    to_email = os.environ["CLIENT_EMAIL"]
    from_email = os.environ.get("GMAIL_SENDER", to_email)

    student = row.get("학생 이름", "")
    job = row.get("작업", "")
    subject = f"[확인 필요] {student} 학생 '{job}' 요청이 들어왔습니다"

    body_lines = [
        "슬기쌤, 수동 처리가 필요한 요청이 접수되었습니다.",
        "",
        "─── 요청 내용 ───",
        f"학생: {student}",
        f"작업: {job}",
        f"과목: {row.get('과목', '')}",
        f"희망 기한: {row.get('희망 기한', '')}",
        f"학교 제출 기한: {row.get('학교 제출 기한', '')}",
        f"상세설명: {row.get('상세설명', '')}",
        f"과제 파일: {row.get('과제 ', '')}",
    ]

    body = "\n".join(body_lines)
    message = MIMEText(body, "plain", "utf-8")
    message["to"] = to_email
    message["from"] = from_email
    message["subject"] = subject

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service = _get_gmail_service()
    service.users().messages().send(
        userId="me", body={"raw": raw}
    ).execute()


if __name__ == "__main__":
    import sys, argparse, json

    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["complete", "notify"], default="complete")
    parser.add_argument("--student", default="")
    parser.add_argument("--job-type", default="")
    parser.add_argument("--drive-link", default="")
    parser.add_argument("--note", default="")
    parser.add_argument("--row-json", default="")
    args = parser.parse_args()

    if args.mode == "notify":
        row = json.loads(args.row_json) if args.row_json else {}
        send_notification_email(row)
    else:
        send_completion_email(args.student, args.job_type, args.drive_link, args.note)
    print("ok")
