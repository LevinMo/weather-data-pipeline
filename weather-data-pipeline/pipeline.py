"""Idempotent hourly weather ETL; SQLite offline, PostgreSQL optional."""
import argparse, csv, json, logging, math, os, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT=Path(__file__).parent
LOCATIONS={'Stuttgart':(48.7758,9.1829),'Munich':(48.1351,11.5820),'Frankfurt':(50.1109,8.6821)}
FIELDS=('location','observed_at','temperature_c','humidity_pct','wind_kmh')
LOG=logging.getLogger('weather_etl')

def fetch(city):
    lat,lon=LOCATIONS[city]
    query=urlencode({'latitude':lat,'longitude':lon,'hourly':'temperature_2m,relative_humidity_2m,wind_speed_10m','past_days':2,'forecast_days':1,'timezone':'GMT'})
    with urlopen('https://api.open-meteo.com/v1/forecast?'+query,timeout=25) as response:
        return json.load(response)

def transform(city,payload,now=None):
    h=payload['hourly']; keys=('time','temperature_2m','relative_humidity_2m','wind_speed_10m')
    if len({len(h[k]) for k in keys})!=1: raise ValueError('Hourly arrays have unequal length')
    now=now or datetime.now(timezone.utc); accepted=[]; rejected=0
    for timestamp,temp,humidity,wind in zip(*(h[k] for k in keys)):
        try:
            dt=datetime.fromisoformat(timestamp)
            if dt.tzinfo is None: dt=dt.replace(tzinfo=timezone.utc)
            dt=dt.astimezone(timezone.utc)
            if dt>now: continue
            t,r,w=map(float,(temp,humidity,wind))
            if not all(map(math.isfinite,(t,r,w))) or not (-90<=t<=65 and 0<=r<=100 and 0<=w<=400): raise ValueError('Invalid measurement')
            accepted.append((city,dt.isoformat(timespec='minutes'),t,r,w))
        except (ValueError,TypeError,OverflowError): rejected+=1
    return accepted,rejected

def connect(db):
    if db.startswith(('postgresql://','postgres://')):
        import psycopg
        return psycopg.connect(db), '%s'
    return sqlite3.connect(db), '?'

def store(db,rows):
    conn,p=connect(db)
    try:
        with conn:
            conn.execute('CREATE TABLE IF NOT EXISTS weather (location TEXT NOT NULL, observed_at TEXT NOT NULL, temperature_c REAL NOT NULL, humidity_pct REAL NOT NULL, wind_kmh REAL NOT NULL, PRIMARY KEY(location, observed_at))')
            sql=f'INSERT INTO weather ({",".join(FIELDS)}) VALUES ({",".join([p]*5)}) ON CONFLICT(location, observed_at) DO UPDATE SET temperature_c=excluded.temperature_c, humidity_pct=excluded.humidity_pct, wind_kmh=excluded.wind_kmh'
            with_cursor=conn.cursor(); with_cursor.executemany(sql,rows); with_cursor.close()
    finally: conn.close()

def daily_summary(db):
    conn,_=connect(db)
    try:
        return conn.execute('SELECT location, SUBSTR(observed_at,1,10) AS day, COUNT(*) AS hours, ROUND(AVG(temperature_c)*100)/100 AS avg_temp_c, ROUND(AVG(humidity_pct)*100)/100 AS avg_humidity_pct, MAX(wind_kmh) AS max_wind_kmh FROM weather GROUP BY location,SUBSTR(observed_at,1,10) ORDER BY day,location').fetchall()
    finally: conn.close()

def export(db,path):
    rows=daily_summary(db)
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        out=csv.writer(f); out.writerow(['location','day','hours','avg_temp_c','avg_humidity_pct','max_wind_kmh']); out.writerows(rows)
    return len(rows)

def run(db,mode,output):
    all_rows=[]; rejected=0
    if mode=='fixture':
        inputs=json.loads((ROOT/'data/fixture.json').read_text()); now=datetime.fromisoformat('2025-01-03T00:00:00+00:00')
    else:
        inputs={city:fetch(city) for city in LOCATIONS}; now=datetime.now(timezone.utc)
    for city,payload in inputs.items():
        rows,bad=transform(city,payload,now); all_rows.extend(rows); rejected+=bad
    if not all_rows: raise ValueError('No valid rows; refusing empty load')
    store(db,all_rows); count=export(db,output)
    LOG.info('mode=%s accepted=%d rejected=%d daily_groups=%d',mode,len(all_rows),rejected,count)
    return len(all_rows),rejected,count

if __name__=='__main__':
    logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
    parser=argparse.ArgumentParser(); parser.add_argument('--mode',choices=['fixture','live'],default='fixture'); parser.add_argument('--db',default=os.getenv('DATABASE_URL',str(ROOT/'weather.db'))); parser.add_argument('--output',default=str(ROOT/'output/daily.csv')); args=parser.parse_args()
    run(args.db,args.mode,args.output)
