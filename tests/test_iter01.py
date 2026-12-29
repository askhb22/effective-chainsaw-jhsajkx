"""迭代 1 验收测试（对应 docs/iter-01/gate.md A1 的 AC-1.1 ~ AC-1.5）。

测试名与 gate.md 的「测试」一栏一一对应。
"""

from datetime import date, timedelta

from conftest import seed_booking, seed_room

TODAY = date.today()


def day(offset):
    return (TODAY + timedelta(days=offset)).isoformat()


def submit(client, room_id="R1", target_date=None, start="09:00", end="11:00"):
    return client.post(
        "/bookings",
        data={"room_id": room_id, "date": target_date, "start_time": start, "end_time": end},
        follow_redirects=False,
    )


def count_bookings(db):
    return db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]


def test_ac_1_1_submit_success(applicant, db):
    seed_room(db, "R1")
    target = day(1)

    r = submit(applicant, "R1", target, "09:00", "11:00")

    assert r.status_code == 302
    location = r.headers["location"]
    assert "/bookings" in location
    page = applicant.get(location)
    assert page.status_code == 200
    assert "提交成功，等待审批" in page.text

    rows = db.execute(
        "SELECT applicant, room_id, date, status, start_time, end_time FROM bookings"
    ).fetchall()
    assert len(rows) == 1
    row = rows[0]
    assert row["applicant"] == "user1"
    assert row["room_id"] == "R1"
    assert row["date"] == target
    assert row["status"] == "pending"
    assert row["start_time"] == "09:00"
    assert row["end_time"] == "11:00"
    assert db.execute("SELECT COUNT(*) FROM bookings WHERE status = 'approved'").fetchone()[0] == 0


def test_ac_1_2_daily_limit_rejected(applicant, db):
    seed_room(db, "R1")
    target = day(1)
    seed_booking(db, "user1", "R1", target, "09:00", "10:00", "pending")
    seed_booking(db, "user1", "R1", target, "10:00", "11:00", "approved")

    r = submit(applicant, "R1", target, "11:00", "12:00")

    assert r.status_code == 409
    assert "每人每日最多预约 2 场" in r.text
    assert count_bookings(db) == 2


def test_ac_1_3_duration_limit_rejected(applicant, db):
    seed_room(db, "R1")

    r = submit(applicant, "R1", day(1), "09:00", "14:00")

    assert r.status_code == 400
    assert "单次最长预约 4 小时" in r.text
    assert count_bookings(db) == 0


def test_ac_1_4_advance_days_rejected(applicant, db):
    seed_room(db, "R1")

    r = submit(applicant, "R1", day(8), "09:00", "11:00")

    assert r.status_code == 400
    assert "只能预约未来 7 天内" in r.text
    assert count_bookings(db) == 0


def test_ac_1_5_invalid_time_range_rejected(applicant, db):
    seed_room(db, "R1")

    r = submit(applicant, "R1", day(1), "11:00", "09:00")

    assert r.status_code == 400
    assert "结束时间必须晚于开始时间" in r.text
    assert count_bookings(db) == 0