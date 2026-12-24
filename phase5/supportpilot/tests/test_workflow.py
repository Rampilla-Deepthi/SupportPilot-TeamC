import unittest
from agents import validation
from ml.classifier import classify

class WorkflowTests(unittest.TestCase):
    def test_formula(self):
        c = {"description": "one two three four five six seven eight", "email": "a@b.co", "phone": "1",
             "selected": "X", "category": "X", "diagnosis": 0.8, "similarity": 0.82, "steps": [1, 2, 3]}
        validation.run(c)
        self.assertEqual(c["confidence"], 84.8)

    def test_classifier(self):
        self.assertEqual(classify("My calls keep disconnecting")[0], "Call Drops")
