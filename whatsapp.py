"""
whatsapp.py — Opens a WhatsApp deep-link with the non-reply summary.
Works via wa.me URL opened in the system browser.
No third-party API needed.
"""

import webbrowser
import urllib.parse
import logging
from datetime import datetime

import config

logger = logging.getLogger("hotel_automation")


def build_whatsapp_message(non_replied: list) -> str:
    """Build the WhatsApp alert message text."""
    from datetime import datetime

    now = datetime.now().strftime("%d %b %Y, %I:%M %p")

    if not non_replied:
        hotel_lines = "  ✅ All hotels have replied! No action needed."
    else:
        hotel_lines = "\n".join(
            f"  {i+1}. *{h['name']}* ({h['city']})\n"
            f"     📞 {h['phone']}\n"
            f"     ✉ {h['email']}"
            for i, h in enumerate(non_replied)
        )

    msg = (
        f"🏨 *Hotel Booking — Non-Reply Alert*\n"
        f"─────────────────────────────\n"
        f"⏰ Checked at: {now}\n\n"
        f"Hi {config.SENDER_NAME},\n\n"
        f"The {config.WAIT_HOURS}-hour reply window has passed.\n"
        f"The following hotels have *NOT* responded:\n\n"
        f"{hotel_lines}\n\n"
        f"📋 *Your Booking*\n"
        f"  Room   : {config.ROOM_TYPE} × {config.NUM_ROOMS}\n"
        f"  Dates  : {config.CHECKIN_DATE} → {config.CHECKOUT_DATE}\n\n"
        f"👉 Consider calling them directly or sending a follow-up email.\n\n"
        f"— Hotel Automation System"
    )
    return msg


def send_whatsapp_alert(non_replied: list) -> bool:
    """
    Open WhatsApp Web/app with the pre-drafted alert message.
    The message is pre-filled; the user just hits Send.
    Returns True if browser was opened successfully.
    """
    msg     = build_whatsapp_message(non_replied)
    number  = config.YOUR_WHATSAPP.replace("+", "").replace(" ", "").replace("-", "")
    encoded = urllib.parse.quote(msg)
    url     = f"https://wa.me/{number}?text={encoded}"

    try:
        webbrowser.open(url)
        logger.info(f"📱 WhatsApp alert opened → {config.YOUR_WHATSAPP}")
        logger.info(f"   Non-replied count: {len(non_replied)}")
        return True
    except Exception as e:
        logger.error(f"✗ Could not open WhatsApp: {e}")
        logger.info(f"   Manual URL: {url}")
        return False


def print_whatsapp_preview(non_replied: list):
    """Print the WhatsApp message to console for preview."""
    msg = build_whatsapp_message(non_replied)
    print("\n" + "═"*54)
    print("  WHATSAPP MESSAGE PREVIEW")
    print("─"*54)
    print(msg)
    print("═"*54 + "\n")
