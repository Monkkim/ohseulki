"""데모용 인메모리 토큰 저장. 실제 서비스에서는 DB/세션 사용."""
import time
from threading import Lock

_lock = Lock()
_state: dict = {
    "access_token": None,
    "refresh_token": None,
    "expires_at": 0,
}


def save(access_token: str, refresh_token: str | None, expires_in: int) -> None:
    with _lock:
        _state["access_token"] = access_token
        if refresh_token:
            _state["refresh_token"] = refresh_token
        _state["expires_at"] = int(time.time()) + int(expires_in)


def get_access_token() -> str | None:
    with _lock:
        return _state["access_token"]


def get_refresh_token() -> str | None:
    with _lock:
        return _state["refresh_token"]


def is_expired() -> bool:
    with _lock:
        return int(time.time()) >= _state["expires_at"] - 30


def clear() -> None:
    with _lock:
        _state["access_token"] = None
        _state["refresh_token"] = None
        _state["expires_at"] = 0
