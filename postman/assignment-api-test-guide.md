# MediBook API Test Guide

This guide follows the clinic appointment assignment. It lists the local URLs, request bodies, expected HTTP statuses, and response shapes stated in the assignment. If the assignment does not define an exact response body, that is called out instead of guessing one.

## Local service URLs

| Service | Base URL |
|---|---|
| Appointment | `http://localhost:5001` |
| Doctor & Schedule | `http://localhost:5002` |
| Billing | `http://localhost:5003` |
| Patient | `http://localhost:5004` |
| Notification | `http://localhost:5005` |

## Common response rules

All endpoints return JSON. The error envelope is:

```json
{"error":{"code":"NOT_FOUND","message":"Resource not found"}}
```

| HTTP status | Assignment meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 400 | Missing or invalid input; `VALIDATION_ERROR` |
| 401 | Wrong email or password; `INVALID_CREDENTIALS` |
| 404 | Resource not found; `NOT_FOUND` |
| 409 | State conflict, such as a booked slot or invalid appointment status |
| 503 | A dependent service is unavailable or timed out; `SERVICE_UNAVAILABLE` |

Money is a JSON number rounded to two decimal places. Dates use `YYYY-MM-DD`; times use `HH:MM`. Password hashes must never appear in responses.

## Combined Postman collection

Import [`medibook-T2.postman_collection.json`](medibook-T2.postman_collection.json) into Postman. Its collection variables default to the five local service ports and can be edited if your setup differs. Set `run_fault_injection` to `false` for the normal run. Ensure MySQL and all five services are running, open **Runner**, select the collection, and run folders 0 through 8 in order. The flow registers three fresh test patients, selects a future available slot for seeded doctor 1, checks Team 2 quotes, books an appointment, verifies its invoice and notifications, then runs the Phase 3 cancellation and completion flow.

The Runner uses collection variables populated by earlier requests (`patient_id`, `slot_id`, `slot_date`, `appointment_id`, and `completion_appointment_id`). Don’t run the Phase 3 folder by itself unless those variables already contain IDs from a successful setup run. Folder 9 contains manual outage checks and is skipped by default.

### Phase 3 normal flow

Folder 8 checks these steps in sequence:

1. Patient appointment history includes the booking.
2. Doctor appointments filtered to the booking date include its patient and slot details.
3. The doctor’s no-date appointment list includes the confirmed future booking.
4. Cancel the booking and expect `200` with `status: CANCELLED`.
5. Cancel it again and expect `409 INVALID_STATUS`; cancel a missing appointment and expect `404 NOT_FOUND`.
6. Check that cancellation released the slot (`status: AVAILABLE`).
7. Book that slot again, then complete the new appointment and expect `200` with `status: COMPLETED`.
8. Repeat completion and expect `409 INVALID_STATUS`; complete a missing appointment and expect `404 NOT_FOUND`.
9. Check patient history contains both the cancelled and completed appointments.

At the end, the Runner’s **Test Results** tab should show passing checks for the Phase 3 folder. The notifications and appointment rows are written to the local database as part of this flow.

The direct invoice lifecycle uses a unique synthetic appointment ID because the invoice table does not enforce an appointment foreign key; it leaves that test invoice cancelled. The optional direct notification request adds an extra EMAIL/SMS pair for the booking. Manual service-failure requests are skipped by default. To run one, set `run_fault_injection` to `true`, stop the dependency named in that request, run only that request, then restart the service before continuing. For the booking compensation check, first run “Prepare an available slot for manual fault checks” while Doctor & Schedule is running; stop Billing, run “Booking compensates when Billing is down”, then restart Billing. Expect a JSON `503 SERVICE_UNAVAILABLE`; the slot should be released and the appointment marked cancelled.

## Health endpoints

Run one health request per service:

| Method and URL | Expected |
|---|---|
| `GET http://localhost:5001/health` | `200` — `{"service":"appointment","status":"UP"}` |
| `GET http://localhost:5002/health` | `200` — `{"service":"doctor","status":"UP"}` |
| `GET http://localhost:5003/health` | `200` — `{"service":"billing","status":"UP"}` |
| `GET http://localhost:5004/health` | `200` — `{"service":"patient","status":"UP"}` |
| `GET http://localhost:5005/health` | `200` — `{"service":"notification","status":"UP"}` |

## Phase 1 — Doctor & Schedule, port 5002

