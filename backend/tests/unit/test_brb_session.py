"""Our own mini-app session cookie: an HMAC-signed ``sub`` with an expiry."""

from __future__ import annotations

SECRET = "session-secret-for-tests-only-0123456789"
SUB = "au_7f3c1b9e2d4a"


def test_a_signed_session_reads_back_its_sub() -> None:
    from app.brb.session import read_session, sign_session

    value = sign_session(SUB, SECRET, ttl_s=3600, now=1000)
    assert read_session(value, SECRET, now=1000 + 3599) == SUB


def test_an_expired_session_is_rejected() -> None:
    from app.brb.session import read_session, sign_session

    value = sign_session(SUB, SECRET, ttl_s=3600, now=1000)
    assert read_session(value, SECRET, now=1000 + 3600) is None


def test_a_session_signed_with_another_secret_is_rejected() -> None:
    from app.brb.session import read_session, sign_session

    value = sign_session(SUB, "another-secret-another-secret-0000", ttl_s=3600, now=1000)
    assert read_session(value, SECRET, now=1001) is None


def test_a_tampered_session_is_rejected() -> None:
    from app.brb.session import read_session, sign_session

    value = sign_session(SUB, SECRET, ttl_s=3600, now=1000)
    other = sign_session("au_someone_else", SECRET, ttl_s=3600, now=1000)
    # take the other user's sub part with this signature, and the reverse
    payload, sig = value.rsplit(".", 1)
    other_payload, other_sig = other.rsplit(".", 1)
    assert read_session(f"{other_payload}.{sig}", SECRET, now=1001) is None
    assert read_session(f"{payload}.{other_sig}", SECRET, now=1001) is None
    assert read_session(value[:-1] + ("A" if value[-1] != "A" else "B"), SECRET, now=1001) is None


def test_garbage_is_rejected_without_raising() -> None:
    from app.brb.session import read_session

    for junk in ["", ".", "..", "a.b.c", "not-a-session", "x" * 500, "é.é.é"]:
        assert read_session(junk, SECRET, now=1000) is None


def test_a_sub_with_dots_survives_the_round_trip() -> None:
    from app.brb.session import read_session, sign_session

    sub = "au.with.dots"
    assert read_session(sign_session(sub, SECRET, ttl_s=60, now=0), SECRET, now=1) == sub
