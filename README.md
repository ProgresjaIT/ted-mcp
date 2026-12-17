# TED MCP

Serwer MCP udostępniający asystentom AI wyszukiwarkę ogłoszeń TED (Tenders Electronic Daily). Łączy się bezpośrednio z oficjalnym, publicznym TED API v3. Nie wymaga konta TED ani klucza API.

## Możliwości

- Wyszukiwanie ogłoszeń i postępowań aktywnych.
- Wyszukiwanie ogłoszeń o udzieleniu zamówienia.
- Odczyt ogłoszenia po numerze publikacji i pobieranie linków do dostępnych dokumentów.
- Wyszukiwanie po nazwie zamawiającego lub zwycięskiego wykonawcy.
- Dowolne zapytania w języku ekspertowym TED.
- Paginacja numerem strony (`PAGE_NUMBER`) albo tokenem iteracji (`ITERATION`).
- Preferowany widok wielojęzycznych wartości oraz dostęp do oryginalnej odpowiedzi API.
- Transport lokalny STDIO oraz zdalny Streamable HTTP.

Serwer wykorzystuje publiczną operację TED `POST /v3/notices/search`. TED nie udostępnia osobnych publicznych endpointów wyszukiwania nabywców, dostawców ani pobierania szczegółów ogłoszenia; narzędzia MCP składają zapytania do tej udokumentowanej operacji.

## Wymagania

- Python 3.11 lub nowszy.
- `uv` albo `pip`.
- Dostęp sieciowy do `api.ted.europa.eu` dla rzeczywistych zapytań.

Wyszukiwanie opublikowanych ogłoszeń nie wymaga klucza TED API.

## Instalacja i uruchomienie

```bash
uv sync
```

Lokalny serwer dla klienta MCP korzysta domyślnie ze STDIO:

```bash
uv run ted-mcp
```

Aby uruchomić Streamable HTTP:

```bash
MCP_TRANSPORT=streamable-http uv run ted-mcp
```

Domyślny adres MCP to `http://localhost:8000/mcp`.

### Konfiguracja

Skopiuj `.env.example` do `.env`. Docker Compose wczytuje ten plik automatycznie. Przy uruchomieniu lokalnym załaduj go do powłoki przed startem serwera:

```bash
set -a
source .env
set +a
uv run ted-mcp
```

Dostępne ustawienia:

| Zmienna | Domyślna wartość | Opis |
| --- | --- | --- |
| `MCP_TRANSPORT` | `stdio` | `stdio` lub `streamable-http` |
| `MCP_HOST` | `127.0.0.1` | Adres nasłuchiwania HTTP |
| `MCP_PORT` | `8000` | Port HTTP |
| `TED_TIMEOUT` | `30` | Limit czasu żądania TED w sekundach |
| `TED_RETRIES` | `2` | Liczba ponowień błędów przejściowych |

Przykładowy wpis klienta STDIO znajduje się w `mcp-config.example.json`. Zmień ścieżkę projektu na bezwzględną ścieżkę na swoim komputerze. Klient obsługujący Streamable HTTP może połączyć się z `http://localhost:8000/mcp`.

## Narzędzia MCP

| Narzędzie | Zastosowanie |
| --- | --- |
| `search_notices` | Wyszukiwanie opublikowanych ogłoszeń zapytaniem TED. |
| `get_notice` | Wyszukanie ogłoszenia według numeru publikacji. |
| `search_active_tenders` | Wyszukiwanie z zakresem TED `ACTIVE`. Wymaga zapytania, np. `buyer-country=POL`. |
| `search_awards` | Wyszukiwanie ogłoszeń typu `can-standard`; dodatkowy filtr zapytaniem TED jest opcjonalny. |
| `get_documents` | Zwrócenie adresów dokumentów dostępnych przy ogłoszeniu, w tym formatów i języków podanych przez TED. |
| `search_buyer` | Wyszukiwanie po polu TED `buyer-name`, opcjonalnie z kodem kraju. |
| `search_supplier` | Wyszukiwanie po polach TED `winner-name` i opcjonalnie `winner-country`. |
| `expert_search` | Wykonanie dowolnego zapytania TED. |

Narzędzia wyszukiwania przyjmują między innymi `fields`, `limit`, `page`, `pagination_mode`, `iteration_next_token`, `language` i `raw`, zależnie od danego narzędzia. TED ogranicza stronę do 250 ogłoszeń oraz 10 000 pól. `raw=true` zwraca oryginalną odpowiedź TED; w trybie domyślnym dane wielojęzyczne mają pole `text` z wybranym językiem i `translations` ze źródłowymi wariantami.

## Przykłady zapytań

Zapytanie o ogłoszenia z Polski:

```text
buyer-country=POL
```

Zapytanie o usługi IT opublikowane w ostatnich 30 dniach:

```text
classification-cpv=72000000 AND publication-date>=today(-30) SORT BY publication-date DESC
```

Następne żądanie w paginacji `ITERATION` powinno przekazać token `iterationNextToken` otrzymany w poprzedniej odpowiedzi. API zwraca token i serwer udostępnia go bez zmian.

Zapytania korzystają ze składni ekspertowej TED. API TED sprawdza poprawność pól i składni oraz zwraca szczegóły błędu, jeśli zapytanie jest nieprawidłowe.

## Docker

```bash
cp .env.example .env
```

Ustaw `MCP_TRANSPORT=streamable-http` w `.env`, a następnie uruchom:

```bash
docker compose up --build
```

Serwer będzie dostępny pod `http://localhost:8000/mcp`.

## Testy

Testy jednostkowe i testy narzędzi z mockowanym API:

```bash
uv run --extra test pytest
```

Test integracyjny wykonujący rzeczywiste zapytanie do TED API (wymaga dostępu do internetu):

```bash
TED_LIVE_TEST=1 uv run --extra test pytest tests/test_live.py
```
