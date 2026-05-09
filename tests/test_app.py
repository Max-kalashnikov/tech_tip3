import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app, reset_users_state


@pytest.fixture(autouse=True)
def clean_users():
    reset_users_state()
    yield
    reset_users_state()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client


@pytest.mark.asyncio
async def test_create_user_returns_201_and_structure(client, faker):
    payload = {"username": faker.user_name(), "age": faker.random_int(min=19, max=80)}

    response = await client.post("/users", json=payload)

    assert response.status_code == 201
    assert response.json() == {"id": 1, **payload}


@pytest.mark.asyncio
async def test_get_existing_user(client, faker):
    payload = {"username": faker.user_name(), "age": faker.random_int(min=19, max=80)}
    created = await client.post("/users", json=payload)

    response = await client.get(f"/users/{created.json()['id']}")

    assert response.status_code == 200
    assert response.json() == {"id": 1, **payload}


@pytest.mark.asyncio
async def test_get_missing_user_returns_404(client):
    response = await client.get("/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_delete_existing_user_returns_204(client, faker):
    payload = {"username": faker.user_name(), "age": faker.random_int(min=19, max=80)}
    created = await client.post("/users", json=payload)

    response = await client.delete(f"/users/{created.json()['id']}")

    assert response.status_code == 204
    assert response.content == b""


@pytest.mark.asyncio
async def test_delete_same_user_twice_returns_404(client, faker):
    payload = {"username": faker.user_name(), "age": faker.random_int(min=19, max=80)}
    created = await client.post("/users", json=payload)
    user_url = f"/users/{created.json()['id']}"

    first_delete = await client.delete(user_url)
    second_delete = await client.delete(user_url)

    assert first_delete.status_code == 204
    assert second_delete.status_code == 404
    assert second_delete.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_custom_exception_a_response(client):
    response = await client.get("/custom-error-a")

    assert response.status_code == 400
    assert response.json() == {
        "error_code": "CUSTOM_A",
        "message": "Condition for operation A is not met",
    }


@pytest.mark.asyncio
async def test_custom_exception_b_response(client):
    response = await client.get("/custom-error-b/42")

    assert response.status_code == 404
    assert response.json() == {
        "error_code": "CUSTOM_B",
        "message": "Requested resource was not found",
    }


@pytest.mark.asyncio
async def test_validation_error_response(client, faker):
    payload = {
        "username": faker.user_name(),
        "age": 18,
        "email": "bad-email",
        "password": "short",
    }

    response = await client.post("/validate-user", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert body["error_code"] == "VALIDATION_ERROR"
    assert body["message"] == "Request validation failed"
    assert body["details"]
