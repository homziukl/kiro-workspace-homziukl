---
name: "Insecure Defaults"
version: "1.0.0"
description: "Detect insecure default configurations, hardcoded credentials, and fail-open security patterns. From Trail of Bits."
tags:
  - security
  - configuration
  - defaults
  - trail-of-bits
---

# Insecure Defaults Detection (Trail of Bits)

## Kiedy używać
- Audit konfiguracji aplikacji przed deploymentem
- Sprawdzanie nowych projektów pod kątem insecure defaults
- Review konfiguracji frameworków (Django, Express, Spring Boot)
- Szukanie hardcoded credentials i fail-open patterns

## Instrukcje
1. Sprawdź konfigurację frameworka:
   - Django: `DEBUG=True`, `SECRET_KEY` hardcoded, `ALLOWED_HOSTS=['*']`
   - Express: brak helmet.js, CORS `origin: '*'`, brak rate limiting
   - Spring Boot: actuator endpoints publiczne, H2 console enabled
2. Szukaj hardcoded credentials:
   - Wzorce: `password=`, `secret=`, `api_key=`, `token=`, `AWS_ACCESS_KEY`
   - Pliki: `.env.example` z prawdziwymi wartościami, config files w git
3. Sprawdź fail-open patterns:
   - Auth middleware z `catch` który przepuszcza request
   - Default `allow` w authorization logic
   - Error handling które zwraca `200 OK` zamiast `500`
4. Sprawdź TLS/SSL:
   - `verify=False` w HTTP clients
   - Self-signed certificates w produkcji
   - Brak HSTS header

## Przykłady
```python
# INSECURE DEFAULT
DEBUG = True  # Should be False in production
ALLOWED_HOSTS = ['*']  # Should be specific domains
```

## Anty-wzorce
- Sprawdzanie tylko kodu, ignorowanie konfiguracji
- Ignorowanie `.env.example` (często zawiera prawdziwe sekrety)
- Brak sprawdzenia CI/CD pipeline configuration
