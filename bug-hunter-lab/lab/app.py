"""
Bug Hunter Lab — deliberately vulnerable practice app.

================================  SAFETY  ==================================
This app contains INTENTIONAL security bugs for you to find and learn from.
It binds to 127.0.0.1 only, so nothing outside your own machine can reach it.

  - NEVER deploy this to a public server.
  - NEVER put real data in it.
  - The vulnerabilities here are for YOU to practice on, on YOUR machine.

Each bug is marked with a `# [VULN]` comment explaining what it is and how a
real app should fix it. Try to find them yourself first (see README.md), then
read the comments to check your understanding.
============================================================================
"""

from flask import Flask, request, session, redirect, make_response

app = Flask(__name__)
app.secret_key = "dev-only-not-secret"  # fine for a local lab; never do this in prod

# --- tiny in-memory "database" -------------------------------------------------
# Two normal users and one admin. Passwords are stored in plaintext here only to
# keep the lab simple — that is itself a bug a real app must never ship.
USERS = {
    1: {"username": "alice", "password": "password1", "role": "user",
        "ssn": "111-11-1111", "notes": "Alice's private note: my diary code is 4821"},
    2: {"username": "bob", "password": "hunter2", "role": "user",
        "ssn": "222-22-2222", "notes": "Bob's private note: buy milk"},
    99: {"username": "admin", "password": "admin123", "role": "admin",
         "ssn": "999-99-9999", "notes": "FLAG{admin_panel_had_no_access_check}"},
}


def current_user():
    uid = session.get("uid")
    return USERS.get(uid) if uid else None


def page(body):
    return f"""<!doctype html><meta charset=utf-8>
<title>Bug Hunter Lab</title>
<style>body{{font-family:system-ui;max-width:640px;margin:40px auto;padding:0 16px}}
nav a{{margin-right:12px}} .box{{border:1px solid #ccc;padding:12px;border-radius:8px}}</style>
<nav><a href="/">home</a><a href="/login">login</a><a href="/me">my profile</a>
<a href="/admin">admin</a><a href="/search">search</a></nav><hr>{body}"""


@app.route("/")
def home():
    u = current_user()
    who = f"logged in as <b>{u['username']}</b> (id={session.get('uid')})" if u else "not logged in"
    return page(f"""<h1>Bug Hunter Lab</h1><p>You are {who}.</p>
    <p>Your mission: find the planted bugs. See <code>lab/README.md</code> for challenges.</p>
    <p>Try logging in as <code>alice</code> / <code>password1</code> and then poke around.</p>""")


@app.route("/login", methods=["GET", "POST"])
def login():
    # [VULN] Broken auth: no rate limiting, no lockout, plaintext password compare.
    #        A real app needs hashed passwords (bcrypt/argon2) + rate limiting.
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        for uid, u in USERS.items():
            if u["username"] == username and u["password"] == password:
                session["uid"] = uid
                return redirect("/me")
        return page("<p>Wrong credentials.</p>")
    return page("""<h2>Login</h2><form method=post>
    <p>user <input name=username></p><p>pass <input name=password type=password></p>
    <button>login</button></form>""")


@app.route("/me")
def me():
    u = current_user()
    if not u:
        return redirect("/login")
    return redirect(f"/profile/{session['uid']}")


@app.route("/profile/<int:user_id>")
def profile(user_id):
    # [VULN] IDOR / Broken Object Level Authorization:
    #        It serves ANY user_id without checking it belongs to the logged-in
    #        user. Log in as alice (id 1), then visit /profile/2 or /profile/99
    #        to read someone else's private notes and SSN.
    #        Fix: enforce `if user_id != session['uid'] and not is_admin: 403`.
    if not current_user():
        return redirect("/login")
    target = USERS.get(user_id)
    if not target:
        return page("<p>No such user.</p>")
    return page(f"""<h2>Profile #{user_id}</h2><div class=box>
    <p>username: {target['username']}</p>
    <p>role: {target['role']}</p>
    <p>ssn: {target['ssn']}</p>
    <p>private notes: {target['notes']}</p></div>
    <p>(Now try changing the number in the URL...)</p>""")


@app.route("/admin")
def admin():
    # [VULN] Missing function-level access control:
    #        Any logged-in user (or even anonymous) can load the admin panel.
    #        There is no check that current_user()['role'] == 'admin'.
    #        Fix: require an authenticated admin before rendering this.
    rows = "".join(
        f"<tr><td>{uid}</td><td>{u['username']}</td><td>{u['role']}</td><td>{u['ssn']}</td></tr>"
        for uid, u in USERS.items()
    )
    return page(f"""<h2>Admin — all users</h2>
    <table border=1 cellpadding=6><tr><th>id</th><th>user</th><th>role</th><th>ssn</th></tr>
    {rows}</table><p>If you can see this without being an admin, that's the bug.</p>""")


@app.route("/search")
def search():
    # [VULN] Reflected XSS:
    #        The query is echoed back into the HTML without escaping, so
    #        /search?q=<script>alert(document.domain)</script> executes.
    #        Fix: HTML-escape all user input before rendering (Jinja autoescape,
    #        markupsafe.escape, etc.).
    q = request.args.get("q", "")
    return page(f"""<h2>Search</h2><form><input name=q value="{q}">
    <button>go</button></form><p>You searched for: {q}</p>""")


if __name__ == "__main__":
    # Bound to localhost on purpose. Do not change host to 0.0.0.0.
    print("Bug Hunter Lab running at http://127.0.0.1:5000 (local only)")
    app.run(host="127.0.0.1", port=5000, debug=False)
