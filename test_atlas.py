import unittest
from atlas import book,evaluate,fee
class Tests(unittest.TestCase):
 def test_book(self):
  self.assertEqual(book({'orderbook_fp':{'yes_dollars':[['0.40','2']], 'no_dollars':[['0.55','3']]}}),((40,2),(55,3)))
 def test_normal(self):
  r=evaluate((40,2),(55,3));self.assertEqual(r['spread'],5);self.assertEqual(r['pair_cost'],105);self.assertLess(r['pair_net'],0)
 def test_empty(self): self.assertIsNone(evaluate((None,0),(50,2)))
 def test_fee(self): self.assertEqual(fee(50),2)
if __name__=='__main__':unittest.main()
