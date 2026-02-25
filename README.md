# 🧠 MindCare - Mental Health Support Chatbot

A responsive, intent-based NLP chatbot providing mental health support with
real-time chat interface, crisis detection, sentiment analysis, and evidence-based
coping strategies.

## Features

- **Intent Classification**: Ensemble ML model (SVM + Logistic Regression + SGD + Naive Bayes)
- **Crisis Detection**: Real-time detection of suicidal ideation and self-harm
- **Sentiment Analysis**: Tracks emotional state throughout conversation
- **25+ Intent Categories**: Including anxiety, depression, stress, grief, relationships
- **Real-time WebSocket Chat**: Instant responses via Socket.IO
- **Conversation Context**: Maintains session history and emotional trends
- **Responsive UI**: Works on desktop and mobile
- **Evidence-based Responses**: Grounding techniques, breathing exercises, CBT strategies

## Quick Start

### 1. Clone and Setup
```bash
cd mental_health_chatbot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm  # Optional