| Method and URL | Request | Expected |
|---|---|---|
| `GET http://localhost:5002/api/doctors` | Optional query `?specialty=ENT` | `200`, JSON array of doctors; specialty filter is optional. |
| `GET http://localhost:5002/api/doctors/1` | None | `200`, one doctor. Missing doctor: `404 NOT_FOUND`. |
| `GET http://localhost:5002/api/doctors/1/slots?date=2026-12-27` | Optional `date` query | `200`, only `AVAILABLE` slots, sorted by date and time. Missing doctor: `404 NOT_FOUND`. |
| `GET http://localhost:5002/api/slots/1` | None | `200`, one slot including its status. Missing slot: `404 NOT_FOUND`. |
| `PUT http://localhost:5002/api/slots/1/reserve` | No body | `200`, slot status becomes `BOOKED`. Missing slot: `404`; unavailable slot: `409 SLOT_NOT_AVAILABLE`. |
| `PUT http://localhost:5002/api/slots/1/release` | No body | `200`, slot status becomes `AVAILABLE`. Missing slot: `404`; invalid state: `409 INVALID_STATUS`. |

Doctor example from the assignment:

```json
{"doctor_id":1,"name":"Dr. Mona Khaled","specialty":"Cardiology","consultation_fee":600.00,"room":"A-101"}
```

Slot example from the assignment:

```json
{"slot_id":1,"doctor_id":1,"slot_date":"2026-12-27","start_time":"10:00","status":"AVAILABLE"}
```

The reserve operation must use one conditional SQL `UPDATE` and check the affected-row count. A read-then-update sequence is not safe for simultaneous requests.

## Phase 1 — Patient, port 5004

| Method and URL | Request | Expected |
|---|---|---|
| `POST http://localhost:5004/api/patients/register` | `{"name":"Sara Ahmed","email":"sara@example.com","phone":"01098765432","password":"secret1","insurance_plan_code":"GOLD"}`; plan code is optional | `201` plus the created patient. Invalid fields: `400 VALIDATION_ERROR`; duplicate email: `409 EMAIL_EXISTS`; billing unavailable: `503`. Never return `password_hash`. |
| `POST http://localhost:5004/api/patients/login` | `{"email":"sara@example.com","password":"secret1"}` | `200`, including `patient_id` and `name`. Invalid input: `400`; wrong credentials: `401 INVALID_CREDENTIALS`. |
| `GET http://localhost:5004/api/patients/3` | None | `200`, profile fields: `patient_id`, `name`, `email`, `phone`, `insurance_plan_code`, `completed_visits`; missing patient: `404`. |
| `PUT http://localhost:5004/api/patients/3/visits` | No body | `200`; increments `completed_visits`. Missing patient: `404`. The assignment does not specify the exact success JSON body. |
| `GET http://localhost:5004/api/patients/3/appointments` | None | `200`, `{ "patient": {...}, "appointments": [...] }`. Missing patient: `404`; Appointment Service unavailable: JSON `503 SERVICE_UNAVAILABLE`. |

Registration validation required by the assignment: non-empty name; email contains `@`; phone is 11 digits and starts with `01`; password has at least 6 characters. When an insurance plan code is supplied, check it through Billing `GET /api/billing/plans/{plan_code}`. At least three demo patients must be created through registration: uninsured, `BASIC`, and `GOLD`.

## Phase 1 and 2 — Billing, port 5003

| Phase | Method and URL | Request | Expected |
|---|---|---|---|
| 1 | `GET http://localhost:5003/api/billing/plans/BASIC` | None | `200`, one plan (`plan_code`, `plan_name`, `coverage_percent`, `max_coverage`). Missing plan: `404 NOT_FOUND`. |
| 2 | `POST http://localhost:5003/api/billing/quote` | `{"patient_id":3,"doctor_id":1}` | `200`, price breakdown; saves nothing. Errors: `400`, `404`, `503`. |
| 2 | `POST http://localhost:5003/api/billing/invoices` | `{"appointment_id":15,"patient_id":3,"doctor_id":1}` | `201`, invoice saved. Errors: `400`, `404`, `409` if an invoice already exists for the appointment, `503`. The assignment does not name the 409 error code. |
| 2 | `GET http://localhost:5003/api/billing/invoices/15` | Path value is appointment ID | `200`, the invoice; missing invoice: `404`. |
| 2 | `PUT http://localhost:5003/api/billing/invoices/15/cancel` | Path value is appointment ID; no body | `200`, invoice status becomes `CANCELLED`; errors: `404`, `409`. |

Billing calculation rules: consultation fee comes from Doctor Service; loyalty discount is 10% when completed visits meet `3 + (T mod 3)`; insurance covers the discounted fee times coverage percent, capped by `max_coverage`; booking fee is `20 + T` and is never insured; total is discounted fee minus insurance coverage plus booking fee. Use `Decimal` and round to two decimals.

Worked quote example from the assignment (`T=7`, threshold `4`):

