from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
import uuid

import requests

from conftest import BASE_URL, registered_user, access_token


def test_can_call_docs():
    response = requests.get(BASE_URL + "/docs")
    assert response.status_code == 200


# ========================REGISTER USER TEST=============================
def test_register_user(user_factory):

    new_user = user_factory()
    response = requests.post(
        BASE_URL + "/user/register",
        json=new_user,
    )

    assert response.status_code == 201

    body = response.json()
    assert body["user_name"] == new_user["user_name"]
    assert body["user_email"] == new_user["user_email"]
    assert "user_id" in body


def test_register_user_empty_username(user_factory):

    new_user = user_factory()
    new_user["user_name"] = ""

    response = requests.post(
        BASE_URL + "/user/register",
        json=new_user,
    )

    assert response.status_code == 422

    body = response.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)


def test_register_user_incorrect_email(user_factory):

    new_user = user_factory()
    new_user["user_email"] = "invalid-email"

    response = requests.post(BASE_URL + "/user/register", json=new_user)

    assert response.status_code == 422

    body = response.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)


def test_register_user_short_password(user_factory):

    new_user = user_factory()
    new_user["password"] = "e"

    response = requests.post(BASE_URL + "/user/register", json=new_user)

    assert response.status_code == 422

    body = response.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)


def test_register_user_already_exists(user_factory):

    new_user = user_factory()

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


# ========================TOKEN TEST=============================


def test_access_token_created(access_token):
    assert access_token is not None
    assert isinstance(access_token, str)


# ========================LOGIN USER TEST=============================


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
            "username": "nonexistent@example.com",
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 401


# ========================REGISTER MULTIPLE USERS TEST=============================


def test_create_10_users(base_url, user_factory):

    how_many = 1000
    barrier = Barrier(how_many)

    def create_one(_):

        new_user = user_factory()
        unique = uuid.uuid4().hex[:8]

        new_user["user_name"] = f"user_{unique}"
        new_user["user_email"] = f"user_{unique}@example.com"

        barrier.wait()

        return requests.post(
            base_url + "/user/register",
            json=new_user,
        )

    with ThreadPoolExecutor(max_workers=how_many) as executor:
        responses = list(executor.map(create_one, range(how_many)))

    assert len(responses) == how_many
    assert all(i.status_code == 201 for i in responses)

    user_ids = [i.json()["user_id"] for i in responses]
    assert len(set(user_ids)) == how_many


def test_create_same_user_10_times(base_url, user_factory):

    how_many = 10
    barrier = Barrier(how_many)

    new_user = user_factory()

    def create_one(_):
        barrier.wait()
        return requests.post(
            base_url + "/user/register",
            json=new_user,
        )

    with ThreadPoolExecutor(max_workers=how_many) as executor:
        responses = list(executor.map(create_one, range(how_many)))

    status_codes = [i.status_code for i in responses]

    assert status_codes.count(201) == 1
    assert status_codes.count(409) == 9


# ========================MULTIPLE USERS ACCESS TEST=============================


def test_user_b_cannot_get_user_a_journal(base_url, auth_users):

    headers_a, headers_b = auth_users

    create_response = requests.post(
        base_url + "/journals",
        json={"journal": "User A private journal"},
        headers=headers_a,
    )
    assert create_response.status_code == 201

    journal_id = create_response.json()["journal_id"]

    response = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=headers_b,
    )

    assert response.status_code == 404


def test_user_b_cannot_update_user_a_journal(base_url, auth_users):

    headers_a, headers_b = auth_users

    create_response = requests.post(
        base_url + "/journals",
        json={"journal": "User A private journal"},
        headers=headers_a,
    )
    assert create_response.status_code == 201

    journal_id = create_response.json()["journal_id"]

    response = requests.put(
        base_url + f"/journals/{journal_id}",
        json={"journal": "changed by user B"},
        headers=headers_b,
    )

    assert response.status_code == 404


def test_user_b_cannot_delete_user_a_journal(base_url, auth_users):

    headers_a, headers_b = auth_users

    create_response = requests.post(
        base_url + "/journals",
        json={"journal": "User A private journal"},
        headers=headers_a,
    )
    assert create_response.status_code == 201

    journal_id = create_response.json()["journal_id"]

    response = requests.delete(
        base_url + f"/journals/{journal_id}",
        headers=headers_b,
    )

    assert response.status_code == 404

def test_user_b_cannot_get_user_a_journals(base_url, auth_users):

    headers_a, headers_b = auth_users

    create_response = requests.post(
        base_url + "/journals",
        json={"journal": "User A private journal"},
        headers=headers_a,
    )
    assert create_response.status_code == 201

    response = requests.get(
        base_url + f"/journals/",
        headers=headers_b,
    )

    data = response.json()

    assert isinstance(data, list)

    assert response.status_code == 200
    assert all(j["journal"] != "User A private journal" for j in data)