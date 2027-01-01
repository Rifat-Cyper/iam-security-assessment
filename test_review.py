import unittest
from review import assess,read,run
class Tests(unittest.TestCase):
    def setUp(self):
        self.a=read('before.csv')
    def test_registration_is_not_enforcement(self):
        self.assertIn('F01',assess(dict(self.a['A01'],mfa_registered='yes')))
    def test_disabled_departure(self):
        self.assertFalse(assess(dict(self.a['A19'],enabled='no')))
    def test_two_rules_one_identity(self):
        self.assertEqual(set(assess(dict(self.a['A01'],approved_role='Reader'))),{'F01','F03'})
    def test_due_today(self):
        self.assertFalse(assess(dict(self.a['G02'],review_due='2026-12-31')))
    def test_invalid_date(self):
        self.assertIn('F04',assess(dict(self.a['G02'],review_due='invalid')))
    def test_missing_sponsor(self):
        self.assertIn('F04',assess(dict(self.a['G02'],sponsor=' ')))
    def test_full_register(self):
        rows=run()
        self.assertEqual([(r['id'],r['rule']) for r in rows],[('A01','F01'),('A02','F01'),('A06','F03'),('A11','F03'),('A16','F03'),('A19','F02'),('G01','F04'),('G02','F04')])
        self.assertEqual([(r['id'],r['state']) for r in rows if r['state']!='Cleared'],[('G02','Open')])
