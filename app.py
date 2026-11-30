from datetime import date

import mysql.connector
import streamlit as st

from database import query

st.title("Vehicle Maintenance Tracker")
st.write("Keep track of vehicles, completed services, and upcoming maintenance.")


def options(rows, id_field, label):
    return {row[id_field]: label(row) for row in rows}


def choose(label, choices, key=None):
    return st.selectbox(label, list(choices), format_func=lambda item: choices[item], key=key)


def save(sql, values):
    try:
        query(sql, values, change=True)
        st.success("Saved successfully.")
    except mysql.connector.IntegrityError:
        st.error("Could not save. Check for a duplicate email or VIN, or a missing related record.")
    except mysql.connector.Error as error:
        st.error(f"Database error: {error}")


try:
    users = query("SELECT UserID, FirstName, LastName, Email FROM `User` ORDER BY LastName, FirstName")
    vehicles = query("SELECT VehicleID, UserID, Make, Model, `Year`, VIN, CurrentMileage FROM Vehicle ORDER BY VehicleID")
    services = query("SELECT ServiceTypeID, ServiceName FROM ServiceType ORDER BY ServiceName")
    locations = query("SELECT LocationID, LocationName FROM ServiceLocation ORDER BY LocationName")
except (mysql.connector.Error, ValueError) as error:
    st.error(f"Could not connect to the database: {error}")
    st.info("Check your .env settings, start MySQL, and run schema.sql. See README.md for setup.")
    st.stop()

user_choices = options(users, "UserID", lambda r: f"{r['FirstName']} {r['LastName']} ({r['Email']})")
vehicle_choices = options(vehicles, "VehicleID", lambda r: f"#{r['VehicleID']} - {r['Year']} {r['Make']} {r['Model']}")
service_choices = options(services, "ServiceTypeID", lambda r: r['ServiceName'])
location_choices = options(locations, "LocationID", lambda r: r['LocationName'])

page = st.sidebar.radio("Menu", ["Users and vehicles", "Service types and locations", "Maintenance history", "Upcoming maintenance"])

if page == "Users and vehicles":
    st.header("Users")
    with st.form("user", clear_on_submit=True):
        first = st.text_input("First name")
        last = st.text_input("Last name")
        email = st.text_input("Email")
        if st.form_submit_button("Add user"):
            if first.strip() and last.strip() and email.strip():
                save("INSERT INTO `User` (FirstName, LastName, Email) VALUES (%s, %s, %s)", (first.strip(), last.strip(), email.strip()))
            else:
                st.warning("Enter a first name, last name, and email.")
    st.header("Vehicles")
    if not users:
        st.info("Add a user before registering a vehicle.")
    else:
        with st.form("vehicle", clear_on_submit=True):
            owner = choose("Owner", user_choices)
            make = st.text_input("Make")
            model = st.text_input("Model")
            year = st.number_input("Year", min_value=1886, max_value=2100, value=date.today().year, step=1)
            vin = st.text_input("VIN (optional, up to 17 characters)", max_chars=17)
            mileage = st.number_input("Current mileage", min_value=0, max_value=2000000000, step=1)
            if st.form_submit_button("Add vehicle"):
                if make.strip() and model.strip():
                    save("INSERT INTO Vehicle (UserID, Make, Model, `Year`, VIN, CurrentMileage) VALUES (%s, %s, %s, %s, %s, %s)", (owner, make.strip(), model.strip(), int(year), vin.strip() or None, int(mileage)))
                else:
                    st.warning("Enter a make and model.")
    if vehicles:
        st.write("Registered vehicles")
        st.dataframe(vehicles, hide_index=True)
        selected = choose("Vehicle to update", vehicle_choices, key="update_vehicle")
        current = next(v for v in vehicles if v['VehicleID'] == selected)
        with st.form("mileage"):
            new_mileage = st.number_input("Update current mileage", min_value=0, max_value=2000000000, value=current['CurrentMileage'], step=1)
            if st.form_submit_button("Save mileage"):
                save("UPDATE Vehicle SET CurrentMileage = %s WHERE VehicleID = %s", (int(new_mileage), selected))

elif page == "Service types and locations":
    st.header("Service types")
    with st.form("service", clear_on_submit=True):
        name = st.text_input("Service name (for example, oil change)")
        description = st.text_input("Description (optional)")
        if st.form_submit_button("Add service type"):
            if name.strip():
                save("INSERT INTO ServiceType (ServiceName, Description) VALUES (%s, %s)", (name.strip(), description.strip() or None))
            else:
                st.warning("Enter a service name.")
    if services:
        st.dataframe(services, hide_index=True)
    st.header("Service locations")
    with st.form("location", clear_on_submit=True):
        name = st.text_input("Location name")
        address = st.text_input("Address (optional)")
        phone = st.text_input("Phone number (optional)")
        if st.form_submit_button("Add location"):
            if name.strip():
                save("INSERT INTO ServiceLocation (LocationName, Address, PhoneNumber) VALUES (%s, %s, %s)", (name.strip(), address.strip() or None, phone.strip() or None))
            else:
                st.warning("Enter a location name.")
    if locations:
        st.dataframe(locations, hide_index=True)

