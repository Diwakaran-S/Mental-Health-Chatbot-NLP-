import re
import string
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)

class TextPreprocessor:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        # Keep emotion-related stop words
        self.keep_words = {
            'not', 'no', 'nor', 'neither', 'never', 'nobody', 'nothing',
            'nowhere', 'hardly', 'barely', 'cannot', "can't", "won't",
            "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't",
            "weren't", "shouldn't", "wouldn't", "couldn't", "mustn't",
            'very', 'too', 'so', 'more', 'most', 'own', 'self',
            'i', 'me', 'my', 'myself', 'we', 'our', 'you', 'your',
            'myself', 'again', 'against', 'am', 'been', 'being', 'do',
            'does', 'did', 'doing', 'have', 'has', 'had', 'having',
            'should', 'could', 'would', 'will', 'just', 'now',
            'feeling', 'feel', 'felt'
        }
        self.stop_words -= self.keep_words
    
    def clean_text(self, text):
        """Basic text cleaning"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower().strip()
        
        # Expand contractions
        text = self._expand_contractions(text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\'\-]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _expand_contractions(self, text):
        """Expand common contractions"""
        contractions = {
            "i'm": "i am", "i've": "i have", "i'll": "i will",
            "i'd": "i would", "i'd": "i had",
            "you're": "you are", "you've": "you have",
            "you'll": "you will", "you'd": "you would",
            "he's": "he is", "she's": "she is", "it's": "it is",
            "we're": "we are", "we've": "we have", "we'll": "we will",
            "they're": "they are", "they've": "they have",
            "they'll": "they will", "they'd": "they would",
            "that's": "that is", "who's": "who is",
            "what's": "what is", "where's": "where is",
            "there's": "there is", "here's": "here is",
            "can't": "cannot", "couldn't": "could not",
            "shouldn't": "should not", "wouldn't": "would not",
            "won't": "will not", "don't": "do not",
            "doesn't": "does not", "didn't": "did not",
            "isn't": "is not", "aren't": "are not",
            "wasn't": "was not", "weren't": "were not",
            "haven't": "have not", "hasn't": "has not",
            "hadn't": "had not", "let's": "let us",
            "gonna": "going to", "wanna": "want to",
            "gotta": "got to", "kinda": "kind of",
            "sorta": "sort of", "dunno": "do not know",
            "ain't": "is not", "ima": "i am going to",
            "im": "i am", "ive": "i have",
            "cant": "cannot", "dont": "do not",
            "doesnt": "does not", "didnt": "did not",
            "isnt": "is not", "arent": "are not",
            "wasnt": "was not", "werent": "were not",
            "havent": "have not", "hasnt": "has not",
            "hadnt": "had not", "wouldnt": "would not",
            "couldnt": "could not", "shouldnt": "should not",
            "wont": "will not", "thats": "that is"
        }
        
        for contraction, expansion in contractions.items():
            text = text.replace(contraction, expansion)
        
        return text
    
    def preprocess(self, text, remove_stopwords=False):
        """Full preprocessing pipeline"""
        text = self.clean_text(text)
        
        # Tokenize
        try:
            tokens = word_tokenize(text)
        except Exception:
            tokens = text.split()
        
        # Optional: Remove stopwords (careful with emotion text)
        if remove_stopwords:
            tokens = [t for t in tokens if t not in self.stop_words]
        
        # Lemmatize
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens]
        
        return ' '.join(tokens)
    
    def get_tokens(self, text):
        """Get preprocessed tokens"""
        processed = self.preprocess(text)
        return processed.split()