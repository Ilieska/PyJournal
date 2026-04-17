import uuid

import pytest
import requests


BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def user_factory(base_url):
    def create_user():
        unique = uuid.uuid4().hex[:8]
        return {
            "user_name": f"user_{unique}",
            "user_email": f"user_{unique}@example.com",
            "password": "strongpass123",
        }

    return create_user


@pytest.fixture
def registered_user(user_factory):

    new_user = user_factory()
    response = requests.post(
        BASE_URL + "/user/register",
        json=new_user,
    )

    assert response.status_code == 201
    return new_user


@pytest.fixture
def access_token(registered_user):
    response = requests.post(
        BASE_URL + "/auth/token",
        data={
            "username": registered_user["user_email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200
    return response.json()["access_token"]


# --- for one user
@pytest.fixture
def auth_headers(access_token):
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def journal_factory(base_url, auth_headers):
    def created_journal(text="Creating a new journal for test"):
        response = requests.post(
            base_url + "/journals",
            json={"journal": text},
            headers=auth_headers,
        )

        assert response.status_code == 201
        return response, response.json()

    return created_journal


@pytest.fixture
def auth_users(base_url, user_factory):
    user_a = user_factory()
    user_b = user_factory()

    # register
    requests.post(base_url + "/user/register", json=user_a)
    requests.post(base_url + "/user/register", json=user_b)

    # login A
    login_a = requests.post(
        base_url + "/auth/token",
        data={
            "username": user_a["user_email"],
            "password": user_a["password"],
        },
    )

    # login B
    login_b = requests.post(
        base_url + "/auth/token",
        data={
            "username": user_b["user_email"],
            "password": user_b["password"],
        },
    )

    headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}
    headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}

    return headers_a, headers_b
