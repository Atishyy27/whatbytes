# Patient Domain Security Audit Report

## Verified Controls

Based on a thorough review of the codebase and execution of the integration test suite, the following security controls are verified and actively functioning:

1. **Query-Level Isolation**: Enforced. `PatientViewSet` strictly overrides `get_queryset()` to `Patient.objects.filter(owner=self.request.user)`. All underlying generic views (list, retrieve, update, destroy) use this base queryset.
2. **Immutability of Ownership**: Enforced. The `owner` field is hardcoded into `read_only_fields` within `PatientSerializer`.
3. **List Isolation (Zero Leakage)**: Enforced. Verified by `test_list_patients`, the pagination and serialization logic evaluates exclusively against the restricted queryset.
4. **Existence Obfuscation**: Enforced. Detail requests (`GET`, `PUT`, `PATCH`, `DELETE`) for records belonging to other tenants return a strict `404 Not Found` rather than `403 Forbidden`. This successfully masks the existence of external object IDs.
5. **Update Integrity**: Enforced. Verified by `test_update_patient_ownership_transfer_blocked`, attempts to manually inject foreign `owner_id` payloads into `PUT` and `PATCH` requests are silently discarded.
6. **Data Validation**: Enforced.
   - `contact_number` strictly enforces E.164 formats via Regex.
   - `date_of_birth` strictly rejects dates in the future.
   - `gender` natively restricts inputs to compiled `TextChoices` (`M`, `F`, `O`).

## Potential Risks

- **Application-Level Reliance**: The multi-tenant isolation strategy relies entirely on the Django ORM and ViewSet configuration. If an engineer creates a custom view, a Celery task, or uses raw SQL in the future and forgets to apply `.filter(owner=user)`, a data leak will occur.
- **Data Deletion**: `Patient` records currently use `on_delete=models.CASCADE` tied to the User. If a User is deleted, their patient data is instantly hard-deleted. Depending on healthcare compliance (e.g., HIPAA), soft deletes may be legally required for audit trails.

## Remaining Technical Debt

- **Service Layer Extraction**: The logic to automatically assign `owner = request.user` currently lives inside the `PatientSerializer.create()` method. While functional, it tangles business logic with the presentation layer. Extracting this into a dedicated `patient_service.py` (as previously designed) would drastically improve maintainability and decouple the logic from HTTP requests.
- **Database Row-Level Security (RLS)**: For mission-critical healthcare data, implementing PostgreSQL Row-Level Security would add a mandatory, database-enforced safety net underneath the Django ORM.
