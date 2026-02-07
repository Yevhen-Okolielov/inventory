import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock
from app.main import app, get_db_conn
import asyncpg

# Initialize the TestClient
client = TestClient(app)

# --- Fixtures ---

@pytest.fixture
def mock_db_conn():
    """
    Creates a mock asyncpg connection.
    We override the dependency so the app uses this mock
    instead of trying to connect to a real database.
    """
    mock_conn = AsyncMock()

    # Override the dependency in the FastAPI app
    app.dependency_overrides[get_db_conn] = lambda: mock_conn

    yield mock_conn

    # Clean up after test
    app.dependency_overrides = {}

# --- Test Cases ---

def test_read_servers_empty(mock_db_conn):
    """Test listing servers when DB is empty"""
    # Setup Mock: fetch returns an empty list
    mock_db_conn.fetch.return_value = []

    response = client.get("/servers")

    assert response.status_code == 200
    assert response.json() == []
    # Verify the SQL query was executed
    mock_db_conn.fetch.assert_called_once()


def test_create_server_success(mock_db_conn):
    """Test successfully creating a server"""
    payload = {"hostname": "web-01", "ip_address": "192.168.1.10"}

    # Setup Mock: fetchrow returns the created record (as a dict)
    mock_return = {"id": 1, "hostname": "web-01", "ip_address": "192.168.1.10"}
    mock_db_conn.fetchrow.return_value = mock_return

    response = client.post("/servers", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["hostname"] == "web-01"
    assert data["id"] == 1

    # Verify raw SQL logic
    mock_db_conn.fetchrow.assert_called_once()
    args = mock_db_conn.fetchrow.call_args[0]
    assert "INSERT INTO servers" in args[0]
    assert args[1] == "web-01"


def test_create_server_invalid_ip(mock_db_conn):
    """Test Pydantic validation for bad IPs (No DB mock needed really)"""
    payload = {"hostname": "web-01", "ip_address": "not-an-ip"}

    response = client.post("/servers", json=payload)

    assert response.status_code == 422
    # Ensure we didn't even try to call the DB
    mock_db_conn.fetchrow.assert_not_called()


def test_get_server_found(mock_db_conn):
    """Test getting a single server"""
    mock_return = {"id": 1, "hostname": "db-01", "ip_address": "10.0.0.1"}
    mock_db_conn.fetchrow.return_value = mock_return

    response = client.get("/servers/1")

    assert response.status_code == 200
    assert response.json()["hostname"] == "db-01"


def test_get_server_not_found(mock_db_conn):
    """Test getting a non-existent server"""
    mock_db_conn.fetchrow.return_value = None

    response = client.get("/servers/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Server not found"


def test_update_server_success(mock_db_conn):
    """Test updating a server"""
    payload = {"ip_address": "10.0.0.99"}
    mock_return = {"id": 1, "hostname": "web-01", "ip_address": "10.0.0.99"}
    mock_db_conn.fetchrow.return_value = mock_return

    response = client.put("/servers/1", json=payload)

    assert response.status_code == 200
    assert response.json()["ip_address"] == "10.0.0.99"


def test_update_server_no_fields(mock_db_conn):
    """Test updating a server with no fields provided"""
    response = client.put("/servers/1", json={})

    assert response.status_code == 400
    assert response.json()["detail"] == "No fields provided for update"
    mock_db_conn.fetchrow.assert_not_called()


def test_create_server_invalid_state(mock_db_conn):
    """Test validation for invalid state values"""
    payload = {
        "hostname": "web-01",
        "ip_address": "192.168.1.10",
        "state": "broken"  # Invalid value
    }

    response = client.post("/servers", json=payload)

    assert response.status_code == 422
    assert "Input should be 'active', 'offline' or 'retired'" in response.text


def test_create_server_duplicate_hostname(mock_db_conn):
    """
    Test that the API returns 409 Conflict when a
    unique constraint violation occurs in the database.
    """
    # 1. Prepare the payload
    payload = {"hostname": "web-01", "ip_address": "192.168.1.10"}

    # 2. Setup the Mock to raise the specific asyncpg error
    # This simulates exactly what happens when Postgres hits a UNIQUE constraint
    mock_db_conn.fetchrow.side_effect = asyncpg.UniqueViolationError()

    # 3. Send the request
    response = client.post("/servers", json=payload)

    # 4. Verify the response
    assert response.status_code == 409
    assert response.json()["detail"] == "Hostname already exists"


def test_delete_server_success(mock_db_conn):
    """Test deleting a server"""
    # Mock returning the deleted ID (simulating RETURNING id)
    mock_db_conn.fetchrow.return_value = {"id": 1}

    response = client.delete("/servers/1")

    assert response.status_code == 204

    # Verify the SQL contained DELETE
    args = mock_db_conn.fetchrow.call_args[0]
    assert "DELETE FROM servers" in args[0]


def test_delete_server_not_found(mock_db_conn):
    """Test deleting a non-existent server"""
    mock_db_conn.fetchrow.return_value = None

    response = client.delete("/servers/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Server not found"
