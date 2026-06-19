import requests
import uuid
import sys

BASE_URL = "http://localhost:8080/api"

results = []

def run_test(name, func):
    try:
        success, evidence = func()
        status = "PASS" if success else "FAIL"
        results.append({"name": name, "status": status, "evidence": evidence})
        print(f"{status}: {name}")
    except Exception as e:
        results.append({"name": name, "status": "FAIL", "evidence": f"Exception: {str(e)}"})
        print(f"FAIL: {name} (Exception: {str(e)})")

def generate_random_string():
    return str(uuid.uuid4())[:8]

username = f"testuser_{generate_random_string()}"
password = "TestPassword123!"
token = ""

def test_register():
    res = requests.post(f"{BASE_URL}/auth/register/", json={
        "username": username,
        "password": password,
        "email": f"{username}@example.com"
    })
    if res.status_code == 201:
        return True, f"Status 201. User {username} created."
    return False, f"Status {res.status_code}: {res.text}"

def test_login():
    global token
    res = requests.post(f"{BASE_URL}/auth/login/", json={
        "email": f"{username}@example.com",
        "password": password
    })
    if res.status_code == 200 and "data" in res.json() and "access" in res.json()["data"]:
        token = res.json()["data"]["access"]
        return True, "Status 200. Token received."
    return False, f"Status {res.status_code}: {res.text}"

def test_unauthenticated_rejection():
    res = requests.get(f"{BASE_URL}/patients/")
    if res.status_code == 401:
        return True, "Status 401. Access denied without token."
    return False, f"Status {res.status_code}: {res.text}"

patient_id = None

def test_post_patient():
    global patient_id
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.post(f"{BASE_URL}/patients/", json={
        "name": "John Doe",
        "date_of_birth": "1990-01-01",
        "gender": "M",
        "contact_number": "1234567890"
    }, headers=headers)
    if res.status_code == 201:
        patient_id = res.json()["id"]
        return True, f"Status 201. Patient ID: {patient_id}"
    return False, f"Status {res.status_code}: {res.text}"

def test_get_patient_list():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/patients/", headers=headers)
    if res.status_code == 200 and isinstance(res.json().get("results", res.json()), list):
        return True, "Status 200. Patients list retrieved."
    return False, f"Status {res.status_code}: {res.text}"

def test_get_patient_detail():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/patients/{patient_id}/", headers=headers)
    if res.status_code == 200 and res.json().get("id") == patient_id:
        return True, "Status 200. Patient detail matched."
    return False, f"Status {res.status_code}: {res.text}"

def test_put_patient():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.put(f"{BASE_URL}/patients/{patient_id}/", json={
        "name": "Johnny Doe",
        "date_of_birth": "1990-01-01",
        "gender": "M",
        "contact_number": "1234567890"
    }, headers=headers)
    if res.status_code == 200 and res.json().get("name") == "Johnny Doe":
        return True, "Status 200. Patient updated."
    return False, f"Status {res.status_code}: {res.text}"

doctor_id = None

def test_post_doctor():
    global doctor_id
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.post(f"{BASE_URL}/doctors/", json={
        "name": f"Dr. Smith {generate_random_string()}",
        "specialization": "Cardiology",
        "contact_number": f"{generate_random_string()}99",
        "email": f"drsmith{generate_random_string()}@example.com"
    }, headers=headers)
    if res.status_code == 201:
        doctor_id = res.json()["id"]
        return True, f"Status 201. Doctor ID: {doctor_id}"
    return False, f"Status {res.status_code}: {res.text}"

def test_get_doctor_list():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/doctors/", headers=headers)
    if res.status_code == 200:
        return True, "Status 200. Doctors list retrieved."
    return False, f"Status {res.status_code}: {res.text}"

def test_get_doctor_detail():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/doctors/{doctor_id}/", headers=headers)
    if res.status_code == 200 and res.json().get("id") == doctor_id:
        return True, "Status 200. Doctor detail matched."
    return False, f"Status {res.status_code}: {res.text}"

