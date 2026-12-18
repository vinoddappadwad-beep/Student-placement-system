from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from database import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = "change_this_secret_key_in_production"

init_db()


@app.route("/")
def index():
    conn = get_db_connection()
    jobs = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", jobs=jobs)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        department = request.form["department"].strip()
        cgpa = float(request.form.get("cgpa", 0.0) or 0.0)

        hashed_pw = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute(
                """
                INSERT INTO users (name, email, password, department, cgpa)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, email, hashed_pw, department, cgpa),
            )
            conn.commit()
            flash("Registration Successful! Please Login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("This email is already registered.", "error")
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash(f"WELL COME👋, {user['name']}!", "success🎉")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have successfully logout.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please login first to view the dashboard.", "error")
        return redirect(url_for("login"))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    jobs = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    applied_rows = conn.execute(
        """
        SELECT a.id, a.status, a.applied_at, j.company_name, j.job_role, j.package_lpa
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE a.user_id = ?
        ORDER BY a.applied_at DESC
        """,
        (session["user_id"],),
    ).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        user=user,
        jobs=jobs,
        applications=applied_rows,
    )


@app.route("/update-profile", methods=["POST"])
def update_profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    department = request.form["department"].strip()
    cgpa = float(request.form["cgpa"])

    conn = get_db_connection()
    conn.execute(
        "UPDATE users SET department = ?, cgpa = ? WHERE id = ?",
        (department, cgpa, session["user_id"]),
    )
    conn.commit()
    conn.close()

    flash("Profile information updated successfully!", "success")
    return redirect(url_for("dashboard"))


@app.route("/apply/<int:job_id>", methods=["POST"])
def apply_job(job_id):
    if "user_id" not in session:
        return jsonify({"ok": False, "message": "please login first."}), 401

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    job = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()

    if not job:
        conn.close()
        return jsonify({"ok": False, "message": "No job opportunities found."}), 404

    if user["cgpa"] < job["min_cgpa"]:
        conn.close()
        return jsonify({
            "ok": False,
            "message": f"Minimum required for this position {job['min_cgpa']} CGPA is important. (YOUR CGPA: {user['cgpa']})."
        }), 400

    try:
        conn.execute(
            "INSERT INTO applications (user_id, job_id) VALUES (?, ?)",
            (user["id"], job_id),
        )
        conn.commit()
        conn.close()
        return jsonify({"ok": True, "message": f"{job['company_name']} Appliction submitted successfully!"})
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"ok": False, "message": "You have already applied for this position"}), 409


if __name__ == "_main_":
    app.run(debug=True)