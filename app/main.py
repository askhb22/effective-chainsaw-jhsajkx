"""本地 Web 入口：登录、提交预约与预约列表（迭代 1）。"""

import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import db
from .config import MAX_ADVANCE_DAYS, MAX_DAILY_BOOKINGS, MAX_DURATION_HOURS

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="场地/会议室预约系统")
db.init_db()

OK_MESSAGE = "提交成功，等待审批"


def current_user(request: Request):
    return request.cookies.get("user")


def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {"user": current_user(request)})


@app.post("/login")
def login(username: str = Form(...)):
    response = RedirectResponse("/bookings", status_code=302)
    response.set_cookie("user", username)
    return response


@app.get("/bookings", response_class=HTMLResponse)
def list_bookings(request: Request, msg: str = ""):
    user = current_user(request)
    conn = db.connect()
    try:
        rows = conn.execute(
            "SELECT id, room_id, date, start_time, end_time, status"
            " FROM bookings WHERE applicant = ? ORDER BY date, start_time",
            (user,),
        ).fetchall()
    finally:
        conn.close()
    return templates.TemplateResponse(
        request, "bookings.html", {"user": user, "rows": rows, "msg": msg}
    )


@app.post("/bookings")
def create_booking(
    request: Request,
    room_id: str = Form(...),
    date: str = Form(...),
    start_time: str = Form(...),
    end_time: str = Form(...),
):
    user = current_user(request)
    if not user:
        return HTMLResponse("<p>请先登录</p>", status_code=401)

    try:
        start = minutes(start_time)
        end = minutes(end_time)
    except ValueError:
        return HTMLResponse("<p>时间格式非法</p>", status_code=400)

    if end <= start:
        return HTMLResponse("<p>结束时间必须晚于开始时间</p>", status_code=400)

    duration = (end - start) / 60
    if duration > MAX_DURATION_HOURS:
        return HTMLResponse("<p>单次最长预约 4 小时</p>", status_code=400)

    try:
        target = datetime.date.fromisoformat(date)
    except ValueError:
        return HTMLResponse("<p>日期格式非法</p>", status_code=400)

    today = datetime.date.today()
    if target < today or target > today + datetime.timedelta(days=MAX_ADVANCE_DAYS):
        return HTMLResponse("<p>只能预约未来 7 天内</p>", status_code=400)

    conn = db.connect()
    try:
        active = conn.execute(
            "SELECT COUNT(*) FROM bookings"
            " WHERE applicant = ? AND date = ? AND status IN ('pending', 'approved')",
            (user, date),
        ).fetchone()[0]
        if active >= MAX_DAILY_BOOKINGS:
            return HTMLResponse("<p>每人每日最多预约 2 场</p>", status_code=409)
        conn.execute(
            "INSERT INTO bookings (applicant, room_id, date, start_time, end_time, status)"
            " VALUES (?, ?, ?, ?, ?, 'pending')",
            (user, room_id, date, start_time, end_time),
        )
        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/bookings?msg=" + quote(OK_MESSAGE), status_code=302)