import json
import os
import re
from datetime import datetime, timezone

from common.codegen import generate_code
from common.dynamo import get_table
from common.response import json_response

URL_RE = re.compile(r"^https?://[^\s]+$")
MAX_ATTEMPTS = 5


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return json_response(400, {"error": "JSON inválido"})

    long_url = (body.get("url") or "").strip()
    if not long_url or not URL_RE.match(long_url):
        return json_response(400, {"error": "Debes indicar una URL válida (http:// o https://)"})

    custom_code = (body.get("code") or "").strip()
    table = get_table()

    if custom_code:
        code = custom_code
        if not _try_put(table, code, long_url):
            return json_response(409, {"error": f"El código '{code}' ya está en uso"})
    else:
        code = None
        for _ in range(MAX_ATTEMPTS):
            candidate = generate_code()
            if _try_put(table, candidate, long_url):
                code = candidate
                break
        if code is None:
            return json_response(500, {"error": "No se pudo generar un código único, prueba de nuevo"})

    base_url = os.environ.get("BASE_URL", "").rstrip("/")
    return json_response(
        201,
        {
            "code": code,
            "long_url": long_url,
            "short_url": f"{base_url}/{code}" if base_url else code,
        },
    )


def _try_put(table, code: str, long_url: str) -> bool:
    """Inserta el link solo si el código no existe aún. Devuelve False si ya existía."""
    try:
        table.put_item(
            Item={
                "code": code,
                "long_url": long_url,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "click_count": 0,
            },
            ConditionExpression="attribute_not_exists(code)",
        )
        return True
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return False
