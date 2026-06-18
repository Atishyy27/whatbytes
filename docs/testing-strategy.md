# Testing Strategy

This document outlines the testing methodology for the Healthcare Backend. We utilize `pytest` along with `pytest-django` to ensure a robust, reliable, and secure API.

## Rationale & Testing Layers

We approach testing through multiple layers, ensuring both individual components function correctly in isolation, and the system behaves as expected when integrated.

### 1. Unit Tests (`test_models.py`, `test_serializers.py`, `test_exceptions.py`)
**Rationale:** Catch logic errors at the lowest level. These tests run extremely fast and do not rely on HTTP request parsing overhead.
* **Scope:** We test model validation, custom manager methods, database constraints (e.g., uniqueness, normalization), serializer data validation (e.g., password complexity rules), and global exception formatting.
* **Approach:** Instantiate the model or serializer directly with various inputs (valid and invalid) and assert the output or exceptions raised.

### 2. Integration Tests (`test_auth_api.py`)
**Rationale:** Ensure that the API endpoints wire together the views, serializers, and services correctly and return the expected HTTP responses.
* **Scope:** End-to-end functionality of an API route. 
* **Approach:** Use the DRF `APIClient` to send synthetic HTTP requests. We assert on the HTTP status codes and the JSON response structure (verifying our consistent API envelope of `success`, `message`, and `data`/`errors`).

### 3. Security Tests (`test_jwt_security.py`)
**Rationale:** Identity and access management are critical in healthcare. We cannot rely purely on "happy path" integration tests to guarantee security boundaries.
* **Scope:** Token expiration, blacklist enforcement, and strict permission denials.
* **Approach:** We artificially manipulate token lifetimes (e.g., setting an access token's expiration date to the past) or manually blacklist tokens in the database, then attempt to access protected endpoints to guarantee a `401 Unauthorized` or `403 Forbidden` response is consistently enforced.

## Fixtures & Environment (`conftest.py`)
We leverage `pytest` fixtures heavily to avoid boilerplate and ensure isolated test states.

* `mock_user`: Provisions a standard `CustomUser` in the database.
* `authenticated_client`: Injects a valid JWT access token into the `APIClient` headers, allowing instant access to protected endpoints without manually authenticating in every test.
* `unauthenticated_client`: A baseline `APIClient` used for testing public routes (like registration) or verifying unauthorized access blocks.

All database-touching tests are marked with `@pytest.mark.django_db` to ensure transactions are safely rolled back after every test, maintaining a pristine testing database.
