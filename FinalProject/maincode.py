import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox
from PIL import Image, ImageTk

from modules.ai import check_bet_outcome, simulate_match_score
from modules.auth import authenticate_user, register_user, update_balance
from modules.database import append_history, load_history, load_match, save_match

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BALL_IMAGE_PATH = os.path.join(BASE_DIR, "register_ball.jpg")


def open_admin_window(username):
    admin_win = tk.Toplevel(window)
    admin_win.title("Misli.Az — Admin")
    admin_win.geometry("760x500")
    admin_win.resizable(False, False)
    admin_win.config(bg="#FF7A00")

    tk.Label(
        admin_win,
        text=f"Admin: {username}",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 18, "bold"),
    ).pack(pady=(15, 10))

    match_data = load_match()
    odds = match_data["odds"]

    top_frame = tk.Frame(admin_win, bg="#FF7A00")
    top_frame.pack(pady=5)

    tk.Label(top_frame, text="Команда 1:", fg="white", bg="#FF7A00", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=5)
    team1_entry = tk.Entry(top_frame, font=("Arial", 11), width=18)
    team1_entry.insert(0, match_data["team1"])
    team1_entry.grid(row=0, column=1, padx=5)

    tk.Label(top_frame, text="Команда 2:", fg="white", bg="#FF7A00", font=("Arial", 11, "bold")).grid(row=0, column=2, padx=5)
    team2_entry = tk.Entry(top_frame, font=("Arial", 11), width=18)
    team2_entry.insert(0, match_data["team2"])
    team2_entry.grid(row=0, column=3, padx=5)

    odds_frame = tk.Frame(admin_win, bg="#FF7A00")
    odds_frame.pack(pady=10)

    odd_entries = {}
    keys = ["П1", "X", "П2"]
    for idx, key in enumerate(keys):
        tk.Label(odds_frame, text=key, fg="white", bg="#FF7A00", font=("Arial", 11, "bold")).grid(row=0, column=idx, padx=16)
        ent = tk.Entry(odds_frame, font=("Arial", 11), width=8, justify="center")
        ent.insert(0, str(odds.get(key, 2.0)))
        ent.grid(row=1, column=idx, padx=16)
        odd_entries[key] = ent

    def save_match_settings():
        t1 = team1_entry.get().strip()
        t2 = team2_entry.get().strip()
        if not t1 or not t2:
            messagebox.showerror("Ошибка", "Введите обе команды", parent=admin_win)
            return
        try:
            new_odds = {k: round(float(odd_entries[k].get().replace(",", ".")), 2) for k in keys}
            if any(v <= 1.0 for v in new_odds.values()):
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Коэффициенты должны быть больше 1.0", parent=admin_win)
            return

        save_match({"team1": t1, "team2": t2, "odds": new_odds})
        messagebox.showinfo("Готово", "Матч обновлён", parent=admin_win)

    tk.Button(
        admin_win,
        text="Сохранить матч",
        fg="#FF7A00",
        bg="white",
        font=("Arial", 11, "bold"),
        command=save_match_settings,
    ).pack(pady=8, ipadx=15, ipady=4)

    history_box = tk.Text(admin_win, font=("Consolas", 9), bg="white", fg="black", height=12, width=88)
    history_box.pack(pady=10)
    for item in reversed(load_history()[-12:]):
        history_box.insert(
            tk.END,
            f"[{item['time']}] {item['user']} | {item['match']} | {item['pick']} ({item['odd']}) | "
            f"{item['stake']} AZN | Счёт {item['score']} -> {item['status']}\n",
        )
    history_box.config(state="disabled")


