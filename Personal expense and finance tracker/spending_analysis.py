
import database


def get_category_breakdown(user_id, month=None):
    transactions = database.get_transactions(user_id)
    spending = {}

    for transaction in transactions:
        if transaction[2] == "Expense":
            if month is None or transaction[6].startswith(month):
                category = transaction[4]
                amount = transaction[3]

                spending[category] = spending.get(category, 0) + amount

    return spending


def get_total_spending(user_id, month=None):
    spending = get_category_breakdown(user_id, month)
    return sum(spending.values())


def get_top_category(user_id, month=None):
    spending = get_category_breakdown(user_id, month)

    if not spending:
        return None

    return max(spending, key=spending.get)


def get_category_percentages(user_id, month=None):
    spending = get_category_breakdown(user_id, month)
    total = sum(spending.values())

    if total == 0:
        return {}

    return {
        category: (amount / total) * 100
        for category, amount in spending.items()
    }
