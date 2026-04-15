import requests

from conftest import BASE_URL, new_user, registered_user, access_token


def test_can_call_docs():
    response = requests.get(BASE_URL + "/docs")
    assert response.status_code == 200


def test_register_user(new_user):

    response = requests.post(
        BASE_URL + "/user/register",
        json=new_user,
    )

    assert response.status_code == 201

    body = response.json()
    assert body["user_name"] == new_user["user_name"]
    assert body["user_email"] == new_user["user_email"]
    assert "user_id" in body


def test_register_user_incorrect_email(new_user):

    new_user["user_email"] = "invalid-email"

    response = requests.post(BASE_URL + "/user/register", json=new_user)

    assert response.status_code == 422

    body = response.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)


def test_access_token_created(access_token):
    assert access_token is not None
    assert isinstance(access_token, str)


def test_register_user_already_exists(new_user):
    response_one = requests.post(
        BASE_URL + "/user/register",
        json=new_user,
    )

    assert response_one.status_code == 201

    response_two = requests.post(
        BASE_URL + "/user/register",
        json=new_user,
    )

    assert response_two.status_code == 409


def test_user_login(registered_user):
    response = requests.post(
        BASE_URL + "/auth/token",
        data={
            "username": registered_user["user_email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200

    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_user_login_incorrect_pass(registered_user):
    response = requests.post(
        BASE_URL + "/auth/token",
        data={
            "username": registered_user["user_email"],
            "password": "invalid-password",
        },
    )

    assert response.status_code == 401


def test_user_login_incorrect_username(registered_user):
    response = requests.post(
        BASE_URL + "/auth/token",
        data={
            "username": ["hdsgcghdahgsdhds@example.com"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 401
