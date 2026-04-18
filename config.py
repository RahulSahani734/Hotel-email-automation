"""
config.py — Hotel Outreach Automation
Edit this file to set your credentials and booking details.
"""

# ─────────────────────────────────────────────
#  YOUR EMAIL (Gmail SMTP)
# ─────────────────────────────────────────────
SENDER_NAME    = "Rahul Sahani"
SENDER_EMAIL   = "rahulsgnr2022@gmail.com"

# Use your Gmail password (enable "Less secure app access" first)
# Steps: myaccount.google.com → Security → Less secure app access → Turn ON
GMAIL_PASSWORD = "eicfzx pvihx nyfhx tvkhx"

# ─────────────────────────────────────────────
#  YOUR WHATSAPP (via wa.me link — opens browser)
# ─────────────────────────────────────────────
YOUR_WHATSAPP  = "+917340008831"   # include country code, no spaces

# ─────────────────────────────────────────────
#  BOOKING DETAILS
# ─────────────────────────────────────────────
ROOM_TYPE      = "Deluxe Double Room"
NUM_ROOMS      = 2
CHECKIN_DATE   = "2026-04-10"
CHECKOUT_DATE  = "2026-04-13"
SPECIAL_NOTES  = "Non-smoking rooms, ground floor preferred"

# ─────────────────────────────────────────────
#  HOTELS TO CONTACT
# ─────────────────────────────────────────────
HOTELS = [
    {
        "name":  "The Grand Palace Hotel",
        "email": "rudraksh8107@gmail.com",
        "city":  "Tirupati",
        "phone": "0877-2234567",
    },
    {
        "name":  "Bliss Inn & Suites",
        "email": "rahulsahani734000@gmail.com",
        "city":  "Tirupati",
        "phone": "9876543210",
    },
    {
        "name":  "Srinivasam Heritage",
        "email": "rahulsahani.g36python@gmail.com",
        "city":  "Tirupati",
        "phone": "9988776655",
    },
]

# ─────────────────────────────────────────────
#  AUTOMATION SETTINGS
# ─────────────────────────────────────────────
WAIT_HOURS          = 0.1        # hours to wait before checking non-replies
EMAIL_SUBJECT       = "Room Enquiry — Booking Request"
FOLLOWUP_SUBJECT    = "Follow-Up: Room Enquiry — Booking Request"
TRACKER_FILE        = "reply_tracker.json"   # stores sent/reply state
LOG_FILE            = "automation.log"
