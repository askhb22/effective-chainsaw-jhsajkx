"""第 1 轮验收测试的公共夹具。

约定（实现必须满足，测试按此打真实 HTTP 入口）：
- 数据库路径由环境变量 MEETING_DB 指定，app.db.init_db() 负责建表。
- 表结构：rooms(id, name)；bookings(id, applicant, room_id, date, start_time, end_time, status)。
- 登录：POST /login，表单字段 username；申请人账号 user1。
"""

import os
import sqlite3

import pytest


@pytest.fixture()
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("MEETING_DB", str(path))
    from app import db as app_db

    app_db.init_db()
    return path


@pytest.fixture()
def db(db_path):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


@pytest.fixture()
def client(db_path):
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture()
def applicant(client):
    r = client.post("/login", data={"username": "user1"}, follow_redirects=False)
    assert r.status_code in (302, 303)
    return client


def seed_room(db, room_id="R1"):
    db.execute("INSERT INTO rooms (id, name) VALUES (?, ?)", (room_id, room_id))
    db.commit()


def seed_booking(db, applicant, room_id, day, start_time, end_time, status):
    db.execute(
        "INSERT INTO bookings (applicant, room_id, date, start_time, end_time, status)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (applicant, room_id, day, start_time, end_time, status),
    )
    db.commit()
