"""
emailer.py — Builds and sends emails via Gmail SMTP (SSL)
"""# only works with Gmail accounts, not other email providers

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

import config

logger = logging.getLogger("hotel_automation")


# ─────────────────────────────────────────────────────────────────────────────
#  Email body builder
# ─────────────────────────────────────────────────────────────────────────────

def build_email_body(hotel: dict, is_followup: bool = False) -> str:
    """Return plain-text email body personalised for the given hotel."""
    from_date = datetime.strptime(config.CHECKIN_DATE, "%Y-%m-%d")
    to_date   = datetime.strptime(config.CHECKOUT_DATE, "%Y-%m-%d")
    nights    = (to_date - from_date).days

    special_line = (
        f"\n  Special Req.  : {config.SPECIAL_NOTES}" if config.SPECIAL_NOTES else ""
    )
    preamble = (
        "This is a gentle follow-up to our earlier enquiry.\n"
        "We have not yet received a response and would appreciate your earliest reply.\n\n"
        "─────────────────────────────────────────\n\n"
        if is_followup else ""
    )

    body = f"""{preamble}Dear {hotel['name']} Reservations Team,

I hope this message finds you well. I am writing to enquire about room \
availability and rates for an upcoming stay.

  Guest Name    : {config.SENDER_NAME}
  Room Type     : {config.ROOM_TYPE}
  No. of Rooms  : {config.NUM_ROOMS}
  Check-in      : {config.CHECKIN_DATE}
  Check-out     : {config.CHECKOUT_DATE}
  Duration      : {nights} night(s){special_line}

Could you please confirm:
  1. Availability of the above room type
  2. Best available rate per night (with and without GST)
  3. Any meal plan inclusions or packages
  4. Cancellation / refund policy

I would appreciate a reply at your earliest convenience so I can confirm \
the booking. Please feel free to contact me at {config.SENDER_EMAIL}.

Warm regards,
{config.SENDER_NAME}
{config.SENDER_EMAIL}
"""
    return body


def build_html_body(hotel: dict, is_followup: bool = False) -> str:
    """Return an HTML version of the email body."""
    from_date = datetime.strptime(config.CHECKIN_DATE, "%Y-%m-%d")
    to_date   = datetime.strptime(config.CHECKOUT_DATE, "%Y-%m-%d")
    nights    = (to_date - from_date).days

    special_row = (
        f"<tr><td><b>Special Requirements</b></td><td>{config.SPECIAL_NOTES}</td></tr>"
        if config.SPECIAL_NOTES else ""
    )
    followup_banner = """
    <div style="background:#fff3cd;border-left:4px solid #f39c12;padding:10px 14px;margin-bottom:20px;border-radius:4px;">
      <b>Follow-up Notice:</b> This is a gentle reminder regarding our earlier enquiry.
      We have not yet received a response and would appreciate your earliest reply.
    </div>""" if is_followup else ""

    return f"""
<html><body style="font-family:Arial,sans-serif;font-size:14px;color:#333;max-width:600px;margin:auto;">
  <div style="background:#1a3a5c;padding:20px 24px;border-radius:8px 8px 0 0;">
    <h2 style="color:#fff;margin:0;font-size:18px;">🏨 Room Booking Enquiry</h2>
  </div>
  <div style="border:1px solid #dde;border-top:none;padding:24px;border-radius:0 0 8px 8px;">
    {followup_banner}
    <p>Dear <b>{hotel['name']}</b> Reservations Team,</p>
    <p>I hope this message finds you well. I am writing to enquire about room availability and rates for an upcoming stay.</p>
    <table style="border-collapse:collapse;width:100%;margin:16px 0;font-size:13px;">
      <tr style="background:#f4f6fa;"><td style="padding:8px 12px;border:1px solid #dde;"><b>Guest Name</b></td><td style="padding:8px 12px;border:1px solid #dde;">{config.SENDER_NAME}</td></tr>
      <tr><td style="padding:8px 12px;border:1px solid #dde;"><b>Room Type</b></td><td style="padding:8px 12px;border:1px solid #dde;">{config.ROOM_TYPE}</td></tr>
      <tr style="background:#f4f6fa;"><td style="padding:8px 12px;border:1px solid #dde;"><b>No. of Rooms</b></td><td style="padding:8px 12px;border:1px solid #dde;">{config.NUM_ROOMS}</td></tr>
      <tr><td style="padding:8px 12px;border:1px solid #dde;"><b>Check-in</b></td><td style="padding:8px 12px;border:1px solid #dde;">{config.CHECKIN_DATE}</td></tr>
      <tr style="background:#f4f6fa;"><td style="padding:8px 12px;border:1px solid #dde;"><b>Check-out</b></td><td style="padding:8px 12px;border:1px solid #dde;">{config.CHECKOUT_DATE}</td></tr>
      <tr><td style="padding:8px 12px;border:1px solid #dde;"><b>Duration</b></td><td style="padding:8px 12px;border:1px solid #dde;">{nights} night(s)</td></tr>
      {special_row}
    </table>
    <p>Could you please confirm:</p>
    <ol style="line-height:1.9;">
      <li>Availability of the above room type</li>
      <li>Best available rate per night (with and without GST)</li>
      <li>Any meal plan inclusions or packages</li>
      <li>Cancellation / refund policy</li>
    </ol>
    <p>I would appreciate a reply at your earliest convenience so I can confirm the booking.</p>
    <p style="margin-top:24px;">Warm regards,<br><b>{config.SENDER_NAME}</b><br>
    <a href="mailto:{config.SENDER_EMAIL}" style="color:#1a6b4a;">{config.SENDER_EMAIL}</a></p>
  </div>
  <p style="font-size:11px;color:#999;text-align:center;margin-top:10px;">
    Sent via Hotel Outreach Automation
  </p>
</body></html>"""


