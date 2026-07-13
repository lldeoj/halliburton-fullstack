# Gateway Node

NestJS API Gateway for the FastAPI backend.

## Run locally

```bash
cd gateway-node
npm install
npm run start:dev
```

## Docker

Build and run with Docker Compose from `Halliburton` root.

The gateway proxies `/api/*` traffic to the backend and performs request validation, rate limiting, authorization, structured logging, and requestId propagation.
