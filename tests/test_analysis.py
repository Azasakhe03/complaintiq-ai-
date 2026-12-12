import unittest

from scripts.analyze_complaints import classify_sentiment, classify_severity

class TestComplaintAnalysis(unittest.TestCase):

def test_negative_sentiment(self):
    result = classify_sentiment(
        "I am disappointed and frustrated with the poor service."
    )
    self.assertEqual(result, "Negative")

def test_positive_sentiment(self):
    result = classify_sentiment(
        "Thank you for the excellent and helpful service."
    )
    self.assertEqual(result, "Positive")

def test_neutral_sentiment(self):
    result = classify_sentiment(
        "I contacted the department yesterday."
    )
    self.assertEqual(result, "Neutral")

def test_high_severity(self):
    result = classify_severity(
        "I suspect fraud on my account."
    )
    self.assertEqual(result, "High")

def test_medium_severity(self):
    result = classify_severity(
        "My refund has been delayed."
    )
    self.assertEqual(result, "Medium")

def test_low_severity(self):
    result = classify_severity(
        "I have a general question about the service."
    )
    self.assertEqual(result, "Low")

if name == "main":
unittest.main()
