# MediBook-1

# GitHub

GitHub Link : https://github.com/Ibrahim-Mohamed12/MediBook-1

# Team Members

1) Ezzeldin Omar   20230233  Pateint Service + Database + db.py Helper file
2) Ibrahim Mohamed 20230003  Doctor & Schedule Service + Database + db.py Helper file
3) Ziad Sabry      20230155  JSP Pages
4) Ahmed Hussein   20230016  Appointment & Notifications Service
5) Mohamed Walid   20230585  Billing Service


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