elif page == "Maintenance history":
    st.header("Maintenance history")
    if not vehicles:
        st.info("Register a vehicle first.")
    else:
        vehicle = choose("Vehicle", vehicle_choices)
        records = query("""SELECT r.RecordID, s.ServiceName, r.ServiceDate, r.Mileage, r.Cost,
                           l.LocationName, r.Notes FROM MaintenanceRecord r
                           JOIN ServiceType s ON r.ServiceTypeID = s.ServiceTypeID
                           JOIN ServiceLocation l ON r.LocationID = l.LocationID
                           WHERE r.VehicleID = %s ORDER BY r.ServiceDate DESC, r.RecordID DESC""", (vehicle,))
        total = query("SELECT COALESCE(SUM(Cost), 0) AS Total FROM MaintenanceRecord WHERE VehicleID = %s", (vehicle,))[0]['Total']
        st.write(f"Total spent: ${total:.2f}")
        if records:
            st.dataframe(records, hide_index=True)
        else:
            st.info("No maintenance records for this vehicle yet.")
        st.subheader("Add a completed service")
        if not services or not locations:
            st.info("Add a service type and location first.")
        else:
            with st.form("record", clear_on_submit=True):
                service = choose("Service type", service_choices)
                location = choose("Location", location_choices)
                service_date = st.date_input("Service date", value=date.today())
                mileage = st.number_input("Mileage at service", min_value=0, max_value=2000000000, step=1)
                cost = st.number_input("Cost ($)", min_value=0.0, max_value=99999999.99, step=0.01, format="%.2f")
                notes = st.text_area("Notes (optional)")
                if st.form_submit_button("Add maintenance record"):
                    save("INSERT INTO MaintenanceRecord (VehicleID, ServiceTypeID, LocationID, ServiceDate, Mileage, Cost, Notes) VALUES (%s, %s, %s, %s, %s, %s, %s)", (vehicle, service, location, service_date, int(mileage), str(cost), notes.strip() or None))

else:
    st.header("Upcoming maintenance")
    if not vehicles:
        st.info("Register a vehicle first.")
    else:
        vehicle = choose("Vehicle", vehicle_choices)
        current = next(v for v in vehicles if v['VehicleID'] == vehicle)
        st.write(f"Current mileage: {current['CurrentMileage']:,}")
        schedules = query("""SELECT m.ScheduleID, s.ServiceName, m.DueDate, m.DueMileage, m.Status
                             FROM MaintenanceSchedule m JOIN ServiceType s ON m.ServiceTypeID = s.ServiceTypeID
                             WHERE m.VehicleID = %s ORDER BY m.Status, m.DueDate, m.ScheduleID""", (vehicle,))
        for schedule in schedules:
            if schedule['Status'] == 'Pending':
                due_date = schedule['DueDate']
                due_miles = schedule['DueMileage']
                schedule['Due'] = 'Due now' if ((due_date is not None and due_date <= date.today()) or (due_miles is not None and due_miles <= current['CurrentMileage'])) else 'Upcoming'
            else:
                schedule['Due'] = 'Completed'
        if schedules:
            st.dataframe(schedules, hide_index=True)
            pending = options([s for s in schedules if s['Status'] == 'Pending'], "ScheduleID", lambda s: f"#{s['ScheduleID']} - {s['ServiceName']} (date: {s['DueDate'] or 'none'}, mileage: {s['DueMileage'] if s['DueMileage'] is not None else 'none'})")
            if pending:
                selected = choose("Schedule to complete", pending)
                if st.button("Mark completed"):
                    save("UPDATE MaintenanceSchedule SET Status = %s WHERE ScheduleID = %s AND VehicleID = %s", ('Completed', selected, vehicle))
        else:
            st.info("No scheduled services for this vehicle yet.")
        st.subheader("Schedule a service")
        if not services:
            st.info("Add a service type first.")
        else:
            with st.form("schedule", clear_on_submit=True):
                service = choose("Service type", service_choices)
                has_date = st.checkbox("Set a due date")
                due_date = st.date_input("Due date", value=date.today())
                has_mileage = st.checkbox("Set a due mileage")
                due_mileage = st.number_input("Due mileage", min_value=0, max_value=2000000000, step=1)
                if st.form_submit_button("Add schedule"):
                    if not has_date and not has_mileage:
                        st.warning("Choose a due date, due mileage, or both.")
                    else:
                        save("INSERT INTO MaintenanceSchedule (VehicleID, ServiceTypeID, DueDate, DueMileage, Status) VALUES (%s, %s, %s, %s, %s)", (vehicle, service, due_date if has_date else None, int(due_mileage) if has_mileage else None, 'Pending'))
