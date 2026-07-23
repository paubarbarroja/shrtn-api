import os
import boto3

_table = None


def get_table():
    global _table
    if _table is None:
        resource_kwargs = {"region_name": os.getenv("AWS_REGION", "us-east-1")}
        endpoint_url = os.getenv("DYNAMODB_ENDPOINT_URL")
        if endpoint_url:
            resource_kwargs["endpoint_url"] = endpoint_url
        dynamodb = boto3.resource("dynamodb", **resource_kwargs)
        _table = dynamodb.Table(os.environ["TABLE_NAME"])
    return _table
