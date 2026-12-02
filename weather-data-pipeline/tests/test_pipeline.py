import unittest,tempfile,sqlite3,json
from pathlib import Path
from datetime import datetime,timezone
from pipeline import transform,store,run,daily_summary,ROOT
class ETLTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=str(Path(self.tmp.name)/'test.db'); self.out=Path(self.tmp.name)/'out.csv'
    def tearDown(self): self.tmp.cleanup()
    def test_fixture(self):
        self.assertEqual(run(self.db,'fixture',self.out),(143,1,6)); self.assertTrue(self.out.exists())
    def test_idempotent(self):
        run(self.db,'fixture',self.out); run(self.db,'fixture',self.out)
        with sqlite3.connect(self.db) as c: self.assertEqual(c.execute('select count(*) from weather').fetchone()[0],143)
    def test_update(self):
        row=('Stuttgart','2025-01-01T00:00+00:00',1,50,5); store(self.db,[row]); store(self.db,[row[:2]+(4,50,5)])
        self.assertEqual(daily_summary(self.db)[0][3],4)
    def test_unequal_lengths(self):
        with self.assertRaises(ValueError): transform('X',{'hourly':{'time':['2025-01-01'],'temperature_2m':[],'relative_humidity_2m':[1],'wind_speed_10m':[1]}})
    def test_future_excluded(self):
        inputs=json.loads((ROOT/'data/fixture.json').read_text()); rows,bad=transform('Munich',inputs['Munich'],datetime(2025,1,1,tzinfo=timezone.utc)); self.assertEqual(len(rows),1)
    def test_nan_rejected(self):
        p={'hourly':{'time':['2025-01-01T00:00'],'temperature_2m':[float('nan')],'relative_humidity_2m':[60],'wind_speed_10m':[5]}}; self.assertEqual(transform('X',p),([],1))
if __name__=='__main__': unittest.main()
