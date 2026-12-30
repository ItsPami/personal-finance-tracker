
import database


def get_financial_summary(user_id):
    transactions = database.get_transactions(user_id)

    total_income = sum(
        t[3] for t in transactions if t[2] == "Income"
    )

    total_expenses = sum(
        t[3] for t in transactions if t[2] == "Expense"
    )

    balance = total_income - total_expenses

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }


def get_monthly_summary(user_id, month):
    transactions = database.get_transactions(user_id)

    monthly_transactions = [
        t for t in transactions if t[6].startswith(month)
    ]

    total_income = sum(
        t[3] for t in monthly_transactions if t[2] == "Income"
    )

    total_expenses = sum(
        t[3] for t in monthly_transactions if t[2] == "Expense"
    )

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": total_income - total_expenses
    }
