def create_task(client, payload):
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_and_get_task(client):
    task = create_task(
        client,
        {
            "title": "Call patients",
            "description": "Daily calls",
            "start_date": "2026-04-01",
            "recurrence": {"type": "daily", "every_n_days": 2},
        },
    )

    response = client.get(f"/tasks/{task['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Call patients"


def test_monthly_occurrences(client):
    create_task(
        client,
        {
            "title": "Monthly report",
            "description": "",
            "start_date": "2026-01-01",
            "recurrence": {"type": "monthly_day", "day_of_month": 15},
        },
    )

    response = client.get("/tasks/occurrences", params={"date_from": "2026-04-01", "date_to": "2026-04-30"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["date"] == "2026-04-15"


def test_specific_dates_occurrences(client):
    create_task(
        client,
        {
            "title": "Inventory",
            "description": "",
            "start_date": "2026-01-01",
            "recurrence": {
                "type": "specific_dates",
                "dates": ["2026-04-02", "2026-04-04", "2026-04-10"],
            },
        },
    )

    response = client.get("/tasks/occurrences", params={"date_from": "2026-04-01", "date_to": "2026-04-05"})
    assert response.status_code == 200
    dates = [x["date"] for x in response.json()]
    assert dates == ["2026-04-02", "2026-04-04"]


def test_even_days_occurrences(client):
    create_task(
        client,
        {
            "title": "Even day routine",
            "description": "",
            "start_date": "2026-01-01",
            "recurrence": {"type": "day_parity", "parity": "even"},
        },
    )

    response = client.get("/tasks/occurrences", params={"date_from": "2026-04-01", "date_to": "2026-04-06"})
    assert response.status_code == 200
    dates = [x["date"] for x in response.json()]
    assert dates == ["2026-04-02", "2026-04-04", "2026-04-06"]
