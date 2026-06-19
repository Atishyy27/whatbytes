# Assignment Verification

| Endpoint / Scenario | Status | Evidence |
| --- | --- | --- |
| Register | PASS | Status 201. User testuser_c367443c created. |
| Login | PASS | Status 200. Token received. |
| Unauthenticated Rejection | PASS | Status 401. Access denied without token. |
| Validation Errors | PASS | Status 400. Validation errors received: {"success":false,"message":"Validation Error","errors":{"name":["This field is required."],"date_of_birth":["This field is required."],"gender":["This field is required."],"contact_number":["This field is required."]}} |
| Patients - POST | PASS | Status 201. Patient ID: 08ffa746-d878-4793-b0cc-52b3c877d6a4 |
| Patients - GET list | PASS | Status 200. Patients list retrieved. |
| Patients - GET detail | PASS | Status 200. Patient detail matched. |
| Patients - PUT | PASS | Status 200. Patient updated. |
| Doctors - POST | PASS | Status 201. Doctor ID: 3a154403-be02-4dc8-b952-973a56f86fe4 |
| Doctors - GET list | PASS | Status 200. Doctors list retrieved. |
| Doctors - GET detail | PASS | Status 200. Doctor detail matched. |
| Doctors - PUT | PASS | Status 200. Doctor updated. |
| Mappings - POST | PASS | Status 201. Mapping ID: 78bf5365-9d24-4790-98e4-995753eb7b60 |
| Mappings - GET list | PASS | Status 200. Mappings list retrieved. |
| Mappings - GET by patient | PASS | Status 200. Mapping filtered by patient. |
| Mappings - DELETE | PASS | Status 204. Mapping deleted. |
| Doctors - DELETE | PASS | Status 204. Doctor deleted. |
| Patients - DELETE | PASS | Status 204. Patient deleted. |
