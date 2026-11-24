# MediBook-0

Clinic appointment system SOA skeleton. Change `TEAM_NUMBER = 0` in each service config and `TEAM_NUMBER=0` in the webapp config when the assigned team number is known.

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

Run `mysql -u root -p < database/schema.sql`, then `mysql -u root -p < database/sample_data.sql`.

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

Build the Maven WAR with Java 17 (`mvn package`) and deploy `webapp/target/medibook.war` to Tomcat 10.x. Update `webapp/src/main/resources/config.properties` for team number and service URLs.

All business endpoints are Phase 1 stubs and return the documented JSON TODO error until implemented.
