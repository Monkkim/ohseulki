from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

from . import kakao_calendar, kakao_oauth, token_store

app = FastAPI(title="Kakao TalkCalendar Demo")


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    has_token = token_store.get_access_token() is not None
    status = "✅ 로그인됨" if has_token else "❌ 로그인 필요"
    return f"""
    <html><body style="font-family: sans-serif; padding: 24px; line-height: 1.7;">
      <h2>Kakao TalkCalendar Demo</h2>
      <p>상태: <b>{status}</b></p>
      <ol>
        <li><a href="/oauth/kakao/login">카카오 로그인 (talk_calendar 동의)</a></li>
        <li><a href="/calendars">캘린더 목록 조회</a></li>
        <li><a href="/events">일정 목록 조회 (기본: 지난 7일 ~ 다음 30일)</a></li>
        <li><a href="/docs">Swagger UI (/docs) — 일정 생성/수정/삭제 테스트</a></li>
      </ol>
      <form method="post" action="/logout"><button>로그아웃 (로컬 토큰 삭제)</button></form>
    </body></html>
    """


@app.get("/oauth/kakao/login")
async def login():
    return RedirectResponse(kakao_oauth.build_authorize_url(scope="talk_calendar"))


@app.get("/oauth/kakao/callback")
async def callback(
    code: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
):
    if error:
        raise HTTPException(400, f"{error}: {error_description}")
    if not code:
        raise HTTPException(400, "code missing")

    tok = await kakao_oauth.exchange_code_for_token(code)
    token_store.save(
        access_token=tok["access_token"],
        refresh_token=tok.get("refresh_token"),
        expires_in=int(tok.get("expires_in", 0)),
    )
    return RedirectResponse("/")


async def _require_token() -> str:
    t = token_store.get_access_token()
    if not t:
        raise HTTPException(401, "먼저 /oauth/kakao/login 으로 로그인하세요.")
    if token_store.is_expired():
        rt = token_store.get_refresh_token()
        if not rt:
            raise HTTPException(401, "토큰 만료. 다시 로그인하세요.")
        tok = await kakao_oauth.refresh(rt)
        token_store.save(
            access_token=tok["access_token"],
            refresh_token=tok.get("refresh_token"),
            expires_in=int(tok.get("expires_in", 0)),
        )
        t = tok["access_token"]
    return t


@app.get("/calendars")
async def calendars():
    return await kakao_calendar.list_calendars(await _require_token())


@app.get("/events")
async def events(
    from_: str | None = Query(None, alias="from"),
    to: str | None = None,
    calendar_id: str | None = None,
):
    if not from_ or not to:
        now = datetime.now(timezone.utc)
        from_ = from_ or (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
        to = to or (now + timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return await kakao_calendar.list_events(
        await _require_token(), from_, to, calendar_id=calendar_id
    )


@app.get("/events/{event_id}")
async def event_detail(event_id: str):
    return await kakao_calendar.get_event(await _require_token(), event_id)


class EventTime(BaseModel):
    start_at: str  # 예: "2026-05-20T10:00:00Z" (UTC) — all_day일 때는 "2026-05-20"
    end_at: str
    time_zone: str = "Asia/Seoul"
    all_day: bool = False


class CreateEventBody(BaseModel):
    title: str
    time: EventTime
    description: str | None = None
    location_name: str | None = None
    calendar_id: str | None = None  # None이면 기본(primary) 캘린더


@app.post("/events")
async def create_event(body: CreateEventBody):
    event: dict[str, Any] = {
        "title": body.title,
        "time": body.time.model_dump(),
    }
    if body.description:
        event["description"] = body.description
    if body.location_name:
        event["location"] = {"name": body.location_name}

    return await kakao_calendar.create_event(
        await _require_token(), event=event, calendar_id=body.calendar_id
    )


class UpdateEventBody(BaseModel):
    title: str | None = None
    time: EventTime | None = None
    description: str | None = None
    location_name: str | None = None


@app.patch("/events/{event_id}")
async def update_event(event_id: str, body: UpdateEventBody):
    event: dict[str, Any] = {}
    if body.title is not None:
        event["title"] = body.title
    if body.time is not None:
        event["time"] = body.time.model_dump()
    if body.description is not None:
        event["description"] = body.description
    if body.location_name is not None:
        event["location"] = {"name": body.location_name}
    return await kakao_calendar.update_event(await _require_token(), event_id, event)


@app.delete("/events/{event_id}")
async def delete_event(event_id: str):
    return await kakao_calendar.delete_event(await _require_token(), event_id)


@app.post("/logout")
async def logout():
    token_store.clear()
    return RedirectResponse("/", status_code=303)
