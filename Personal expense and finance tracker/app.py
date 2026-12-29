
import streamlit as st
import database
import auth
import expense_logic
import pandas as pd
import plotly.express as px
from datetime import date

database.create_tables()

st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide"
)

if "user" not in st.session_state:
    st.session_state.user = None




def show_auth():
    st.title("Personal Finance Tracker")
    st.caption("Take control of your money.")

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        st.subheader("Welcome back")

        username = st.text_input("Username", key="login_username")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):
            user = auth.login_user(username, password)

            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with register_tab:
        st.subheader("Create your account")

        new_username = st.text_input(
            "Choose a username",
            key="register_username"
        )
        new_password = st.text_input(
            "Choose a password",
            type="password",
            key="register_password"
        )
        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            key="confirm_password"
        )

        if st.button("Create Account", use_container_width=True):
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                success, message = auth.register_user(
                    new_username,
                    new_password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)


@st.dialog("Add Transaction")
def add_transaction_dialog():
    with st.form("add_transaction_form"):
        transaction_type = st.selectbox("Transaction Type", ["Expense", "Income"])

        if transaction_type == "Expense":
            categories = ["Food", "Transport", "Education", "Bills", "Shopping", "Health", "Entertainment", "Other"]
        else:
            categories = ["Salary", "Business", "Allowance", "Gift", "Other"]

        amount = st.number_input("Amount (₦)", min_value=0.01, step=100.0)
        category = st.selectbox("Category", categories)
        description = st.text_input("Description")
        transaction_date = st.date_input("Date", value=date.today())

        submitted = st.form_submit_button("Save Transaction", use_container_width=True)

        if submitted:
            if amount <= 0:
                st.error("Enter an amount greater than zero.")
            else:
                database.add_transaction(
                    st.session_state.user["id"],
                    transaction_type,
                    amount,
                    category,
                    description.strip(),
                    transaction_date.isoformat()
                )
                st.success("Transaction added successfully.")
                st.rerun()


@st.dialog("Edit Transaction")
def edit_transaction_dialog(transaction):
    with st.form("edit_transaction_form"):
        transaction_type = st.selectbox(
            "Transaction Type",
            ["Expense", "Income"],
            index=0 if transaction[2] == "Expense" else 1
        )
        amount = st.number_input("Amount (₦)", min_value=0.01, value=float(transaction[3]), step=100.0)
        category = st.text_input("Category", value=transaction[4])
        description = st.text_input("Description", value=transaction[5] or "")
        transaction_date = st.date_input("Date", value=date.fromisoformat(transaction[6]))

        if st.form_submit_button("Save Changes", use_container_width=True):
            if not category.strip():
                st.error("Enter a category.")
            else:
                database.update_transaction(
                    transaction[0],
                    st.session_state.user["id"],
                    transaction_type,
                    amount,
                    category.strip(),
                    description.strip(),
                    transaction_date.isoformat()
                )
                st.success("Transaction updated.")
                st.rerun()


