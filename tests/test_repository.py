"""integration test ของชั้น repository กับ SQLite จริง (ไฟล์ชั่วคราวจาก tmp_path)"""

import sqlite3

import pytest

from app.repository import Link, SQLiteLinkRepository


def make_link(code="abc123", url="https://example.com"):
    return Link(code=code, url=url, clicks=0, created_at="2026-09-28T00:00:00+00:00")


# ตัวอย่างที่เขียนให้แล้ว: fixture repo ได้ไฟล์ฐานข้อมูลเปล่าใหม่ทุก test
def test_add_then_get_returns_same_link(repo):
    repo.add(make_link())
    assert repo.get("abc123") == make_link()


# TODO 7: test_get_unknown_code_returns_none
#   repo.get ของรหัสที่ไม่มีต้องคืน None


# TODO 8: test_increment_clicks
#   add ลิงก์ แล้ว increment_clicks สองครั้ง จำนวนคลิกต้องเป็น 2


# ตัวอย่างที่เขียนให้แล้ว: รหัสซ้ำต้องถูกฐานข้อมูลปฏิเสธ (code เป็น PRIMARY KEY)
def test_duplicate_code_is_rejected(repo):
    repo.add(make_link())
    with pytest.raises(sqlite3.IntegrityError):
        repo.add(make_link(url="https://other.example"))


def test_data_survives_new_repository_object(tmp_path):
    # ข้อมูลอยู่ในไฟล์ ไม่ได้อยู่ในหน่วยความจำของ object
    path = str(tmp_path / "links.db")
    SQLiteLinkRepository(path).add(make_link())
    assert SQLiteLinkRepository(path).get("abc123") is not None


def test_ping_ok(repo):
    repo.ping()  # ไม่โยน exception ถือว่าผ่าน


# TODO 9: test_ping_fails_when_database_is_broken
#   เปลี่ยน repo.path ให้ชี้ไปที่ "โฟลเดอร์" str(tmp_path) แทนไฟล์
#   แล้วตรวจว่า repo.ping() โยน sqlite3.Error
