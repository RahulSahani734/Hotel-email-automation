"""
main.py — Hotel Outreach Automation
─────────────────────────────────────────────────────────────────────────────
Full pipeline:
  Step 1 → Send initial emails to all hotels
  Step 2 → Wait 5 hours (or configured duration)
  Step 3 → Check inbox — detect who has replied
  Step 4 → Send WhatsApp alert with list of non-repliers
  Step 5 → (Optional) Send follow-up emails to non-repliers

Usage:
  python main.py                    # Run full automation
  python main.py --step send        # Only send initial emails
  python main.py --step check       # Only check replies
  python main.py --step whatsapp    # Only send WhatsApp alert
  python main.py --step followup    # Only send follow-up emails
  python main.py --step status      # Show current tracker status
  python main.py --mark-replied reservations@grandpalace.com
─────────────────────────────────────────────────────────────────────────────
"""

import sys
import time
import logging
import argparse
from datetime import datetime, timedelta

import config
import tracker as tr
import emailer
import whatsapp
import inbox_checker


# ─────────────────────────────────────────────────────────────────────────────
#  Logging setup
# ─────────────────────────────────────────────────────────────────────────────

def setup_logging():
    fmt = "%(asctime)s  %(levelname)-7s  %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"
    logging.basicConfig(
        level=logging.INFO,
        format=fmt,
        datefmt=datefmt,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(config.LOG_FILE, encoding="utf-8"),
        ]
    )
    return logging.getLogger("hotel_automation")


logger = setup_logging()


# ─────────────────────────────────────────────────────────────────────────────
#  Individual steps
# ─────────────────────────────────────────────────────────────────────────────

def step_send(state: dict):
    """Step 1: Send initial emails to all hotels."""
    print_banner("STEP 1 — SENDING INITIAL EMAILS")
    results = emailer.send_all_emails(config.HOTELS)
    for hotel in config.HOTELS:
        if results.get(hotel["email"]):
            tr.mark_sent(state, hotel["email"])
    tr.print_status(state)


