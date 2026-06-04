from apscheduler.schedulers.blocking import BlockingScheduler
from main import etl_pipeline

def run_scheduler():
    scheduler = BlockingScheduler()
    
    # Schedule ETL pipeline to run every 24 hours
    scheduler.add_job(
        etl_pipeline,
        'interval',
        hours=24
    )
    
    print("Scheduler service started. Running ETL pipeline every 24 hours. Press Ctrl+C to stop.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")

if __name__ == "__main__":
    run_scheduler()
