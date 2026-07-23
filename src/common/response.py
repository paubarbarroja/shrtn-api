import json


def json_response(status_code: int, body: dict, headers: dict | None = None) -> dict:
    base_headers = {"Content-Type": "application/json"}
    if headers:
        base_headers.update(headers)
    return {
        "statusCode": status_code,
        "headers": base_headers,
        "body": json.dumps(body),
    }


def redirect_response(location: str) -> dict:
    return {
        "statusCode": 302,
        "headers": {"Location": location},
        "body": "",
    }
