from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from config import CHECK_INTERVAL_MINUTES
from database import init_db, job_exists, save_job, log_run
from fetcher import fetch_jobs_from_rss
from scorer import score_batch
from drafter import draft_top_jobs

console = Console()

def run_pipeline():
    console.print(Panel(f'[bold cyan]Pipeline Run — {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}[/bold cyan]', expand=False))
    console.print('\n[bold]Fetching...[/bold]')
    all_jobs = fetch_jobs_from_rss()
    console.print('\n[bold]Deduplicating...[/bold]')
    new_jobs = [j for j in all_jobs if not job_exists(j['id'])]
    console.print(f'  {len(new_jobs)} new / {len(all_jobs)-len(new_jobs)} skipped')
    if not new_jobs:
        log_run(len(all_jobs),0,0,0)
        return
    console.print(f'\n[bold]Scoring {len(new_jobs)} jobs...[/bold]')
    passed, failed = score_batch(new_jobs)
    console.print(f'\n[bold]Drafting proposals...[/bold]')
    passed = draft_top_jobs(passed)
    drafted = sum(1 for j in passed if j.get('proposal_draft'))
    console.print(f'\n[bold]Saving...[/bold]')
    for job in passed: save_job(job)
    for job in failed: save_job({**job, 'status':'filtered'})
    log_run(len(all_jobs), len(new_jobs), len(passed), drafted)
    console.print(Panel(f'[green]Done[/green]  Fetched:{len(all_jobs)}  New:{len(new_jobs)}  Passed:{len(passed)}  Drafted:{drafted}', expand=False))

def start():
    init_db()
    run_pipeline()
    scheduler = BlockingScheduler()
    scheduler.add_job(run_pipeline, IntervalTrigger(minutes=CHECK_INTERVAL_MINUTES), id='pipeline', replace_existing=True)
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        console.print('\n[yellow]Agent stopped.[/yellow]')
