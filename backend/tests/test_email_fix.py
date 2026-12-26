import os
import smtplib
from unittest.mock import patch
import httpx
import pytest
from cryptography.fernet import Fernet
from fastapi import HTTPException
from app.prep.mail_settings import mail_server, send_error
from app.prep.gmail_errors import google_error, check_grant, READ
from check_email import check


def test_gmail_settings(tmp_path, capsys):
    with patch.dict(os.environ, {}, clear=True):
        f = tmp_path / ".env"
        assert check(f) == 1
        f.write_text(
            "OTP_MODE=smtp\nSMTP_HOST=smtp.gmail.com\nSMTP_PORT=587\nSMTP_USER=sample@example.org\nSMTP_PASSWORD=abcd abcd abcd abcd\nGOOGLE_CLIENT_ID=demo.apps.googleusercontent.com\nGOOGLE_CLIENT_SECRET=dummy_secret\nGMAIL_ENCRYPTION_KEY="
            + Fernet.generate_key().decode()
        )
        assert check(f) == 0
        assert mail_server().password == "abcd" * 4
        assert "abcd" not in repr(mail_server())
        os.environ["OTP_MODE"] = "console"
        assert check(f) == 1
        output = capsys.readouterr().out
        assert "overrides" in output
        assert not any(
            key in output
            for key in (
                "abcd",
                "sample@",
                "dummy_secret",
                os.environ["GMAIL_ENCRYPTION_KEY"],
            )
        )


def test_invalid_password():
    with patch.dict(
        os.environ,
        {
            "SMTP_USER": "sample@example.org",
            "SMTP_HOST": "smtp.gmail.com",
            "SMTP_PASSWORD": "wrong",
        },
        clear=True,
    ):
        with pytest.raises(ValueError, match="16-character"):
            mail_server()
        msg = send_error(smtplib.SMTPAuthenticationError(535, b"private"))
        assert "App Password" in msg and "private" not in msg


@pytest.mark.parametrize(
    "reason,hint",
    [
        ("SERVICE_DISABLED", "disabled"),
        ("insufficientPermissions", "permission missing"),
        ("domainPolicy", "administrator"),
        ("rateLimitExceeded", "quota"),
    ],
)
def test_google_reasons(reason, hint):
    r = httpx.Response(
        403,
        request=httpx.Request("GET", "https://example.org"),
        json={"error": {"message": "private", "details": [{"reason": reason}]}},
    )
    with pytest.raises(httpx.HTTPStatusError) as err:
        r.raise_for_status()
    msg = google_error(err.value, "profile").detail
    assert hint in msg and "private" not in msg


def test_check_permission():
    assert check_grant({"access_token": "dummy", "scope": READ})
    with pytest.raises(HTTPException, match="permission missing"):
        check_grant({"access_token": "dummy", "scope": "openid"})
