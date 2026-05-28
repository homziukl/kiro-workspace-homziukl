---
name: "Text Processing"
version: "1.0.0"
description: "Log parsing, CSV/TSV, structured text extraction, template engines (Jinja2, Handlebars), diffing/patching"
tags:
  - text-processing
  - log-parsing
  - template-engines
  - jinja2
  - handlebars
  - diffing
  - structured-text
---

# Text Processing

## Kiedy używać
Aktywuj ten skill gdy:
- Parsing log files (Apache, Nginx, application logs)
- Extracting structured data from unstructured text
- Using template engines (Jinja2, Handlebars, Mustache, EJS)
- Implementing text diffing and patching
- Processing CSV/TSV with edge cases (quoted fields, multiline)
- Building text transformation pipelines

## Instrukcje

### Log Parsing Patterns
```python
# Apache/Nginx combined log format
import re
LOG_PATTERN = re.compile(
    r'(?P<ip>[\d.]+) - (?P<user>\S+) \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\w+) (?P<path>\S+) HTTP/[\d.]+" '
    r'(?P<status>\d+) (?P<size>\d+) "(?P<referer>[^"]*)" "(?P<agent>[^"]*)"'
)

# JSON log parsing (structured logs)
import json
for line in open('app.log'):
    entry = json.loads(line)
    if entry.get('level') == 'error':
        print(f"{entry['timestamp']} {entry['message']}")

# Multi-line log entries (Java stack traces)
# Pattern: line starting with whitespace or "at " is continuation
entries = re.split(r'\n(?=\d{4}-\d{2}-\d{2})', log_text)
```

### Template Engines
```python
# Jinja2 (Python)
from jinja2 import Environment, FileSystemLoader
env = Environment(loader=FileSystemLoader('templates'))
template = env.get_template('report.html')
output = template.render(title="Report", items=data_list)

# Features: inheritance, macros, filters, autoescaping
# {% extends "base.html" %}
# {% block content %}...{% endblock %}
# {{ name | upper | truncate(50) }}
# {% for item in items %}...{% endfor %}
# {% if condition %}...{% elif %}...{% else %}...{% endif %}
```

```javascript
// Handlebars (JavaScript)
import Handlebars from 'handlebars';
const template = Handlebars.compile('Hello, {{name}}!');
const output = template({ name: 'World' });

// Helpers, partials, block helpers
Handlebars.registerHelper('uppercase', (str) => str.toUpperCase());
// {{uppercase name}} → "WORLD"
```

### Text Diffing
```typescript
// Node.js: diff library
import { diffLines, createPatch } from 'diff';

const changes = diffLines(oldText, newText);
changes.forEach(part => {
  const prefix = part.added ? '+' : part.removed ? '-' : ' ';
  console.log(prefix, part.value);
});

// Generate unified diff patch
const patch = createPatch('file.txt', oldText, newText);
```

```python
# Python: difflib
import difflib
diff = difflib.unified_diff(
    old_lines, new_lines,
    fromfile='old.txt', tofile='new.txt', lineterm=''
)
print('\n'.join(diff))
```

### CSV Edge Cases
```python
# Python: csv module handles edge cases
import csv
# Handles: quoted fields, embedded commas, embedded newlines, escaped quotes
reader = csv.DictReader(open('data.csv', encoding='utf-8-sig'))
for row in reader:
    print(row['name'], row['value'])

# Edge cases to handle:
# - BOM (byte order mark): use encoding='utf-8-sig'
# - Different delimiters: delimiter=';' or delimiter='\t'
# - Quoted fields with newlines: csv module handles this
# - Empty fields: check for empty string
# - Inconsistent column count: use error handling
```

### Structured Text Extraction
```python
# Extract key-value pairs from text
import re
text = "Name: John Doe\nAge: 30\nEmail: john@example.com"
pairs = dict(re.findall(r'(\w+):\s*(.+)', text))

# Extract tables from text (fixed-width)
# Use column positions or regex with \s{2,} as separator

# Extract data between markers
content = re.search(r'BEGIN\n(.*?)\nEND', text, re.DOTALL).group(1)
```

## Przykłady

### Example: Log analysis pipeline
```python
from collections import Counter
import re

errors = Counter()
for line in open('access.log'):
    match = LOG_PATTERN.match(line)
    if match and int(match.group('status')) >= 500:
        errors[match.group('path')] += 1

for path, count in errors.most_common(10):
    print(f"{count:5d} {path}")
```

## Anty-wzorce

1. **Regex for CSV parsing**: CSV has edge cases (quoted fields, newlines) — use a proper CSV parser
2. **Loading entire file into memory**: stream large files line by line — use generators/iterators
3. **No encoding handling**: always specify encoding (UTF-8) — default varies by OS and language
4. **String concatenation for templates**: use a template engine — concatenation is error-prone and insecure
5. **No error handling for malformed input**: text data is messy — handle parse errors gracefully
6. **Hardcoded column positions**: use headers or named groups — column positions change
