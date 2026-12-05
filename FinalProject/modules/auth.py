from modules.database import load_users, save_users

ADMIN_LOGIN = "faxo"


def register_user(login, password):
    login = login.strip()
    if not login or not password:
        return False, "Введите логин и пароль"
    if len(login) < 3:
        return False, "Логин должен быть от 3 символов"

    users = load_users()
    if login in users:
        return False, "Пользователь уже существует"

    role = "admin" if login.lower() == ADMIN_LOGIN.lower() else "user"
    users[login] = {
        "password": password,
        "role": role,
        "balance": 1000.0,
    }
    if save_users(users):
        return True, "Регистрация прошла успешно"
    return False, "Ошибка сохранения данных"


def authenticate_user(login, password):
    login = login.strip()
    if not login or not password:
        return False, None, "Введите логин и пароль"

    users = load_users()
    user_data = users.get(login)

    if user_data is None:
        return False, None, "Аккаунт не найден"

    if isinstance(user_data, str):
        if user_data != password:
            return False, None, "Неверный пароль"
        role = "admin" if login.lower() == ADMIN_LOGIN.lower() else "user"
        user_data = {
            "password": user_data,
            "role": role,
            "balance": 1000.0,
        }
        users[login] = user_data
        save_users(users)
        return True, user_data, "Успешный вход"

    if not isinstance(user_data, dict) or user_data.get("password") != password:
        return False, None, "Неверный пароль"

    if login.lower() == ADMIN_LOGIN.lower() and user_data.get("role") != "admin":
        user_data["role"] = "admin"
        users[login] = user_data
        save_users(users)

    return True, user_data, "Успешный вход"


def update_balance(login, new_balance):
    users = load_users()
    if login in users and isinstance(users[login], dict):
        users[login]["balance"] = round(float(new_balance), 2)
        save_users(users)