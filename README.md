# Teste FullStack - Angular, Node, Python, Java, Grafana

## Visão Geral

Este repositório implementa um sistema de gestão de releases com:
- **Frontend Angular SPA** em `frontend-angular`
- **API Gateway NestJS** em `gateway-node`
- **Backend Python FastAPI** em `service-backend`
- **Serviço de token Java** em `service-token-java`
- **Banco PostgreSQL** via Docker Compose
- **Observabilidade** com Prometheus e Grafana em `monitoring`

O sistema oferece autenticação por token com roles, auditoria, regras de promoção baseadas em policy, pontuação de evidências, bloqueio otimista e idempotência em promote.


## Arquitetura

- **Frontend**: app Angular usa o gateway como única entrada de API.
- **Gateway**: roteia requisições, aplica auth/roles, gerencia cabeçalhos, logs estruturados e proxifica para backend e token service.
- **Backend**: FastAPI implementa lógica de domínio para aplicações, releases, aprovações, promoções, cálculo de score e auditoria.
- **Serviço de token**: emite JWTs com claims de role.

## Principais Funcionalidades

- **Tela de login inicial**: a tela de login é a rota inicial da aplicação.
- **Transporte de token**: o frontend envia token em `X-TOKEN` e role em `x-user-role`.
- **Validação de role**: gateway e backend verificam se a role do JWT confere com `x-user-role`.
- **Busca de auditoria**: a tela de auditoria possui filtros rotulados e ordenados.
- **Policy de promoção**: o backend carrega `policy.json` no startup e aplica:
  - `minApprovals`
  - `minScore`
  - `freezeWindows` para `PROD`
- **Pontuação de evidências**: endpoint determinístico calcula score a partir de `evidence_url`.
- **Lock otimista**: updates em release usam `version_row` para evitar conflitos de concorrência.
- **Promote idempotente**: header `Idempotency-Key` deduplica requests de promote.
- **Métricas**: rotas expõem contadores simples e durações de request.

## Serviços e Portas

- Frontend: `http://localhost:4200`
- Gateway: `http://localhost:3000`
- Backend: `http://localhost:8000`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3001`
- Swagger do gateway: `http://localhost:3000/docs`

## Usuários Padrão

- ADMIN: `admin` / `admin123`
- APPROVER: `approver` / `approver123`
- VIEWER: `viewer` / `viewer123`

## Monitoria Grafana

- Usuário `admin` / `admin`
- Dashboard / System Overview


## Executando o Sistema

A partir da raiz do repositório:

```bash
docker compose up --build
```

Isso inicia banco, backend, serviço de token, gateway, frontend, Prometheus e Grafana.

## Variáveis de Ambiente do Backend

O backend lê:
- `DATABASE_URL`: URL de conexão SQLAlchemy
- `JWT_SECRET`: chave de assinatura JWT (compartilhada com gateway e token service)

O gateway também lê:
- `BACKEND_URL`
- `AUTH_SERVICE_URL`
- `JWT_SECRET`

## Endpoints da API

O gateway expõe a API do frontend em `/api/*`.

Rotas importantes:
- `POST /api/auth/login` — autenticar e obter token
- `POST /api/applications` — criar aplicação
- `POST /api/releases` — criar release
- `POST /api/releases/{id}/approve` — aprovar release
- `POST /api/releases/{id}/promote` — promover release
- `GET /api/releases/{id}/score` — calcular score de evidência
- `GET /api/audit` — consultar logs de auditoria

## Política e Regras

O arquivo de policy do backend é `service-backend/policy.json`.
A policy atual inclui:
- `minApprovals: 1`
- `minScore: 70`
- `freezeWindows` para `PROD` entre `22:00` e `23:59`
- `timezone: America/Sao_Paulo`

Regras de promoção:
- DEV → PRE-PROD: permitido
- PRE-PROD → PROD: exige aprovações, score válido e não estar em janela de freeze

## Testes

O backend inclui testes de unidade e integração em `service-backend/tests`.

Cobertura notável:
- `test_score_and_promote.py` — regras de promoção e lógica de scoring
- `test_audit_filters.py` — filtro de auditoria
- `test_integration_create_approve_promote.py` — fluxo completo: criar, aprovar, promover

Execute os testes do backend com:

```bash
cd service-backend
pytest -q
```

## Observações

- A tela de login é a entrada principal do frontend.
- O gateway valida `X-TOKEN` e `x-user-role` e repassa esses headers ao backend.
- Os filtros de auditoria na UI são rotulados e ordenados para melhor usabilidade.

- Apesar de não ter sido solicitado, fiz o sistema de token em java, para demonstrar proficiencia nas duas linguagens.
- Utilizei o Grafana e Prometeus para demonstrar conhecimento em monitoria.
- Criei endpont metrics no gateway e no backend para fornecer dados para o grafana.

## Duvida
- Eu fiquei um pouco confuso com o funcionamento do sistema. Por exemplo não compreendi se o promote deveria modificar o status da release ou não. Ou se o promote deveria criar a nova release.
Fiz o promote alterando o status da release de Pending para Deployed.
