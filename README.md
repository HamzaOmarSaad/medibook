# MediBook

Clinic appointment system SOA skeleton. Set the team's number once in the root `team.properties` file. All five Flask services and the JSP webapp read that shared value. Rebuild the webapp WAR after changing it.

## Team ownership

| Role | Name | ID | Owns |
|---|---|---|---|
| Doctor + DB | TBD | TBD | Doctor/schedule service and doctor/slot tables |
| Patient | TBD | TBD | Patient service and patient table |
| Billing | TBD | TBD | Billing service, plans, invoices |
| Appointment | TBD | TBD | Appointment service and appointments table |
| Notification | TBD | TBD | Notification service and notification log |
| JSP | TBD | TBD | Jakarta JSP/Servlet webapp |

## Database

With MySQL 8.0 running, execute `powershell -ExecutionPolicy Bypass -File .\database\setup-local-mysql.ps1`. The script prompts for the local MySQL root password, creates the schema and sample data, generates a password for `clinic_user`, and stores it in the ignored `.env` file. Flask services load that local password automatically. Do not commit `.env`.

## Services

From each `services/<service>` directory, create a virtual environment, activate it, install dependencies, and run the service:

```sh
python -m venv .venv
. .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ports: Appointment 5001, Doctor 5002, Billing 5003, Patient 5004, Notification 5005.

### Doctor & Schedule API (port 5002)

The Doctor service owns the `doctors` and `slots` tables. Start it from `services/doctor`; the local `.env` file supplies the database password:

```powershell
.\.venv\Scripts\python.exe app.py
```

| Method | Local URL | Result |
|---|---|---|
| GET | `http://localhost:5002/health` | Service health JSON |
| GET | `http://localhost:5002/api/doctors?specialty=ENT` | Doctor list; specialty filter is optional |
| GET | `http://localhost:5002/api/doctors/{doctor_id}` | One doctor; `404 NOT_FOUND` if missing |
| GET | `http://localhost:5002/api/doctors/{doctor_id}/slots?date=2026-12-27` | Available slots, sorted by date and time; date is optional |
| GET | `http://localhost:5002/api/slots/{slot_id}` | One slot with status |
| PUT | `http://localhost:5002/api/slots/{slot_id}/reserve` | Books an available slot; `409 SLOT_NOT_AVAILABLE` if already booked |
| PUT | `http://localhost:5002/api/slots/{slot_id}/release` | Makes a booked slot available; `409 INVALID_STATUS` if it is not booked |

To test the service in Postman, import `postman/doctor-schedule-local-ready.postman_collection.json` and run the **Doctor and Schedule** folder in order. The collection uses `http://localhost:5002` directly and needs no Postman environment. Its reservation sequence ends by returning slot 1 to `AVAILABLE`. The assignment-wide endpoint URLs, request bodies, status codes, and expected response shapes are in `postman/assignment-api-test-guide.md`.

## Webapp

Build the Maven WAR with Java 17 (`mvn package`) and deploy `webapp/target/medibook.war` to Tomcat 10.x. Service URLs are in `webapp/src/main/resources/config.properties`; the team number comes from the root `team.properties` file.

The Doctor & Schedule Phase 1 endpoints are implemented. Patient endpoints, Billing plan lookup, JSP request flows, and later appointment and notification integrations are still pending.
