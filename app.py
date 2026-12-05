import streamlit as st
import pandas as pd
from atlas import scan,append
st.set_page_config(page_title='Oracle Atlas',layout='wide')
st.title('Oracle Atlas | Research laboratory')
st.caption('Read-only market scanner • No real orders • No API keys')
st.info('First experiment: inspect executable quotes, spreads and apparent crossed books. A normal single-market YES/NO pair cannot yield arbitrage from one consistent order book. Crossed quotes are data-quality flags, not trades.')
limit=st.slider('Markets per scan',5,100,30)
if st.button('Scan markets'):
    try:
        with st.spinner('Reading public order books…'):
            rows,errors=scan(limit);append(rows)
        st.session_state['rows']=rows;st.session_state['errors']=errors
    except Exception as e: st.error(f'Scan failed: {e}')
rows=st.session_state.get('rows',[])
if rows:
    df=pd.DataFrame(rows);a,b,c=st.columns(3);a.metric('Usable books',len(df));b.metric('Crossed book flags',int((df.spread<0).sum()));c.metric('Real money exposed','$0');st.dataframe(df,use_container_width=True);st.download_button('Download scan CSV',df.to_csv(index=False),'atlas_scan.csv')
for e in st.session_state.get('errors',[]):st.warning(e)
try:
    journal=pd.read_csv('atlas_journal.csv');st.subheader('Research journal');st.metric('Recorded observations',len(journal));st.download_button('Download full journal',journal.to_csv(index=False),'atlas_journal.csv')
except FileNotFoundError:pass
st.caption('Fee estimate: general taker formula, rounded per one-contract order; actual market-specific fees may differ. Journal storage on Streamlit Cloud may reset.')
