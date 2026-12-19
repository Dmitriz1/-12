import csv
from datetime import datetime, timedelta
from io import BytesIO, StringIO

import pytest
from openpyxl import load_workbook

from app.core.security import create_token

REPORT = "/reports/analytics/sales-by-category"
DATES = {"date_from": "2026-03-01", "date_to": "2026-03-31"}


@pytest.fixture
def headers(user):
    return {"Authorization": f"Bearer {create_token(user.id)}"}


async def test_dashboard(client, headers, make_tx):
    now = datetime.utcnow()
    await make_tx("Зарплата", "income", "Работа", 500, now)
    await make_tx("Обед", "expense", "Еда", 120, now)
    await make_tx("Метро", "expense", "Проезд", 60, now)
    await make_tx("Такси", "expense", "Проезд", 400, now - timedelta(days=8))

    url = "/reports/dashboard"
    response = await client.get(url + "/kpi?period=week", headers=headers)
    assert response.json() == {
        "income": 500, "expense": 180, "balance": 320, "count": 3,
        "avg_expense": 90, "period": "week",
    }
    chart = await client.get(url + "/sales-chart?period=week", headers=headers)
    assert len(chart.json()["labels"]) == 7
    assert sum(chart.json()["expense"]) == 180
    top = await client.get(url + "/top-products?limit=1&period=week", headers=headers)
    assert top.json() == [{"category": "Еда", "total": 120}]


async def test_report_formats(client, headers, make_tx):
    await make_tx("Обед", "expense", "Еда", 100, datetime(2026, 3, 1))
    await make_tx("Ужин", "expense", "Еда", 101, datetime(2026, 3, 31, 23, 59, 59, 999999))
    await make_tx("Возврат", "income", "Еда", 30, datetime(2026, 3, 1))
    await make_tx("Завтрак", "expense", "Еда", 50, datetime(2026, 4, 1))

    response = await client.get(REPORT, params=DATES, headers=headers)
    assert response.json() == [{"category": "Еда", "count": 2, "total": 201, "average": 100.5}]
    response = await client.get(REPORT + "/csv", params=DATES, headers=headers)
    assert response.content.startswith(b"\xef\xbb\xbf")
    rows = list(csv.reader(StringIO(response.content.decode("utf-8-sig")), delimiter=";"))
    assert rows[1] == ["Еда", "2", "201.00", "100.50"]
    response = await client.get(REPORT + "/excel", params=DATES, headers=headers)
    sheet = load_workbook(BytesIO(response.content)).active
    assert list(sheet.values)[1] == ("Еда", 2, 201, 100.5)
    assert sheet["D2"].number_format == "#,##0.00"


async def test_empty_and_invalid_reports(client, headers):
    assert (await client.get(REPORT, params=DATES)).status_code == 401
    params = dict(DATES, date_to="2026-02-01")
    assert (await client.get(REPORT, params=params, headers=headers)).status_code == 400
    response = await client.get(REPORT + "/excel", params=DATES, headers=headers)
    assert load_workbook(BytesIO(response.content)).active.max_row == 1
    response = await client.get("/reports/dashboard/kpi", headers=headers)
    assert response.json()["avg_expense"] == 0


async def test_invoice(client, headers, make_tx, db):
    from app.models.user import User

    other = User(username="other", password="other")
    db.add(other)
    await db.commit()
    other_headers = {"Authorization": f"Bearer {create_token(other.id)}"}
    for kind in ("income", "expense"):
        tx = await make_tx("Перевод", kind, "Прочее", 100.25, datetime(2026, 3, 1))
        url = f"/reports/documents/invoice/{tx.id}/pdf"
        response = await client.get(url, headers=headers)
        assert response.content.startswith(b"%PDF-")
        assert response.headers["content-type"] == "application/pdf"
        assert (await client.get(url, headers=other_headers)).status_code == 404
    assert (await client.get(REPORT, params=DATES, headers=other_headers)).json() == []
