# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Acortador de URLs serverless: HTTP API + 4 Lambdas (Python 3.12) + DynamoDB, definido en `template.yaml` (AWS SAM). Se despliega en **AWS**, no en el mini PC del `../CLAUDE.md`. Su consumidor es `../shrtn-dashboard`.

## Comandos

```bash
pip install -r requirements-dev.txt
pytest -v                                               # moto mockea DynamoDB: sin Docker ni AWS
pytest tests/test_handlers.py::test_list_links -v       # un test

# Local contra DynamoDB Local (puerto 8000)
docker compose -f docker-compose.local.yml up -d
aws dynamodb create-table --table-name shrtn-links-local \
  --attribute-definitions AttributeName=code,AttributeType=S \
  --key-schema AttributeName=code,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --endpoint-url http://localhost:8000
sam build && sam local start-api --env-vars env.local.json   # API en :3000

# Despliegue (stack shrtn-api, región eu-west-2, ver samconfig.toml)
sam build && sam deploy
```

`sam deploy` publica en una cuenta AWS real: pide confirmación al usuario antes de ejecutarlo.

## Arquitectura

- `CodeUri: src/` en todas las funciones: cada Lambda empaqueta todo `src/`, y su handler es `<carpeta>.app.handler`. El código compartido va en `src/common/` (`dynamo.py`, `response.py`, `codegen.py`) y se importa como `from common import ...`; los tests añaden `src/` al `sys.path` en `conftest.py`.
- `common/dynamo.py` cachea la tabla en un singleton `_table`; la fixture `dynamo_table` lo resetea entre tests. Si `DYNAMODB_ENDPOINT_URL` está definida, apunta a DynamoDB Local (`env.local.json` usa `host.docker.internal:8000`).
- Códigos de 6 caracteres base62 con `secrets.choice`; el `put_item` usa `ConditionExpression=attribute_not_exists(code)` para evitar colisiones/sobrescrituras. El clic se cuenta con `ADD click_count :inc` atómico en el redirect.
- Variables de entorno de las Lambdas: `TABLE_NAME` (`<stack>-links`) y `BASE_URL` (parámetro `BaseUrl`, por defecto `https://shrtn.paubarbarroja.com`). Al añadir una función nueva, añade también su bloque en `env.local.json` (es por función).
- Sin autenticación: `POST /links` es público y CORS está abierto a `*`.
