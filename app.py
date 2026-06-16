from flask import Flask, render_template, request, redirect, session
from datetime import datetime
import sqlite3
import os

app = Flask(__name__) 

app.secret_key = "NCB_ARCHIVE_2025"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# إنشاء قاعدة البيانات والجداول
def create_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incoming_mail (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch TEXT,
        reference_number TEXT,
        mail_date TEXT,
        sender TEXT,
        subject TEXT,
        notes TEXT,
        attachment TEXT
    )
    """)

    cursor.execute("""
CREATE TABLE IF NOT EXISTS outgoing_mail (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    branch TEXT,
    reference_number TEXT,
    mail_date TEXT,
    sender TEXT,
    subject TEXT,
    notes TEXT,
    attachment TEXT
)
""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_name TEXT,
        employee_number TEXT,
        branch TEXT,
        attachment TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS circulars (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reference_number TEXT,
        subject TEXT,
        attachment TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch TEXT,
        report_number TEXT,
        subject TEXT,
        attachment TEXT
    )
    """)


    conn.commit()
    conn.close()

create_database()

# الصفحة الرئيسية
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "ncbncb" and password == "Ncb13950":

            session["logged_in"] = True

            return redirect("/home")

    return render_template("login.html")

@app.route("/home")
def home():

    if not session.get("logged_in"):
        return redirect("/")

    return render_template("index.html")

# البريد الوارد
@app.route("/incoming")
def incoming():
    return render_template("incoming.html")

@app.route("/outgoing")
def outgoing():
    return render_template("outgoing.html")

@app.route("/employees", methods=["GET", "POST"])
def employees():

    if request.method == "POST":

        employee_name = request.form.get("employee_name")
        employee_number = request.form.get("employee_number")
        branch = request.form.get("branch")

        attachment_name = ""

        file = request.files.get("attachment")
        if file and file.filename:

            attachment_name = file.filename
            file.save(os.path.join("uploads", attachment_name))

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO employees
            (
                employee_name,
                employee_number,
                branch,
                attachment
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                employee_name,
                employee_number,
                branch,
                attachment_name
            )
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    search = request.args.get("search", "")

    if search:

        cursor.execute(
            """
            SELECT id,
                   employee_name,
                   employee_number,
                   branch,
                   attachment
            FROM employees
            WHERE employee_number LIKE ?
            ORDER BY id DESC
            """,
            (f"%{search}%",)
        )

    else:

        cursor.execute(
            """
            SELECT id,
                   employee_name,
                   employee_number,
                   branch,
                   attachment
            FROM employees
            ORDER BY id DESC
            """
        )

    employees_list = cursor.fetchall()

    conn.close()

    return render_template(
    "employees.html",
    employees_list=employees_list,
    search=search
)


@app.route("/outgoing_branch/<branch_name>", methods=["GET", "POST"])
def outgoing_branch(branch_name):

    if request.method == "POST":

        reference_number = request.form.get("reference_number")
        sender = request.form.get("sender")
        subject = request.form.get("subject")
        notes = request.form.get("notes")

        mail_date = datetime.now().strftime("%Y-%m-%d %H:%M")

        attachment_name = ""

        file = request.files.get("attachment")
        if file and file.filename:

            attachment_name = file.filename

            print("FILE =", attachment_name)

            save_path = os.path.join("uploads", attachment_name)

            print("SAVE TO =", save_path)

            file.save(save_path)

            print("FILE SAVED")
       

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            """
           INSERT INTO outgoing_mail
            (
                branch,
                reference_number,
                mail_date,
                sender,
                subject,
                notes,
                attachment
            )
            VALUES
            (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                branch_name,
                reference_number,
                mail_date,
                sender,
                subject,
                notes,
                attachment_name
            )
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    search = request.args.get("search", "")

    if search:

        cursor.execute(
            """
            SELECT id,
                   reference_number,
                   mail_date,
                   sender,
                   subject,
                   attachment
            FROM outgoing_mail
            WHERE branch = ?
            AND (
                reference_number LIKE ?
                OR subject LIKE ?
            )
            ORDER BY id DESC
            """,
            (
                branch_name,
                f"%{search}%",
                f"%{search}%"
            )
        )

    else:

        cursor.execute(
            """
           SELECT id,
                  reference_number,
                  mail_date,
                  sender,
                  subject,
                  attachment
            FROM outgoing_mail
            WHERE branch = ?
            ORDER BY id DESC
            """,
            (branch_name,)
        )

    mails = cursor.fetchall()

    conn.close()

    return render_template(
    "branch.html",
    branch_name=branch_name,
    mails=mails,
    search=search,
    page_title="البريد الصادر",
    delete_url="/delete_outgoing"
)

