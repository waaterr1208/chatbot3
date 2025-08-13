# CTI Table API

FastAPI service to fetch and cache CTI data for IoCs (domain, ip, file) using VirusTotal v3.

## Setup

1. Create and configure `config.json` (already present).
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the API:

```bash
uvicorn app.api:app --reload --host 0.0.0.0 --port 8080
```

## Authentication
Pass header `access_token: secret-key` with each request.

## Endpoints
- `GET /ioc/{ioc_type}/{value}`: Get cached IoC if exists.
- `POST /ioc/fetch`:
  - Request body:
```json
{
  "ioc_type": "domain",
  "ioc_value": "example.com"
}
```
  - Behavior: If not cached, fetch from VirusTotal and store. 