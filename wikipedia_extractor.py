#!/usr/bin/env python3
"""
Wikipedia Content Extractor

A simple Python script to extract content from Wikipedia articles.
Supports extracting the summary, full text, and sections from any Wikipedia page.
"""

import re
import sys
from urllib.parse import quote, urlparse

import requests
from bs4 import BeautifulSoup


class WikipediaExtractor:
    """A class to extract content from Wikipedia articles."""

    BASE_URL = "https://en.wikipedia.org/wiki/"
    API_URL = "https://en.wikipedia.org/w/api.php"
    MIN_PARAGRAPH_LENGTH = 20
    EXCLUDED_SECTIONS = frozenset([
        "See also", "References", "External links",
        "Notes", "Further reading", "Bibliography"
    ])

    def __init__(self, timeout=10):
        """Initialize the Wikipedia extractor.

        Args:
            timeout: Request timeout in seconds.
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "WikipediaExtractor/1.0 (Educational purposes)"
        })

    def _make_request(self, url, params=None):
        """Make an HTTP GET request.

        Args:
            url: The URL to request.
            params: Optional query parameters.

        Returns:
            Response object.

        Raises:
            requests.RequestException: If the request fails.
        """
        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        return response

    def get_article(self, title):
        """Fetch a Wikipedia article by title.

        Args:
            title: The title of the Wikipedia article.

        Returns:
            A dictionary containing article data:
                - title: The article title
                - summary: The first paragraph/summary
                - content: The full text content
                - sections: List of section headings
                - url: The article URL

        Raises:
            ValueError: If the article is not found.
            requests.RequestException: If the request fails.
        """
        if not title or not title.strip():
            raise ValueError("Article title cannot be empty")

        # Sanitize the title
        clean_title = title.strip()
        encoded_title = quote(clean_title.replace(" ", "_"))
        url = f"{self.BASE_URL}{encoded_title}"

        response = self._make_request(url)
        soup = BeautifulSoup(response.text, "html.parser")

        # Check if article exists
        not_found = soup.find("div", class_="noarticletext")
        if not_found:
            raise ValueError(f"Article '{title}' not found on Wikipedia")

        # Extract content
        content_div = soup.find("div", id="mw-content-text")
        if not content_div:
            raise ValueError(f"Could not parse article '{title}'")

        # Get the article title from the page
        page_title_elem = soup.find("h1", id="firstHeading")
        page_title = page_title_elem.get_text() if page_title_elem else clean_title

        # Extract paragraphs
        paragraphs = []
        for p_tag in content_div.find_all("p", recursive=True):
            text = p_tag.get_text().strip()
            # Filter out empty paragraphs and citation-only content
            if text and not text.startswith("[") and len(text) > self.MIN_PARAGRAPH_LENGTH:
                # Clean up citation references like [1], [2], etc.
                text = re.sub(r"\[\d+\]", "", text)
                paragraphs.append(text)

        # Get summary (first substantial paragraph)
        summary = paragraphs[0] if paragraphs else ""

        # Extract section headings
        sections = []
        for heading in content_div.find_all(["h2", "h3"]):
            span = heading.find("span", class_="mw-headline")
            if span:
                section_title = span.get_text().strip()
                if section_title not in self.EXCLUDED_SECTIONS:
                    sections.append(section_title)

        return {
            "title": page_title,
            "summary": summary,
            "content": "\n\n".join(paragraphs),
            "sections": sections,
            "url": url
        }

    def search(self, query, limit=5):
        """Search Wikipedia for articles matching a query.

        Args:
            query: The search query.
            limit: Maximum number of results to return (default 5).

        Returns:
            A list of dictionaries with article titles and snippets.

        Raises:
            ValueError: If the query is empty.
            requests.RequestException: If the request fails.
        """
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")

        params = {
            "action": "query",
            "list": "search",
            "srsearch": query.strip(),
            "srlimit": min(limit, 50),  # API limit is 50
            "format": "json"
        }

        response = self._make_request(self.API_URL, params=params)
        data = response.json()

        results = []
        for item in data.get("query", {}).get("search", []):
            # Clean HTML from snippet
            snippet = re.sub(r"<[^>]+>", "", item.get("snippet", ""))
            results.append({
                "title": item.get("title", ""),
                "snippet": snippet
            })

        return results


def main():
    """Main function to demonstrate the Wikipedia extractor."""
    extractor = WikipediaExtractor()

    if len(sys.argv) < 2:
        print("Wikipedia Content Extractor")
        print("=" * 40)
        print("\nUsage:")
        print("  python wikipedia_extractor.py <article_title>")
        print("  python wikipedia_extractor.py --search <query>")
        print("\nExamples:")
        print('  python wikipedia_extractor.py "Python (programming language)"')
        print('  python wikipedia_extractor.py --search "machine learning"')
        return

    if sys.argv[1] == "--search":
        if len(sys.argv) < 3:
            print("Error: Please provide a search query")
            sys.exit(1)

        query = " ".join(sys.argv[2:])
        print(f"Searching Wikipedia for: {query}")
        print("=" * 40)

        try:
            results = extractor.search(query)
            if not results:
                print("No results found.")
            else:
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. {result['title']}")
                    print(f"   {result['snippet'][:100]}...")
        except requests.RequestException as e:
            print(f"Error: Failed to connect to Wikipedia: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        title = " ".join(sys.argv[1:])
        print(f"Fetching article: {title}")
        print("=" * 40)

        try:
            article = extractor.get_article(title)

            print(f"\nTitle: {article['title']}")
            print(f"URL: {article['url']}")
            print(f"\nSummary:\n{article['summary'][:500]}...")

            if article["sections"]:
                print(f"\nSections ({len(article['sections'])}):")
                for section in article["sections"][:10]:
                    print(f"  - {section}")
                if len(article["sections"]) > 10:
                    print(f"  ... and {len(article['sections']) - 10} more")

        except requests.RequestException as e:
            print(f"Error: Failed to connect to Wikipedia: {e}")
            sys.exit(1)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
