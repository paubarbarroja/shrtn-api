import os

from common.dynamo import get_table
from common.response import json_response


def handler(event, context):
    code = (event.get("pathParameters") or {}).get("code")
    if not code:
        return json_response(400, {"error": "Falta el código"})

    table = get_table()
    result = table.get_item(Key={"code": code})
    item = result.get("Item")
    if not item:
        return json_response(404, {"error": "Enlace no encontrado"})

    base_url = os.environ.get("BASE_URL", "").rstrip("/")
    return json_response(
        200,
        {
            "code": item["code"],
            "long_url": item["long_url"],
            "short_url": f"{base_url}/{item['code']}" if base_url else item["code"],
            "click_count": int(item.get("click_count", 0)),
            "created_at": item.get("created_at"),
        },
    )
