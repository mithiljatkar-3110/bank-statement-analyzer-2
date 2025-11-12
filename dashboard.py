# # dashboard.py
# import streamlit as st
# import pandas as pd
# import mysql.connector
# from mysql.connector import Error

# st.set_page_config(page_title="RDS Inspector", layout="wide")
# st.title("🔎 RDS Inspector — View Tables & Data")

# # ---------- CONFIG ----------
# DB_CONFIG = {
#     "host": "bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com",
#     "user": "admin",
#     "password": "Admin123",
#     "database": "bank_statement",
#     "raise_on_warnings": True,
#     "use_pure": True,
# }

# # ---------- SIDEBAR (Diagnostics & Controls) ----------
# st.sidebar.header("Connection & Diagnostics")
# show_diag = st.sidebar.checkbox("Show diagnostics", value=True)
# auto_refresh = st.sidebar.checkbox("Auto-refresh on actions", value=False)

# # ---------- CONNECT ----------
# conn = None
# try:
#     conn = mysql.connector.connect(
#         host=DB_CONFIG["host"],
#         user=DB_CONFIG["user"],
#         password=DB_CONFIG["password"],
#         database=DB_CONFIG["database"],
#     )
#     st.sidebar.success("✅ Connected to RDS")
# except Error as e:
#     st.sidebar.error("❌ DB connection failed")
#     st.error(f"Database connection error: {e}")
#     st.stop()

# # ---------- LIST TABLES ----------
# def get_tables(connection):
#     cur = connection.cursor()
#     cur.execute("SHOW TABLES")
#     rows = cur.fetchall()
#     cur.close()
#     return [r[0] for r in rows]

# tables = []
# try:
#     tables = get_tables(conn)
# except Error as e:
#     st.error(f"Failed to list tables: {e}")
#     conn.close()
#     st.stop()

# st.subheader("Database Tables")
# if len(tables) == 0:
#     st.warning("No tables found in the database.")
# else:
#     cols = st.columns(3)
#     for i, t in enumerate(tables):
#         with cols[i % 3]:
#             st.markdown(f"**{t}**")
#             # show row count for each table
#             try:
#                 cnt = pd.read_sql(f"SELECT COUNT(*) AS cnt FROM `{t}`", conn).iloc[0]["cnt"]
#                 st.caption(f"Rows: {int(cnt)}")
#             except Exception:
#                 st.caption("Rows: ? (error)")

# # ---------- SELECT TABLE TO VIEW ----------
# st.markdown("---")
# st.subheader("Browse Table Data")
# table_to_view = st.selectbox("Choose a table", options=tables)

# if table_to_view:
#     # page controls
#     page_size = st.selectbox("Rows per page", options=[5, 10, 25, 50], index=1)
#     page = st.number_input("Page number (1-indexed)", min_value=1, value=1, step=1)

#     offset = (page - 1) * page_size
#     try:
#         df_sample = pd.read_sql(f"SELECT * FROM `{table_to_view}` LIMIT {page_size} OFFSET {offset}", conn)
#         st.write(f"Showing rows {offset + 1} to {offset + len(df_sample)} of table `{table_to_view}`")
#         st.dataframe(df_sample, use_container_width=True)
#     except Exception as e:
#         st.error(f"Error querying table `{table_to_view}`: {e}")

#     # show table schema
#     with st.expander("Show table schema"):
#         try:
#             schema = pd.read_sql(f"DESCRIBE `{table_to_view}`", conn)
#             st.table(schema)
#         except Exception as e:
#             st.write("Could not get schema:", e)

# # ---------- SIMPLE QUERY RUNNER ----------
# st.markdown("---")
# st.subheader("Run a quick SELECT query (read-only)")
# default_q = f"SELECT * FROM `{table_to_view}` LIMIT 20" if table_to_view else "SELECT * FROM information_schema.tables LIMIT 10"
# query = st.text_area("SQL SELECT query", value=default_q, height=120)

# if st.button("Run query"):
#     q_strip = query.strip().lower()
#     if not q_strip.startswith("select"):
#         st.error("Only SELECT queries are allowed here.")
#     else:
#         try:
#             # Execute manually to handle unnamed aggregates
#             cursor = conn.cursor()
#             cursor.execute(query)
#             result = cursor.fetchall()
#             columns = [desc[0] for desc in cursor.description]

#             if result:
#                 result_df = pd.DataFrame(result, columns=columns)
#                 st.success(f"✅ Query returned {len(result_df)} rows")
#                 st.dataframe(result_df, use_container_width=True)
#             else:
#                 st.info("ℹ️ Query executed successfully but returned no rows.")
#             cursor.close()

#         except Exception as e:
#             st.error(f"❌ Query failed: {e}")
#             st.info("💡 Tip: Try using aliases like 'AS total_amount' for aggregate results.")

# # ---------- CLEANUP ----------
# if conn:
#     conn.close()

# dashboard.py
import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

st.set_page_config(page_title="RDS Inspector", layout="wide")
st.title("🔎 RDS Inspector — View Tables & Data")

