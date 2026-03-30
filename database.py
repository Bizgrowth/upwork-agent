import sqlite3, json
from datetime import datetime
from pathlib import Path

DB_PATH = Path('upwork_agent.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY, title TEXT, description TEXT, budget TEXT,
        url TEXT, posted_at TEXT, score INTEGER DEFAULT 0, reason TEXT,
        red_flags TEXT DEFAULT '[]', green_flags TEXT DEFAULT '[]',
        suggested_rate TEXT, win_tip TEXT, proposal_draft TEXT DEFAULT '',
        status TEXT DEFAULT 'new', created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS bids (
        id INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT, job_title TEXT,
        job_url TEXT, bid_amount TEXT, bid_type TEXT, cover_letter TEXT,
        submitted_at TEXT, status TEXT DEFAULT 'submitted',
        client_response TEXT DEFAULT '', notes TEXT DEFAULT '')''')
    c.execute('''CREATE TABLE IF NOT EXISTS correspondence (
        id INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT, job_title TEXT,
        direction TEXT, message TEXT, sent_at TEXT, notes TEXT DEFAULT '')''')
    c.execute('''CREATE TABLE IF NOT EXISTS runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, run_at TEXT,
        jobs_fetched INTEGER DEFAULT 0, jobs_new INTEGER DEFAULT 0,
        jobs_passed INTEGER DEFAULT 0, drafted INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

def job_exists(job_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id FROM jobs WHERE id = ?', (job_id,))
    r = c.fetchone()
    conn.close()
    return r is not None

def save_job(job):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO jobs
        (id,title,description,budget,url,posted_at,score,reason,
         red_flags,green_flags,suggested_rate,win_tip,proposal_draft,status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
        job.get('id'), job.get('title'), job.get('description'),
        job.get('budget'), job.get('url'), job.get('posted_at'),
        job.get('score', 0), job.get('reason',''),
        json.dumps(job.get('red_flags',[])), json.dumps(job.get('green_flags',[])),
        job.get('suggested_rate',''), job.get('win_tip',''),
        job.get('proposal_draft',''), job.get('status','new')))
    conn.commit()
    conn.close()

def update_job_status(job_id, status):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE jobs SET status=? WHERE id=?', (status, job_id))
    conn.commit()
    conn.close()

def get_jobs(min_score=0, status=None, limit=200):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    if status:
        c.execute('SELECT * FROM jobs WHERE score>=? AND status=? ORDER BY score DESC, created_at DESC LIMIT ?', (min_score, status, limit))
    else:
        c.execute('SELECT * FROM jobs WHERE score>=? ORDER BY score DESC, created_at DESC LIMIT ?', (min_score, limit))
    rows = c.fetchall()
    conn.close()
    result = []
    for row in rows:
        j = dict(row)
        j['red_flags']  = json.loads(j.get('red_flags')  or '[]')
        j['green_flags'] = json.loads(j.get('green_flags') or '[]')
        result.append(j)
    return result

def save_bid(job_id, job_title, job_url, bid_amount, bid_type, cover_letter, notes=''):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO bids (job_id,job_title,job_url,bid_amount,bid_type,
        cover_letter,submitted_at,notes) VALUES (?,?,?,?,?,?,?,?)''',
        (job_id, job_title, job_url, bid_amount, bid_type,
         cover_letter, datetime.now().isoformat(), notes))
    bid_id = c.lastrowid
    conn.commit()
    conn.close()
    update_job_status(job_id, 'bid_sent')
    return bid_id

def update_bid(bid_id, status, client_response='', notes=''):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE bids SET status=?, client_response=?, notes=? WHERE id=?',
              (status, client_response, notes, bid_id))
    conn.commit()
    conn.close()

def get_bids(status=None):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    if status:
        c.execute('SELECT * FROM bids WHERE status=? ORDER BY submitted_at DESC', (status,))
    else:
        c.execute('SELECT * FROM bids ORDER BY submitted_at DESC')
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def save_message(job_id, job_title, direction, message, notes=''):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO correspondence (job_id,job_title,direction,message,sent_at,notes)
        VALUES (?,?,?,?,?,?)''',
        (job_id, job_title, direction, message, datetime.now().isoformat(), notes))
    conn.commit()
    conn.close()

def get_messages(job_id=None):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    if job_id:
        c.execute('SELECT * FROM correspondence WHERE job_id=? ORDER BY sent_at DESC', (job_id,))
    else:
        c.execute('SELECT * FROM correspondence ORDER BY sent_at DESC')
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def log_run(fetched, new, passed, drafted):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO runs (run_at,jobs_fetched,jobs_new,jobs_passed,drafted) VALUES (?,?,?,?,?)',
              (datetime.now().isoformat(), fetched, new, passed, drafted))
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    stats = {}
    for key, sql in [
        ('total_jobs',   'SELECT COUNT(*) FROM jobs'),
        ('passed_jobs',  'SELECT COUNT(*) FROM jobs WHERE score>=68'),
        ('top_jobs',     'SELECT COUNT(*) FROM jobs WHERE score>=80'),
        ('total_bids',   'SELECT COUNT(*) FROM bids'),
        ('interviews',   'SELECT COUNT(*) FROM bids WHERE status=''interview'''),
        ('hired',        'SELECT COUNT(*) FROM bids WHERE status=''hired'''),
        ('messages',     'SELECT COUNT(*) FROM correspondence'),
    ]:
        c.execute(sql)
        stats[key] = c.fetchone()[0]
    conn.close()
    return stats