```json
{"patient_id":3,"doctor_id":1,"consultation_fee":600.00,"loyalty_discount":60.00,"insurance_plan":"GOLD","insurance_covered":432.00,"booking_fee":27.00,"total":135.00}
```

## Phase 2 — Appointment, port 5001

| Method and URL | Request | Expected |
|---|---|---|
| `POST http://localhost:5001/api/appointments/book` | `{"patient_id":3,"doctor_id":1,"slot_id":2,"reason":"Checkup"}` | `201`, booking response shown below. Errors: `400`, `404`, `409 SLOT_NOT_AVAILABLE`, `503`. |
| `GET http://localhost:5001/api/appointments/15` | None | `200`, one appointment; missing appointment: `404`. |
| `GET http://localhost:5001/api/appointments?patient_id=3` | Required `patient_id` query | `200`, that patient's appointments, newest first. Missing `patient_id`: `400`. |
| `PUT http://localhost:5001/api/appointments/15/cancel` | No body | `200`, updated appointment. Missing: `404`; non-`CONFIRMED` state: `409 INVALID_STATUS`. |
| `PUT http://localhost:5001/api/appointments/15/complete` | No body | `200`. Missing: `404`; non-`CONFIRMED` state: `409 INVALID_STATUS`. |
| `GET http://localhost:5001/api/appointments?doctor_id=1&date=2026-12-27` | Required positive `doctor_id`; optional ISO `date` | With `date`, `200` returns appointments for that date. Without `date` (or with an empty date), `200` returns the doctor's confirmed appointments from now onward, sorted by slot date and time. Each result includes `slot` (`slot_id`, `slot_date`, `start_time`) and `patient_name`. Invalid `doctor_id` or date: `400`; Doctor or Patient dependency unavailable: JSON `503 SERVICE_UNAVAILABLE`. |
| `PUT http://localhost:5001/api/appointments/15/reschedule` | Phase 3 F2: `{"new_slot_id":4}` | Reschedules a `CONFIRMED` appointment with the same doctor; reserve new slot first, release old slot, update appointment, send `RESCHEDULED`. Invoice stays unchanged. The assignment does not specify exact status or response JSON. |

Patient web history is at `/medibook/my-appointments` after sign-in. The doctor dashboard is `/medibook/doctor-dashboard?doctor_id=1`; leave the date field blank to see upcoming confirmed visits, or select a date to filter. The dashboard can mark confirmed visits completed. To exercise a dependency outage, stop the required downstream service, call the applicable endpoint, and confirm a JSON `503 SERVICE_UNAVAILABLE`; restart the dependency before continuing the flow.

Booking response example from the assignment:

```json
{
  "appointment_id": 15,
  "status": "CONFIRMED",
  "doctor": {"doctor_id": 1, "name": "Dr. Mona Khaled", "room": "A-101"},
  "slot": {"slot_id": 2, "slot_date": "2026-12-27", "start_time": "10:30"},
  "invoice": {"total": 135.00, "insurance_covered": 432.00, "booking_fee": 27.00},
  "notification": "SENT"
}
```

Booking flow must validate positive IDs and all four fields, verify patient, verify slot and that it belongs to the requested doctor, reserve atomically, create the appointment, create the invoice, then send a confirmation notification. If invoice creation fails, compensate by releasing the slot and cancelling the appointment, then return `503`. If notification fails, booking still succeeds and returns `"notification":"FAILED"`.

## Phase 2 — Notification, port 5005

| Method and URL | Request | Expected |
|---|---|---|
| `POST http://localhost:5005/api/notifications/send` | `{"appointment_id":15,"type":"CONFIRMED"}`; supported types: `CONFIRMED`, `CANCELLED`, `COMPLETED`, and Phase 3 `RESCHEDULED` | `201`, `{"logged":2}`. Errors: `400`, `404`, `503`. Sends simulated EMAIL and SMS and inserts two log rows. |
| `GET http://localhost:5005/api/notifications?patient_id=3` | Required `patient_id` query | `200`, patient's logged messages newest first. Missing/invalid query: `400`. Exact row JSON is not specified; use `notification_log` fields. |

For `CONFIRMED`, the Notification Service calls Appointment, Patient, and Doctor & Schedule; for that type only, it also calls Billing for the invoice total. It prints an EMAIL and an SMS to the console. The assignment's sample uses clinic name `MediBook-7` because its example team number is 7.

## Running and recording verification

The combined collection contains runnable success and error cases; its presence is not evidence that the requests have been run. Use Postman's Collection Runner with MySQL and all five services running for the normal flow, then save or export the run results with the submission evidence. Run the skipped fault-injection requests separately because they require stopping a dependency.
