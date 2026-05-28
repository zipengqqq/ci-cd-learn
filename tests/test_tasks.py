def test_get_num_returns_static_value(client):
    response = client.get("/get_num")

    assert response.status_code == 200
    assert response.json() == {"num": 1}
