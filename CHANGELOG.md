# Changelog

## v0.4-patient-doctor-mapping

### Added

* PatientDoctorMapping model
* Patient ownership validation
* Database-level uniqueness constraint
* Mapping CRUD endpoints
* Query optimization with select_related

### Concurrency

* TOCTOU race condition protection
* Database-enforced uniqueness

### Testing

* Mapping workflow tests
* Concurrency tests
* Cascade delete tests
* DB integrity tests

## v0.3-doctor-management

### Added

* Doctor domain model
* UUID-based Doctor resources
* CRUD API endpoints for doctors
* Global authenticated access to doctor resources
* Pagination support (20 records/page)
* Filtering support using django-filter
* Doctor specialization indexing
* Unique constraints on doctor email
* Unique constraints on doctor contact number

### Testing

* Doctor model constraint tests
* Doctor CRUD integration tests
* Pagination tests
* Filtering tests
* Authorization tests for unauthenticated access

### Notes

* Doctors are modeled as global resources rather than tenant-owned resources.
* Patient ownership and tenant isolation remain enforced independently.

---

## v0.2-patient-management

### Added

* Patient domain model
* Multi-tenant ownership model
* Patient CRUD endpoints
* Query-level tenant isolation
* Custom IsOwner permission
* E.164 contact number validation
* Date-of-birth validation
* Gender enumeration support
* Cross-tenant access protection

### Testing

* Patient model tests
* CRUD integration tests
* Ownership isolation tests
* Validation tests
* PATCH/PUT ownership integrity tests

### Documentation

* Patient domain architecture
* Patient security audit
* Doctor domain architecture
* Search vs filtering tradeoffs

### Security

* 404 masking for unauthorized object access
* Ownership reassignment prevention
* Query-level filtering enforcement

---

## v0.1-auth-foundation

### Added

* Custom User model
* JWT Authentication
* Registration endpoint
* Login endpoint
* Token refresh support
* Service layer architecture
* Global exception handling
* Structured logging
* Unit tests
* Integration tests
* Security tests
* Authentication documentation

### Security

* JWT token rotation
* JWT blacklisting
* Authentication validation
* Standardized API responses
