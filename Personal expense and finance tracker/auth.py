import bcrypt
import database

def register_user(username, password):
    if not username.strip() or not password:
        return False, "Username and password are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")
    
    success = database.add_user(username.strip(), password_hash)

    if success:
        return True, "Account created successfully."

    return False, "Username already exists."


def login_user(username, password):
    user = database.get_user(username.strip())

    if user is None:
        return None

    stored_hash = user[2].encode("utf-8")

    if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
        return {
            "id": user[0],
            "username": user[1]
        }

    return None
