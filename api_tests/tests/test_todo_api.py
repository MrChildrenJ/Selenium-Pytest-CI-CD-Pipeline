import pytest

BASE = "/todos"


@pytest.mark.api
class TestTodoCreate:
    """Tests for POST /todos — creating todos."""

    def test_create_todo_returns_201(self, api_client):
        """Creating a todo returns HTTP 201."""
        response = api_client.post(BASE, json={"title": "Buy milk"})
        assert response.status_code == 201

    def test_create_todo_returns_title(self, api_client):
        """Created todo response contains the submitted title."""
        response = api_client.post(BASE, json={"title": "Walk the dog"})
        assert response.json()["title"] == "Walk the dog"

    def test_create_todo_defaults_completed_false(self, api_client):
        """New todo defaults to completed=False."""
        response = api_client.post(BASE, json={"title": "New task"})
        assert response.json()["completed"] is False

    def test_create_todo_assigns_url(self, api_client):
        """Created todo has a unique URL identifier."""
        response = api_client.post(BASE, json={"title": "Task"})
        data = response.json()
        assert "url" in data
        assert "todos/" in data["url"]

    def test_create_todo_assigns_unique_ids(self, api_client):
        """Each created todo gets a unique ID."""
        ids = [
            api_client.post(BASE, json={"title": f"Task {i}"}).json()["id"]
            for i in range(3)
        ]
        assert len(set(ids)) == 3

    def test_create_todo_without_title_returns_422(self, api_client):
        """Creating a todo without a title returns 422 Unprocessable Entity."""
        response = api_client.post(BASE, json={})
        assert response.status_code == 422


@pytest.mark.api
class TestTodoRead:
    """Tests for GET /todos — reading todos."""

    def test_get_all_todos_returns_empty_list(self, api_client):
        """GET all todos returns empty list when none exist."""
        response = api_client.get(BASE)
        assert response.status_code == 200
        assert response.json() == []

    def test_get_all_todos_returns_created_items(self, api_client):
        """GET all todos includes all previously created items."""
        titles = ["Task A", "Task B", "Task C"]
        for title in titles:
            api_client.post(BASE, json={"title": title})

        data = api_client.get(BASE).json()
        assert len(data) == 3
        returned_titles = [item["title"] for item in data]
        for title in titles:
            assert title in returned_titles

    def test_get_single_todo_by_id(self, api_client):
        """GET /todos/:id returns the correct todo."""
        created = api_client.post(BASE, json={"title": "Specific task"}).json()
        todo_id = created["id"]

        response = api_client.get(f"{BASE}/{todo_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Specific task"

    def test_get_nonexistent_todo_returns_404(self, api_client):
        """GET /todos/:id returns 404 for unknown ID."""
        response = api_client.get(f"{BASE}/does-not-exist")
        assert response.status_code == 404


@pytest.mark.api
class TestTodoUpdate:
    """Tests for PATCH /todos/:id — updating todos."""

    def test_mark_todo_as_completed(self, api_client):
        """PATCH can mark a todo as completed."""
        todo_id = api_client.post(BASE, json={"title": "Finish report"}).json()["id"]

        response = api_client.patch(f"{BASE}/{todo_id}", json={"completed": True})
        assert response.status_code == 200
        assert response.json()["completed"] is True

    def test_update_todo_title(self, api_client):
        """PATCH can update the title of a todo."""
        todo_id = api_client.post(BASE, json={"title": "Old title"}).json()["id"]

        response = api_client.patch(f"{BASE}/{todo_id}", json={"title": "New title"})
        assert response.status_code == 200
        assert response.json()["title"] == "New title"

    def test_partial_update_preserves_other_fields(self, api_client):
        """Updating completed does not change the title."""
        todo_id = api_client.post(BASE, json={"title": "Keep me"}).json()["id"]

        api_client.patch(f"{BASE}/{todo_id}", json={"completed": True})
        updated = api_client.get(f"{BASE}/{todo_id}").json()

        assert updated["title"] == "Keep me"
        assert updated["completed"] is True

    def test_update_nonexistent_todo_returns_404(self, api_client):
        """PATCH /todos/:id returns 404 for unknown ID."""
        response = api_client.patch(f"{BASE}/ghost-id", json={"title": "Nope"})
        assert response.status_code == 404


@pytest.mark.api
class TestTodoDelete:
    """Tests for DELETE /todos and DELETE /todos/:id."""

    def test_delete_single_todo(self, api_client):
        """DELETE /todos/:id removes the item."""
        todo_id = api_client.post(BASE, json={"title": "Delete me"}).json()["id"]

        response = api_client.delete(f"{BASE}/{todo_id}")
        assert response.status_code == 204

        all_ids = [t["id"] for t in api_client.get(BASE).json()]
        assert todo_id not in all_ids

    def test_delete_all_todos(self, api_client):
        """DELETE /todos clears the entire list."""
        for i in range(3):
            api_client.post(BASE, json={"title": f"Task {i}"})

        api_client.delete(BASE)

        assert api_client.get(BASE).json() == []

    def test_delete_nonexistent_todo_returns_404(self, api_client):
        """DELETE /todos/:id returns 404 for unknown ID."""
        response = api_client.delete(f"{BASE}/no-such-id")
        assert response.status_code == 404


@pytest.mark.api
class TestTodoOrdering:
    """Tests for the optional order field."""

    def test_create_todo_with_order(self, api_client):
        """Todo created with order field stores that value."""
        response = api_client.post(BASE, json={"title": "Priority task", "order": 1})
        assert response.status_code == 201
        assert response.json()["order"] == 1

    def test_update_todo_order(self, api_client):
        """PATCH can change the order of a todo."""
        todo_id = api_client.post(BASE, json={"title": "Reorder me", "order": 5}).json()["id"]

        response = api_client.patch(f"{BASE}/{todo_id}", json={"order": 1})
        assert response.json()["order"] == 1

    def test_order_defaults_to_none(self, api_client):
        """Todo created without order has order=None."""
        todo_id = api_client.post(BASE, json={"title": "No order"}).json()["id"]
        todo = api_client.get(f"{BASE}/{todo_id}").json()
        assert todo["order"] is None