@app.route("/branch/<branch_name>", methods=["GET", "POST"])
def branch(branch_name):

    if request.method == "POST":

        reference_number = request.form.get("reference_number")
        sender = request.form.get("sender")
        subject = request.form.get("subject")
        notes = request.form.get("notes")

        mail_date = datetime.now().strftime("%Y-%m-%d %H:%M")

        attachment_name = ""

        file = request.files.get("attachment")
        if file and file.filename:

            attachment_name = file.filename

            print("FILE =", attachment_name)

            save_path = os.path.join("uploads", attachment_name)

            print("SAVE TO =", save_path)

            file.save(save_path)

            print("FILE SAVED")
       

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO incoming_mail
            (
                branch,
                reference_number,
                mail_date,
                sender,
                subject,
                notes,
                attachment
            )
            VALUES
            (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                branch_name,
                reference_number,
                mail_date,
                sender,
                subject,
                notes,
                attachment_name
            )
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    search = request.args.get("search", "")

    if search:

        cursor.execute(
            """
            SELECT id,
                   reference_number,
                   mail_date,
                   sender,
                   subject,
                   attachment
            FROM incoming_mail
            WHERE branch = ?
            AND (
                reference_number LIKE ?
                OR subject LIKE ?
            )
            ORDER BY id DESC
            """,
            (
                branch_name,
                f"%{search}%",
                f"%{search}%"
            )
        )

    else:

        cursor.execute(
            """
           SELECT id,
                  reference_number,
                  mail_date,
                  sender,
                  subject,
                  attachment
            FROM incoming_mail
            WHERE branch = ?
            ORDER BY id DESC
            """,
            (branch_name,)
        )

    mails = cursor.fetchall()

    conn.close()

    return render_template(
    "branch.html",
    branch_name=branch_name,
    mails=mails,
    search=search,
    page_title="البريد الوارد",
    delete_url="/delete"
)
@app.route("/uploads/<filename>")
def uploaded_file(filename):

    from flask import send_from_directory
    return send_from_directory("uploads", filename)
    
@app.route("/delete/<int:mail_id>")
def delete_mail(mail_id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM incoming_mail WHERE id = ?",
        (mail_id,)
    )

    conn.commit()
    conn.close()

    from flask import redirect, request
    return redirect(request.referrer)
@app.route("/delete_outgoing/<int:mail_id>")
def delete_outgoing(mail_id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM outgoing_mail WHERE id = ?",
        (mail_id,)
    )

    print("DELETED ID =", mail_id)
    print("ROWS =", cursor.rowcount)

    conn.commit()
    conn.close()

    from flask import redirect, request
    return redirect(request.referrer)
    
@app.route("/delete_employee/<int:employee_id>")
def delete_employee(employee_id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employees WHERE id = ?",
        (employee_id,)
    )

    conn.commit()
    conn.close()

@app.route("/audit")
def audit():
    return render_template("audit.html")

@app.route("/circulars", methods=["GET", "POST"])
def circulars():

    if request.method == "POST":

        reference_number = request.form.get("reference_number")
        subject = request.form.get("subject")

        attachment_name = ""

        file = request.files.get("attachment")
        if file and file.filename:

            attachment_name = file.filename
            file.save(os.path.join("uploads", attachment_name))

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO circulars
            (
                reference_number,
                subject,
                attachment
            )
            VALUES (?, ?, ?)
            """,
            (
                reference_number,
                subject,
                attachment_name
            )
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id,
           reference_number,
           subject,
           attachment
    FROM circulars
    ORDER BY id DESC
    """)

    circulars_list = cursor.fetchall()

    conn.close()

    return render_template(
        "circulars.html",
        circulars_list=circulars_list
    )

@app.route("/delete_circular/<int:id>")
def delete_circular(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM circulars WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/circulars")

@app.route("/reports")
def reports():

    return render_template("reports.html")

@app.route("/report_branch/<branch_name>", methods=["GET", "POST"])
def report_branch(branch_name):

    if request.method == "POST":

        report_number = request.form.get("report_number")
        subject = request.form.get("subject")

        attachment_name = ""

        file = request.files.get("attachment")
        if file and file.filename:

            attachment_name = file.filename
            file.save(os.path.join("uploads", attachment_name))

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO reports
            (
                branch,
                report_number,
                subject,
                attachment
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                branch_name,
                report_number,
                subject,
                attachment_name
            )
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id,
               report_number,
               subject,
               attachment
        FROM reports
        WHERE branch = ?
        ORDER BY id DESC
        """,
        (branch_name,)
    )

    reports_list = cursor.fetchall()

    conn.close()

    return render_template(
        "report_branch.html",
        branch_name=branch_name,
        reports_list=reports_list
    )

@app.route("/delete_report/<int:id>")
def delete_report(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM reports WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(request.referrer)

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
