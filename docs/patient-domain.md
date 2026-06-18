# Patient Domain Architecture

## Patient Ownership Model
The Patient model relies on strict ownership semantics to ensure data privacy:
- Each Patient record is permanently bound to a specific `owner` via a `ForeignKey` to the `User` model.
- The `owner` field is enforced as read-only at the API level and is automatically populated during creation using the authenticated `request.user`.
- The field is heavily indexed (`db_index=True`) to ensure fast lookups, as almost all queries to the Patient table are filtered by owner.

## Multi-tenant Isolation Strategy
The application operates as a multi-tenant system where each `User` acts as an isolated tenant. 
Data isolation is guaranteed through a layered defense strategy:
1. **Query-Level Scoping**: The base `QuerySet` is permanently restricted to the current user's records.
2. **Object-Level Permissions**: A custom `IsOwner` permission class explicitly blocks access if the object's owner does not match the requesting user.

## Why Query-Level Filtering is Mandatory
Relying solely on object-level permissions is a common vector for data leaks. If a developer accidentally removes the `IsOwner` permission class from a view or writes a custom bulk-action endpoint, data belonging to other tenants could be exposed.

By forcefully overriding `get_queryset()` to return `Patient.objects.filter(owner=self.request.user)`, we guarantee that the framework cannot physically retrieve another user's data from the database within that ViewSet context. It forms a fail-safe boundary.

## Why 404 is Returned Instead of 403
When a user attempts to access a Patient ID belonging to another user (e.g., `GET /api/patients/999/`), the API responds with a `404 Not Found` rather than a `403 Forbidden`.

- **Mechanism**: Because query-level filtering drops all other users' records before the view even looks for the ID, the object simply "does not exist" from the perspective of the requesting user.
- **Security Benefit**: Returning `404` prevents resource enumeration. Malicious actors cannot brute-force IDs to discover the existence of other tenants' data, as the API treats unauthorized records identically to non-existent ones.

## Validation Rules
To maintain data integrity, strict validation rules are enforced:
- **Contact Number**: Must adhere to the E.164 international format (e.g., `+19876543210`).
- **Date of Birth**: Must be a valid date and physically cannot be set in the future.
- **Gender**: Restricted to explicit `TextChoices` (`M` for Male, `F` for Female, `O` for Other).
- **Completeness**: `name`, `date_of_birth`, `gender`, and `contact_number` are strictly required fields.

---

## Diagrams

### Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant ViewSet as PatientViewSet
    participant Permissions as IsOwner Permission
    participant Service as Patient Service
    participant Database

    Client->>ViewSet: POST /api/patients/ (Data)
    ViewSet->>Permissions: Check IsAuthenticated
    Permissions-->>ViewSet: Allowed
    ViewSet->>Service: create_patient(user, data)
    Service->>Service: Validate Data (Dates, E.164)
    Service->>Database: INSERT INTO patients (owner_id=user.id)
    Database-->>Service: Patient Record
    Service-->>ViewSet: Patient Instance
    ViewSet-->>Client: 201 Created (Patient Data)
```

### Authorization Flow

```mermaid
flowchart TD
    A[Incoming Request] --> B{Is Authenticated?}
    B -- No --> C[401 Unauthorized]
    B -- Yes --> D[Execute get_queryset]
    
    D --> E[Filter: owner = request.user]
    E --> F{Does Object Exist \nin Filtered QuerySet?}
    
    F -- No --> G[404 Not Found]
    F -- Yes --> H{Passes IsOwner \nObject Permission?}
    
    H -- No --> I[403 Forbidden]
    H -- Yes --> J[Process Action \nGET/PUT/DELETE]
```
