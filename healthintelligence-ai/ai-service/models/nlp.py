"""
HealthIntelligence AI - Medical NLP
Natural language processing for medical text
"""

from typing import Dict, Any, List
import structlog
import re

logger = structlog.get_logger()


class MedicalNLP:
    """Medical NLP for entity extraction and text analysis"""
    
    def __init__(self):
        self.is_loaded = False
        self.medical_terms = {}
        self.entity_patterns = {}
    
    async def load(self):
        """Load NLP models and medical dictionaries"""
        logger.info("Loading medical NLP models...")
        
        # Medical entity patterns
        self.entity_patterns = {
            "medication": [
                r"\b(aspirin|ibuprofen|acetaminophen|lisinopril|metformin|atorvastatin|"
                r"amlodipine|omeprazole|metoprolol|levothyroxine)\b",
                r"\b\d+\s*(mg|mcg|g|ml)\s+(tablet|capsule|injection|solution)\b"
            ],
            "condition": [
                r"\b(hypertension|diabetes|asthma|depression|anxiety|arthritis|"
                r"heart disease|cancer|stroke|pneumonia|infection)\b",
                r"\b(chronic|acute)\s+\w+\b"
            ],
            "symptom": [
                r"\b(pain|fever|headache|nausea|fatigue|dizziness|cough|"
                r"shortness of breath|chest pain|rash|swelling)\b"
            ],
            "procedure": [
                r"\b(surgery|biopsy|endoscopy|colonoscopy|mri|ct scan|x-ray|"
                r"ultrasound|blood test|ecg|eeg)\b"
            ],
            "anatomy": [
                r"\b(heart|lungs|liver|kidney|brain|stomach|intestine|"
                r"blood|skin|bone|muscle|nerve)\b"
            ],
            "lab_value": [
                r"\b\d+\.?\d*\s*(mg/dL|mmol/L|g/L|U/L|mEq/L)\b",
                r"\b(HbA1c|glucose|cholesterol|creatinine|WBC|RBC|platelet|"
                r"hemoglobin|sodium|potassium)\s*:?\s*\d+\.?\d*"
            ]
        }
        
        # Medical terms dictionary
        self.medical_terms = {
            "medications": [
                "aspirin", "ibuprofen", "acetaminophen", "lisinopril", "metformin",
                "atorvastatin", "amlodipine", "omeprazole", "metoprolol", "levothyroxine",
                "insulin", "warfarin", "digoxin", "furosemide", "hydrochlorothiazide"
            ],
            "conditions": [
                "hypertension", "diabetes", "type 1 diabetes", "type 2 diabetes",
                "asthma", "copd", "depression", "anxiety", "bipolar disorder",
                "arthritis", "osteoarthritis", "rheumatoid arthritis",
                "heart disease", "coronary artery disease", "heart failure",
                "stroke", "cancer", "pneumonia", "bronchitis", "influenza"
            ],
            "symptoms": [
                "pain", "chest pain", "abdominal pain", "headache", "migraine",
                "fever", "nausea", "vomiting", "diarrhea", "constipation",
                "fatigue", "weakness", "dizziness", "vertigo", "syncope",
                "cough", "shortness of breath", "dyspnea", "wheezing",
                "rash", "pruritus", "swelling", "edema"
            ],
            "procedures": [
                "surgery", "operation", "biopsy", "endoscopy", "colonoscopy",
                "mri", "ct scan", "x-ray", "radiograph", "ultrasound",
                "echocardiogram", "ecg", "eeg", "emg", "blood test",
                "urinalysis", "spirometry", "bronchoscopy"
            ]
        }
        
        self.is_loaded = True
        logger.info("Medical NLP models loaded")
    
    async def analyze(
        self,
        text: str,
        analysis_type: str = "extract_entities"
    ) -> Dict[str, Any]:
        """Analyze medical text"""
        if analysis_type == "extract_entities":
            return await self._extract_entities(text)
        elif analysis_type == "sentiment":
            return await self._analyze_sentiment(text)
        elif analysis_type == "summarize":
            return await self._summarize(text)
        else:
            raise ValueError(f"Unknown analysis type: {analysis_type}")
    
    async def _extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract medical entities from text"""
        entities = []
        text_lower = text.lower()
        
        # Extract using patterns
        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text_lower, re.IGNORECASE)
                for match in matches:
                    entities.append({
                        "text": match.group(),
                        "type": entity_type,
                        "start": match.start(),
                        "end": match.end(),
                        "confidence": 0.85
                    })
        
        # Extract using dictionary matching
        for entity_type, terms in self.medical_terms.items():
            for term in terms:
                if term in text_lower:
                    start = text_lower.find(term)
                    # Check if already found by pattern
                    if not any(e["start"] == start for e in entities):
                        entities.append({
                            "text": term,
                            "type": entity_type.rstrip("s"),  # Remove plural 's'
                            "start": start,
                            "end": start + len(term),
                            "confidence": 0.90
                        })
        
        # Remove duplicates and sort
        seen = set()
        unique_entities = []
        for e in sorted(entities, key=lambda x: x["start"]):
            key = (e["text"].lower(), e["type"])
            if key not in seen:
                seen.add(key)
                unique_entities.append(e)
        
        # Extract relationships
        relationships = self._extract_relationships(text, unique_entities)
        
        return {
            "entities": unique_entities,
            "relationships": relationships
        }
    
    def _extract_relationships(
        self,
        text: str,
        entities: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract relationships between entities"""
        relationships = []
        
        # Look for medication-condition relationships
        medication_entities = [e for e in entities if e["type"] == "medication"]
        condition_entities = [e for e in entities if e["type"] == "condition"]
        symptom_entities = [e for e in entities if e["type"] == "symptom"]
        
        # Simple proximity-based relationship extraction
        for med in medication_entities:
            for cond in condition_entities:
                distance = abs(med["start"] - cond["start"])
                if distance < 100:  # Within 100 characters
                    relationships.append({
                        "type": "treats",
                        "source": med,
                        "target": cond,
                        "confidence": max(0.5, 1 - distance / 100)
                    })
        
        for cond in condition_entities:
            for sym in symptom_entities:
                distance = abs(cond["start"] - sym["start"])
                if distance < 100:
                    relationships.append({
                        "type": "presents_with",
                        "source": cond,
                        "target": sym,
                        "confidence": max(0.5, 1 - distance / 100)
                    })
        
        return relationships
    
    async def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of medical text"""
        # Simple rule-based sentiment analysis
        positive_words = ["improved", "better", "good", "excellent", "positive", "stable", "normal"]
        negative_words = ["worse", "poor", "severe", "critical", "negative", "abnormal", "concerning"]
        
        text_lower = text.lower()
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
            score = min(1.0, 0.5 + (positive_count - negative_count) * 0.1)
        elif negative_count > positive_count:
            sentiment = "negative"
            score = max(0.0, 0.5 - (negative_count - positive_count) * 0.1)
        else:
            sentiment = "neutral"
            score = 0.5
        
        return {
            "sentiment": sentiment,
            "score": score,
            "positive_indicators": positive_count,
            "negative_indicators": negative_count
        }
    
    async def _summarize(self, text: str) -> Dict[str, Any]:
        """Generate summary of medical text"""
        # Simple extractive summarization
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        # Score sentences based on medical term density
        scored_sentences = []
        for sentence in sentences:
            score = 0
            sentence_lower = sentence.lower()
            
            # Check for medical terms
            for terms in self.medical_terms.values():
                score += sum(1 for term in terms if term in sentence_lower)
            
            # Check for numerical values (often important in medical text)
            score += len(re.findall(r'\d+\.?\d*', sentence)) * 0.5
            
            scored_sentences.append((sentence, score))
        
        # Get top sentences
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        top_sentences = [s[0] for s in scored_sentences[:3]]
        
        # Sort by original order
        top_sentences.sort(key=lambda x: text.find(x))
        
        summary = ". ".join(top_sentences) + "."
        
        return {
            "summary": summary,
            "original_length": len(text),
            "summary_length": len(summary),
            "compression_ratio": len(summary) / len(text) if text else 0,
            "key_sentences": len(top_sentences)
        }
