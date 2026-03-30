import json, re, anthropic
from config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL, GOAL_PROFILE, SCORE_THRESHOLD
from rich.console import Console

console = Console()
client  = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

PROMPT = '''You are an expert Upwork career coach scoring job opportunities for this freelancer.

FREELANCER GOAL PROFILE:
{goal_profile}

JOB POST:
Title: {title}
Description: {description}
Budget: {budget}

Score 0-100. Respond ONLY with valid JSON, no extra text:
{{
  "score": <integer>,
  "reason": "<2 sentences why it matches or does not>",
  "red_flags": ["<flag>"],
  "green_flags": ["<flag>"],
  "suggested_rate": "<e.g. 20 per hour or 250 fixed>",
  "win_tip": "<one specific tip to win this job, or empty string if skip>"
}}

Rubric: 90-100=perfect apply now, 75-89=strong high priority, 60-74=decent worth applying, 40-59=weak skip unless desperate, 0-39=skip bad fit.'''

def parse_json(raw):
    try: return json.loads(raw)
    except:
        m = re.search(r'\{.*\}', raw, re.DOTALL)
        if m:
            try: return json.loads(m.group())
            except: pass
    return {'score':0,'reason':'Parse error','red_flags':[],'green_flags':[],'suggested_rate':'','win_tip':''}

def score_job(job):
    try:
        prompt = PROMPT.format(
            goal_profile=GOAL_PROFILE,
            title=job.get('title',''),
            description=job.get('description','')[:2500],
            budget=job.get('budget','Not specified'))
        msg = client.messages.create(
            model=ANTHROPIC_MODEL, max_tokens=400, temperature=0.2,
            messages=[{'role':'user','content':prompt}])
        return {**job, **parse_json(msg.content[0].text)}
    except Exception as e:
        console.print(f'[red]Score error:[/red] {e}')
        return {**job,'score':0,'reason':str(e),'red_flags':[],'green_flags':[],'suggested_rate':'','win_tip':''}

def score_batch(jobs):
    passed, failed = [], []
    for i, job in enumerate(jobs):
        console.print(f'[dim]  [{i+1}/{len(jobs)}] {job.get("title","")[:60]}[/dim]')
        result = score_job(job)
        score  = result.get('score',0)
        icon   = '🔥' if score>=90 else '✅' if score>=75 else '👀' if score>=60 else '✗'
        if score >= SCORE_THRESHOLD:
            console.print(f'  {icon} [green]{score}[/green] — {job.get("title","")[:55]}')
            passed.append(result)
        else:
            console.print(f'  {icon} [dim]{score}[/dim] — {job.get("title","")[:55]}')
            failed.append(result)
    passed.sort(key=lambda x: x.get('score',0), reverse=True)
    return passed, failed
