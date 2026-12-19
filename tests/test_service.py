"""unit test ของชั้น service: กฎทางธุรกิจ (ตรวจ URL, สร้างรหัส, นับคลิก)

ชั้น service ไม่รู้เรื่อง HTTP จึงเรียกฟังก์ชันตรงๆ ได้เลย ไม่ต้องเปิดเว็บเซิร์ฟเวอร์
"""

import pytest

# สี่ชื่อในสองบรรทัดที่มี noqa ใช้ในข้อ 3-6: เมื่อเขียนเสร็จ ลบ noqa ท้ายสองบรรทัดนั้นและคอมเมนต์บรรทัดนี้
from app.repository import Link
from app.service import InvalidUrlError, LinkNotFoundError  # noqa: F401
from app.service.links import ALPHABET, CODE_LENGTH  # noqa: F401


# ตัวอย่างที่เขียนให้แล้ว: test เดียวรันกับข้อมูลหลายชุดด้วย parametrize
@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/a?b=1"])
def test_create_accepts_http_and_https(service, url):
    link = service.create(url)  # Arrange + Act
    assert link.url == url  # Assert
    assert link.clicks == 0


# TODO 3: test_create_rejects_non_http_url
#   ใช้ parametrize กับ URL ที่ต้องถูกปฏิเสธ 5 แบบ: "", "example.com",
#   "ftp://example.com", "javascript:alert(1)" และ "http:/example.com" (ทับตัวเดียว)
#   แล้วตรวจว่าโยน InvalidUrlError ด้วย with pytest.raises(InvalidUrlError, match="..."):


# TODO 4: test_new_code_has_six_allowed_characters
#   รหัสที่ได้ต้องยาว CODE_LENGTH และทุกตัวอักษรต้องอยู่ใน ALPHABET


# ตัวอย่างที่เขียนให้แล้ว: สุ่มรหัส 50 ครั้งต้องไม่ซ้ำกันเลย
def test_codes_are_different(service):
    codes = {service.create("https://example.com").code for _ in range(50)}
    assert len(codes) == 50


# ตัวอย่างที่เขียนให้แล้ว: monkeypatch แทนฟังก์ชันสุ่มชั่วคราว ทำให้ทดสอบกรณีรหัสชนกันได้แน่นอน
def test_new_code_retries_when_code_is_taken(service, monkeypatch):
    # บังคับให้สุ่มได้ "aaaaaa" ก่อน ซึ่งมีในฐานข้อมูลแล้ว จึงต้องสุ่มใหม่ได้ "bbbbbb"
    service.repo.add(Link("aaaaaa", "https://old.example", 0, "2026-01-01T00:00:00"))
    letters = iter("a" * CODE_LENGTH + "b" * CODE_LENGTH)
    monkeypatch.setattr("app.service.links.secrets.choice", lambda _: next(letters))
    assert service.create("https://new.example").code == "bbbbbb"


def test_short_url_joins_base_url_and_code(service):
    assert service.short_url("abc123") == "https://sho.rt/abc123"


# TODO 5: test_follow_returns_url_and_counts_click
#   สร้างลิงก์ แล้วเรียก service.follow(code) สองครั้ง
#   ต้องได้ URL เดิมกลับมา และ service.get(code).clicks ต้องเป็น 2


# TODO 6: test_get_unknown_code_raises
#   service.get("nope00") ต้องโยน LinkNotFoundError
