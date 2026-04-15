import requests
from conftest import base_url, auth_headers, journal_factory


def test_journals_requires_login(base_url):
    response = requests.get(base_url + "/journals")

    assert response.status_code == 401


def test_create_journal(journal_factory):

    response, body = journal_factory("Creating a new journal from test")

    assert response.status_code == 201

    body = response.json()
    assert body["journal"] == "Creating a new journal from test"
    assert "journal_id" in body
    assert "journal_timestamp" in body
    assert "user_id" in body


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

    response, journal = journal_factory("Creating a new journal for list")

    journal_text = journal["journal"]

    response_for_list = requests.get(
        base_url + "/journals",
        headers=auth_headers,
    )

    assert response_for_list.status_code == 200

    body = response_for_list.json()
    assert isinstance(body, list)
    assert any(i["journal"] == journal_text for i in body)


def test_search_journal_found(base_url, auth_headers, journal_factory):

    journal_factory()

    response_found = requests.get(
        base_url + "/journals/search",
        params={"text_to_search": "test"},
        headers=auth_headers,
    )

    assert response_found.status_code == 200

    body = response_found.json()
    assert isinstance(body, list)
    assert any("test" in i["journal"] for i in body)


def test_search_journal_not_found(base_url, auth_headers, journal_factory):
    response_not_found = requests.get(
        base_url + "/journals/search",
        params={"text_to_search": "Python"},
        headers=auth_headers,
    )

    assert response_not_found.status_code == 200
    body = response_not_found.json()
    assert body == []
