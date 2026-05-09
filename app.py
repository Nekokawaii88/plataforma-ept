
from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "ept_secret"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

DB = "database.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS usuarios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        usuario TEXT,
        password TEXT,
        rol TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS evidencias(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        estudiante TEXT,
        grado TEXT,
        titulo TEXT,
        archivo TEXT
    )
    ''')

    conn.commit()
    conn.close()

@app.route("/")
def inicio():
    return render_template("index.html")

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form["nombre"]
        usuario = request.form["usuario"]
        password = request.form["password"]
        rol = request.form["rol"]

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("INSERT INTO usuarios(nombre, usuario, password, rol) VALUES(?,?,?,?)",
                  (nombre, usuario, password, rol))
        conn.commit()
        conn.close()

        flash("Usuario registrado correctamente")
        return redirect("/login")

    return render_template("registro.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        password = request.form["password"]

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT * FROM usuarios WHERE usuario=? AND password=?",
                  (usuario, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["usuario"] = user[1]
            session["rol"] = user[4]

            if user[4] == "docente":
                return redirect("/docente")
            else:
                return redirect("/estudiante")

        flash("Datos incorrectos")

    return render_template("login.html")

@app.route("/estudiante", methods=["GET", "POST"])
def estudiante():
    if "usuario" not in session:
        return redirect("/login")

    if request.method == "POST":
        estudiante = session["usuario"]
        grado = request.form["grado"]
        titulo = request.form["titulo"]

        archivo = request.files["archivo"]
        nombre_archivo = secure_filename(archivo.filename)
        archivo.save(os.path.join(app.config["UPLOAD_FOLDER"], nombre_archivo))

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("INSERT INTO evidencias(estudiante, grado, titulo, archivo) VALUES(?,?,?,?)",
                  (estudiante, grado, titulo, nombre_archivo))
        conn.commit()
        conn.close()

        flash("Evidencia subida correctamente")

    return render_template("estudiante.html")

@app.route("/docente")
def docente():
    if "usuario" not in session:
        return redirect("/login")

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM evidencias")
    evidencias = c.fetchall()
    conn.close()

    return render_template("docente.html", evidencias=evidencias)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
