import logging
import re

logger = logging.getLogger(__name__)

class DocumentClassifier:
    def __init__(self):
        # Define keyword patterns for each category
        # Using regex for flexible matching (case insensitive)
        self.rules = {
            "Government": [
                r"passport", r"republic", r"government", r"driving license", r"driver's license", 
                r"voter", r"identity card", r"aadhaar", r"pan card", r"ssn", r"social security"
            ],
            "Legal": [
                r"agreement", r"contract", r"terms and conditions", r"terms of service", 
                r"affidavit", r"deed", r"memorandum", r"non-disclosure", r"nda"
            ],
            "Financial": [
                r"invoice", r"receipt", r"tax", r"bill", r"statement", r"balance", 
                r"payment", r"transaction", r"amount", r"currency"
            ],
            "Medical": [
                r"hospital", r"clinic", r"prescription", r"medical", r"patient", 
                r"doctor", r"diagnosis", r"lab report", r"radiology"
            ],
            "Educational": [
                r"certificate", r"degree", r"diploma", r"university", r"college", 
                r"school", r"transcript", r"grade sheet", r"mark sheet"
            ]
        }
        
        # Compile regexes for performance
        self.patterns = {
            cat: [re.compile(p, re.IGNORECASE) for p in pats]
            for cat, pats in self.rules.items()
        }

    def classify(self, text: str) -> str:
        """
        Classifies document text into a specific sub-category.
        Returns 'General' if no specific keywords match.
        """
        if not text:
            return "General"
            
        scores = {cat: 0 for cat in self.rules.keys()}
        
        # Simple scoring based on keyword matches
        for cat, compiled_patterns in self.patterns.items():
            for pattern in compiled_patterns:
                if pattern.search(text):
                    scores[cat] += 1
        
        # Find category with max score
        best_cat = max(scores, key=scores.get)
        
        if scores[best_cat] > 0:
            return best_cat
        
        return "General"
