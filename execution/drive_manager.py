from __future__ import annotations

import os
import mimetypes
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from dotenv import load_dotenv
try:
    from execution.auth_helper import get_credentials
except ImportError:
    from auth_helper import get_credentials

load_dotenv()


def _get_drive_service():
    return build("drive", "v3", credentials=get_credentials())


def find_student_folder(student_name: str) -> str | None:
    """Drive 메인 폴더에서 학생 이름 폴더 ID를 찾아 반환."""
    service = _get_drive_service()
    main_folder_id = os.environ["DRIVE_MAIN_FOLDER_ID"]
    results = service.files().list(
        q=(
            f"'{main_folder_id}' in parents "
            f"and name = '{student_name}' "
            "and mimeType = 'application/vnd.google-apps.folder' "
            "and trashed = false"
        ),
        fields="files(id, name)",
    ).execute()
    files = results.get("files", [])
    return files[0]["id"] if files else None


def create_student_folder(student_name: str) -> str:
    """Drive 메인 폴더 아래에 학생 이름 폴더를 생성하고 ID 반환."""
    service = _get_drive_service()
    main_folder_id = os.environ["DRIVE_MAIN_FOLDER_ID"]
    folder_metadata = {
        "name": student_name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [main_folder_id],
    }
    folder = service.files().create(body=folder_metadata, fields="id").execute()
    return folder["id"]


def find_or_create_student_folder(student_name: str) -> str:
    """학생 폴더가 있으면 반환, 없으면 생성 후 반환."""
    folder_id = find_student_folder(student_name)
    if not folder_id:
        folder_id = create_student_folder(student_name)
    return folder_id


def upload_file(local_path: str, folder_id: str) -> str:
    """파일을 Drive 폴더에 업로드하고 공유 링크를 반환."""
    service = _get_drive_service()
    file_name = Path(local_path).name
    mime_type = mimetypes.guess_type(local_path)[0] or "application/octet-stream"

    file_metadata = {"name": file_name, "parents": [folder_id]}
    media = MediaFileUpload(local_path, mimetype=mime_type, resumable=True)

    uploaded = service.files().create(
        body=file_metadata, media_body=media, fields="id"
    ).execute()

    file_id = uploaded["id"]
    service.permissions().create(
        fileId=file_id,
        body={"type": "anyone", "role": "reader"},
    ).execute()

    return f"https://drive.google.com/file/d/{file_id}/view"


if __name__ == "__main__":
    import sys, argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="cmd")

    up = subparsers.add_parser("upload")
    up.add_argument("--file", required=True)
    up.add_argument("--student", required=True)

    find = subparsers.add_parser("find_folder")
    find.add_argument("--student", required=True)

    args = parser.parse_args()

    if args.cmd == "upload":
        folder_id = find_or_create_student_folder(args.student)
        link = upload_file(args.file, folder_id)
        print(link)

    elif args.cmd == "find_folder":
        folder_id = find_student_folder(args.student)
        print(folder_id or "")

    else:
        parser.print_help()
        sys.exit(1)
