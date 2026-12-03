import streamlit as st
import mysql.connector
import pandas as pd
from werkzeug.security import check_password_hash
from datetime import date

st.set_page_config(page_title="Sales Intelligence Hub", page_icon="📊", layout="wide")

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Swami@123",
    "database": "sales_management"
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def read_df(query, params=None):
    conn = get_connection()
    try:
        return pd.read_sql(query, conn, params=params)
    finally:
        conn.close()

def execute(query, params):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        cur.close()
    finally:
        conn.close()

def login(username, password):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user["password"], password):
            return user
        return None
    finally:
        conn.close()

if "user" not in st.session_state:
    st.session_state.user = None

st.title("📊 Sales Intelligence Hub")
st.caption("Branch-Based Sales Management System")

if st.session_state.user is None:
    st.subheader("Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
    if submitted:
        try:
            user = login(username, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid username or password.")
        except Exception as e:
            st.error(f"Database connection error: {e}")
    st.info("Create your first user by running: python create_admin.py")
    st.stop()

user = st.session_state.user
is_super = user["role"] == "Super Admin"

with st.sidebar:
    st.write(f"Logged in: **{user['username']}**")
    st.write(f"Role: **{user['role']}**")
    page = st.radio("Navigation", [
        "Overview", "Add Sale", "Add Payment", "Sales Report", "SQL Analytics"
    ])
    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()

def branch_filter():
    if is_super:
        return "", []
    return " WHERE cs.branch_id = %s", [user["branch_id"]]

if page == "Overview":
    where, params = branch_filter()
    sales = read_df(
        "SELECT COUNT(*) AS sales_count, COALESCE(SUM(cs.gross_sales),0) AS gross, "
        "COALESCE(SUM(cs.received_amount),0) AS received, "
        "COALESCE(SUM(cs.pending_amount),0) AS pending "
        "FROM customer_sales cs" + where, params
    )
    r = sales.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Number of Sales", int(r.sales_count))
    c2.metric("Gross Sales", f"₹{r.gross:,.2f}")
    c3.metric("Received", f"₹{r.received:,.2f}")
    c4.metric("Pending", f"₹{r.pending:,.2f}")

    st.subheader("Branch-wise Sales")
    branch_sql = """
        SELECT b.branch_name, SUM(cs.gross_sales) AS gross_sales,
               SUM(cs.received_amount) AS received,
               SUM(cs.pending_amount) AS pending
        FROM customer_sales cs JOIN branches b ON cs.branch_id=b.branch_id
    """
    if not is_super:
        branch_sql += " WHERE cs.branch_id=%s"
    branch_sql += " GROUP BY b.branch_id, b.branch_name ORDER BY gross_sales DESC"
    branch_df = read_df(branch_sql, None if is_super else [user["branch_id"]])
    st.dataframe(branch_df, use_container_width=True)
    if not branch_df.empty:
        st.bar_chart(branch_df.set_index("branch_name")["gross_sales"])

elif page == "Add Sale":
    st.subheader("Add New Sale")
    branches = read_df("SELECT branch_id, branch_name FROM branches ORDER BY branch_name")
    if branches.empty:
        st.warning("Add branches to the database first.")
    else:
        with st.form("sale_form"):
            if is_super:
                branch_options = dict(zip(branches.branch_name, branches.branch_id))
                selected_branch = st.selectbox("Branch", list(branch_options))
                branch_id = branch_options[selected_branch]
            else:
                branch_id = user["branch_id"]
                st.text_input("Assigned branch", value=str(branch_id), disabled=True)
            customer = st.text_input("Customer name")
            mobile = st.text_input("Mobile number")
            product = st.selectbox("Product", ["DS", "DA", "BA", "FSD"])
            sale_date = st.date_input("Sale date", value=date.today())
            gross = st.number_input("Gross sales amount", min_value=0.01, step=100.0)
            save = st.form_submit_button("Save Sale")
        if save:
            try:
                execute(
                    """INSERT INTO customer_sales
                       (branch_id, `date`, name, mobile_number, product_name, gross_sales)
                       VALUES (%s,%s,%s,%s,%s,%s)""",
                    (branch_id, sale_date, customer, mobile, product, gross)
                )
                st.success("Sale added successfully.")
            except Exception as e:
                st.error(f"Could not save sale: {e}")

elif page == "Add Payment":
    st.subheader("Record a Payment")
    sale_sql = "SELECT sale_id, name, pending_amount FROM customer_sales"
    sale_params = None
    if not is_super:
        sale_sql += " WHERE branch_id=%s"
        sale_params = [user["branch_id"]]
    sale_sql += " AND pending_amount > 0" if "WHERE" in sale_sql else " WHERE pending_amount > 0"
    available_sales = read_df(sale_sql, sale_params)
    if available_sales.empty:
        st.info("There are no pending sales.")
    else:
        options = {
            f"Sale #{row.sale_id} - {row.name} (Pending ₹{row.pending_amount:,.2f})": int(row.sale_id)
            for row in available_sales.itertuples()
        }
        with st.form("payment_form"):
            selected = st.selectbox("Select sale", list(options))
            amount = st.number_input("Amount paid", min_value=0.01, step=100.0)
            payment_date = st.date_input("Payment date", value=date.today())
            method = st.selectbox("Payment method", ["Cash", "UPI", "Card"])
            save_payment = st.form_submit_button("Save Payment")
        if save_payment:
            sale_id = options[selected]
            pending = float(available_sales.loc[available_sales.sale_id == sale_id, "pending_amount"].iloc[0])
            if amount > pending:
                st.error(f"Payment cannot exceed pending amount ₹{pending:,.2f}.")
            else:
                try:
                    execute(
                        """INSERT INTO payment_splits
                           (sale_id, payment_date, amount_paid, payment_method)
                           VALUES (%s,%s,%s,%s)""",
                        (sale_id, payment_date, amount, method)
                    )
                    st.success("Payment saved. MySQL trigger updated received and pending amounts.")
                except Exception as e:
                    st.error(f"Could not save payment: {e}")

elif page == "Sales Report":
    st.subheader("Sales Report")
    query = """
        SELECT cs.sale_id, cs.date, cs.name, cs.mobile_number, cs.product_name,
               b.branch_name, cs.gross_sales, cs.received_amount,
               cs.pending_amount, cs.status
        FROM customer_sales cs JOIN branches b ON cs.branch_id=b.branch_id
    """
    params = None
    if not is_super:
        query += " WHERE cs.branch_id=%s"
        params = [user["branch_id"]]
    query += " ORDER BY cs.date DESC"
    report = read_df(query, params)
    st.dataframe(report, use_container_width=True)
    if not report.empty:
        st.download_button("Download CSV", report.to_csv(index=False), "sales_report.csv", "text/csv")

elif page == "SQL Analytics":
    st.subheader("Predefined SQL Analytics")
    choices = {
        "Total gross sales": "SELECT SUM(gross_sales) AS total_gross_sales FROM customer_sales",
        "Total received amount": "SELECT SUM(received_amount) AS total_received FROM customer_sales",
        "Total pending amount": "SELECT SUM(pending_amount) AS total_pending FROM customer_sales",
        "Sales count by branch": """SELECT b.branch_name, COUNT(*) AS sales_count
            FROM customer_sales cs JOIN branches b ON cs.branch_id=b.branch_id
            GROUP BY b.branch_id,b.branch_name""",
        "Top 3 sales": "SELECT sale_id,name,gross_sales FROM customer_sales ORDER BY gross_sales DESC LIMIT 3",
        "Payment method collection": """SELECT payment_method,SUM(amount_paid) AS collection
            FROM payment_splits GROUP BY payment_method""",
        "Monthly sales": """SELECT YEAR(`date`) AS year, MONTH(`date`) AS month,
            SUM(gross_sales) AS monthly_sales FROM customer_sales
            GROUP BY YEAR(`date`),MONTH(`date`) ORDER BY year,month"""
    }
    selected_query = st.selectbox("Choose a query", list(choices))
    if st.button("Run SQL Query"):
        try:
            sql = choices[selected_query]
            params = None
            if not is_super:
                # Apply branch restriction to the selected report.
                if selected_query == "Sales count by branch":
                    sql = sql.replace("GROUP BY", "WHERE cs.branch_id=%s GROUP BY")
                    params = [user["branch_id"]]
                elif selected_query == "Payment method collection":
                    sql = """SELECT ps.payment_method,SUM(ps.amount_paid) AS collection
                        FROM payment_splits ps JOIN customer_sales cs ON ps.sale_id=cs.sale_id
                        WHERE cs.branch_id=%s GROUP BY ps.payment_method"""
                    params = [user["branch_id"]]
                elif selected_query == "Monthly sales":
                    sql = sql.replace("FROM customer_sales", "FROM customer_sales WHERE branch_id=%s")
                    params = [user["branch_id"]]
                elif selected_query == "Top 3 sales":
                    sql = sql.replace("FROM customer_sales", "FROM customer_sales WHERE branch_id=%s")
                    params = [user["branch_id"]]
                else:
                    sql = sql.replace("FROM customer_sales", "FROM customer_sales WHERE branch_id=%s")
                    params = [user["branch_id"]]
            result = read_df(sql, params)
            st.dataframe(result, use_container_width=True)
        except Exception as e:
            st.error(f"Query failed: {e}")
