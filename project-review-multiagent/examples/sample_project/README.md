# NLP Sentiment Analyzer

A deep learning based sentiment analysis toolkit built with PyTorch and Transformers.

## Features

- BERT-based text classification with fine-tuning support
- Sentiment analysis (positive/neutral/negative)
- Keyword extraction using TF-IDF
- Batch processing pipeline for large datasets
- Modular design for easy customization

## Installation

```bash
pip install torch transformers
```

## Quick Start

```python
from model import NLPipeline

pipeline = NLPipeline()
result = pipeline.analyze("This product is amazing!")
print(result)
# {
#   "sentiment": {"negative": 0.01, "neutral": 0.05, "positive": 0.94},
#   "keywords": ["product", "amazing"],
#   "text_length": 24
# }
```

## Architecture

```
Input Text -> Tokenizer -> BERT Encoder -> Classifier -> Sentiment
                                    -> Keyword Extractor -> Keywords
```

## Performance

| Model | Accuracy | F1-Score |
|-------|----------|----------|
| BERT-base | 92.3% | 91.8% |
| BERT-large | 94.1% | 93.5% |

## License

MIT