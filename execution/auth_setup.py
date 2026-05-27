"""
최초 1회 Google OAuth 승인을 위한 셋업 스크립트.
브라우저가 열리고 snu10098@gmail.com으로 로그인하면 token.json이 생성됨.

Usage:
  python scripts/auth_setup.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from execution.auth_helper import get_credentials
except ImportError:
    from auth_helper import get_credentials

print("Google OAuth 승인을 시작합니다...")
print("브라우저가 열리면 snu10098@gmail.com 계정으로 로그인하세요.")
creds = get_credentials()
print("인증 완료. token.json 저장됨.")
print(f"   유효 여부: {creds.valid}")
print(f"   만료일: {creds.expiry}")