def show_transactions():
    user_id = st.session_state.user["id"]
    st.title("Transactions")
    st.caption("View and manage your income and expenses.")

    transactions = database.get_transactions(user_id)

    if not transactions:
        st.info("No transactions recorded yet.")
        return

    col1, col2 = st.columns(2)

    with col1:
        selected_type = st.selectbox("Transaction Type", ["All", "Income", "Expense"])

    with col2:
        date_range = st.date_input(
            "Date Range",
            value=(date.today().replace(day=1), date.today())
        )

    filtered = transactions

    if selected_type != "All":
        filtered = [t for t in filtered if t[2] == selected_type]

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
        filtered = [
            t for t in filtered
            if start_date.isoformat() <= t[6] <= end_date.isoformat()
        ]

    if filtered:
        transaction_df = pd.DataFrame(
            filtered,
            columns=["ID", "User ID", "Type", "Amount", "Category", "Description", "Date"]
        )
        st.dataframe(
            transaction_df[["Type", "Amount", "Category", "Description", "Date"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount": st.column_config.NumberColumn("Amount", format="₦%.2f")
            }
        )

        st.divider()
        st.subheader("Manage Transaction")

        selected_transaction = st.selectbox(
            "Choose a transaction",
            filtered,
            format_func=lambda t: f"#{t[0]} · {t[2]} · {t[4]} · ₦{t[3]:,.2f}"
        )

        edit_col, delete_col = st.columns(2)

        with edit_col:
            if st.button("Edit Transaction", use_container_width=True):
                edit_transaction_dialog(selected_transaction)

        with delete_col:
            confirm_delete = st.checkbox("Confirm deletion")
            if st.button("Delete Transaction", use_container_width=True, disabled=not confirm_delete):
                database.delete_transaction(selected_transaction[0], user_id)
                st.success("Transaction deleted.")
                st.rerun()
    else:
        st.info("No transactions match these filters.")


def show_dashboard():
    user = st.session_state.user

    st.sidebar.title("Finance Tracker")
    st.sidebar.caption(f"Logged in as {user['username']}")

    page = st.sidebar.radio("Navigation", ["Overview", "Transactions"])

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

    if page == "Transactions":
        show_transactions()
        return

    if st.button("＋ Add Transaction", type="primary"):
        add_transaction_dialog()

    st.title("Dashboard")
    st.caption(f"Welcome back, {user['username']}. Here's your financial overview.")

    current_month = date.today().strftime("%Y-%m")
    selected_month = st.segmented_control(
        "Period", ["This Month", "All Time"], default="This Month"
    )

    if selected_month == "This Month":
        summary = expense_logic.get_monthly_summary(user["id"], current_month)
        spending = expense_logic.get_spending_by_category(user["id"], current_month)
    else:
        summary = expense_logic.get_financial_summary(user["id"])
        spending = expense_logic.get_spending_by_category(user["id"])

    st.subheader("Financial Overview")
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.caption("Total Income")
            st.metric("Income", f"₦{summary['total_income']:,.2f}", label_visibility="collapsed")

    with col2:
        with st.container(border=True):
            st.caption("Total Expenses")
            st.metric("Expenses", f"₦{summary['total_expenses']:,.2f}", label_visibility="collapsed")

    with col3:
        with st.container(border=True):
            st.caption("Available Balance")
            st.metric("Balance", f"₦{summary['balance']:,.2f}", label_visibility="collapsed")

    st.divider()
    st.subheader("Spending Analysis")

    if spending:
        chart_col, details_col = st.columns([2, 1])
        spending_df = pd.DataFrame(list(spending.items()), columns=["Category", "Amount"])

        with chart_col:
            fig = px.bar(
                spending_df, x="Category", y="Amount",
                color_discrete_sequence=["#059669"],
                title="Expenses by Category"
            )
            fig.update_layout(
                template="plotly_dark" if st.context.theme == "dark" else "plotly_white",
                showlegend=False,
                margin=dict(l=10, r=10, t=50, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

        with details_col:
            st.write("**Category Breakdown**")
            for category, amount in spending.items():
                st.write(f"**{category}**")
                st.write(f"₦{amount:,.2f}")
    else:
        st.info("No expense records available for this period.")

    st.divider()
    st.subheader("Recent Transactions")
    transactions = database.get_transactions(user["id"])

    if transactions:
        recent_df = pd.DataFrame(
            transactions[:10],
            columns=["ID", "User ID", "Type", "Amount", "Category", "Description", "Date"]
        )
        recent_df = recent_df[["Type", "Amount", "Category", "Description", "Date"]]
        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount": st.column_config.NumberColumn("Amount", format="₦%.2f")
            }
        )
    else:
        st.info("You haven't recorded any transactions yet.")



if st.session_state.user is None:
    show_auth()
else:
    show_dashboard()