def open_user_window(username, user_data):
    user_win = tk.Toplevel(window)
    user_win.title("Misli.Az")
    user_win.geometry("760x500")
    user_win.resizable(False, False)
    user_win.config(bg="#FF7A00")

    balance = [float(user_data.get("balance", 1000.0))]
    selected_pick = [None]
    match_data = load_match()
    odds = match_data["odds"]

    tk.Label(
        user_win,
        text=f"Добро пожаловать, {username}",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 17, "bold"),
    ).place(x=60, y=22)

    balance_label = tk.Label(
        user_win,
        text=f"Баланс: {balance[0]:.2f} AZN",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 14, "bold"),
    )
    balance_label.place(x=540, y=25)

    tk.Label(
        user_win,
        text=f"{match_data['team1']}  —  {match_data['team2']}",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 20, "bold"),
    ).pack(pady=(85, 18))

    buttons_frame = tk.Frame(user_win, bg="#FF7A00")
    buttons_frame.pack(pady=5)

    pick_buttons = {}

    def select_pick(code):
        selected_pick[0] = code
        for k, b in pick_buttons.items():
            if k == code:
                b.config(bg="#222222", fg="white")
            else:
                b.config(bg="white", fg="#FF7A00")

    for code in ["П1", "X", "П2"]:
        btn = tk.Button(
            buttons_frame,
            text=f"{code}\n{odds[code]:.2f}",
            bg="white",
            fg="#FF7A00",
            font=("Arial", 12, "bold"),
            width=12,
            height=2,
            command=lambda c=code: select_pick(c),
        )
        btn.pack(side="left", padx=14)
        pick_buttons[code] = btn

    bet_frame = tk.Frame(user_win, bg="#FF7A00")
    bet_frame.pack(pady=(24, 10))

    stake_entry = tk.Entry(bet_frame, font=("Arial", 12), width=12, justify="center")
    stake_entry.pack(side="left", padx=(0, 12))

    result_label = tk.Label(
        user_win,
        text="",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 13, "bold"),
    )
    result_label.pack(pady=20)

    def place_bet():
        pick = selected_pick[0]
        if not pick:
            messagebox.showwarning("Внимание", "Выберите исход", parent=user_win)
            return

        try:
            stake = float(stake_entry.get().replace(",", "."))
            if stake <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Неверная сумма", parent=user_win)
            return

        if stake > balance[0]:
            messagebox.showerror("Ошибка", "Недостаточно средств", parent=user_win)
            return

        goals1, goals2, source = simulate_match_score(match_data["team1"], match_data["team2"])
        score_str = f"{goals1}:{goals2}"
        won = check_bet_outcome(pick, goals1, goals2)
        odd = odds[pick]

        if won:
            payout = round(stake * odd, 2)
            balance[0] = round(balance[0] + (payout - stake), 2)
            status_text = f"ЗАШЛА (+{payout:.2f} AZN)"
            result_label.config(text=f"{score_str} — Ставка зашла (+{payout:.2f} AZN)")
        else:
            balance[0] = round(balance[0] - stake, 2)
            status_text = f"НЕ ЗАШЛА (-{stake:.2f} AZN)"
            result_label.config(text=f"{score_str} — Ставка не зашла (-{stake:.2f} AZN)")

        update_balance(username, balance[0])
        balance_label.config(text=f"Баланс: {balance[0]:.2f} AZN")

        append_history(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "user": username,
                "match": f"{match_data['team1']} - {match_data['team2']}",
                "pick": pick,
                "odd": odd,
                "stake": stake,
                "score": score_str,
                "source": source,
                "status": status_text,
            }
        )

    tk.Button(
        bet_frame,
        text="Поставить",
        fg="#FF7A00",
        bg="white",
        font=("Arial", 12, "bold"),
        command=place_bet,
    ).pack(side="left", ipadx=12, ipady=3)


def open_register_window():
    reg_window = tk.Toplevel(window)
    reg_window.title("Registration — Misli.Az")
    reg_window.geometry("450x320")
    reg_window.resizable(False, False)
    reg_window.config(bg="#FF7A00")

    tk.Label(
        reg_window,
        text="New Login",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 12, "bold"),
    ).place(x=75, y=40)

    reg_login_entry = tk.Entry(reg_window, fg="black", font=("Arial", 11))
    reg_login_entry.place(x=75, y=75, width=300, height=30)

    tk.Label(
        reg_window,
        text="New Password",
        fg="white",
        bg="#FF7A00",
        font=("Arial", 12, "bold"),
    ).place(x=75, y=125)

    reg_pass_entry = tk.Entry(reg_window, fg="black", font=("Arial", 11), show="*")
    reg_pass_entry.place(x=75, y=160, width=300, height=30)

    def submit_registration():
        success, msg = register_user(reg_login_entry.get(), reg_pass_entry.get())
        if success:
            messagebox.showinfo("Success", msg, parent=reg_window)
            reg_window.destroy()
        else:
            messagebox.showerror("Error", msg, parent=reg_window)

    tk.Button(
        reg_window,
        text="Create Account",
        fg="#FF7A00",
        bg="white",
        font=("Arial", 12, "bold"),
        command=submit_registration,
    ).place(x=75, y=220, width=300, height=35)


def check_login():
    login = login_entry.get().strip()
    password = password_entry.get()

    success, user_data, msg = authenticate_user(login, password)
    if not success:
        messagebox.showerror("Error", msg)
        return

    login_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)

    if user_data.get("role") == "admin":
        open_admin_window(login)
    else:
        open_user_window(login, user_data)


window = tk.Tk()
window.title("Misli.Az")
window.geometry("900x600")
window.resizable(False, False)
window.config(bg="#FF7A00")

if os.path.exists(BALL_IMAGE_PATH):
    image = Image.open(BALL_IMAGE_PATH).resize((130, 130))
    photo = ImageTk.PhotoImage(image)
    image_label = tk.Label(window, image=photo, highlightthickness=0, bd=0, bg="#FF7A00")
    image_label.place(x=385, y=45)
    image_label.image = photo

tk.Label(
    window,
    text="Misli.Az",
    fg="white",
    bg="#FF7A00",
    font=("Comic Sans MS", 30, "bold"),
).place(x=40, y=10)

tk.Label(
    window, text="Login", fg="white", bg="#FF7A00", font=("Arial", 12, "bold")
).place(x=300, y=160)

login_entry = tk.Entry(window, fg="black", width=25, font=("Arial", 11))
login_entry.place(x=300, y=200, width=300, height=30)

tk.Label(
    window, text="Password", fg="white", bg="#FF7A00", font=("Arial", 12, "bold")
).place(x=300, y=260)

password_entry = tk.Entry(window, fg="black", width=25, font=("Arial", 11), show="*")
password_entry.place(x=300, y=300, width=300, height=30)

tk.Button(
    window,
    text="Login",
    fg="#FF7A00",
    bg="white",
    width=25,
    font=("Arial", 12, "bold"),
    command=check_login,
).place(x=300, y=370, width=300, height=35)

tk.Button(
    window,
    text="Registration",
    fg="#FF7A00",
    bg="white",
    width=25,
    font=("Arial", 12, "bold"),
    command=open_register_window,
).place(x=300, y=420, width=300, height=35)

window.mainloop()