def test_put_doctor():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.put(f"{BASE_URL}/doctors/{doctor_id}/", json={
        "name": "Dr. Smith",
        "specialization": "Neurology",
        "contact_number": "0987654321",
        "email": "drsmith_updated@example.com"
    }, headers=headers)
    if res.status_code == 200 and res.json().get("specialization") == "Neurology":
        return True, "Status 200. Doctor updated."
    return False, f"Status {res.status_code}: {res.text}"

mapping_id = None

def test_post_mapping():
    global mapping_id
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.post(f"{BASE_URL}/mappings/", json={
        "patient": patient_id,
        "doctor": doctor_id,
        "illness_details": "Headache"
    }, headers=headers)
    if res.status_code == 201:
        mapping_id = res.json()["id"]
        return True, f"Status 201. Mapping ID: {mapping_id}"
    return False, f"Status {res.status_code}: {res.text}"

def test_get_mapping_list():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/mappings/", headers=headers)
    if res.status_code == 200:
        return True, "Status 200. Mappings list retrieved."
    return False, f"Status {res.status_code}: {res.text}"

def test_get_mapping_by_patient():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/mappings/?patient={patient_id}", headers=headers)
    if res.status_code == 200:
        return True, "Status 200. Mapping filtered by patient."
    return False, f"Status {res.status_code}: {res.text}"

def test_delete_mapping():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.delete(f"{BASE_URL}/mappings/{mapping_id}/", headers=headers)
    if res.status_code == 204:
        return True, "Status 204. Mapping deleted."
    return False, f"Status {res.status_code}: {res.text}"

def test_delete_doctor():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.delete(f"{BASE_URL}/doctors/{doctor_id}/", headers=headers)
    if res.status_code == 204:
        return True, "Status 204. Doctor deleted."
    return False, f"Status {res.status_code}: {res.text}"

def test_delete_patient():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.delete(f"{BASE_URL}/patients/{patient_id}/", headers=headers)
    if res.status_code == 204:
        return True, "Status 204. Patient deleted."
    return False, f"Status {res.status_code}: {res.text}"

def test_validation_errors():
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.post(f"{BASE_URL}/patients/", json={}, headers=headers)
    if res.status_code == 400:
        return True, f"Status 400. Validation errors received: {res.text}"
    return False, f"Status {res.status_code}: {res.text}"


run_test("Register", test_register)
run_test("Login", test_login)
run_test("Unauthenticated Rejection", test_unauthenticated_rejection)
run_test("Validation Errors", test_validation_errors)

run_test("Patients - POST", test_post_patient)
run_test("Patients - GET list", test_get_patient_list)
run_test("Patients - GET detail", test_get_patient_detail)
run_test("Patients - PUT", test_put_patient)

run_test("Doctors - POST", test_post_doctor)
run_test("Doctors - GET list", test_get_doctor_list)
run_test("Doctors - GET detail", test_get_doctor_detail)
run_test("Doctors - PUT", test_put_doctor)

run_test("Mappings - POST", test_post_mapping)
run_test("Mappings - GET list", test_get_mapping_list)
run_test("Mappings - GET by patient", test_get_mapping_by_patient)
run_test("Mappings - DELETE", test_delete_mapping)

run_test("Doctors - DELETE", test_delete_doctor)
run_test("Patients - DELETE", test_delete_patient)

with open("assignment_verification.md", "w", encoding='utf-8') as f:
    f.write("# Assignment Verification\n\n")
    f.write("| Endpoint / Scenario | Status | Evidence |\n")
    f.write("| --- | --- | --- |\n")
    for r in results:
        # replace newlines in evidence with spaces
        evidence = r["evidence"].replace('\n', ' ').replace('\r', '')
        f.write(f"| {r['name']} | {r['status']} | {evidence} |\n")

print("\nVerification complete. Wrote assignment_verification.md")
