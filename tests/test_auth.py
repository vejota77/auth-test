def register(client, username="ana", email="ana@example.com", password="senha-segura"):
    return client.post("/register", data={"username": username, "email": email, "password": password}, follow_redirects=True)


def test_register_and_login(client):
    response = register(client)
    assert b"Cadastro realizado" in response.data

    response = client.post("/login", data={"login_id": "ana", "password": "senha-segura"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Ol\xc3\xa1, ana" in response.data


def test_invalid_login_does_not_authenticate(client):
    register(client)
    response = client.post("/login", data={"login_id": "ana", "password": "errada"})
    assert response.status_code == 401
    assert b"Usu\xc3\xa1rio ou senha inv\xc3\xa1lidos" in response.data
    assert client.get("/dashboard").status_code == 401
