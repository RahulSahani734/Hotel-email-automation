"""
tracker.py — Persists sent/reply state to a JSON file.
The tracker file stores:
  {
    "sent_at": "2026-04-05T10:30:00",
    "hotels": {
      "reservations@grandpalace.com": {
        "name": "The Grand Palace Hotel",
        "city": "Tirupati",
        "phone": "0877-2234567",
        "sent": true,
        "replied": false,
        "sent_at": "2026-04-05T10:30:05",
        "replied_at": null,
        "followup_sent": false,
        "followup_sent_at": null
      },
      ...
    }
  }
"""

import json
import os
import logging
from datetime import datetime

import config

logger = logging.getLogger("hotel_automation")


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def load_tracker() -> dict:
    """Load tracker state from disk. Returns empty structure if not found."""
    if os.path.exists(config.TRACKER_FILE):
        with open(config.TRACKER_FILE, "r") as f:
            return json.load(f)
    return {"sent_at": None, "hotels": {}}


def save_tracker(state: dict):
    """Persist tracker state to disk."""
    with open(config.TRACKER_FILE, "w") as f:
        json.dump(state, f, indent=2)
    logger.debug(f"Tracker saved → {config.TRACKER_FILE}")


def init_tracker(hotels: list) -> dict:
    """Create a fresh tracker from the hotel list."""
    state = {
        "sent_at": _now(),
        "hotels": {}
    }
    for h in hotels:
        state["hotels"][h["email"]] = {
            "name":             h["name"],
            "city":             h["city"],
            "phone":            h["phone"],
            "sent":             False,
            "replied":          False,
            "sent_at":          None,
            "replied_at":       None,
            "followup_sent":    False,
            "followup_sent_at": None,
        }
    save_tracker(state)
    return state


def mark_sent(state: dict, email: str):
    if email in state["hotels"]:
        state["hotels"][email]["sent"]    = True
        state["hotels"][email]["sent_at"] = _now()
        save_tracker(state)


def mark_replied(state: dict, email: str):
    """Mark a hotel as replied (call this manually or from inbox-check logic)."""
    if email in state["hotels"]:
        state["hotels"][email]["replied"]    = True
        state["hotels"][email]["replied_at"] = _now()
        save_tracker(state)
        logger.info(f"✓ Marked as replied: {state['hotels'][email]['name']}")


def mark_followup_sent(state: dict, email: str):
    if email in state["hotels"]:
        state["hotels"][email]["followup_sent"]    = True
        state["hotels"][email]["followup_sent_at"] = _now()
        save_tracker(state)


def get_non_replied(state: dict) -> list:
    """Return list of hotel dicts that were sent to but have not replied."""
    result = []
    for email, info in state["hotels"].items():
        if info["sent"] and not info["replied"]:
            result.append({
                "email": email,
                "name":  info["name"],
                "city":  info["city"],
                "phone": info["phone"],
            })
    return result


def get_replied(state: dict) -> list:
    result = []
    for email, info in state["hotels"].items():
        if info["replied"]:
            result.append({"email": email, **info})
    return result


def print_status(state: dict):
    """Pretty-print current tracker status to console."""
    hotels = state["hotels"]
    total    = len(hotels)
    sent     = sum(1 for h in hotels.values() if h["sent"])
    replied  = sum(1 for h in hotels.values() if h["replied"])
    pending  = sent - replied
    followup = sum(1 for h in hotels.values() if h["followup_sent"])

    print("\n" + "═"*54)
    print("  HOTEL REPLY TRACKER STATUS")
    print("═"*54)
    print(f"  Total hotels   : {total}")
    print(f"  Emails sent    : {sent}")
    print(f"  Replied        : {replied}")
    print(f"  No reply yet   : {pending}")
    print(f"  Follow-ups sent: {followup}")
    print("─"*54)
    for email, info in hotels.items():
        status = "✓ REPLIED " if info["replied"] else ("📤 SENT    " if info["sent"] else "⏳ PENDING ")
        fu     = " [FU sent]" if info["followup_sent"] else ""
        print(f"  {status}  {info['name'][:28]:<28} {fu}")
    print("═"*54 + "\n")
