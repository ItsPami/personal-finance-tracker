
import database
import spending_analysis


def create_budget(user_id, category, monthly_limit, month):
    if not category or monthly_limit <= 0:
        return False

    return database.add_budget(
        user_id, category, monthly_limit, month
    )


def get_budget_status(user_id, month):
    budgets = database.get_budgets(user_id, month)
    spending = spending_analysis.get_category_breakdown(
        user_id, month
    )

    results = []

    for budget in budgets:
        category = budget[2]
        monthly_limit = budget[3]
        amount_spent = spending.get(category, 0)

        remaining = monthly_limit - amount_spent
        percentage_used = (amount_spent / monthly_limit) * 100

        if percentage_used >= 100:
            status = "Exceeded"
        elif percentage_used >= 80:
            status = "Warning"
        else:
            status = "Within Budget"

        results.append({
            "category": category,
            "monthly_limit": monthly_limit,
            "amount_spent": amount_spent,
            "remaining": remaining,
            "percentage_used": percentage_used,
            "status": status
        })

    return results


def update_budget(budget_id, user_id, monthly_limit):
    if monthly_limit <= 0:
        return False

    return database.update_budget(
        budget_id, user_id, monthly_limit
    )


def delete_budget(budget_id, user_id):
    return database.delete_budget(budget_id, user_id)
