
import streamlit as st
import database
import auth
import expense_logic
import pandas as pd
import plotly.express as px
from datetime import date
import spending_analysis
import budget_logic
import goals
import notifications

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


def show_budgets():
    user_id = st.session_state.user["id"]
    current_month = date.today().strftime("%Y-%m")

    st.title("Monthly Budgets")
    st.caption("Set spending limits and monitor your expenses.")

    with st.form("create_budget_form"):
        st.subheader("Create a Budget")

        category = st.selectbox(
            "Category",
            ["Food", "Transport", "Education", "Bills",
             "Shopping", "Health", "Entertainment", "Other"]
        )

        monthly_limit = st.number_input(
            "Monthly Limit (₦)", min_value=1.0, step=500.0
        )

        submitted = st.form_submit_button(
            "Create Budget", use_container_width=True
        )

        if submitted:
            success = budget_logic.create_budget(
                user_id, category, monthly_limit, current_month
            )

            if success:
                st.success("Budget created successfully.")
                st.rerun()
            else:
                st.error("Budget already exists or the details are invalid.")

    st.divider()
    st.subheader("Your Budget Overview")

    budgets = budget_logic.get_budget_status(user_id, current_month)

    if budgets:
        for budget in budgets:
            st.write(f"**{budget['category']}**")
            st.write(
                f"Spent: ₦{budget['amount_spent']:,.2f} / "
                f"₦{budget['monthly_limit']:,.2f}"
            )

            st.progress(
                min(budget["percentage_used"] / 100, 1.0)
            )

            st.caption(
                f"Remaining: ₦{budget['remaining']:,.2f} "
                f"· {budget['status']}"
            )
    else:
        st.info("You haven't created any budgets for this month.")

    st.divider()
    st.subheader("Manage Budgets")

    existing_budgets = database.get_budgets(user_id, current_month)

    if existing_budgets:
        selected_budget = st.selectbox(
            "Choose a budget to manage",
            existing_budgets,
            format_func=lambda b: f"{b[2]} — ₦{b[3]:,.2f}"
        )

        with st.form("update_budget_form"):
            new_limit = st.number_input(
                "New Monthly Limit (₦)",
                min_value=1.0,
                value=float(selected_budget[3]),
                step=500.0
            )

            update_submitted = st.form_submit_button("Update Budget")

            if update_submitted:
                if budget_logic.update_budget(
                    selected_budget[0], user_id, new_limit
                ):
                    st.success("Budget updated.")
                    st.rerun()
                else:
                    st.error("Could not update budget.")

        confirm_delete = st.checkbox("Confirm budget deletion")

        if st.button("Delete Budget", disabled=not confirm_delete):
            budget_logic.delete_budget(selected_budget[0], user_id)
            st.success("Budget deleted.")
            st.rerun()


def show_goals():
    user_id = st.session_state.user["id"]

    st.title("Savings Goals")
    st.caption("Set financial goals and track your progress.")

    with st.form("create_goal_form"):
        st.subheader("Create a Savings Goal")

        goal_name = st.text_input("Goal Name")
        target_amount = st.number_input(
            "Target Amount (₦)", min_value=1.0, step=1000.0
        )
        saved_amount = st.number_input(
            "Amount Already Saved (₦)", min_value=0.0, step=1000.0
        )
        target_date = st.date_input("Target Date")

        submitted = st.form_submit_button(
            "Create Goal", use_container_width=True
        )

        if submitted:
            if saved_amount > target_amount:
                st.error("Saved amount cannot exceed the target amount.")
            else:
                success = goals.create_goal(
                    user_id,
                    goal_name,
                    target_amount,
                    saved_amount,
                    target_date.isoformat()
                )

                if success:
                    st.success("Savings goal created.")
                    st.rerun()
                else:
                    st.error("Please enter valid goal details.")

    st.divider()
    st.subheader("Your Savings Goals")

    user_goals = goals.get_goals_with_progress(user_id)

    if user_goals:
        for goal in user_goals:
            st.write(f"**{goal['goal_name']}**")
            st.write(
                f"₦{goal['saved_amount']:,.2f} / "
                f"₦{goal['target_amount']:,.2f}"
            )

            st.progress(
                min(goal["percentage"] / 100, 1.0)
            )

            st.caption(
                f"{goal['percentage']:.1f}% complete · "
                f"{goal['status']} · Due {goal['target_date']}"
            )
    else:
        st.info("You haven't created any savings goals yet.")

    st.divider()
    st.subheader("Manage Savings Goals")

    existing_goals = database.get_goals(user_id)

    if existing_goals:
        selected_goal = st.selectbox(
            "Choose a goal to manage",
            existing_goals,
            format_func=lambda g: f"{g[2]} — ₦{g[3]:,.2f}"
        )

        with st.form("update_goal_form"):
            new_name = st.text_input(
                "Goal Name", value=selected_goal[2]
            )
            new_target = st.number_input(
                "Target Amount (₦)",
                min_value=1.0,
                value=float(selected_goal[3])
            )
            new_saved = st.number_input(
                "Amount Saved (₦)",
                min_value=0.0,
                value=float(selected_goal[4])
            )
            new_date = st.date_input(
                "Target Date",
                value=date.fromisoformat(selected_goal[5])
            )

            update_submitted = st.form_submit_button("Update Goal")

            if update_submitted:
                if new_saved > new_target:
                    st.error("Saved amount cannot exceed the target.")
                elif goals.update_goal(
                    selected_goal[0],
                    user_id,
                    new_name,
                    new_target,
                    new_saved,
                    new_date.isoformat()
                ):
                    st.success("Goal updated.")
                    st.rerun()
                else:
                    st.error("Could not update goal.")

        confirm_delete = st.checkbox("Confirm goal deletion")

        if st.button("Delete Goal", disabled=not confirm_delete):
            goals.delete_goal(selected_goal[0], user_id)
            st.success("Goal deleted.")
            st.rerun()


if st.session_state.user is None:
    show_auth()
else:
    show_dashboard()
