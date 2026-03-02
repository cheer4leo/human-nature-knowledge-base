# API Specification

- Spec file: `api/openapi.json`
- Runtime: `worker/src/index.ts` (Cloudflare Worker)
- Current payload version: `1.1.0`
- Discovery endpoint: `GET /v1/llms`

## Response Envelope

All successful responses use:

```json
{
  "version": "1.1.0",
  "updated_at": "2026-03-01T00:00:00Z",
  "data": {}
}
```

All errors use:

```json
{
  "error": {
    "code": "not_found",
    "message": "...",
    "details": {}
  }
}
```
