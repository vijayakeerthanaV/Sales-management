# Sales Intelligence Hub – Beginner Project

## 1. Software required
- Python 3.10 or newer
- MySQL Server and MySQL Workbench
- VS Code (recommended)

## 2. Create the database
1. Open MySQL Workbench and connect to your local MySQL server.
2. Open `schema.sql`.
3. Run the complete script. It creates the `sales_management` database, four tables, a generated column and payment triggers.
4. Open `sample_data.sql` and run it to insert sample branches, sales and payments.
5. Open `queries.sql` to view the 20 SQL practice queries.

## 3. Configure the Python files
Open `app.py` and `create_admin.py`.
Replace `YOUR_MYSQL_PASSWORD` with your MySQL root password in both files.
If your MySQL username is not `root`, change that too.

## 4. Install Python packages
Open Command Prompt or the VS Code terminal in this project folder:

```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

Install packages:
```bash
pip install -r requirements.txt
```

## 5. Create login users
Run:
```bash
python create_admin.py
```
Create a Super Admin first. For a Super Admin, branch_id is not required.
Run the script again to create an Admin. Use branch_id 1, 2 or 3 for the sample branches.

Keep your own test usernames and passwords private. Do not submit real passwords in your report.

## 6. Run the dashboard
```bash
streamlit run app.py
```
The browser will open the Sales Intelligence Hub login page.

## 7. Test the project
1. Log in as Super Admin and confirm all branches are visible.
2. Add a new sale.
3. Add one or more payments to that sale.
4. Check the Sales Report. The received amount should update automatically.
5. Check pending_amount. MySQL calculates it using the generated column.
6. Log in as an Admin assigned to branch 1. Confirm only that branch's records are shown.
7. Run the SQL analytics options.

## 8. Important database logic
- `branches` has one-to-many relationships with `customer_sales` and `users`.
- `customer_sales` has a one-to-many relationship with `payment_splits`.
- `pending_amount` is a stored generated column: `gross_sales - received_amount`.
- Payment triggers recalculate `received_amount` after inserting, updating or deleting a payment.
- Passwords are stored as password hashes, not plain text.

## 9. Project modules
- `schema.sql`: database and table creation, generated column and triggers
- `sample_data.sql`: demo records
- `queries.sql`: 20 SQL queries from the assignment
- `create_admin.py`: creates a login user with a hashed password
- `app.py`: Streamlit login, dashboard, sales, payments and reports
- `requirements.txt`: required Python packages

## Notes
This is a beginner learning implementation. Test it with sample data before your assessment. For a production system, add stronger validation, audit logging, CSRF/session hardening, and more comprehensive permissions.
