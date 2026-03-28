"""
inbox_checker.py — Checks Gmail IMAP for replies from hotels.
Marks hotels as replied in the tracker automatically.
"""

import imaplib
import email as email_lib
import logging
import re
from email.header import decode_header

import config
import tracker as tr

logger = logging.getLogger("hotel_automation")


def _decode_header_value(value: str) -> str:
    """Decode encoded email header values."""
    parts = decode_header(value)
    decoded = []
    for part, encoding in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(encoding or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return "".join(decoded)


def _extract_sender_email(from_header: str) -> str:
    """Extract plain email address from 'Name <email>' format."""
    match = re.search(r"<([^>]+)>", from_header)
    if match:
        return match.group(1).lower().strip()
    return from_header.lower().strip()


def check_inbox_for_replies(state: dict) -> list:
    """
    Connect to Gmail IMAP and check for reply emails from hotels.
    Automatically marks hotels as replied in the tracker.
    Returns list of newly-detected reply email addresses.
    """
    newly_replied = []
    pending_hotels = {
        email.lower(): info
        for email, info in state["hotels"].items()
        if info["sent"] and not info["replied"]
    }

    if not pending_hotels:
        logger.info("No pending hotels to check.")
        return []

    logger.info(f"Checking inbox for replies from {len(pending_hotels)} hotel(s)...")

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
        mail.login(config.SENDER_EMAIL, config.GMAIL_PASSWORD)
        mail.select("INBOX")

        # Search for recent emails (last 7 days)
        _, msg_ids = mail.search(None, "ALL")
        msg_id_list = msg_ids[0].split()

        # Check last 200 messages max
        recent = msg_id_list[-200:] if len(msg_id_list) > 200 else msg_id_list

        for mid in reversed(recent):
            _, msg_data = mail.fetch(mid, "(RFC822)")
            raw = msg_data[0][1]
            msg = email_lib.message_from_bytes(raw)

            from_header = msg.get("From", "")
            sender_email = _extract_sender_email(from_header)
            subject = _decode_header_value(msg.get("Subject", ""))

            # Check if this sender is one of our pending hotels
            if sender_email in pending_hotels and not state["hotels"][sender_email]["replied"]:
                tr.mark_replied(state, sender_email)
                newly_replied.append(sender_email)
                hotel_name = pending_hotels[sender_email]["name"]
                logger.info(f"✓ Reply detected from: {hotel_name} <{sender_email}>")
                logger.info(f"  Subject: {subject}")

        mail.logout()

        if not newly_replied:
            logger.info("No new replies found in inbox.")
        else:
            logger.info(f"Found {len(newly_replied)} new reply(ies).")

    except imaplib.IMAP4.error as e:
        logger.error(f"✗ IMAP error: {e}")
        logger.error("  Check your Gmail credentials and ensure IMAP is enabled in Gmail settings.")
    except Exception as e:
        logger.error(f"✗ Inbox check failed: {e}")

    return newly_replied
