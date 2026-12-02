# Weather Operations — Automated ETL Pipeline

An end-to-end data engineering prototype for location-based weather analytics, illustrating a possible logistics and operations planning use case.

## What the project demonstrates

- API ingestion or reproducible offline fixture
- Validation, transformation and duplicate-safe database loads
- SQL daily aggregations, CSV output and optional Streamlit dashboard
- Optional PostgreSQL/Docker configuration and live API mode

## Technology

Python · SQL · SQLite · REST APIs · ETL · optional PostgreSQL and Docker

## Quick start

```bash
cd weather-data-pipeline
python pipeline.py --mode fixture
python -m unittest discover -s tests -v
# Optional dashboard:
python -m pip install -r requirements.txt
streamlit run app.py
```

## Project status and limitations

The offline fixture contains 144 synthetic hourly records; expected output is 143 valid records and one rejected record. Live API, PostgreSQL and Docker integrations require further testing. Scheduled automation is not yet enabled.

## Learning roadmap

Validate the live API and PostgreSQL integrations, add retry/backoff and execution metadata, and configure scheduled execution.

This is an AI-assisted portfolio learning project. Planned extensions are not presented as completed personal contributions. See the [contribution notes](weather-data-pipeline/PORTFOLIO_NOTES.md) and [full technical documentation](weather-data-pipeline/README.md) for details.

## Explore the source

- [Project files](weather-data-pipeline/)
- [Technical README](weather-data-pipeline/README.md)
- [Automated tests](weather-data-pipeline/tests/)

[GitHub portfolio](https://github.com/LevinMo)
