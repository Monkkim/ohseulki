"""카카오 톡캘린더 REST API 클라이언트.

API 레퍼런스: https://developers.kakao.com/docs/ko/talkcalendar/rest-api
"""
import json

import httpx

BASE = "https://kapi.kakao.com/v2/api/calendar"


def _headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


async def list_calendars(access_token: str) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.get(f"{BASE}/calendars", headers=_headers(access_token))
        r.raise_for_status()
        return r.json()


async def list_events(
    access_token: str,
    from_: str,
    to: str,
    calendar_id: str | None = None,
    category: str | None = None,
    limit: int | None = None,
) -> dict:
    params: dict[str, str] = {"from": from_, "to": to}
    if calendar_id:
        params["calendar_id"] = calendar_id
    if category:
        params["category"] = category
    if limit:
        params["limit"] = str(limit)

    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.get(
            f"{BASE}/events", headers=_headers(access_token), params=params
        )
        r.raise_for_status()
        return r.json()


async def get_event(access_token: str, event_id: str) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.get(
            f"{BASE}/event",
            headers=_headers(access_token),
            params={"event_id": event_id},
        )
        r.raise_for_status()
        return r.json()


async def create_event(
    access_token: str,
    event: dict,
    calendar_id: str | None = None,
) -> dict:
    data: dict[str, str] = {"event": json.dumps(event, ensure_ascii=False)}
    if calendar_id:
        data["calendar_id"] = calendar_id

    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(
            f"{BASE}/create/event",
            headers=_headers(access_token),
            data=data,
        )
        r.raise_for_status()
        return r.json()


async def update_event(access_token: str, event_id: str, event: dict) -> dict:
    data = {
        "event_id": event_id,
        "event": json.dumps(event, ensure_ascii=False),
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(
            f"{BASE}/update/event/host",
            headers=_headers(access_token),
            data=data,
        )
        r.raise_for_status()
        return r.json()


async def delete_event(access_token: str, event_id: str) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.delete(
            f"{BASE}/delete/event",
            headers=_headers(access_token),
            params={"event_id": event_id},
        )
        r.raise_for_status()
        return r.json()
