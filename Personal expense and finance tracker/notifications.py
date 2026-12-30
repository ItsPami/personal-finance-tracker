
import budget_logic
import goals
from datetime import date, timedelta


def get_notifications(user_id, month):
    notifications = []

    # Budget notifications
    budgets = budget_logic.get_budget_status(user_id, month)

    for budget in budgets:
        if budget["status"] == "Exceeded":
            notifications.append({
                "type": "error",
                "message": (
                    f"You have exceeded your "
                    f"{budget['category']} budget."
                )
            })

        elif budget["status"] == "Warning":
            notifications.append({
                "type": "warning",
                "message": (
                    f"You have used "
                    f"{budget['percentage_used']:.1f}% of your "
                    f"{budget['category']} budget."
                )
            })

    # Savings goal notifications
    user_goals = goals.get_goals_with_progress(user_id)

    today = date.today()
    reminder_date = today + timedelta(days=7)

    for goal in user_goals:
        if goal["status"] == "Completed":
            notifications.append({
                "type": "success",
                "message": (
                    f"Congratulations! You completed your "
                    f"{goal['goal_name']} savings goal."
                )
            })

        else:
            target_date = date.fromisoformat(goal["target_date"])

            if target_date < today:
                notifications.append({
                    "type": "warning",
                    "message": (
                        f"Your {goal['goal_name']} savings goal "
                        f"has passed its target date."
                    )
                })

            elif target_date <= reminder_date:
                notifications.append({
                    "type": "warning",
                    "message": (
                        f"Your {goal['goal_name']} savings goal "
                        f"is due within 7 days."
                    )
                })

    return notifications
