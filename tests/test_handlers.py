import json


def _event(method="GET", path_params=None, body=None):
    return {
        "requestContext": {"http": {"method": method}},
        "pathParameters": path_params,
        "body": json.dumps(body) if body is not None else None,
    }


def test_create_link_generates_code(dynamo_table):
    from create_link.app import handler

    resp = handler(_event("POST", body={"url": "https://example.com/foo"}), None)
    assert resp["statusCode"] == 201
    data = json.loads(resp["body"])
    assert len(data["code"]) == 6
    assert data["long_url"] == "https://example.com/foo"
    assert data["short_url"] == f"https://shrtn.test/{data['code']}"


def test_create_link_rejects_invalid_url(dynamo_table):
    from create_link.app import handler

    resp = handler(_event("POST", body={"url": "not-a-url"}), None)
    assert resp["statusCode"] == 400


def test_create_link_custom_code_conflict(dynamo_table):
    from create_link.app import handler

    r1 = handler(_event("POST", body={"url": "https://a.com", "code": "mine"}), None)
    assert r1["statusCode"] == 201

    r2 = handler(_event("POST", body={"url": "https://b.com", "code": "mine"}), None)
    assert r2["statusCode"] == 409


def test_redirect_increments_click_count(dynamo_table):
    from create_link.app import handler as create_handler
    from redirect.app import handler as redirect_handler
    from stats.app import handler as stats_handler

    created = json.loads(create_handler(_event("POST", body={"url": "https://example.com"}), None)["body"])
    code = created["code"]

    r1 = redirect_handler(_event("GET", path_params={"code": code}), None)
    assert r1["statusCode"] == 302
    assert r1["headers"]["Location"] == "https://example.com"

    redirect_handler(_event("GET", path_params={"code": code}), None)  # segundo clic

    stats = json.loads(stats_handler(_event("GET", path_params={"code": code}), None)["body"])
    assert stats["click_count"] == 2


def test_redirect_unknown_code_404(dynamo_table):
    from redirect.app import handler

    resp = handler(_event("GET", path_params={"code": "nope"}), None)
    assert resp["statusCode"] == 404


def test_list_links(dynamo_table):
    from create_link.app import handler as create_handler
    from list_links.app import handler as list_handler

    create_handler(_event("POST", body={"url": "https://a.com"}), None)
    create_handler(_event("POST", body={"url": "https://b.com"}), None)

    resp = list_handler(_event("GET"), None)
    assert resp["statusCode"] == 200
    data = json.loads(resp["body"])
    assert data["count"] == 2
    urls = {link["long_url"] for link in data["links"]}
    assert urls == {"https://a.com", "https://b.com"}


def test_stats_unknown_code_404(dynamo_table):
    from stats.app import handler

    resp = handler(_event("GET", path_params={"code": "nope"}), None)
    assert resp["statusCode"] == 404
