# Vehicle Maintenance Tracker

A simple local Python and MySQL project for recording vehicle maintenance. It uses Streamlit for the interface and `mysql-connector-python` to connect to MySQL.

## Requirements

- Python
- A running local MySQL Server
- MySQL Workbench

## Setup

1. Open MySQL Workbench and connect to your local server. Open and run `schema.sql`. The MySQL account used for setup needs permission to create the database and tables. The application account needs permission to read and change rows in `VehicleMaintenanceTracker`.
2. *Optional:* run `sample_data.sql` **once** to add a sample user, vehicle, service types, location, record, and schedule.
3. In a terminal opened in this project folder, create an environment and install the packages:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and edit it to match your local MySQL account and port:

   ```powershell
   Copy-Item .env.example .env
   ```

   Set `DB_PASSWORD` to your MySQL password (leave it empty if your local account has none). Keep `.env` private; it is excluded from Git.
5. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

   Open the local URL displayed in the terminal. Stop the app with Ctrl+C.

## Using the app

- Add a user and register a vehicle. Update the vehicle's current mileage as it changes.
- Add service types and service locations, then record completed work under Maintenance history. Select a vehicle to see its history and total cost.
- Add an upcoming service with a due date, due mileage, or both. A pending schedule shows **Due now** when either its date has arrived or the vehicle's current mileage has reached its due mileage. Otherwise it shows **Upcoming**. Mark it completed when finished; add a maintenance record separately to keep the service details and cost.
- Entries added in a form are available in the selections after Streamlit refreshes; select another menu item or reload the page if needed.

The six tables use primary and foreign keys. The application uses parameterized SQL, joins, an aggregate total, and commits or rolls back changes.

If the app cannot connect, check that MySQL is running, the database and tables were created, and the host, port, username, password, and database name in `.env` are correct. If an import is missing, activate the environment and install `requirements.txt` again.
