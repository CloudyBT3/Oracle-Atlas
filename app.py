import streamlit as st
from pathlib import Path
import csv
import atlas

st.set_page_config(page_title='Oracle Atlas', page_icon='🌐', layout='wide')
st.title('🌐 Oracle Atlas')
st.caption('Read-only market research | No orders | No credentials')
st.info('Observations are not verified trading opportunities. All prices and estimated fees are in cents.')
limit = st.slider('Markets to inspect', 5, 50, 10, 5)
if st.button('Scan markets', type='primary'):
    try:
        with st.spinner('Reading public market order books…'):
            rows, errors = atlas.scan(limit)
        st.session_state['atlas_rows'] = rows
        st.session_state['atlas_errors'] = errors
        try:
            atlas.append(rows)
        except Exception as exc:
            st.warning(f'Journal write failed: {exc}')
    except Exception as exc:
        st.error(f'Scan failed: {exc}')
rows = st.session_state.get('atlas_rows', [])
errors = st.session_state.get('atlas_errors', [])
a,b,c = st.columns(3)
a.metric('Usable books', len(rows))
b.metric('Scan errors', len(errors))
c.metric('Crossed books', sum(r['spread'] < 0 for r in rows))
st.subheader('Latest observations')
if rows:
    st.dataframe(sorted(rows, key=lambda r:r['pair_net'], reverse=True), use_container_width=True, hide_index=True)
else:
    st.caption('Press Scan markets to collect observations.')
if errors:
    with st.expander('Scan error details'):
        for error in errors:
            st.text(error)
st.subheader('Research journal')
p = Path('atlas_journal.csv')
if p.exists():
    try:
        with p.open(encoding='utf8', newline='') as f:
            journal = list(csv.DictReader(f))
        st.dataframe(journal[-200:], use_container_width=True, hide_index=True)
        st.download_button('Download journal', p.read_bytes(), 'atlas_journal.csv', 'text/csv')
    except Exception as exc:
        st.warning(f'Journal read failed: {exc}')
else:
    st.caption('No journal yet.')
st.caption('Cloud storage may reset on reboot or redeployment. Download your journal to preserve it. Scans run only when requested; background collection is not enabled here.')
