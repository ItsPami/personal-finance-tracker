
import database


def create_goal(user_id, goal_name, target_amount, saved_amount, target_date):
    if not goal_name.strip() or target_amount <= 0 or saved_amount < 0:
        return False

    database.add_goal(
        user_id, goal_name, target_amount, saved_amount, target_date
    )

    return True

def get_goals_with_progress(user_id):
    goals = database.get_goals(user_id)

    results = []

    for goal in goals:
        target_amount = goal[3]
        saved_amount = goal[4]

        percentage = (saved_amount / target_amount) * 100

        status = "Completed" if saved_amount >= target_amount else "In Progress"

        results.append({
            "id": goal[0],
            "goal_name": goal[2],
            "target_amount": target_amount,
            "saved_amount": saved_amount,
            "target_date": goal[5],
            "percentage": percentage,
            "status": status
        })

    return results


def update_goal(goal_id, user_id, goal_name, target_amount, saved_amount, target_date):
    if not goal_name.strip() or target_amount <= 0 or saved_amount < 0:
        return False

    return database.update_goal(
        goal_id, user_id, goal_name, target_amount, saved_amount, target_date
    )


def delete_goal(goal_id, user_id):
    return database.delete_goal(goal_id, user_id)
