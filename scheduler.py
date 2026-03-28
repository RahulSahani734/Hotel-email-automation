"""
scheduler.py — Run the automation on a schedule using only Python stdlib.
Useful for running as a background service.

Usage:
  python scheduler.py             # Runs the full pipeline once, then exits
  python scheduler.py --daily     # Runs every day at 9:00 AM
  python scheduler.py --interval 6  # Runs every 6 hours
"""

import argparse
import time
import logging
import sys
from datetime import datetime, timedelta

import config
import tracker as tr
import emailer
import whatsapp
import inbox_checker
from main import (
    setup_logging, print_banner,
    step_send, step_check, step_whatsapp, step_followup
)

logger = logging.getLogger("hotel_automation")


def run_once():
    """Run the full pipeline once without user prompts."""
    print_banner("HOTEL AUTOMATION — SCHEDULED RUN", big=True)
    logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Step 1: Send emails
    state = tr.init_tracker(config.HOTELS)
    step_send(state)

    # Step 2: Wait
    wait_secs = config.WAIT_HOURS * 3600
    end_time  = datetime.now() + timedelta(seconds=wait_secs)
    logger.info(f"\n⏳ Waiting {config.WAIT_HOURS} hours until {end_time.strftime('%H:%M:%S')}...")

    check_interval = 300  # re-check inbox every 5 minutes during wait
    elapsed = 0
    replied_all = False

    while elapsed < wait_secs:
        sleep_chunk = min(check_interval, wait_secs - elapsed)
        time.sleep(sleep_chunk)
        elapsed += sleep_chunk

        # Periodic inbox check during wait
        logger.info(f"[{elapsed//60} min elapsed] Checking inbox...")
        inbox_checker.check_inbox_for_replies(state)
        remaining = tr.get_non_replied(state)

        if not remaining:
            logger.info("✓ All hotels have replied early! Skipping remaining wait.")
            replied_all = True
            break

    # Step 3: Final inbox check
    non_replied = step_check(state)

    # Step 4: WhatsApp alert (only if there are non-replied hotels)
    if non_replied:
        step_whatsapp(non_replied)
    else:
        logger.info("🎉 All hotels replied — no WhatsApp alert needed.")

    # Step 5: Follow-up emails to non-replied
    if non_replied:
        logger.info(f"Auto-sending follow-up to {len(non_replied)} non-replied hotel(s)...")
        step_followup(state)

    logger.info(f"\nRun completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    tr.print_status(state)


def run_daily(target_hour: int = 9):
    """Run the pipeline every day at target_hour (24h format)."""
    logger.info(f"Scheduler started. Running daily at {target_hour:02d}:00")
    while True:
        now  = datetime.now()
        next_run = now.replace(hour=target_hour, minute=0, second=0, microsecond=0)
        if next_run <= now:
            next_run += timedelta(days=1)
        wait = (next_run - now).total_seconds()
        logger.info(f"Next run at: {next_run.strftime('%Y-%m-%d %H:%M:%S')} (in {int(wait//3600)}h {int((wait%3600)//60)}m)")
        time.sleep(wait)
        run_once()


def run_interval(hours: float):
    """Run the pipeline every N hours."""
    logger.info(f"Scheduler started. Running every {hours} hour(s)")
    while True:
        run_once()
        logger.info(f"Sleeping {hours} hours until next run...")
        time.sleep(hours * 3600)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Hotel Automation Scheduler")
    p.add_argument("--daily", action="store_true", help="Run daily at 9 AM")
    p.add_argument("--hour",  type=int, default=9,  help="Hour for --daily (0-23, default 9)")
    p.add_argument("--interval", type=float,        help="Run every N hours")
    args = p.parse_args()

    setup_logging()

    try:
        if args.daily:
            run_daily(args.hour)
        elif args.interval:
            run_interval(args.interval)
        else:
            run_once()
    except KeyboardInterrupt:
        logger.info("\nScheduler stopped by user.")
        sys.exit(0)
