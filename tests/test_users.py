import pytest
from httpx import AsyncClient


class TestUserMe:
    async def test_get_current_user(self, client: AsyncClient, auth_headers, test_user):
        response = await client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["full_name"] == test_user.full_name

    async def test_get_current_user_no_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/users/me")
        assert response.status_code == 401

    async def test_get_current_user_invalid_token(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer invalid_token"},
        )
        assert response.status_code == 401


class TestListUsers:
    async def test_list_users_as_admin(self, client: AsyncClient, admin_headers, test_user, admin_user):
        response = await client.get("/api/v1/users", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2

    async def test_list_users_as_member_forbidden(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/users", headers=auth_headers)
        assert response.status_code == 403

    async def test_list_users_no_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/users")
        assert response.status_code == 401


class TestGetUser:
    async def test_get_user_by_id(self, client: AsyncClient, auth_headers, test_user):
        response = await client.get(f"/api/v1/users/{test_user.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["email"] == test_user.email

    async def test_get_user_not_found(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/users/9999", headers=auth_headers)
        assert response.status_code == 404


class TestUpdateUser:
    async def test_update_user_as_admin(self, client: AsyncClient, admin_headers, test_user):
        response = await client.patch(
            f"/api/v1/users/{test_user.id}",
            headers=admin_headers,
            json={"full_name": "Updated Name"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Updated Name"

    async def test_update_user_role_as_admin(self, client: AsyncClient, admin_headers, test_user):
        response = await client.patch(
            f"/api/v1/users/{test_user.id}",
            headers=admin_headers,
            json={"role": "admin"},
        )
        assert response.status_code == 200
        assert response.json()["role"] == "admin"

    async def test_update_user_as_member_forbidden(self, client: AsyncClient, auth_headers, test_user):
        response = await client.patch(
            f"/api/v1/users/{test_user.id}",
            headers=auth_headers,
            json={"full_name": "New Name"},
        )
        assert response.status_code == 403

    async def test_update_nonexistent_user(self, client: AsyncClient, admin_headers):
        response = await client.patch(
            "/api/v1/users/9999",
            headers=admin_headers,
            json={"full_name": "New Name"},
        )
        assert response.status_code == 404
