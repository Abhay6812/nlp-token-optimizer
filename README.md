# NLP Token Optimizer

A FastAPI application for reducing prompt token usage through an external NLP
semantic-compression workflow. It includes a browser interface and measures
prompts with the `o200k_base` tokenizer.

## Features

- Web UI for submitting prompts and comparing before/after token counts.
- `POST /api/optimize` forwards prompts to an n8n-compatible webhook.
- Rejects invalid workflow responses and preserves the original prompt when
  optimization does not reduce its token count.
- `GET /health` health-check endpoint.

## Requirements

- Python 3.10 or later
- An n8n-compatible webhook that accepts `{"prompt": "..."}` and returns:

  ```json
  {
    "optimized_prompt": "Shorter prompt",
    "optimization_method": "nlp_semantic",
    "status": "optimized",
    "reason": "Removed redundant wording"
  }
  ```

  The response may also wrap these fields in an `output` object.

## Run locally

From the repository root, create and activate a virtual environment, then
install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Configure the webhook URL and, optionally, its shared secret:

```powershell
Copy-Item .env.example .env
```

Set `N8N_WEBHOOK_URL` and `N8N_WEBHOOK_SECRET` in `.env`. The secret is sent in
the `X-Optimizer-Secret` request header when configured. Do not commit `.env`
or share real webhook credentials.

Start the app:

```powershell
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>. Interactive API documentation is available at
<http://127.0.0.1:8000/docs>.

The app starts without a configured webhook, but `/api/optimize` returns
`503 Service Unavailable` until `N8N_WEBHOOK_URL` is set.

## Evaluation tests

Run the deterministic evaluation suite without calling a real webhook:

```powershell
python -m unittest discover -s tests -v
```

The evaluations cover token-count reporting, safe fallback when compression
does not reduce tokens, nested workflow responses, invalid workflow responses,
and missing configuration. They use mocked webhook responses and require no
network access.

Latest evaluation run: **5 passed, 0 failed**.

| Evaluation | Result |
| --- | --- |
| Token savings and reduction percentage | PASS |
| Preserve original when token count does not shrink | PASS |
| Nested workflow response and shared-secret header | PASS |
| Reject invalid workflow response | PASS |
| Missing webhook configuration | PASS |

`test_benchmark.py` is an optional live benchmark that sends sample prompts to
the running local API. Start the app first, then run:

```powershell
python test_benchmark.py
```
