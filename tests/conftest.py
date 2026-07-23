import os
import sys

import boto3
import pytest
from moto import mock_aws

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

TABLE_NAME = "shrtn-links-test"


@pytest.fixture
def dynamo_table():
    os.environ["TABLE_NAME"] = TABLE_NAME
    os.environ["BASE_URL"] = "https://shrtn.test"
    os.environ.pop("DYNAMODB_ENDPOINT_URL", None)

    with mock_aws():
        # reset the cached table singleton between tests
        from common import dynamo
        dynamo._table = None

        client = boto3.client("dynamodb", region_name="us-east-1")
        client.create_table(
            TableName=TABLE_NAME,
            AttributeDefinitions=[{"AttributeName": "code", "AttributeType": "S"}],
            KeySchema=[{"AttributeName": "code", "KeyType": "HASH"}],
            BillingMode="PAY_PER_REQUEST",
        )
        yield
        dynamo._table = None
