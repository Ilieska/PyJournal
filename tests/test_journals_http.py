from threading import Barrier
from concurrent.futures import ThreadPoolExecutor

import requests
import uuid
from conftest import base_url, auth_headers, journal_factory


# ========================LOG IN TEST=============================
def test_journals_requires_login(base_url):
    response = requests.get(base_url + "/journals")

    assert response.status_code == 401


# ========================CREATE JOURNAL TEST=============================
def test_create_journal(journal_factory):

    response, body = journal_factory("Creating a new journal from test")

    assert response.status_code == 201

    body = response.json()
    assert body["journal"] == "Creating a new journal from test"
    assert "journal_id" in body
    assert "journal_timestamp" in body
    assert "user_id" in body


def test_create_journal_empty_text(base_url, auth_headers):

    response = requests.post(
        base_url + "/journals",
        json={"journal": ""},
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_create_journal_large_text(base_url, auth_headers):

    text = "text" * 300000
    response = requests.post(
        base_url + "/journals",
        json={"journal": text},
        headers=auth_headers,
    )

    assert response.status_code == 422


# ========================GET JOURNALS TEST=============================
def test_get_all_journals_empty_list(base_url, auth_headers):

    response = requests.get(
        base_url + "/journals",
        json={},
        headers=auth_headers,
    )

    assert response.status_code == 200

    body = response.json()
    assert body == []


def test_get_all_journals(base_url, auth_headers, journal_factory):

    _, journal = journal_factory("Creating a new journal for list")

    journal_text = journal["journal"]

    response_for_list = requests.get(
        base_url + "/journals",
        headers=auth_headers,
    )

    assert response_for_list.status_code == 200

    body = response_for_list.json()
    assert isinstance(body, list)
    assert any(i["journal"] == journal_text for i in body)


# ========================SEARCH IN JOURNAL TEST=============================
def test_search_journal_found(base_url, auth_headers, journal_factory):

    journal_factory()

    text_to_search = "test"
    response_found = requests.get(
        base_url + "/journals/search",
        params={"text_to_search": text_to_search},
        headers=auth_headers,
    )

    assert response_found.status_code == 200

    body = response_found.json()
    assert isinstance(body, list)
    assert any("test" in i["journal"] for i in body)


def test_search_journal_not_found(base_url, auth_headers, journal_factory):

    journal_factory()
    text_to_search = "Python"

    response_not_found = requests.get(
        base_url + "/journals/search",
        params={"text_to_search": text_to_search},
        headers=auth_headers,
    )

    assert response_not_found.status_code == 200
    body = response_not_found.json()
    assert body == []


def test_search_journal_case_insensitive(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()
    text_to_search = "TEST"

    response = requests.get(
        base_url + "/journals/search",
        params={"text_to_search": text_to_search},
        headers=auth_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert any(journal["journal"] == i["journal"] for i in body)


# ========================GET ONE JOURNAL TEST=============================
def test_get_one_journal(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()

    journal_id = journal["journal_id"]

    response = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200

    body = response.json()
    assert body["journal_id"] == journal_id
    assert body["journal"] == journal["journal"]


def test_get_one_journal_not_found(base_url, auth_headers, journal_factory):

    journal_factory()

    journal_id = uuid.uuid4().int & 0x7FFFFFFF  # for 32bit

    response = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 404
    body = response.json()
    assert body["detail"] == "Journal not found"


def test_get_one_journal_invalid_id_int(base_url, auth_headers, journal_factory):

    journal_factory()

    huge_id = uuid.uuid4().int

    journal_id = huge_id

    response = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 422
    # invalid path input, like "abc" or huge out-of-range number


def test_get_one_journal_invalid_id_str(base_url, auth_headers, journal_factory):

    journal_factory()

    str_id = "abc"
    journal_id = str_id

    response = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 422


# ========================DELETE JOURNAL TEST=============================
def test_delete_journal(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()
    journal_id = journal["journal_id"]

    response = requests.delete(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200

    response_get = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response_get.status_code == 404


def test_delete_journal_not_found(base_url, auth_headers, journal_factory):

    journal_factory()
    journal_id = uuid.uuid4().int & 0x7FFFFFFF  # for 32bit

    response = requests.delete(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 404


def test_delete_journal_invalid_id_int(base_url, auth_headers, journal_factory):

    huge_id = uuid.uuid4().int

    journal_factory()
    journal_id = huge_id

    response = requests.delete(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_delete_journal_invalid_id_str(base_url, auth_headers, journal_factory):

    str_id = "abc"

    journal_factory()
    journal_id = str_id

    response = requests.delete(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_delete_journal_missing_id(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()

    response = requests.delete(
        base_url + f"/journals/",
        json=journal,
        headers=auth_headers,
    )

    assert response.status_code == 405


# ========================EDIT JOURNAL TEST=============================


def test_edit_journal(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()
    journal_id = journal["journal_id"]

    response_one = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response_one.status_code == 200

    new_text = "Updated journal"

    response_two = requests.put(
        base_url + f"/journals/{journal_id}",
        json={"journal": new_text},
        headers=auth_headers,
    )
    assert response_two.status_code == 200

    body = response_two.json()
    assert body["journal"] == "Updated journal"


def test_edit_journal_not_found(base_url, auth_headers, journal_factory):

    journal_factory()
    journal_id = uuid.uuid4().int & 0x7FFFFFFF  # for 32bit

    new_text = "Updated journal"
    
    response = requests.put(
        base_url + f"/journals/{journal_id}",
        json={"journal": new_text},
        headers=auth_headers,
    )

    assert response.status_code == 404


def test_edit_journal_invalid_id_int(base_url, auth_headers, journal_factory):

    huge_id = uuid.uuid4().int

    _, journal = journal_factory()
    journal_id = huge_id

    new_text = "Updated journal"
    
    response = requests.put(
        base_url + f"/journals/{journal_id}",
        json={"journal": new_text},
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_edit_journal_invalid_id_str(base_url, auth_headers, journal_factory):

    str_id = " "  # handle also space(empty) string

    _, journal = journal_factory()
    journal_id = str_id
    
    new_text = "Updated journal"
    
    response = requests.put(
        base_url + f"/journals/{journal_id}",
        json={"journal": new_text},
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_edit_journal_missing_id(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()

    response = requests.put(
        base_url + f"/journals/",
        json=journal,
        headers=auth_headers,
    )

    assert response.status_code == 405


def test_edit_journal_missing_body(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()
    journal_id = journal["journal_id"]

    response = requests.put(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_edit_journal_wrong_method(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()
    journal_id = journal["journal_id"]

    response = requests.post(
        base_url + f"/journals/{journal_id}",
        json=journal,
        headers=auth_headers,
    )

    assert response.status_code == 405


def test_update_journal_empty_text(base_url, auth_headers, journal_factory):

    _, journal = journal_factory()
    journal_id = journal["journal_id"]

    response_one = requests.get(
        base_url + f"/journals/{journal_id}",
        headers=auth_headers,
    )

    assert response_one.status_code == 200

    new_text = ""

    response_two = requests.put(
        base_url + f"/journals/{journal_id}",
        json={"journal": new_text},
        headers=auth_headers,
    )
    assert response_two.status_code == 422


# ========================CREATE MULTIPLE JOURNAL TEST=============================


def test_create_10_journals_at_same_time(journal_factory):

    how_many = 10
    barrier = Barrier(how_many)

    def create_one(_):
        barrier.wait()
        response, body = journal_factory()
        return response

    with ThreadPoolExecutor(max_workers=how_many) as executor:
        responses = list(executor.map(create_one, range(how_many)))

    assert len(responses) == how_many
    assert all(i.status_code == 201 for i in responses)

    journal_ids = [i.json()["journal_id"] for i in responses]
    assert len(set(journal_ids)) == how_many
