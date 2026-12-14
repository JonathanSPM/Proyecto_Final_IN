import unittest,sqlite3
from datetime import datetime,timedelta
from store import Store
from model import predict
class Tests(unittest.TestCase):
    def setUp(self):self.s=Store(':memory:')
    def test_entry_exit(self):
        self.s.enter('A'); self.assertEqual(self.s.active(),1); self.assertEqual(self.s.exit('A'),15); self.assertEqual(self.s.active(),0)
    def test_duplicate(self):
        self.s.enter('A'); self.assertRaises(sqlite3.IntegrityError,self.s.enter,'A')
    def test_capacity(self):
        self.s.configure(1,15); self.s.enter('A'); self.assertRaises(ValueError,self.s.enter,'B')
    def test_model(self):
        t=datetime(2026,1,1); samples=[(t+timedelta(hours=i),i%24,'Baja' if i%24<12 else 'Alta') for i in range(240)]; result=predict(samples,t+timedelta(days=11),3); self.assertEqual(len(result[2]),3)
    def test_insufficient(self):self.assertIsNone(predict([],datetime.now()))
if __name__=='__main__':unittest.main()
