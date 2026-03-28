# 🏨 Hotel Outreach Automation — Python

Automates hotel room enquiries end-to-end:
1. Sends personalised emails to all hotels via Gmail
2. Waits 5 hours (configurable)
3. Checks Gmail inbox for replies automatically
4. Sends you a WhatsApp alert listing non-replied hotels
5. Optionally sends follow-up emails to non-repliers

---

## 📁 File Structure

```
hotel_automation/
├── config.py          ← ⭐ Edit this first — your credentials & booking details
├── main.py            ← Main runner (full pipeline + CLI)
├── emailer.py         ← Gmail SMTP email sender
├── tracker.py         ← JSON-based reply state tracker
├── inbox_checker.py   ← Gmail IMAP inbox checker
├── whatsapp.py        ← WhatsApp deep-link alert
├── scheduler.py       ← Run on a schedule (daily / interval)
└── README.md
```

---

## ⚙️ Setup (5 minutes)

### Step 1 — Python
Requires Python 3.7+. No third-party packages needed — uses only stdlib.

```bash
python --version   # should be 3.7+
```

### Step 2 — Gmail App Password
You need a Gmail **App Password** (not your regular password):

1. Go to [myaccount.google.com](https://myaccount.google.com)
2. Security → 2-Step Verification → enable it
3. Security → App Passwords → create one for "Mail"
4. Copy the 16-character password

### Step 3 — Edit config.py

```python
SENDER_NAME    = "Your Name"
SENDER_EMAIL   = "your_gmail@gmail.com"
GMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"   # App Password from above
YOUR_WHATSAPP  = "+919876543210"          # Your WhatsApp number

ROOM_TYPE      = "Deluxe Double Room"
NUM_ROOMS      = 2
CHECKIN_DATE   = "2026-04-10"
CHECKOUT_DATE  = "2026-04-13"

HOTELS = [
    {"name": "Hotel ABC", "email": "hotel@abc.com", "city": "Tirupati", "phone": "9876543210"},
    # ... add more
]
```

### Step 4 — Enable Gmail IMAP
1. Gmail → Settings → See All Settings → Forwarding and POP/IMAP
2. Enable IMAP → Save Changes

---

## 🚀 Running

### Full Automation (recommended)
```bash
python main.py
```
Runs all 5 steps. Prompts before sending follow-up emails.

### Individual Steps
```bash
python main.py --step send        # Step 1: Send initial emails
python main.py --step check       # Step 3: Check inbox for replies
python main.py --step whatsapp    # Step 4: Send WhatsApp alert
python main.py --step followup    # Step 5: Send follow-up emails
python main.py --step status      # View current tracker status
```

### Mark a Hotel as Replied (manual)
```bash
python main.py --mark-replied reservations@hotelname.com
```

### Scheduled Runs
```bash
python scheduler.py               # Run pipeline once, fully automated
python scheduler.py --daily       # Run every day at 9:00 AM
python scheduler.py --daily --hour 8   # Run every day at 8:00 AM
python scheduler.py --interval 6  # Run every 6 hours
```

---

## 📊 Tracker File

The automation saves state to `reply_tracker.json`. Example:
```json
{
  "sent_at": "2026-04-05T10:30:00",
  "hotels": {
    "reservations@grandpalace.com": {
      "name": "The Grand Palace Hotel",
      "sent": true,
      "replied": false,
      "sent_at": "2026-04-05T10:30:05",
      "replied_at": null,
      "followup_sent": false
    }
  }
}
```

---

## 📱 WhatsApp Alerts

When non-replied hotels are found, a `wa.me` link is opened in your browser.
The message is pre-filled — just hit **Send** in WhatsApp.

Example message:
```
🏨 Hotel Booking — Non-Reply Alert

Hi Ravi Kumar,

The 5-hour reply window has passed.
The following hotels have NOT responded:

  1. The Grand Palace Hotel (Tirupati)
     📞 0877-2234567
     ✉ reservations@grandpalace.com

📋 Your Booking
  Room   : Deluxe Double Room × 2
  Dates  : 2026-04-10 → 2026-04-13

— Hotel Automation System
```

---

## 🔒 Security Notes

- Never commit `config.py` to git — it contains your App Password
- Add `config.py` and `reply_tracker.json` to `.gitignore`
- App Passwords can be revoked anytime from your Google account

---

## 🛠 Troubleshooting

| Error | Fix |
|-------|-----|
| `SMTPAuthenticationError` | Use App Password, not Gmail password |
| `IMAP error` | Enable IMAP in Gmail settings |
| WhatsApp not opening | Check `YOUR_WHATSAPP` format: `+919876543210` |
| Emails not received | Check spam folder; verify hotel emails |
