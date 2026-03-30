import streamlit as st
import pandas as pd
from datetime import datetime
from database import (init_db, get_jobs, get_bids, get_messages, get_stats,
                      save_bid, update_bid, save_message, update_job_status)

st.set_page_config(page_title='Upwork Agent — Daniel S.', page_icon='🎯', layout='wide')
init_db()

with st.sidebar:
    st.title('🎯 Upwork Agent')
    st.caption('Daniel S. — AI Automation Specialist')
    st.divider()
    page = st.radio('Navigate', [
        '📊 Overview', '🔍 Job Matches', '📤 My Bids',
        '💬 Correspondence', '➕ Log a Bid', '📨 Log a Message', '⚙️ Run Agent'
    ], label_visibility='collapsed')
    st.divider()
    stats = get_stats()
    st.metric('Jobs Found',     stats['total_jobs'])
    st.metric('Strong Matches', stats['top_jobs'])
    st.metric('Bids Sent',      stats['total_bids'])
    st.metric('Interviews',     stats['interviews'])
    st.metric('Hired',          stats['hired'])

if page == '📊 Overview':
    st.title('📊 Overview')
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric('🔍 Scanned',    stats['total_jobs'])
    c2.metric('✅ Passed',     stats['passed_jobs'])
    c3.metric('🔥 Top 80+',   stats['top_jobs'])
    c4.metric('📤 Bids Sent',  stats['total_bids'])
    c5.metric('🤝 Hired',      stats['hired'])
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.subheader('🔥 Top Matches Now')
        tops = get_jobs(min_score=75, limit=6)
        if tops:
            for j in tops:
                icon = '🔥' if j['score']>=90 else '✅'
                st.markdown(f"{icon} **[{j['title'][:50]}]({j['url']})** {j['score']}/100 | {j.get('budget','N/A')}")
        else:
            st.info('No matches yet — run the agent first.')
    with col2:
        st.subheader('📤 Recent Bids')
        bids = get_bids()[:6]
        if bids:
            icons = {'submitted':'🟡','interview':'🟢','hired':'🏆','rejected':'🔴','no_response':'⚫'}
            for b in bids:
                st.markdown(f"{icons.get(b['status'],'⚪')} **{b['job_title'][:45]}** — {b['status']} | {b['bid_amount']}")
        else:
            st.info('No bids logged yet.')

elif page == '🔍 Job Matches':
    st.title('🔍 Job Matches')
    col1,col2,col3 = st.columns(3)
    min_score    = col1.slider('Min Score',0,100,68)
    tier_filter  = col2.selectbox('Tier',['All','🔥 Excellent 90+','✅ Strong 75-89','👀 Decent 60-74'])
    status_filter= col3.selectbox('Status',['All','new','bid_sent','filtered'])
    jobs = get_jobs(min_score=min_score, status=None if status_filter=='All' else status_filter)
    if tier_filter == '🔥 Excellent 90+':  jobs = [j for j in jobs if j['score']>=90]
    elif tier_filter == '✅ Strong 75-89': jobs = [j for j in jobs if 75<=j['score']<90]
    elif tier_filter == '👀 Decent 60-74': jobs = [j for j in jobs if 60<=j['score']<75]
    st.caption(f'Showing {len(jobs)} jobs')
    for j in jobs:
        score = j['score']
        icon  = '🔥' if score>=90 else '✅' if score>=75 else '👀'
        with st.expander(f"{icon} {score}/100 — {j['title'][:70]}"):
            c1,c2 = st.columns([3,1])
            with c1:
                st.markdown(f"**[Open on Upwork]({j['url']})**")
                st.markdown(f"**Budget:** {j.get('budget','N/A')} | **Suggested Rate:** {j.get('suggested_rate','N/A')}")
                st.markdown(f"**Why it matches:** {j.get('reason','')}")
                if j.get('green_flags'): st.markdown('**Green:** ' + ' · '.join(j['green_flags']))
                if j.get('red_flags'):   st.markdown('**Red:** '   + ' · '.join(j['red_flags']))
                if j.get('win_tip'):     st.info(f"Win Tip: {j['win_tip']}")
            with c2:
                st.markdown(f"**Posted:** {j.get('posted_at','')[:10]}")
                st.markdown(f"**Status:** {j.get('status','new')}")
                new_status = st.selectbox('Update',['new','bid_sent','not_interested'], key=f"st_{j['id']}", label_visibility='collapsed')
                if st.button('Save', key=f"upd_{j['id']}"):
                    update_job_status(j['id'], new_status)
                    st.success('Updated!')
            if j.get('proposal_draft'):
                st.divider()
                st.markdown('**Draft Proposal** — edit before sending')
                st.text_area('', value=j['proposal_draft'], height=200, key=f"draft_{j['id']}")
            with st.expander('Full Job Description'):
                st.write(j.get('description','')[:3000])

