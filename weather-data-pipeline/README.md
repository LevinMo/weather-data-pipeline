# Weather Operations | Automated ETL Pipeline

Eine kleine End-to-End-Datenpipeline für Wetterdaten von Stuttgart, München und Frankfurt. Business-Szenario: eine standortübergreifende Operations-Analyse (z. B. Logistikplanung). Kein produktiver Einsatz.

## Offline-Demo (Python 3.10+)
```bash
python pipeline.py --mode fixture
python -m unittest discover -s tests -v
```
Die mitgelieferte **synthetische** Fixture umfasst 144 Stundenwerte (3 Standorte × 48 Stunden); ein fehlender Messwert wird verworfen. Erwartet: 143 gültige Zeilen, 1 fehlerhafte Zeile, 6 Tagesgruppen. Wiederholte Läufe erzeugen keine Duplikate. CSV: `output/daily.csv`.

## Dashboard und Live-Modus
```bash
pip install -r requirements.txt
streamlit run app.py
# optional: mit Internetverbindung tatsächliche API-Daten abrufen
python pipeline.py --mode live --db live.db --output output/daily.csv
```
Live-Modus verwendet [Open-Meteo](https://open-meteo.com/) (Nutzungsbedingungen und Attribution für eigenen Einsatz prüfen). Die API liefert modellbasierte Wetterdaten, keine amtlichen Stationsmessungen. Zukünftige Werte werden ausgefiltert; die neuesten Daten sind möglicherweise noch unvollständig. UTC. Die Live-API wurde in dieser Umgebung nicht aufgerufen. Fixture- und Live-Daten in getrennten Datenbanken speichern.

## PostgreSQL (optional, lokal)
```bash
docker compose up -d
# wenn Datenbank bereit ist:
python pipeline.py --db postgresql://weather:local_demo_only@localhost:5432/weather
```
Die Compose-Konfiguration ist ausschließlich für lokale Entwicklung (Demo-Passwort, Port nur auf Loopback). PostgreSQL-Treiber und Docker benötigen lokale Installation; PostgreSQL/Docker wurden hier nicht ausgeführt. SQLite ist die getestete Standardvariante.

## Automatisierung
`python pipeline.py --mode live --db live.db` kann stündlich mit Cron, Windows Task Scheduler oder n8n Execute Command (self-hosted, falls freigegeben) gestartet werden. Automatisierung separat konfigurieren; keine automatische Live-Ausführung aktiv. Die mitgelieferte GitHub Actions CI führt nur Offline-Tests aus.

```mermaid
flowchart LR
 A[API or fixture] --> B[Validation and transformation] --> C[SQLite or PostgreSQL upsert] --> D[SQL daily aggregations] --> E[CSV and dashboard]
```
Primärschlüssel Standort/Zeitstempel, transaktionaler Upsert, einfache Datenqualitätsregeln, Fehlerprotokoll und Tagesaggregate. `sql/analysis.sql` enthält zusätzliche Abfragen, einschließlich Window Functions. Grenzen: keine Retries, keine Historisierung von Korrekturen, keine Alerting-/Orchestrierungsplattform; fehlende Werte werden verworfen statt imputiert. Tagesgruppen können unvollständig sein.

## Eigene Erweiterung und Interview
Implementiere Retry mit Backoff, speichere Load-Metadaten und verworfene Datensätze, baue einen n8n-Workflow mit Fehlerbenachrichtigung. Erkläre Idempotenz, Primärschlüssel, transaktionale Loads und Datenqualitätschecks. Siehe PORTFOLIO_NOTES.md.
