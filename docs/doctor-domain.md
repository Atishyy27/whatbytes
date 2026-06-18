# Doctor Domain

Welcome to the Doctor domain! This document is intended for backend engineers onboarding to the project. It provides an architectural overview of how doctors are managed within our system.

## 1. Domain Overview
Unlike Patient records which may belong to specific users or clinics, the **Doctor** model is designed as a **global resource**. This means:
- Doctors are not owned by any specific user account.
- Any authenticated user in the system can view the list of doctors and interact with the endpoints.
- This structure supports building a universal directory of healthcare providers available system-wide.

## 2. Authentication Requirements
The `/api/doctors/` endpoints are strictly protected to prevent unauthenticated access. 
- **Policy**: `IsAuthenticated` is applied at the ViewSet level.
- **Mechanism**: We use JWT (JSON Web Tokens) for authentication. Clients must provide a valid `Bearer <token>` in the `Authorization` header.
- **Exceptions**: There are currently no public endpoints for doctors. Every read/write operation requires an authenticated session.

## 3. Data Integrity & Constraints
To maintain a clean and reliable registry, the `Doctor` model enforces strict database-level constraints:
- **Email**: Must be globally unique (`unique=True`).
- **Contact Number**: Must be globally unique (`unique=True`).
- **Indexing**: The `specialization` field has `db_index=True` to heavily optimize read-heavy category lookups.

Attempts to violate these constraints return standardized `400 Bad Request` validation errors.

## 4. Pagination Strategy
To accommodate a potentially massive registry of doctors, the endpoint utilizes global pagination:
- **Class**: `PageNumberPagination`
- **Page Size**: 20 records per page.
- **Behavior**: Responses include metadata such as `count`, `next` URL, `previous` URL, and the array of `results`. This prevents the client from overwhelming the database or network with unbounded queries.

## 5. Querying: Search vs. Filtering
We support two distinct paradigms for querying the registry to balance performance and user experience.

### Exact Filtering
Powered by `django-filter` (`DjangoFilterBackend`), exact filtering is designed for explicit category lookups (e.g., dropdown selections).
- **Usage**: `?specialization=Cardiology`
- **Behavior**: Translates to a direct `WHERE specialization = 'Cardiology'`. Extremely fast and utilizes standard database B-Tree indexes.

### Partial Searching
Powered by DRF's `SearchFilter`, searching provides Google-like text box capabilities.
- **Usage**: `?search=cardio` or `?search=john`
- **Fields**: Checks across both `name` and `specialization`.
- **Behavior**: Performs case-insensitive partial matching (`icontains`). While flexible and user-friendly, this requires evaluating substrings which bypasses standard indexing (unless utilizing specialized DB extensions).

## 6. Request Flow
Below is the standard request flow demonstrating the layers a request passes through before returning data.

```mermaid
sequenceDiagram
    participant Client
    participant APIGateway as API Router
    participant Auth as JWT Authentication
    participant ViewSet as DoctorViewSet
    participant DB as PostgreSQL DB
    
    Client->>APIGateway: GET /api/doctors/?search=john
    APIGateway->>Auth: Validate JWT Token
    
    alt Invalid Token
        Auth-->>Client: 401 Unauthorized
    else Valid Token
        Auth->>ViewSet: Forward Request
        ViewSet->>ViewSet: Apply Pagination (Page=20)
        ViewSet->>ViewSet: Apply SearchFilter & Exact Filters
        ViewSet->>DB: Execute Query
        DB-->>ViewSet: Return QuerySet
        ViewSet-->>Client: 200 OK (Paginated JSON)
    end
```

## 7. Future Scaling Considerations
As the platform grows, the global doctor registry will require specific scaling strategies:
1. **Full-Text Search**: If `?search=` usage grows massively, `icontains` wildcard queries will cause expensive full-table scans. We should migrate the search functionality to PostgreSQL's native Full-Text Search (using `SearchVector`) or introduce an external engine like Elasticsearch/Meilisearch.
2. **Caching**: Since doctor records update infrequently but are read constantly, the list endpoints (`/api/doctors/`) and specific detail endpoints are prime candidates for Redis caching.
3. **Read Replicas**: Being a global read-heavy resource, routing `GET` requests to database read-replicas will significantly offload primary database pressure during traffic spikes.
