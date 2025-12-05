# jules-github
how to utilize jules (Google AI Agent) on your github

## Wikipedia Content Extractor

A simple Python script to extract content from Wikipedia articles.

### Installation

```bash
pip install -r requirements.txt
```

### Usage

#### Command Line

Fetch an article:
```bash
python wikipedia_extractor.py "Python (programming language)"
```

Search Wikipedia:
```bash
python wikipedia_extractor.py --search "machine learning"
```

#### As a Library

```python
from wikipedia_extractor import WikipediaExtractor

extractor = WikipediaExtractor()

# Fetch an article
article = extractor.get_article("Python (programming language)")
print(article["summary"])
print(article["sections"])

# Search for articles
results = extractor.search("machine learning", limit=5)
for result in results:
    print(result["title"], result["snippet"])
```

### Features

- Extract article title, summary, full content, and sections
- Search Wikipedia for articles matching a query
- Clean text output (removes citation references)
- Error handling for missing articles and network issues
- Configurable request timeout
