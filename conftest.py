import uuid

import pytest
import requests


BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def new_user():

    unique = uuid.uuid4().hex[:8]
    return {
        "user_name": f"user_{unique}",
        "user_email": f"user_{unique}@example.com",
        "password": "strongpass123",
    }


@pytest.fixture
def registered_user(new_user):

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