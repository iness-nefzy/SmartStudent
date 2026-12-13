import unittest
from src.train import train_and_save
from src.predict import predict
from src.data import generate_students

class SmartStudentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifact, cls.metrics = train_and_save()

    def test_reproducibility(self):
        self.assertTrue(generate_students(20).equals(generate_students(20)))

    def test_risk_order(self):
        regular = predict(dict(note_moyenne=15, absences=2, heures_revision=3.5, heures_sommeil=8), self.artifact)
        risk = predict(dict(note_moyenne=7, absences=12, heures_revision=.5, heures_sommeil=5), self.artifact)
        self.assertLess(regular['probability'], risk['probability'])
        self.assertNotEqual(regular['cluster'], risk['cluster'])
        for result in (regular, risk):
            self.assertTrue(0 <= result['probability'] <= 1)
            self.assertTrue(result['recommendations'])

    def test_invalid_value(self):
        for note in (-1, 21, float('nan')):
            with self.assertRaises(ValueError):
                predict(dict(note_moyenne=note, absences=2, heures_revision=3, heures_sommeil=8), self.artifact)

    def test_metrics(self):
        self.assertGreater(self.metrics['classification']['roc_auc'], .5)
        self.assertIn(self.metrics['clustering']['k'], range(2, 7))

if __name__ == '__main__':
    unittest.main()