elif page == '📤 My Bids':
    st.title('📤 My Bids Tracker')
    status_f = st.selectbox('Filter', ['All','submitted','interview','hired','rejected','no_response'])
    bids = get_bids(status=None if status_f=='All' else status_f)
    st.caption(f'{len(bids)} bids')
    if not bids:
        st.info('No bids logged yet. Use Log a Bid to track your proposals.')
    else:
        icons = {'submitted':'🟡','interview':'🟢','hired':'🏆','rejected':'🔴','no_response':'⚫'}
        for b in bids:
            with st.expander(f"{icons.get(b['status'],'⚪')} {b['job_title'][:65]} — {b['status'].upper()}"):
                c1,c2 = st.columns([2,1])
                with c1:
                    st.markdown(f"**[Job Link]({b['job_url']})**")
                    st.markdown(f"**Bid:** {b['bid_amount']} ({b['bid_type']}) | **Submitted:** {b['submitted_at'][:10]}")
                    if b.get('cover_letter'):
                        st.markdown('**Cover Letter Sent:**')
                        st.text_area('', value=b['cover_letter'], height=150, key=f"cl_{b['id']}", disabled=True)
                    if b.get('client_response'): st.info(b['client_response'])
                    if b.get('notes'): st.caption(b['notes'])
                with c2:
                    new_s    = st.selectbox('Status',['submitted','interview','hired','rejected','no_response'], key=f"bs_{b['id']}")
                    response = st.text_area('Client response', key=f"cr_{b['id']}", height=80)
                    notes    = st.text_input('Notes', key=f"bn_{b['id']}")
                    if st.button('Save', key=f"bsave_{b['id']}"):
                        update_bid(b['id'], new_s, response, notes)
                        st.success('Saved!')

elif page == '💬 Correspondence':
    st.title('💬 Correspondence Log')
    msgs = get_messages()
    if not msgs:
        st.info('No messages logged yet.')
    else:
        df = pd.DataFrame(msgs)[['job_title','direction','sent_at','message','notes']]
        df['sent_at'] = df['sent_at'].str[:16]
        st.dataframe(df, use_container_width=True, height=400)
        st.divider()
        st.subheader('Message Thread')
        job_names = list(set(m['job_title'] for m in msgs))
        selected  = st.selectbox('Select job', job_names)
        for m in msgs:
            if m['job_title'] == selected:
                arrow = '📤 Sent' if m['direction']=='sent' else '📥 Received'
                st.markdown(f'**{arrow}** — {m["sent_at"][:16]}')
                st.text_area('', value=m['message'], height=120, key=f"msg_{m['id']}", disabled=True)
                if m.get('notes'): st.caption(f"Notes: {m['notes']}")
                st.divider()

elif page == '➕ Log a Bid':
    st.title('➕ Log a Bid')
    st.info('Use this every time you submit a proposal on Upwork.')
    jobs = get_jobs(min_score=0, limit=500)
    job_options = {f"{j['title'][:60]} (score:{j['score']})": j for j in jobs}
    job_options['Manual Entry'] = None
    selected_label = st.selectbox('Select job or manual entry', list(job_options.keys()))
    selected_job   = job_options[selected_label]
    col1, col2 = st.columns(2)
    with col1:
        job_title = st.text_input('Job Title', value=selected_job['title'] if selected_job else '')
        job_url   = st.text_input('Job URL',   value=selected_job['url']   if selected_job else '')
        job_id    = selected_job['id'] if selected_job else job_url
    with col2:
        bid_amount = st.text_input('Your Bid (e.g. 20/hr or 250 fixed)')
        bid_type   = st.selectbox('Type', ['hourly','fixed-price'])
    cover_letter = st.text_area('Cover Letter / Proposal Sent', height=200,
                                value=selected_job.get('proposal_draft','') if selected_job else '')
    notes = st.text_input('Notes (optional)')
    if st.button('Save Bid', type='primary'):
        if job_title and bid_amount and cover_letter:
            save_bid(job_id or job_url, job_title, job_url, bid_amount, bid_type, cover_letter, notes)
            st.success(f'Bid logged for: {job_title[:50]}')
            st.balloons()
        else:
            st.error('Please fill in Job Title, Bid Amount, and Cover Letter.')

elif page == '📨 Log a Message':
    st.title('📨 Log a Message')
    st.info('Log any message you sent or received on Upwork for a job.')
    jobs = get_jobs(min_score=0, limit=500)
    job_options = {f"{j['title'][:60]}": j for j in jobs}
    job_options['Manual Entry'] = None
    selected_label = st.selectbox('Select job', list(job_options.keys()))
    selected_job   = job_options[selected_label]
    col1, col2 = st.columns(2)
    with col1:
        job_title = st.text_input('Job Title', value=selected_job['title'] if selected_job else '')
        job_id    = selected_job['id'] if selected_job else job_title
    with col2:
        direction = st.selectbox('Direction', ['sent','received'])
    message = st.text_area('Message Content', height=200)
    notes   = st.text_input('Notes (optional)')
    if st.button('Save Message', type='primary'):
        if job_title and message:
            save_message(job_id, job_title, direction, message, notes)
            st.success('Message logged!')
        else:
            st.error('Please fill in Job Title and Message.')

elif page == '⚙️ Run Agent':
    st.title('⚙️ Run Agent')
    st.info('Click the button to scan Upwork for new matching jobs right now.')
    col1, col2 = st.columns(2)
    with col1:
        st.metric('Last Jobs Found', stats['total_jobs'])
        st.metric('Last Passed Filter', stats['passed_jobs'])
    with col2:
        st.metric('Top Matches 80+', stats['top_jobs'])
        st.metric('Total Bids Sent', stats['total_bids'])
    st.divider()
    if st.button('▶️ Run Pipeline Now', type='primary', use_container_width=True):
        with st.spinner('Scanning Upwork for jobs... this takes 1-2 minutes...'):
            try:
                from scheduler import run_pipeline
                run_pipeline()
                st.success('Pipeline complete! Check Job Matches for results.')
                st.rerun()
            except Exception as e:
                st.error(f'Error: {e}')
