# shrtn-api

Acortador de URLs serverless: **API Gateway (HTTP API) + Lambda (Python 3.12) + DynamoDB**,
con contador de clics por link. Infraestructura como código con **AWS SAM**.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/links` | Crea un enlace corto. Body: `{"url": "https://...", "code": "opcional"}` |
| `GET` | `/{code}` | Redirige (302) al destino y suma 1 al contador de clics |
| `GET` | `/links` | Lista todos los enlaces con su nº de clics |
| `GET` | `/links/{code}` | Estadísticas de un enlace concreto |

## Estructura

```
template.yaml          # SAM: tabla DynamoDB + 4 funciones Lambda + HTTP API
src/
  common/               # código compartido (generación de código, acceso a Dynamo, respuestas)
  create_link/app.py
  redirect/app.py
  list_links/app.py
  stats/app.py
tests/                  # pytest + moto (DynamoDB mockeado, sin AWS real)
```

## Desplegar en tu cuenta AWS

Requiere [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
y credenciales AWS configuradas.

```bash
sam build
sam deploy --guided   # primera vez; luego basta con `sam deploy`
```

El deploy crea la tabla DynamoDB, las 4 Lambdas y el HTTP API. La URL de la API y el nombre
de la tabla salen como `Outputs` al terminar el deploy.

## Probar en local (sin cuenta AWS)

Usa DynamoDB Local emulado con Docker + `sam local start-api`:

```bash
docker compose -f docker-compose.local.yml up -d

aws dynamodb create-table \
  --table-name shrtn-links-local \
  --attribute-definitions AttributeName=code,AttributeType=S \
  --key-schema AttributeName=code,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --endpoint-url http://localhost:8000

sam build
sam local start-api --env-vars env.local.json
```

Luego:

```bash
curl -X POST http://localhost:3000/links -d '{"url":"https://example.com"}'
curl -L http://localhost:3000/<code>
curl http://localhost:3000/links
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

Los tests mockean DynamoDB con `moto`, así que no necesitan Docker ni AWS.

## Notas de diseño

- Los códigos se generan aleatoriamente (6 caracteres, alfabeto base62) con `secrets.choice`
  y se insertan con `ConditionExpression=attribute_not_exists` para evitar colisiones.
- El contador de clics se incrementa de forma atómica (`ADD click_count :inc`), sin race conditions.
- Sin autenticación en esta versión — pensado como demo pública. Para producción real se
  añadiría un API key / usage plan en API Gateway para el endpoint `POST /links`.
