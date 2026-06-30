# Multi-Account LLM Proxy

A local reverse proxy that sits between an LLM client (like OpenCode) and an upstream API. It intercepts requests, injects credentials, tracks quotas, automatically rotates accounts on rate limits or errors, and preserves streaming responses.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure:
   Edit `config.yaml` to include your upstream URL and API keys. Note: For a real setup, avoid committing `config.yaml` if it contains real tokens.

3. Run the Proxy:
   ```bash
   python app.py
   ```
   Or using uvicorn directly:
   ```bash
   uvicorn app:app --host 127.0.0.1 --port 8000
   ```

## Usage

Point your LLM client (OpenCode, or curl) to `http://127.0.0.1:8000`.

Example using cURL:
```bash
curl -X POST http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "Hello!"}], "stream": true}'
```

The proxy will automatically select an available account, inject its token, and stream the response back.

## Features
- **Account Rotation**: Automatically rotates to the next available account on `429 Too Many Requests` or `401 Unauthorized`.
- **Streaming**: Fully supports `stream=True` to stream chunks natively.
- **Secure Logging**: Redacts sensitive `Bearer` tokens and `sk-` keys from console logs.
