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

## Webapp

Build the Maven WAR with Java 17 (`mvn package`) and deploy `webapp/target/medibook.war` to Tomcat 10.x. Service URLs are in `webapp/src/main/resources/config.properties`; the team number comes from the root `team.properties` file.

The Doctor & Schedule Phase 1 endpoints are implemented. Patient endpoints, Billing plan lookup, JSP request flows, and later appointment and notification integrations are still pending.