# ─────────────────────────────────────────────────────────────────────────────
#  SMTP sender
# ─────────────────────────────────────────────────────────────────────────────

def _build_message(to_email: str, subject: str, plain: str, html: str) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = f"{config.SENDER_NAME} <{config.SENDER_EMAIL}>"
    msg["To"]      = to_email
    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html,  "html"))
    return msg


def send_email(hotel: dict, is_followup: bool = False) -> bool:
    """
    Send one email to a hotel.
    Returns True on success, False on failure.
    """
    subject = config.FOLLOWUP_SUBJECT if is_followup else config.EMAIL_SUBJECT
    plain   = build_email_body(hotel, is_followup)
    html    = build_html_body(hotel, is_followup)
    msg     = _build_message(hotel["email"], subject, plain, html)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(config.SENDER_EMAIL, config.GMAIL_PASSWORD)
            server.sendmail(config.SENDER_EMAIL, hotel["email"], msg.as_string())
        logger.info(f"✓ Email sent → {hotel['name']} <{hotel['email']}>")
        return True
    except smtplib.SMTPAuthenticationError:
        logger.error("✗ Gmail authentication failed. Check SENDER_EMAIL and GMAIL_PASSWORD in config.py.")
        return False
    except smtplib.SMTPException as e:
        logger.error(f"✗ SMTP error for {hotel['name']}: {e}")
        return False
    except Exception as e:
        logger.error(f"✗ Unexpected error for {hotel['name']}: {e}")
        return False


def send_all_emails(hotels: list, is_followup: bool = False) -> dict:
    """
    Send emails to all hotels.
    Returns dict: {email: True/False}
    """
    results = {}
    tag = "follow-up" if is_followup else "initial"
    logger.info(f"\n{'─'*50}")
    logger.info(f"Sending {tag} emails to {len(hotels)} hotel(s)...")
    logger.info(f"{'─'*50}")
    for hotel in hotels:
        results[hotel["email"]] = send_email(hotel, is_followup)
    sent   = sum(1 for v in results.values() if v)
    failed = len(results) - sent
    logger.info(f"\nSummary: {sent} sent, {failed} failed.")
    return results
