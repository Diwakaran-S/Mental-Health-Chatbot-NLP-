import json
import os
import random
import numpy as np
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import VotingClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.calibration import CalibratedClassifierCV
from backend.utils.text_preprocessor import TextPreprocessor
from backend.config import Config


class IntentClassifier:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.vectorizer = None
        self.model = None
        self.label_encoder = None
        self.is_trained = False
        self.intents_data = None
        self._load_intents()
    
    def _load_intents(self):
        """Load intent training data"""
        intents_path = os.path.join(Config.DATA_DIR, 'intents.json')
        with open(intents_path, 'r', encoding='utf-8') as f:
            self.intents_data = json.load(f)
    
    def _augment_data(self, texts, labels):
        """Simple data augmentation for better accuracy"""
        augmented_texts = list(texts)
        augmented_labels = list(labels)
        
        for text, label in zip(texts, labels):
            words = text.split()
            
            # Augmentation 1: Remove one word at a time (if long enough)
            if len(words) > 3:
                for i in range(min(len(words), 3)):
                    new_words = words[:i] + words[i+1:]
                    augmented_texts.append(' '.join(new_words))
                    augmented_labels.append(label)
            
            # Augmentation 2: Swap two random words
            if len(words) >= 2:
                new_words = words.copy()
                i, j = random.sample(range(len(words)), 2)
                new_words[i], new_words[j] = new_words[j], new_words[i]
                augmented_texts.append(' '.join(new_words))
                augmented_labels.append(label)
        
        return augmented_texts, augmented_labels
    
    def train(self):
        """Train the intent classifier using ensemble methods"""
        texts = []
        labels = []
        
        for intent in self.intents_data['intents']:
            for pattern in intent['patterns']:
                processed = self.preprocessor.preprocess(pattern)
                texts.append(processed)
                labels.append(intent['tag'])
        
        # Augment data
        texts, labels = self._augment_data(texts, labels)
        
        # Encode labels
        self.label_encoder = LabelEncoder()
        encoded_labels = self.label_encoder.fit_transform(labels)
        
        # TF-IDF Vectorizer with n-grams
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 3),
            max_features=10000,
            sublinear_tf=True,
            min_df=1,
            max_df=0.95,
            analyzer='word',
            token_pattern=r'\b\w+\b'
        )
        
        X = self.vectorizer.fit_transform(texts)
        
        # Create ensemble of classifiers
        svc = CalibratedClassifierCV(
            LinearSVC(C=1.0, max_iter=10000, class_weight='balanced', dual='auto'),
            cv=3
        )
        
        lr = LogisticRegression(
            C=10.0, max_iter=5000,
            class_weight='balanced',
            solver='lbfgs',
            multi_class='multinomial'
        )
        
        sgd = CalibratedClassifierCV(
            SGDClassifier(
                loss='hinge',
                alpha=0.0001,
                max_iter=5000,
                class_weight='balanced'
            ),
            cv=3
        )
        
        nb = MultinomialNB(alpha=0.1)
        
        # Voting Classifier (ensemble)
        self.model = VotingClassifier(
            estimators=[
                ('svc', svc),
                ('lr', lr),
                ('sgd', sgd),
                ('nb', nb)
            ],
            voting='soft',
            weights=[3, 2, 2, 1]
        )
        
        self.model.fit(X, encoded_labels)
        
        # Cross-validation score
        try:
            scores = cross_val_score(
                LogisticRegression(C=10.0, max_iter=5000, solver='lbfgs', multi_class='multinomial'),
                X, encoded_labels, cv=min(3, len(set(labels))), scoring='accuracy'
            )
            print(f"Cross-validation accuracy: {scores.mean():.4f} (+/- {scores.std():.4f})")
        except Exception as e:
            print(f"Cross-validation skipped: {e}")
        
        self.is_trained = True
        self._save_model()
        
        print(f"Model trained on {len(texts)} samples across {len(set(labels))} intents")
        return True
    
    def predict(self, text):
        """Predict intent with confidence score"""
        if not self.is_trained:
            self._load_model()
        
        processed = self.preprocessor.preprocess(text)
        X = self.vectorizer.transform([processed])
        
        probabilities = self.model.predict_proba(X)[0]
        top_indices = np.argsort(probabilities)[::-1][:3]
        
        predictions = []
        for idx in top_indices:
            intent = self.label_encoder.inverse_transform([idx])[0]
            confidence = float(probabilities[idx])
            predictions.append({
                'intent': intent,
                'confidence': confidence
            })
        
        return predictions
    
    def _save_model(self):
        """Save trained model to disk"""
        os.makedirs(Config.MODELS_DIR, exist_ok=True)
        
        joblib.dump(self.model, os.path.join(Config.MODELS_DIR, 'intent_model.pkl'))
        joblib.dump(self.vectorizer, os.path.join(Config.MODELS_DIR, 'tfidf_vectorizer.pkl'))
        joblib.dump(self.label_encoder, os.path.join(Config.MODELS_DIR, 'label_encoder.pkl'))
        
        print("Model saved successfully")
    
    def _load_model(self):
        """Load trained model from disk"""
        try:
            self.model = joblib.load(os.path.join(Config.MODELS_DIR, 'intent_model.pkl'))
            self.vectorizer = joblib.load(os.path.join(Config.MODELS_DIR, 'tfidf_vectorizer.pkl'))
            self.label_encoder = joblib.load(os.path.join(Config.MODELS_DIR, 'label_encoder.pkl'))
            self.is_trained = True
            print("Model loaded successfully")
        except FileNotFoundError:
            print("No saved model found. Training new model...")
            self.train()