import os

from boto3.dynamodb.conditions import Attr  # noqa: F401 (reservado por si se añade filtrado)
from common.dynamo import get_table
from common.response import json_response


def handler(event, context):
    table = get_table()
    base_url = os.environ.get("BASE_URL", "").rstrip("/")

    items = []
    scan_kwargs = {}
    while True:
        result = table.scan(**scan_kwargs)
        items.extend(result.get("Items", []))
        if "LastEvaluatedKey" not in result:
            break
        scan_kwargs["ExclusiveStartKey"] = result["LastEvaluatedKey"]

    links = [
        {
            "code": item["code"],
            "long_url": item["long_url"],
            "short_url": f"{base_url}/{item['code']}" if base_url else item["code"],
            "click_count": int(item.get("click_count", 0)),
            "created_at": item.get("created_at"),
        }
        for item in items
    ]
    links.sort(key=lambda link: link.get("created_at") or "", reverse=True)

    return json_response(200, {"links": links, "count": len(links)})
