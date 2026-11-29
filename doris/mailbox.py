"""AgentMail through the Sprites gateway (key held by the connector)."""

from __future__ import annotations

import os
import urllib.parse
from email.message import EmailMessage

from . import gateway

FAMILY_INBOX = os.environ.get("DORIS_FAMILY_INBOX", "ask-doris@agentmail.to")
DORIS_INBOX = os.environ.get("DORIS_INBOX", "doris.pemberton@agentmail.to")
DONE_LABEL = "doris-done"


def _q(inbox: str) -> str:
    return urllib.parse.quote(inbox, safe="")


def new_messages(inbox: str, limit: int = 20) -> list[dict]:
    """Received messages Doris hasn't handled yet, oldest first."""
    r = gateway.call("agentmail", "GET", f"/v0/inboxes/{_q(inbox)}/messages?limit={limit}")
    msgs = [m for m in r.get("messages", [])
            if "received" in (m.get("labels") or []) and DONE_LABEL not in (m.get("labels") or [])]
    return list(reversed(msgs))


def get_message(inbox: str, message_id: str) -> dict:
    return gateway.call("agentmail", "GET",
                        f"/v0/inboxes/{_q(inbox)}/messages/{urllib.parse.quote(message_id, safe='')}")


def get_raw(inbox: str, message_id: str) -> bytes:
    """The message as RFC 822 bytes, for intake.parse_forward.

    The Sprites AgentMail connector does not allow AgentMail's /raw endpoint,
    so the message is rebuilt from the JSON the connector does return."""
    full = get_message(inbox, message_id)
    msg = EmailMessage()
    msg["From"] = str(full.get("from") or "")
    msg["To"] = ", ".join(full.get("to") or []) if isinstance(full.get("to"), list) else str(full.get("to") or "")
    msg["Subject"] = str(full.get("subject") or "")
    msg.set_content(full.get("text") or full.get("extracted_text") or full.get("preview") or "")
    return msg.as_bytes()


def mark_done(inbox: str, message_id: str) -> None:
    gateway.call("agentmail", "PATCH",
                 f"/v0/inboxes/{_q(inbox)}/messages/{urllib.parse.quote(message_id, safe='')}",
                 {"add_labels": [DONE_LABEL]})


def send(inbox: str, to: str, subject: str, text: str) -> dict:
    return gateway.call("agentmail", "POST", f"/v0/inboxes/{_q(inbox)}/messages/send",
                        {"to": [to], "subject": subject[:200], "text": text})


def reply(inbox: str, message_id: str, text: str) -> dict:
    return gateway.call("agentmail", "POST",
                        f"/v0/inboxes/{_q(inbox)}/messages/{urllib.parse.quote(message_id, safe='')}/reply",
                        {"text": text})


def set_display_name(inbox: str, name: str) -> dict:
    """The From name scammers see; set per case so it matches that case's persona."""
    return gateway.call("agentmail", "PATCH", f"/v0/inboxes/{_q(inbox)}", {"display_name": name})
