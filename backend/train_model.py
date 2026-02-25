#!/usr/bin/env python3
"""Script to train the intent classification model"""

import sys
import os
import io

# Fix Windows console encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.intent_classifier import IntentClassifier
from backend.utils.logger import setup_logger


def main():
    logger = setup_logger('training')
    logger.info("Starting model training...")
    
    classifier = IntentClassifier()
    success = classifier.train()
    
    if success:
        logger.info("Model training completed successfully!")
        
        # Test predictions
        test_messages = [
            "hello there",
            "i feel really sad today",
            "i have bad anxiety",
            "i want to kill myself",
            "how do i cope with stress",
            "i feel lonely",
            "teach me mindfulness",
            "thank you for helping",
            "goodbye",
            "i feel good today",
            "i hate my job",
            "my relationship is falling apart",
            "i cant sleep at night",
            "i need a therapist"
        ]
        
        logger.info("")
        logger.info("--- Test Predictions ---")
        for msg in test_messages:
            predictions = classifier.predict(msg)
            top = predictions[0]
            logger.info(
                f"  '{msg}' -> {top['intent']} "
                f"(confidence: {top['confidence']:.4f})"
            )
    else:
        logger.error("Model training failed!")


if __name__ == '__main__':
    main()