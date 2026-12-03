"""Run the batch prediction job automatically every SCHEDULE_MINUTES minutes.

Uses APScheduler (a Python scheduler). Runs once immediately on start,
then on a fixed interval. Stop with Ctrl+C.

  python scheduler.py              # predict every 5 minutes
  python scheduler.py --simulate   # also insert new rows before each run (demo)
  python scheduler.py --minutes 1  # custom interval
"""
import argparse
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from batch_predict import log, run
from config import SCHEDULE_MINUTES
from simulate_new_data import add_rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=float, default=SCHEDULE_MINUTES)
    parser.add_argument("--simulate", action="store_true",
                        help="insert new input rows before every run")
    args = parser.parse_args()

    def job():
        if args.simulate:
            log.info("Simulated %d new input rows", add_rows())
        run()

    scheduler = BlockingScheduler()
    scheduler.add_job(job, "interval", minutes=args.minutes,
                      next_run_time=datetime.now(), max_instances=1)
    log.info("Scheduler started: batch job every %s minute(s). Ctrl+C to stop.", args.minutes)
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("Scheduler stopped")


if __name__ == "__main__":
    main()
