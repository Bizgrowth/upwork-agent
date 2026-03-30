import os
from dotenv import load_dotenv
load_dotenv()

ANTHROPIC_API_KEY  = os.getenv('ANTHROPIC_API_KEY', '')
ANTHROPIC_MODEL    = 'claude-sonnet-4-5'

SCORE_THRESHOLD        = 68
TOP_PROPOSAL_THRESHOLD = 80
CHECK_INTERVAL_MINUTES = 45
MAX_JOBS_PER_RUN       = 60

RSS_FEEDS = [
    'https://www.upwork.com/ab/feed/jobs/rss?q=zapier+automation&sort=recency&paging=0%3B50&api_params=1&payment_verified=1',
    'https://www.upwork.com/ab/feed/jobs/rss?q=make.com+automation&sort=recency&paging=0%3B50&api_params=1&payment_verified=1',
    'https://www.upwork.com/ab/feed/jobs/rss?q=n8n+workflow&sort=recency&paging=0%3B50&api_params=1&payment_verified=1',
    'https://www.upwork.com/ab/feed/jobs/rss?q=AI+automation+business&sort=recency&paging=0%3B50&api_params=1&payment_verified=1',
    'https://www.upwork.com/ab/feed/jobs/rss?q=workflow+automation+consultant&sort=recency&paging=0%3B50&api_params=1&payment_verified=1',
    'https://www.upwork.com/ab/feed/jobs/rss?q=AI+tools+setup+business&sort=recency&paging=0%3B50&api_params=1&payment_verified=1',
]

GOAL_PROFILE = '''
## Who I Am
Daniel S. — AI and Business Operations Specialist, Jacksonville Beach, FL.
5+ years consulting. BBA + MIT (Information Technology).
New to Upwork — actively building first reviews.

## Core Skills
1. AI workflow automation — Zapier, Make.com, n8n, ChatGPT integrations
2. Business process documentation — SOPs, process guides, checklists
3. AI tools setup and onboarding for non-technical small business owners
4. CRM automation — HubSpot, Salesforce, GoHighLevel
5. Operations cleanup — Notion, Google Workspace, spreadsheets
6. AI readiness assessments and roadmaps for small businesses
7. AI-assisted content — emails, blogs, internal docs, social posts

## Proven Results
- Zapier/Make automation reduced client operational costs 30%
- AI-driven CRM systems drove 25% profit margin increase
- POS and loyalty system implementation resulted in 25% revenue increase
- Founded AI Ops Expert — translating AI into practical business applications

## Target Client
- Small business owners, solo founders, coaches, consultants
- Non-technical — knows WHAT they want, not HOW to build it
- US preferred, open to AU/CA/UK with payment verified
- Has at least 1 prior Upwork hire, payment verified

## Rate Strategy
- Hourly: 15 to 25 per hour building first 5 reviews then raise to 35
- Fixed-price: 100 dollar minimum, sweet spot 150 to 400 dollars
- NO: equity only, unpaid test tasks, vague scope, under 50 dollar budget

## Green Flags
- Payment verified plus 100 dollars or more previously spent
- 1 or more prior hires with positive reviews
- Specific business problem described not just a tool list
- Mentions Zapier, Make, n8n, ChatGPT, Notion, HubSpot, GoHighLevel, Airtable
- US, Canada, UK, Australia client
- Small team or solo founder

## Red Flags
- No payment verified
- Zero dollars spent, zero hires
- Budget under 50 dollars for complex work
- Requires deep coding from scratch
- Post under 100 words, vague requirements
- Looking for cheapest option
- Requires obscure proprietary tools
- Free sample or test work as part of application
- Cold SMS outreach automation

## Hard No
- Pure software development
- Data entry or VA tasks below skill level
- Crypto or blockchain
- Adult or gambling industries
'''

PORTFOLIO_SAMPLES = '''
1. AI Customer Support Bot — Built 24/7 AI chatbot for small business.
   Automated 80% of support queries, response time from hours to seconds.
   Tools: ChatGPT API, Zapier, website embed.

2. Zapier and HubSpot CRM Automation — Eliminated manual CRM tasks for B2B firm.
   Result: 30% cost reduction, saved 15+ hours per week.

3. Make.com Operations Workflow — AI ops assessment and 90-day roadmap for 12-person company.
   Implemented invoicing, onboarding, and reporting automations.
   Result: Founder reclaimed 10+ hours per week, 40% less manual work.

4. CRM and Sales Funnel Rebuild — Salesforce Einstein and HubSpot for consulting firm.
   Result: 25% profit margin increase through smarter lead scoring.
'''
