# Phase 1 API Verification Results

- **Run date:** 2026-12-04
- **Runner:** Newman (Postman collection runner)
- **Collection:** `medibook-2.postman_collection.json`
- **Result:** PASS
- **Requests:** 37 executed; 0 failed
- **Assertions:** 87 executed; 0 failed
- **Duration:** 8.3 seconds

Coverage includes all five health endpoints; Doctor & Schedule reads, validation, not-found and reserve/release conflict cases; Patient registration with and without insurance, login, profile, visits, each registration validation rule, duplicate email and invalid credentials; and Billing plan lookup success/not-found. Error cases assert HTTP status plus the standard JSON `error.code` and non-empty `error.message`.

## Request results

| # | Request | HTTP | Assertions | Result |
|---:|---|---:|---:|---|
| 1 | Health | 200 | 1/1 | PASS |
| 2 | Health | 200 | 1/1 | PASS |
| 3 | Health | 200 | 1/1 | PASS |
| 4 | Health | 200 | 1/1 | PASS |
| 5 | Health | 200 | 1/1 | PASS |
| 6 | List doctors | 200 | 2/2 | PASS |
| 7 | Filter doctors by specialty | 200 | 2/2 | PASS |
| 8 | Get doctor | 200 | 2/2 | PASS |
| 9 | Get missing doctor | 404 | 3/3 | PASS |
| 10 | Get available slots for a date | 200 | 2/2 | PASS |
| 11 | Get available slots without date filter | 200 | 3/3 | PASS |
| 12 | Get slots for missing doctor | 404 | 3/3 | PASS |
| 13 | Reject invalid date | 400 | 3/3 | PASS |
| 14 | Get slot selected for reservation | 200 | 1/1 | PASS |
| 15 | Get missing slot | 404 | 3/3 | PASS |
| 16 | Reserve selected slot | 200 | 2/2 | PASS |
| 17 | Reject duplicate reservation | 409 | 3/3 | PASS |
| 18 | Reserve missing slot | 404 | 3/3 | PASS |
| 19 | Release selected slot | 200 | 2/2 | PASS |
| 20 | Reject releasing an available slot | 409 | 3/3 | PASS |
| 21 | Release missing slot | 404 | 3/3 | PASS |
| 22 | Register patient (without insurance) | 201 | 2/2 | PASS |
| 23 | Register patient (with insurance plan) | 201 | 2/2 | PASS |
| 24 | Log in | 200 | 2/2 | PASS |
| 25 | Get patient profile | 200 | 2/2 | PASS |
| 26 | Increment completed visits | 200 | 2/2 | PASS |
| 27 | Reject invalid registration fields | 400 | 3/3 | PASS |
| 28 | Reject duplicate registration email | 409 | 3/3 | PASS |
| 29 | Reject incorrect password | 401 | 3/3 | PASS |
| 30 | Get missing patient profile | 404 | 3/3 | PASS |
| 31 | Increment visits for missing patient | 404 | 3/3 | PASS |
| 32 | Reject email without at sign | 400 | 3/3 | PASS |
| 33 | Reject invalid phone | 400 | 3/3 | PASS |
| 34 | Reject short password | 400 | 3/3 | PASS |
| 35 | Reject unknown insurance plan | 400 | 3/3 | PASS |
| 36 | Get plan | 200 | 2/2 | PASS |
| 37 | Get missing plan | 404 | 3/3 | PASS |

## Test data effects

This final run created two local test patients and incremented one visit for the insured test patient. Earlier verification iterations created four additional dummy patients and incremented their visit counts. The reserved doctor slot was released and ended AVAILABLE. No real patient data was used.

This report covers API checks. The Phase 1 browser flow (register, sign in, browse doctors, view slots) still needs its own browser demonstration.
