from transformers import pipeline
import torch
import logging

# Set up logger
logger = logging.getLogger(__name__)

class NLUModule:
    def __init__(self):
        self.device = 0 if torch.cuda.is_available() else -1
        
        logger.info("Loading intent classification model...")
        self.intent_classifier = pipeline(
            "text-classification",
            model="distilbert-base-uncased",
            device=self.device
        )
        
        logger.info("Loading NER model...")
        self.ner_pipeline = pipeline(
            "ner",
            model="dslim/bert-base-NER",
            device=self.device
        )
        
        logger.info("Loading sentiment analysis model...")
        self.sentiment_analyzer = pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            device=self.device
        )
    
    def understand_input(self, text: str):
        try:
            intent = self.intent_classifier(text[:512])
            entities = self.ner_pipeline(text[:512])
            sentiment = self.sentiment_analyzer(text[:512])
            
            return {
                "intent": intent,
                "entities": entities,
                "sentiment": sentiment
            }
        except Exception as e:
            logger.error(f"Error in understand_input: {str(e)}")
            return {
                "intent": [{"label": "error", "score": 1.0}],
                "entities": [],
                "sentiment": {"label": "neutral", "score": 1.0}
            }