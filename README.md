# MediBook-1

# GitHub

GitHub Link : https://github.com/Ibrahim-Mohamed12/MediBook-1

# Team Members

1) Ezzeldin Omar   20230233  Pateint Service + Database + db.py Helper file + PostMan Collection
2) Ibrahim Mohamed 20230003  Doctor & Schedule Service + Database + db.py Helper file + PostMan Collection
3) Ziad Sabry      20230155  JSP Pages
4) Ahmed Hussein   20230016  Appointment & Notifications Service
5) Mohamed Walid   20230585  Billing Service

## Run the Backend Services (`Services/`)

The backend is five Flask microservices that share one MySQL 8 database (`clinic_system`).

| Service | Folder | Port |
|---|---|---|
| Appointment | `Services/Appointment Service` | 5001 |
| Doctor & Schedule | `Services/Doctor & Schedule Service` | 5002 |
| Billing | `Services/Billing Service` | 5003 |
| Patient | `Services/Patient Service` | 5004 |
| Notification | `Services/Notification Service` | 5005 |

### 1. Prerequisites

- Python 3.10+ and `pip`
- MySQL 8 running on `127.0.0.1:3306`

### 2. Set up the database

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p clinic_system < database/sample_data.sql
```

Then create the user the services connect with:

```sql
CREATE USER 'clinic_user'@'localhost' IDENTIFIED BY 'User2005';
GRANT ALL PRIVILEGES ON clinic_system.* TO 'clinic_user'@'localhost';
FLUSH PRIVILEGES;
```

To use other credentials, set the environment variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` and `DB_NAME` before starting a service.

### 3. Install dependencies and start each service

Open one terminal per service. From the repository root:

```bash
cd "Services/Doctor & Schedule Service"
pip install -r requirements.txt
python app.py
```

Repeat the same three steps for `Billing Service`, `Patient Service`, `Appointment Service` and `Notification Service`.

Start order: Doctor & Schedule, Billing, Patient, Appointment, then Notification. Appointment, Patient and Notification call the other services over HTTP (defaults are `http://127.0.0.1:<port>`; override with `BILLING_SERVICE_URL`, `NOTIFICATION_SERVICE_URL`, `PATIENT_SERVICE_URL`, `DOCTOR_SERVICE_URL`, `APPOINTMENT_SERVICE_URL`).

### 4. Check that they are running

Each service prints `Running on http://127.0.0.1:<port>` in its terminal when it starts. Once all five are up, start the JSP frontend (see below).

### Phase 2 Billing

For a Billing demo, start MySQL plus Doctor & Schedule, Patient, and Billing.
Import [the Billing collection](Postman/Phase%202%20Billing.postman_collection.json)
and set `patient_id` to a registered test patient. Run the quote and invoice
requests in order. Use a fresh `appointment_id` when repeating the sequence.

| Request | What it does |
|---|---|
| `POST /api/billing/quote` | Takes `patient_id` and `doctor_id`, then returns the price breakdown without saving an invoice. |
| `POST /api/billing/invoices` | Also takes `appointment_id`, calculates the price, and saves one invoice for the appointment. |
| `GET /api/billing/invoices/{appointment_id}` | Returns the saved invoice by appointment ID. |
| `PUT /api/billing/invoices/{appointment_id}/cancel` | Changes an issued invoice to cancelled. |

Billing reads the consultation fee from Doctor & Schedule and the plan and
visit count from Patient. Team 1 applies a 10% discount from the fourth
completed visit, then applies insurance to the reduced fee up to the plan's
cap. Billing adds the 21 EGP booking fee last. All amounts are calculated with
`Decimal` and rounded to cents before being returned as JSON numbers.

For example, a GOLD patient with four completed visits and a 600 EGP
consultation gets a 60 EGP discount. Insurance covers 80% of the remaining
540 EGP, which is 432 EGP. The patient pays 540 − 432 + 21 = **129 EGP**.

The invoice stores those amounts so its price stays the same if the doctor's
fee or the patient's visit count changes later. The database's unique
`appointment_id` prevents double billing. Invalid inputs return 400, missing
records return 404, duplicate invoices or invalid status changes return 409,
and unavailable dependencies return 503.

## Run the JSP Frontend (`webapp/`)

The frontend is a Java JSP / Jakarta Servlet web application (`webapp/`) packaged as a WAR file and deployed on **Apache Tomcat 10.x** (port `8080`).

### 1. Prerequisites (JDK 17+ & `JAVA_HOME`)

Install **Java JDK 17 or newer** (e.g., from https://adoptium.net/ or https://www.oracle.com/java/technologies/downloads/) and make sure `JAVA_HOME` points to your JDK folder:

```powershell
# Windows (PowerShell) — verify Java and set JAVA_HOME permanently
java -version
setx JAVA_HOME "C:\Program Files\Java\jdk-21"   # replace with your actual JDK path
```

```bash
# macOS / Linux
java -version
export JAVA_HOME=$(/usr/libexec/java_home)       # macOS
```

### 2. Install Apache Maven (build tool for the WAR)

- **Windows (PowerShell):**
  ```powershell
  winget install Apache.Maven
  ```
  *(Or download the binary zip from https://maven.apache.org/download.cgi, extract it, and add its `bin` folder to your system `PATH`.)*
- **macOS:**
  ```bash
  brew install maven
  ```
- **Ubuntu / Debian:**
  ```bash
  sudo apt update && sudo apt install -y maven
  ```

Open a new terminal and verify:
```bash
mvn -version
```

### 3. Build the WAR File

From the repository root, build `medibook.war`:

```bash
mvn -f webapp/pom.xml clean package
```

This generates `webapp/target/medibook.war`.

### 4. Install Apache Tomcat 10.x

> **Note:** Use **Apache Tomcat 10.1.x** (not Tomcat 8/9, such as the one bundled with XAMPP), because this project uses Jakarta Servlets (`jakarta.servlet.*`).

1. Download **Tomcat 10.1.x** (`64-bit Windows zip` or `tar.gz`) from https://tomcat.apache.org/download-10.cgi.
2. Extract it to a folder such as `C:\apache-tomcat-10.1` (Windows) or `~/apache-tomcat-10.1` (macOS/Linux).

### 5. Deploy and Run the Frontend Server

Make sure the backend Flask services (`Doctor & Schedule` on `:5002`, `Billing` on `:5003`, `Patient` on `:5004`) are running first, then deploy the WAR and start Tomcat:

**Windows (PowerShell):**
```powershell
Copy-Item "webapp\target\medibook.war" "C:\apache-tomcat-10.1\webapps\" -Force
C:\apache-tomcat-10.1\bin\startup.bat
```

**macOS / Linux:**
```bash
cp webapp/target/medibook.war ~/apache-tomcat-10.1/webapps/
~/apache-tomcat-10.1/bin/startup.sh
```

Open **http://localhost:8080/medibook/** in your browser.

To stop Tomcat when finished:
```powershell
# Windows
C:\apache-tomcat-10.1\bin\shutdown.bat

# macOS / Linux
~/apache-tomcat-10.1/bin/shutdown.sh
```

