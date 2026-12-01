# MediBook-1

## Run Billing locally

On a fresh MySQL database, run the shared schema and seed scripts from the repository root using a MySQL administrator account.

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p clinic_system < database/sample_data.sql
```

Install the service dependencies in your Python environment and start Billing. Enter the local `clinic_user` password when prompted.

```bash
python3 -m pip install -r 'Services/Billing Service/requirements.txt'
read -rsp 'MySQL password for clinic_user: ' DB_PASSWORD
export DB_PASSWORD
python3 -B 'Services/Billing Service/app.py'
```

Billing listens on port 5003. The default database connection is `clinic_user@127.0.0.1:3306/clinic_system`. Set `DB_USER`, `DB_HOST`, `DB_PORT`, or `DB_NAME` to override those settings.

```bash
curl -i http://localhost:5003/health
curl -i http://localhost:5003/api/billing/plans
curl -i http://localhost:5003/api/billing/plans/GOLD
curl -i http://localhost:5003/api/billing/plans/UNKNOWN
```

The seed data provides `BASIC`, `GOLD`, and `STAFF`. Looking up an unknown plan returns HTTP 404 with `error.code` set to `NOT_FOUND`.
