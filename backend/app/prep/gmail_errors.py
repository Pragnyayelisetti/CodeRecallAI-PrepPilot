"""Map Google failures to actions without returning response bodies, tokens or account data."""

import httpx
from fastapi import HTTPException

READ = "https://www.googleapis.com/auth/gmail.readonly"
PERMISSION = "Gmail read permission missing. Reconnect and grant Gmail read access on the Google consent screen."


def denied_reason(response):
    try:
        data = response.json()
    except ValueError:
        return set()
    error = data.get("error") if isinstance(data, dict) else None
    if isinstance(error, str):
        return {error}
    if not isinstance(error, dict):
        return set()
    reasons = set()
    for name in ("details", "errors"):
        entries = error.get(name, [])
        if isinstance(entries, list):
            reasons.update(
                x["reason"]
                for x in entries
                if isinstance(x, dict) and isinstance(x.get("reason"), str)
            )
    if isinstance(error.get("status"), str):
        reasons.add(error["status"])
    return reasons


def google_error(exc, stage):
    if isinstance(exc, httpx.TimeoutException):
        return HTTPException(
            504, "Google timed out. Check your network and retry Connect Gmail."
        )
    if isinstance(exc, httpx.RequestError):
        return HTTPException(
            502, "Cannot reach Google. Check your connection, proxy and computer clock."
        )
    if not isinstance(exc, httpx.HTTPStatusError):
        return HTTPException(
            502, "Google returned an incomplete response. Retry Connect Gmail."
        )
    r = exc.response
    reasons = denied_reason(r)
    if "invalid_client" in reasons:
        msg = "Google refused the OAuth client. Check GOOGLE_CLIENT_ID and the active GOOGLE_CLIENT_SECRET together, then restart."
    elif "redirect_uri_mismatch" in reasons:
        msg = "GMAIL_REDIRECT_URI must exactly match the Google Web client redirect URI, including the final slash."
    elif "invalid_grant" in reasons:
        msg = (
            "Gmail access expired or was revoked. Use Connect Gmail again."
            if stage == "refresh"
            else "Google code expired or used. Start Connect Gmail again from the configured redirect address."
        )
    elif reasons & {"SERVICE_DISABLED", "accessNotConfigured", "API_DISABLED"}:
        msg = "Gmail API is disabled. Enable Gmail API in the Google Cloud project that owns this OAuth client, then retry."
    elif reasons & {
        "domainPolicy",
        "ORG_RESTRICTION_VIOLATION",
        "admin_policy_enforced",
    }:
        msg = "Your Google administrator restricts Gmail API access. Ask the administrator to allow this client."
    elif reasons & {
        "ACCESS_TOKEN_SCOPE_INSUFFICIENT",
        "insufficientPermissions",
        "invalid_scope",
        "insufficient_scope",
    }:
        msg = PERMISSION
    elif r.status_code == 429 or reasons & {
        "rateLimitExceeded",
        "userRateLimitExceeded",
        "quotaExceeded",
        "dailyLimitExceeded",
        "RESOURCE_EXHAUSTED",
    }:
        msg = "Gmail API quota reached. Wait before retrying and check the project's quota."
    elif r.status_code == 401:
        msg = "Google authorization expired or was rejected. Reconnect Gmail."
    elif r.status_code == 403:
        msg = "Google denied access (403). Check Gmail API, the OAuth test user and Gmail read permission."
    elif reasons & {"failedPrecondition", "FAILED_PRECONDITION"} and stage != "token":
        msg = "Google could not open this mailbox. Verify that Gmail is active for this account."
    elif r.status_code >= 500:
        msg = "Google service is temporarily unavailable. Retry in a few minutes."
    else:
        msg = f"Google {stage} request failed (HTTP {r.status_code}). Reconnect Gmail and verify the OAuth settings."
    return HTTPException(502, msg)


def check_grant(data):
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("access_token"), str)
        or not data["access_token"].strip()
    ):
        raise HTTPException(502, "Missing Google access token. Retry Connect Gmail.")
    # Some token exchanges omit an unchanged scope. The mailbox profile still has to be verified.
    if "scope" in data and (
        not isinstance(data["scope"], str)
        or not {
            READ,
            "https://www.googleapis.com/auth/gmail.modify",
            "https://mail.google.com/",
        }
        & set(data["scope"].split())
    ):
        raise HTTPException(403, PERMISSION)
    return data