# ---------- CONFIG ----------
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com"),
    "user": os.getenv("MYSQL_USER", "admin"),
    "password": os.getenv("MYSQL_PASSWORD", "Admin123"),
    "database": os.getenv("MYSQL_DATABASE", "bank_statement"),
    "raise_on_warnings": True,
    "use_pure": True,
}

# ---------- SIDEBAR ----------
st.sidebar.header("Connection & Diagnostics")
show_diag = st.sidebar.checkbox("Show diagnostics", value=True)

# ---------- CONNECT ----------
try:
    conn = mysql.connector.connect(**DB_CONFIG)
    st.sidebar.success("✅ Connected to RDS")
except Error as e:
    st.sidebar.error("❌ DB connection failed")
    st.error(f"Database connection error: {e}")
    st.stop()

# ---------- HELPER FUNCTIONS ----------
def get_tables(connection):
    cur = connection.cursor()
    cur.execute("SHOW TABLES")
    rows = cur.fetchall()
    cur.close()
    return [r[0] for r in rows]

def get_account_info(connection):
    """Fetch all accounts (id, holder, number)."""
    try:
        df = pd.read_sql("SELECT id, account_holder, account_number FROM account_info", connection)
        return df
    except Exception:
        return None

# ---------- FETCH TABLES ----------
try:
    tables = get_tables(conn)
except Error as e:
    st.error(f"Failed to list tables: {e}")
    conn.close()
    st.stop()

# ---------- ACCOUNTS SIDEBAR ----------
accounts_df = get_account_info(conn)
if accounts_df is not None and not accounts_df.empty:
    accounts_df["label"] = accounts_df["account_holder"] + " — " + accounts_df["account_number"]
    selected_accounts = st.sidebar.multiselect(
        "Select Account(s)",
        options=accounts_df["label"].tolist(),
        default=accounts_df["label"].tolist()
    )
    selected_ids = accounts_df.loc[accounts_df["label"].isin(selected_accounts), "id"].tolist()
else:
    st.sidebar.warning("No accounts found in account_info table.")
    selected_ids = []

# ---------- TABLE OVERVIEW ----------
st.subheader("Database Tables")
if not tables:
    st.warning("No tables found.")
else:
    cols = st.columns(3)
    for i, t in enumerate(tables):
        with cols[i % 3]:
            st.markdown(f"**{t}**")
            try:
                cnt = pd.read_sql(f"SELECT COUNT(*) AS cnt FROM `{t}`", conn).iloc[0]["cnt"]
                st.caption(f"Rows: {int(cnt)}")
            except Exception:
                st.caption("Rows: ?")

# ---------- BROWSE TABLE ----------
st.markdown("---")
st.subheader("Browse Table Data")

table_to_view = st.selectbox("Choose a table", options=tables)

if table_to_view:
    page_size = st.selectbox("Rows per page", [5, 10, 25, 50], index=1)
    page = st.number_input("Page number (1-indexed)", min_value=1, value=1, step=1)
    offset = (page - 1) * page_size

    try:
        if table_to_view == "transactions" and selected_ids:
            # filter transactions linked to selected accounts
            placeholders = ",".join(["%s"] * len(selected_ids))
            query = f"""
                SELECT t.*, a.account_holder, a.account_number
                FROM transactions t
                JOIN account_info a ON t.account_id = a.id
                WHERE a.id IN ({placeholders})
                LIMIT %s OFFSET %s
            """
            params = tuple(selected_ids) + (page_size, offset)
            df_sample = pd.read_sql_query(query, conn, params=params)
        else:
            # normal table view
            query = f"SELECT * FROM `{table_to_view}` LIMIT %s OFFSET %s"
            df_sample = pd.read_sql_query(query, conn, params=(page_size, offset))

        st.write(f"Showing rows {offset + 1} to {offset + len(df_sample)} of table `{table_to_view}`")
        st.dataframe(df_sample, use_container_width=True)
    except Exception as e:
        st.error(f"Error fetching data: {e}")

    with st.expander("Show table schema"):
        try:
            schema = pd.read_sql(f"DESCRIBE `{table_to_view}`", conn)
            st.table(schema)
        except Exception as e:
            st.write("Could not get schema:", e)

# ---------- QUERY RUNNER (Improved) ----------
st.markdown("---")
st.subheader("Run a custom SELECT query (read-only)")

default_q = f"SELECT * FROM `{table_to_view}` LIMIT 20" if table_to_view else "SELECT * FROM account_info LIMIT 10"
query = st.text_area("SQL SELECT query", value=default_q, height=160)

if st.button("Run query"):
    if not query.strip().lower().startswith("select"):
        st.error("Only SELECT queries are allowed.")
    else:
        try:
            df = pd.read_sql_query(query, conn)
            if df.empty:
                st.info("✅ Query executed successfully but returned no rows.")
            else:
                st.success(f"✅ Query returned {len(df)} rows")
                st.dataframe(df, use_container_width=True)
        except Exception as e:
            st.error(f"❌ Query failed: {e}")
            st.info("💡 Tip: Check column names or aliases in your query.")

# ---------- CLEANUP ----------
conn.close()
