import torch
from model import NLPipeline
import json


def test_sentiment():
    pipeline = NLPipeline()
    result = pipeline.analyze("This is a great product, I love it!")
    assert result["sentiment"]["positive"] > result["sentiment"]["negative"]
    print("Sentiment test passed!")


def test_keyword():
    extractor = __import__("model").KeywordExtractor(top_k=3)
    keywords = extractor.extract("hello world hello python hello world python")
    assert "hello" in keywords
    assert "world" in keywords
    print("Keyword test passed!")


def test_pipeline():
    pipeline = NLPipeline()
    result = pipeline.analyze("The quick brown fox jumps over the lazy dog")
    assert "sentiment" in result
    assert "keywords" in result
    assert result["text_length"] > 0
    print("Pipeline test passed!")


if __name__ == "__main__":
    test_sentiment()
    test_keyword()
    test_pipeline()
    print("All tests passed!")