from common.dynamo import get_table
from common.response import json_response, redirect_response


def handler(event, context):
    code = (event.get("pathParameters") or {}).get("code")
    if not code:
        return json_response(400, {"error": "Falta el código"})

    table = get_table()
    try:
        result = table.update_item(
            Key={"code": code},
            UpdateExpression="ADD click_count :inc",
            ExpressionAttributeValues={":inc": 1},
            ConditionExpression="attribute_exists(code)",
            ReturnValues="ALL_NEW",
        )
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return json_response(404, {"error": "Enlace no encontrado"})

    item = result.get("Attributes")
    return redirect_response(item["long_url"])
