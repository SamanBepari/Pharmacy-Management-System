from flask import Flask, render_template, request, redirect, url_for
import pyodbc

app = Flask(__name__)

SERVER = "DESKTOP-JB5MOBB\\SQLEXPRESS"
DATABASE = "pharmacy_db"


# ------------------ CREATE DATABASE IF NOT EXISTS ------------------
def create_database():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER};"
        "DATABASE=master;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"""
        IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = '{DATABASE}')
        CREATE DATABASE {DATABASE}
    """)

    conn.close()


# ------------------ CREATE TABLE IF NOT EXISTS ------------------
def create_table():
    conn = db_connection()
    cur = conn.cursor()

    cur.execute("""
        IF NOT EXISTS (
            SELECT * FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_NAME = 'medicines'
        )
        CREATE TABLE medicines (
            id INT IDENTITY(1,1) PRIMARY KEY,
            ref_no VARCHAR(50),
            company_name VARCHAR(100),
            medicine_type VARCHAR(100),
            medicine_name VARCHAR(100),
            lot_no VARCHAR(50),
            issue_date DATE,
            exp_date DATE,
            uses VARCHAR(255),
            side_effect VARCHAR(255),
            precautions VARCHAR(255),
            dosage VARCHAR(100),
            price DECIMAL(10,2),
            product_qty INT
        )
    """)

    conn.commit()
    conn.close()


# ------------------ NORMAL DB CONNECTION ------------------
def db_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )


# 🔥 AUTO SETUP ON START
create_database()
create_table()


# ------------------ ROUTES ------------------

@app.route("/")
def index():
    conn = db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM medicines ORDER BY id DESC")
    medicines = cur.fetchall()
    conn.close()
    return render_template("index.html", medicines=medicines, edit=None)


@app.route("/edit/<int:id>")
def edit(id):
    conn = db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM medicines WHERE id=?", (id,))
    edit_data = cur.fetchone()

    cur.execute("SELECT * FROM medicines ORDER BY id DESC")
    medicines = cur.fetchall()
    conn.close()

    return render_template("index.html", medicines=medicines, edit=edit_data)


@app.route("/add", methods=["POST"])
def add():
    d = request.form
    conn = db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO medicines
        (ref_no, company_name, medicine_type, medicine_name, lot_no,
         issue_date, exp_date, uses, side_effect, precautions,
         dosage, price, product_qty)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        d["ref_no"], d["company"], d["type"], d["name"], d["lot"],
        d["issue"], d["exp"], d["uses"], d["side"],
        d["precaution"], d["dosage"], d["price"], d["qty"]
    ))

    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    d = request.form
    conn = db_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE medicines SET
        ref_no=?, company_name=?, medicine_type=?, medicine_name=?,
        lot_no=?, issue_date=?, exp_date=?, uses=?, side_effect=?,
        precautions=?, dosage=?, price=?, product_qty=?
        WHERE id=?
    """, (
        d["ref_no"], d["company"], d["type"], d["name"], d["lot"],
        d["issue"], d["exp"], d["uses"], d["side"],
        d["precaution"], d["dosage"], d["price"], d["qty"], id
    ))

    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:id>")
def delete(id):
    conn = db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM medicines WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)