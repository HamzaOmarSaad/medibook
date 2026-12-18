# MediBook

Clinic appointment system (IS434 Service-Oriented Architecture). Set the team's number once in [team.properties](team.properties) at the repository root. All five Flask services and the JSP webapp read that shared value. Rebuild the webapp WAR after changing it.

## Team ownership

| Role         | Name           | ID       | Owns                                           |
| ------------ | -------------- | -------- | ---------------------------------------------- |
| Doctor + DB  | Amr Khaled     | 20230271 | Doctor/schedule service and doctor/slot tables |
| Patient      | Hamza Omar     | 20230127 | Patient service and patient table              |
| Billing      | Mazen ElShazly | 20230579 | Billing service, plans, invoices               |
| Appointment  | Ziyad ElHawary | 20230564 | Appointment service and appointments table     |
| Notification | Hassan Momen   | 20231047 | Notification service and notification log      |
| JSP          | Yassin Ibrahim | 20230463 | Jakarta JSP/Servlet webapp                     |

---

## Prerequisites

1. **MySQL 8.0** (running as Windows service `MySQL80` on port `3306`)
2. **Python 3.8+**
3. **Java 17+** (JDK 17, 21, or 23)
4. **Apache Maven** (or IntelliJ IDEA's built-in Maven)
5. **Apache Tomcat 10.x** _(Tomcat 8/9 will **not** work — this project uses Jakarta EE 10 / `jakarta.servlet`)_

## 1. Database Setup (One-Time)

Make sure **MySQL80** is running, then run from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\database\setup-local-mysql.ps1
```

Enter your MySQL `root` password when prompted. This creates `clinic_system` (5 doctors, 20 slots, 3 insurance plans), creates `clinic_user`, and writes each service's ignored `.env` file.

### Safeguards / Troubleshooting (Database)

- **If `MySQL80` is stopped:** Open **Services** (`Win + R` → `services.msc`), find `MySQL80`, and click **Start** (or run `Start-Service MySQL80` in an Administrator PowerShell).
- **If the script says `A service .env file already contains settings`:** The database was already set up earlier. If you want a fresh reset:
  ```powershell
  "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p -e "DROP DATABASE IF EXISTS clinic_system; DROP USER IF EXISTS 'clinic_user'@'localhost';"
  Remove-Item services\*\.env -Force -ErrorAction SilentlyContinue
  powershell -ExecutionPolicy Bypass -File .\database\setup-local-mysql.ps1
  ```
- **If MySQL runs on a non-default port (e.g. `3307`):** Add `CLINIC_DB_PORT=3307` to each `services/<service>/.env`.

---

## 2. Python Flask Microservices

Each service runs on its own port:

- Appointment: `5001`
- Doctor & Schedule: `5002`
- Billing: `5003`
- Patient: `5004`
- Notification: `5005`

### First-Time Virtual Environment Setup (per service)

Run this once inside each service folder (`appointment`, `doctor`, `billing`, `patient`, `notification`):

```powershell
cd services\doctor
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

### Start All Services at Once

From the repository root, run:

```cmd
start-services.bat
```

This opens 5 labeled windows (one per service). `services/team_config.py` automatically loads each service's `.env` on startup.

### Start one service manually

From the repository root, create its environment once, install its requirements, then start it (repeat for each service):

```sh
cd services/patient
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Use the matching folder for `appointment`, `doctor`, `billing`, or `notification`. On Windows, activate with `.venv\\Scripts\\activate` and use `python` instead of `python3` if needed.

### Safeguards / Troubleshooting (Flask Services)

- **If a window closes immediately after running `start-services.bat`:** That service's `.venv` hasn't been created or `requirements.txt` wasn't installed yet. Run the virtual environment setup above for that service.
- **If you see `503 Database unavailable`:** Confirm `MySQL80` is running and that `services/<service>/.env` exists, then restart the service window.

---

| Method | Local URL                                                             | Result                                                                  |
| ------ | --------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| GET    | `http://localhost:5002/health`                                        | Service health JSON                                                     |
| GET    | `http://localhost:5002/api/doctors?specialty=ENT`                     | Doctor list; specialty filter is optional                               |
| GET    | `http://localhost:5002/api/doctors/{doctor_id}`                       | One doctor; `404 NOT_FOUND` if missing                                  |
| GET    | `http://localhost:5002/api/doctors/{doctor_id}/slots?date=2026-12-27` | Available slots, sorted by date and time; date is optional              |
| GET    | `http://localhost:5002/api/slots/{slot_id}`                           | One slot with status                                                    |
| PUT    | `http://localhost:5002/api/slots/{slot_id}/reserve`                   | Books an available slot; `409 SLOT_NOT_AVAILABLE` if already booked     |
| PUT    | `http://localhost:5002/api/slots/{slot_id}/release`                   | Makes a booked slot available; `409 INVALID_STATUS` if it is not booked |

## 3. Build & Run the JSP Webapp (Tomcat 10.x)

### Build the WAR

From the repository root:

```powershell
mvn -f webapp/pom.xml clean package
```

This outputs `webapp/target/medibook.war`.

### Deploy & Start Tomcat 10.x

1. Copy `webapp\target\medibook.war` into `<TOMCAT_10_HOME>\webapps\`. (`<TOMCAT_10_HOME>` is the directory of tomcat 10.x. e.g., D:\tools\apache-tomcat-10.1.62\)
2. Start Tomcat:
   ```cmd
   "<TOMCAT_10_HOME>\bin\startup.bat"
   ```
3. Open `http://localhost:8080/medibook/` in your browser.

### Safeguards / Troubleshooting (Java, Maven & Tomcat)

- **If `mvn` is not recognized:**
  - **Option A (Install Maven):** Run `winget install Apache.Maven` (or extract the Maven binary zip from https://maven.apache.org/download.cgi and add its `bin` folder to your User `Path`), then reopen your terminal.
  - **Option B (No Maven install needed):** Open `webapp/pom.xml` in **IntelliJ IDEA** as a Maven project, open the **Maven** side panel → **Lifecycle** → double-click **package**.
- **If `java` is not recognized or `JAVA_HOME` is missing:**
  Set `JAVA_HOME` to your JDK folder (e.g. `C:\Users\<you>\.jdks\openjdk-23.0.1`) and add `%JAVA_HOME%\bin` to your User `Path`, then reopen your terminal.
- **If Tomcat says `The CATALINA_HOME environment variable is not defined correctly`:**
  Set `CATALINA_HOME` to your Tomcat 10 folder (and `JAVA_HOME` to your JDK):
  ```powershell
  [Environment]::SetEnvironmentVariable("CATALINA_HOME", "C:\path\to\apache-tomcat-10.1.x", "User")
  [Environment]::SetEnvironmentVariable("JAVA_HOME", "C:\path\to\jdk", "User")
  ```
  Then open a new terminal and run `startup.bat` again.
- **If you get `404` or `jakarta.servlet` errors in Tomcat:** Make sure you are using **Tomcat 10.x**, not Tomcat 8.x or 9.x.
- **If you get `503` on registration with an insurance plan:** Make sure the **Billing** service (`:5003`) is running alongside **Patient** (`:5004`).

## 4. Postman Collections

Import `postman/medibook-T2.postman_collection.json` for the combined Team 2 API verification. It covers the service health checks, registration and booking flow, cancellation, completion, patient history, doctor date filtering, and the no-date upcoming list. See `postman/assignment-api-test-guide.md` for run order, expected outcomes, and manual outage checks. `postman/doctor-schedule-local-ready.postman_collection.json` remains available for direct Doctor & Schedule testing.

## Phase 3 endpoints and end-to-end flow

- Patient history: `GET http://localhost:5004/api/patients/{patient_id}/appointments` returns `{ "patient": {...}, "appointments": [...] }` and requires Appointment Service.
- Patient web history and cancellation: sign in, then open `/medibook/my-appointments`. Confirmed visits can be cancelled; errors are shown on the shared error page.
- Doctor appointment list: `GET http://localhost:5001/api/appointments?doctor_id=1&date=YYYY-MM-DD` joins schedule details and patient names for one date. Omit `date` to get the doctor's confirmed appointments from now onward, in schedule order. The web dashboard is `/medibook/doctor-dashboard?doctor_id=1`; its date filter is optional, and confirmed visits can be marked completed.

For the full flow, start MySQL, all five Flask services, and Tomcat; register/sign in a patient, book an available slot, review history, cancel it, verify the slot is available in Doctor & Schedule, book that slot again, and complete the new appointment from the doctor dashboard. The combined Postman collection covers the API flow; see the test guide for expected errors. Every service dependency call uses a three-second timeout and returns JSON `503 SERVICE_UNAVAILABLE` when the dependency cannot be reached.
