import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from api import app,query
client=TestClient(app)
class ReportTests(unittest.TestCase):
    def test_totals(self):
        rows=client.get('/daily').json()
        self.assertEqual(len(rows),366)
        self.assertEqual(len(client.get('/daily?month=2').json()),29)
        self.assertEqual(client.get('/daily?month=13').status_code,422)
        self.assertEqual(client.get('/forecast').json()['day'],'2025-01-01')
        self.assertEqual(client.get('/').status_code,200)
        for i,r in enumerate(rows):
            if i>=7:
                self.assertEqual(r['baseline'],rows[i-7]['gwh'])
        raw=query("select sum(mw) as energy, max(mw) as peak from meter where day like '2024-%'")[0]
        self.assertAlmostEqual(sum(r['gwh'] for r in rows),raw['energy']/1000)
        self.assertEqual(max(r['peak_mw'] for r in rows),raw['peak'])

    def test_missing_forecast(self):
        with patch('api.query', return_value=[]):
            response = client.get('/forecast')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['detail'], 'Forecast not available')
