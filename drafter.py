import anthropic
from config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL, GOAL_PROFILE, PORTFOLIO_SAMPLES, TOP_PROPOSAL_THRESHOLD
from rich.console import Console

console = Console()
client  = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

PROMPT = '''Write an Upwork proposal for Daniel S., AI automation specialist.

RULES:
- 150 to 220 words max
- NEVER open with Hi I am Daniel or I have X years experience
- First sentence addresses the CLIENT specific problem
- ONE proof point from portfolio most relevant
- End with ONE easy call to action
- Confident, specific, not eager or generic
- NO buzzwords: passionate, detail-oriented, rockstar, ninja, guru

DANIEL PROFILE:
{goal_profile}

PORTFOLIO:
{portfolio}

JOB:
Title: {title}
Description: {description}
Budget: {budget}
Win Tip: {win_tip}

Write ONLY the proposal. No labels or preamble.'''

def draft_proposal(job):
    try:
        msg = client.messages.create(
            model=ANTHROPIC_MODEL, max_tokens=350, temperature=0.65,
            messages=[{'role':'user','content': PROMPT.format(
                goal_profile=GOAL_PROFILE[:600],
                portfolio=PORTFOLIO_SAMPLES,
                title=job.get('title',''),
                description=job.get('description','')[:1500],
                budget=job.get('budget','Not specified'),
                win_tip=job.get('win_tip',''))}])
        return msg.content[0].text.strip()
    except Exception as e:
        return f'[Draft failed: {e}]'

def draft_top_jobs(jobs):
    for job in jobs:
        if job.get('score',0) >= TOP_PROPOSAL_THRESHOLD:
            console.print(f'  [blue]Drafting:[/blue] {job.get("title","")[:55]}')
            job['proposal_draft'] = draft_proposal(job)
        else:
            job['proposal_draft'] = ''
    return jobs