def step_wait(state: dict):
    """Step 2: Wait for the configured number of hours."""
    hours  = config.WAIT_HOURS
    total  = hours * 3600
    end_at = datetime.now() + timedelta(hours=hours)

    print_banner(f"STEP 2 — WAITING {hours} HOURS FOR REPLIES")
    logger.info(f"Timer started. Will check inbox at: {end_at.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("You can manually mark replies using:  python main.py --mark-replied <email>")
    logger.info("Press Ctrl+C to skip the wait and proceed immediately.\n")

    interval = 60  # print progress every 60 seconds
    elapsed  = 0

    try:
        while elapsed < total:
            time.sleep(interval)
            elapsed += interval
            pct      = min(100, int((elapsed / total) * 100))
            mins_left = int((total - elapsed) / 60)
            bar       = "█" * (pct // 5) + "░" * (20 - pct // 5)
            print(f"\r  [{bar}] {pct:3d}%  —  {mins_left} min remaining   ", end="", flush=True)
    except KeyboardInterrupt:
        print("\n\n  Wait skipped by user. Proceeding to inbox check...")
    print()


def step_check(state: dict) -> list:
    """Step 3: Check inbox and return list of non-replied hotels."""
    print_banner("STEP 3 — CHECKING INBOX FOR REPLIES")
    inbox_checker.check_inbox_for_replies(state)
    non_replied = tr.get_non_replied(state)
    tr.print_status(state)

    if non_replied:
        logger.info(f"⚠  {len(non_replied)} hotel(s) have NOT replied:")
        for h in non_replied:
            logger.info(f"   • {h['name']} ({h['city']}) — {h['phone']}")
    else:
        logger.info("🎉 All hotels have replied!")
    return non_replied


def step_whatsapp(non_replied: list):
    """Step 4: Send WhatsApp alert for non-replied hotels."""
    print_banner("STEP 4 — SENDING WHATSAPP ALERT")
    whatsapp.print_whatsapp_preview(non_replied)
    whatsapp.send_whatsapp_alert(non_replied)


def step_followup(state: dict):
    """Step 5: Send follow-up emails to non-replied hotels."""
    print_banner("STEP 5 — SENDING FOLLOW-UP EMAILS")
    non_replied = tr.get_non_replied(state)

    if not non_replied:
        logger.info("✓ All hotels replied — no follow-up needed.")
        return

    logger.info(f"Sending follow-up to {len(non_replied)} hotel(s)...")
    results = emailer.send_all_emails(non_replied, is_followup=True)
    for hotel in non_replied:
        if results.get(hotel["email"]):
            tr.mark_followup_sent(state, hotel["email"])

    tr.print_status(state)


# ─────────────────────────────────────────────────────────────────────────────
#  Full pipeline
# ─────────────────────────────────────────────────────────────────────────────

def run_full_pipeline():
    """Execute the complete 5-step automation pipeline."""
    print_banner("HOTEL OUTREACH AUTOMATION — FULL PIPELINE", big=True)
    logger.info(f"Hotels to contact : {len(config.HOTELS)}")
    logger.info(f"Sender            : {config.SENDER_NAME} <{config.SENDER_EMAIL}>")
    logger.info(f"Room              : {config.ROOM_TYPE} × {config.NUM_ROOMS}")
    logger.info(f"Dates             : {config.CHECKIN_DATE} → {config.CHECKOUT_DATE}")
    logger.info(f"Wait duration     : {config.WAIT_HOURS} hours\n")

    # Init tracker
    state = tr.init_tracker(config.HOTELS)

    # Step 1 — Send
    step_send(state)

    # Step 2 — Wait
    step_wait(state)

    # Step 3 — Check replies
    non_replied = step_check(state)

    # Step 4 — WhatsApp
    step_whatsapp(non_replied)

    # Step 5 — Follow-up (prompt user)
    print()
    answer = input("  Send follow-up emails to non-replied hotels? (y/n): ").strip().lower()
    if answer == "y":
        step_followup(state)
    else:
        logger.info("Follow-up emails skipped.")

    print_banner("AUTOMATION COMPLETE ✓")
    tr.print_status(state)


# ─────────────────────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────────────────────

def print_banner(text: str, big: bool = False):
    width = 54
    if big:
        print("\n" + "╔" + "═"*(width-2) + "╗")
        print("║" + text.center(width-2) + "║")
        print("╚" + "═"*(width-2) + "╝\n")
    else:
        print("\n" + "─"*width)
        print(f"  {text}")
        print("─"*width)


# ─────────────────────────────────────────────────────────────────────────────
#  CLI
# ─────────────────────────────────────────────────────────────────────────────

def parse_args():
    p = argparse.ArgumentParser(
        description="Hotel Outreach Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          Run full pipeline
  python main.py --step send              Send initial emails only
  python main.py --step check             Check inbox for replies
  python main.py --step whatsapp          Send WhatsApp alert
  python main.py --step followup          Send follow-up emails
  python main.py --step status            Show tracker status
  python main.py --mark-replied foo@x.com Mark a hotel as replied manually
        """
    )
    p.add_argument(
        "--step",
        choices=["send", "wait", "check", "whatsapp", "followup", "status"],
        help="Run a single step instead of the full pipeline"
    )
    p.add_argument(
        "--mark-replied",
        metavar="EMAIL",
        help="Manually mark a hotel email as replied"
    )
    return p.parse_args()


def main():
    args = parse_args()

    # Mark replied manually
    if args.mark_replied:
        state = tr.load_tracker()
        tr.mark_replied(state, args.mark_replied.lower())
        tr.print_status(state)
        return

    # Single step mode
    if args.step:
        state = tr.load_tracker()
        if not state["hotels"] and args.step != "send":
            logger.warning("No tracker found. Run --step send first.")
            return

        if args.step == "send":
            state = tr.init_tracker(config.HOTELS)
            step_send(state)
        elif args.step == "wait":
            step_wait(state)
        elif args.step == "check":
            step_check(state)
        elif args.step == "whatsapp":
            non_replied = tr.get_non_replied(state)
            step_whatsapp(non_replied)
        elif args.step == "followup":
            step_followup(state)
        elif args.step == "status":
            tr.print_status(state)
        return

    # Full pipeline
    run_full_pipeline()


if __name__ == "__main__":
    main()
