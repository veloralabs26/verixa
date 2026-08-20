def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_meta_endpoints(client):
    r = client.get("/api/meta/dimensions")
    assert r.status_code == 200
    assert len(r.json()["dimensions"]) == 13

    r = client.get("/api/meta/nodes")
    assert r.status_code == 200
    assert len(r.json()["nodes"]) == 7
