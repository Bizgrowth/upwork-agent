import feedparser, hashlib, re
from config import RSS_FEEDS, MAX_JOBS_PER_RUN
from rich.console import Console

console = Console()

def clean_html(text):
    text = re.sub(r'<[^>]+>', ' ', text or '')
    text = re.sub(r'&nbsp;', ' ', text)
    text = re.sub(r'&amp;', '&', text)
    return re.sub(r'\s+', ' ', text).strip()

def extract_budget(text):
    for pat in [
        r'Budget[:\s]+(\$[\d,]+(?:\s*[-]\s*\$[\d,]+)?)',
        r'Est\.?\s*[Bb]udget[:\s]+(\$[\d,]+)',
        r'Hourly[:\s]+\$?([\d.]+)\s*[-]\s*\$?([\d.]+)',
        r'(\$[\d,]+(?:\s*[-]\s*\$[\d,]+)?)\s*/hr',
    ]:
        m = re.search(pat, text, re.IGNORECASE)
        if m: return m.group(0).strip()
    return 'Not specified'

def make_id(url):
    return hashlib.md5(url.encode()).hexdigest()

def fetch_jobs_from_rss():
    all_jobs, seen = [], set()
    for url in RSS_FEEDS:
        try:
            console.print(f'[cyan]  Fetching:[/cyan] {url[:65]}...')
            feed = feedparser.parse(url)
            if not feed.entries:
                console.print('  [yellow]No entries returned[/yellow]')
                continue
            for entry in feed.entries:
                link = entry.get('link', entry.get('id', ''))
                jid  = make_id(link)
                if jid in seen: continue
                seen.add(jid)
                desc  = clean_html(entry.get('summary', '') or entry.get('description', ''))
                title = re.sub(r'\s*[-]\s*[Uu]pwork\s*$', '', entry.get('title', '').strip())
                all_jobs.append({
                    'id': jid, 'title': title, 'description': desc,
                    'budget': extract_budget(desc), 'url': link,
                    'posted_at': entry.get('published', ''), 'source': 'rss',
                })
        except Exception as e:
            console.print(f'  [red]Feed error:[/red] {e}')
    console.print(f'[green]  Total fetched: {len(all_jobs)} unique jobs[/green]')
    return all_jobs[:MAX_JOBS_PER_RUN]
