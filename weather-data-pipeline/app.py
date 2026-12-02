import streamlit as st
import pandas as pd
from pathlib import Path
st.set_page_config(page_title='Weather Operations',layout='wide')
st.title('Weather Operations · Data Pipeline')
st.caption('Tagesaggregate aus ETL · Quelle und Modus siehe README und Pipeline-Log')
path=Path(__file__).parent/'output/daily.csv'
if not path.exists(): st.info('Zuerst python pipeline.py ausführen.'); st.stop()
df=pd.read_csv(path); df['day']=pd.to_datetime(df['day']); cities=st.multiselect('Standorte',df.location.unique(),default=list(df.location.unique())); df=df[df.location.isin(cities)]
if df.empty: st.info('Keine Daten für die Auswahl.'); st.stop()
a,b,c=st.columns(3); a.metric('Stundenwerte',int(df.hours.sum())); b.metric('Gewichtete Ø Temperatur',f'{(df.avg_temp_c*df.hours).sum()/df.hours.sum():.1f} °C'); c.metric('Max. Wind',f'{df.max_wind_kmh.max():.1f} km/h')
st.subheader('Temperaturverlauf'); st.line_chart(df.pivot(index='day',columns='location',values='avg_temp_c'))
st.subheader('Datenabdeckung (Stunden pro Tag)'); st.bar_chart(df.pivot(index='day',columns='location',values='hours'))
st.dataframe(df,use_container_width=True); st.download_button('CSV exportieren',df.to_csv(index=False),'daily.csv','text/csv')
