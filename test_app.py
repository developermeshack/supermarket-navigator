import pytest

from app import PRODUCTS, STORE, app
from route import plan


@pytest.fixture
def client():
    return app.test_client()


def test_every_product_is_on_a_walkway():
    for product in PRODUCTS.values():
        row, col = product["cell"]
        assert STORE["grid"][row][col] == "."


def test_route_visits_all_stops_without_crossing_shelves(client):
    names = ["Milk", "Maize flour", "Soap"]
    data = client.post("/api/route", json={"products": names}).get_json()
    assert sorted(data["order"]) == sorted(names)
    assert data["path"][0] == STORE["entrance"]
    assert data["path"][-1] == STORE["checkout"]
    for name in names:
        assert PRODUCTS[name]["cell"] in data["path"]
    for (r1, c1), (r2, c2) in zip(data["path"], data["path"][1:]):
        assert abs(r1 - r2) + abs(c1 - c2) == 1
        assert STORE["grid"][r2][c2] == "."


def test_shortest_path_goes_around_a_wall():
    order, path = plan(["...", ".#.", "..."], (0, 0), (2, 2), [("a", (0, 2))])
    assert order == ["a"]
    assert len(path) - 1 == 4


def test_blocked_stop_is_reported():
    with pytest.raises(ValueError, match="a"):
        plan([".#."], (0, 0), (0, 0), [("a", (0, 2))])


def test_search_by_section(client):
    names = [p["name"] for p in client.get("/api/products?q=dairy").get_json()]
    assert names == ["Milk", "Eggs"]


@pytest.mark.parametrize("body, status", [
    ({}, 400), ([], 400), ({"products": []}, 400), ({"products": [1]}, 400),
    ({"products": ["Gold"]}, 404),
])
def test_bad_requests(client, body, status):
    assert client.post("/api/route", json=body).status_code == status


def test_home_page(client):
    assert b"Sample Supermarket" in client.get("/").data
