---
name: "Article Extractor"
version: "1.0.0"
description: "Ekstrakcja tekstu z web: clean text extraction, metadata, author, date, main content"
tags:
  - web
  - extraction
  - text
  - scraping
---

# Article Extractor

## Kiedy używać
- Ekstrakcja czystego tekstu z artykułów webowych (bez reklam, nawigacji, footerów)
- Pobieranie metadanych: autor, data publikacji, kategoria, tagi
- Archiwizacja artykułów w czytelnym formacie (Markdown)
- Batch extraction z wielu URL-i
- Budowanie corpus tekstów do analizy

## Instrukcje
1. **Ekstrakcja treści:**
   - Użyj readability algorithm (Mozilla Readability, newspaper3k, trafilatura)
   - Zidentyfikuj main content area (article body)
   - Usuń: nawigację, sidebar, reklamy, komentarze, footer
   - Zachowaj: nagłówki, paragrafy, listy, obrazy (URL), cytaty, code blocks
2. **Metadata extraction:**
   - Title: `<title>`, `og:title`, `<h1>`
   - Author: `<meta name="author">`, byline, JSON-LD
   - Date: `<meta name="date">`, `article:published_time`, JSON-LD
   - Description: `<meta name="description">`, `og:description`
   - Image: `og:image`, first image in article
   - Language: `<html lang>`, `Content-Language` header
3. **Output format (Markdown):**
   ```markdown
   ---
   title: "Article Title"
   author: "Author Name"
   date: "2024-01-15"
   source: "https://example.com/article"
   extracted: "2024-01-16"
   ---

   # Article Title

   [Main content in clean Markdown...]
   ```
4. **Quality checks:**
   - Czy tekst jest kompletny? (nie ucięty)
   - Czy nie zawiera artefaktów (menu items, cookie banners)?
   - Czy formatowanie jest zachowane (headings, lists, code)?
   - Czy linki są absolutne (nie relative)?

## Przykłady
```python
# Using trafilatura (recommended — best quality)
import trafilatura

def extract_article(url):
    downloaded = trafilatura.fetch_url(url)
    result = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=True,
        output_format='txt',
        with_metadata=True
    )
    return result

# Using newspaper3k
from newspaper import Article

def extract_with_newspaper(url):
    article = Article(url)
    article.download()
    article.parse()
    return {
        'title': article.title,
        'author': article.authors,
        'date': article.publish_date,
        'text': article.text,
        'top_image': article.top_image,
        'keywords': article.keywords,
    }

# Batch extraction
urls = ['https://example.com/article1', 'https://example.com/article2']
articles = [extract_article(url) for url in urls]
```

```python
# Using BeautifulSoup for custom extraction
from bs4 import BeautifulSoup
import requests

def custom_extract(url):
    response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(response.text, 'html.parser')

    # Remove unwanted elements
    for tag in soup.find_all(['nav', 'footer', 'aside', 'script', 'style']):
        tag.decompose()

    article = soup.find('article') or soup.find('main') or soup.find('body')
    return article.get_text(separator='\n', strip=True)
```

## Anty-wzorce
- Scraping bez sprawdzenia robots.txt i ToS — respektuj zasady strony
- Brak User-Agent header — wiele stron blokuje requesty bez UA
- Poleganie na jednej bibliotece — różne strony wymagają różnych podejść
- Ekstrakcja bez weryfikacji jakości — zawsze sprawdź output
- Brak rate limiting — nie bombarduj serwera requestami
- Ignorowanie paywall/login walls — nie próbuj obchodzić zabezpieczeń
