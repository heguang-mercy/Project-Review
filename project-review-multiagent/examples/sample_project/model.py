import torch
import torch.nn as nn
from transformers import AutoModel, AutoTokenizer
from typing import List, Dict, Optional
import numpy as np


class TextClassifier(nn.Module):
    """基于预训练模型的文本分类器."""

    def __init__(self, model_name: str = "bert-base-chinese", num_labels: int = 10):
        super().__init__()
        self.encoder = AutoModel.from_pretrained(model_name)
        self.classifier = nn.Sequential(
            nn.Linear(self.encoder.config.hidden_size, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_labels),
        )
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

    def forward(self, texts: List[str]) -> Dict[str, torch.Tensor]:
        inputs = self.tokenizer(
            texts, padding=True, truncation=True, return_tensors="pt"
        )
        outputs = self.encoder(**inputs)
        pooled = outputs.last_hidden_state[:, 0, :]
        logits = self.classifier(pooled)
        return {"logits": logits, "pooled": pooled}


class SentimentAnalyzer:
    """情感分析器."""

    def __init__(self):
        self.model = TextClassifier(num_labels=3)
        self.labels = ["negative", "neutral", "positive"]

    def predict(self, text: str) -> Dict[str, float]:
        with torch.no_grad():
            result = self.model([text])
            probs = torch.softmax(result["logits"], dim=-1)[0]
            predictions = {
                label: round(float(prob), 4)
                for label, prob in zip(self.labels, probs)
            }
        return predictions

    def batch_predict(self, texts: List[str]) -> List[Dict[str, float]]:
        return [self.predict(text) for text in texts]


class KeywordExtractor:
    """关键词提取器."""

    def __init__(self, top_k: int = 5):
        self.top_k = top_k

    def extract(self, text: str) -> List[str]:
        words = text.split()
        word_freq: Dict[str, int] = {}
        for word in words:
            if len(word) > 1:
                word_freq[word] = word_freq.get(word, 0) + 1
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[: self.top_k]]


class NLPipeline:
    """NLP 处理流水线."""

    def __init__(self):
        self.sentiment = SentimentAnalyzer()
        self.keyword = KeywordExtractor(top_k=10)

    def analyze(self, text: str) -> Dict:
        sentiment_result = self.sentiment.predict(text)
        keywords = self.keyword.extract(text)
        return {
            "sentiment": sentiment_result,
            "keywords": keywords,
            "text_length": len(text),
        }