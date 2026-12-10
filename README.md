# Agentic Quote Pipeline (sample)

Turns unstructured inbound quote requests into structured, validated ERP records with no human touch on the common path.

## Overview

A small, self-contained example of a pattern I use in production: turning unstructured inbound requests (customer emails) into structured, validated records in a backend system (ERP/CRM), end to end, with no human touch on the common path.

This repo is a clean-room recreation of the architecture behind a production system I built and operate — handling a substantial and growing volume of real quote requests, with the large majority going through fully zero-touch, integrated with SAP Business One via its DI API and Outlook via COM automation. The code here uses fictional data and a mocked ERP client, no company, customer, or employee data of any kind.

## Architecture

![Architecture diagram](architecture.png)

inbound request (email/text) -> `parser.py` (extracts structured line items; rules-based here, an LLM call in production) -> `duplicate_cache.py` (has this exact request already been processed?) -> `pipeline.py` (orchestrates confidence routing, dedup, create, log) -> `erp_client.py` (mocked ERP/SAP-style client with retry and backoff) -> `logger.py` (structured run log plus a simple alerting hook)

In production, step 3 ("Match customer") also handles first-time customers end to end — creating the business-partner record and contact automatically when no match is found — and credentials are never hard-coded: the SAP password is loaded from a secured local settings store at runtime.

## Key features (what's production-grade here)

- Idempotency and duplicate detection (`duplicate_cache.py`)
- Confidence-based routing (`pipeline.py`)
- Structured logging (`logger.py`)
- Retries with backoff at the integration boundary (`erp_client.py`)
- Self-tests run before every scheduled execution (`tests/test_pipeline.py`)

## Tech stack

Python 3, standard library only (no external runtime dependencies). `pytest` for tests. Mocked ERP/SAP-style client in place of the real SAP Business One DI API integration used in production.

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q
python demo.py
```

## What this is not

This is not the production code. It contains no real business logic specific to any employer, no customer data, and no credentials. It exists to show the pattern, for anyone evaluating how I think about building automation that has to run unattended and be trusted.

## License

All rights reserved — see [LICENSE](LICENSE). This is a public portfolio demo; viewing is welcome, but reuse requires permission.
