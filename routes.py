from flask import Blueprint, render_template, request, session, redirect, url_for
import sqlite3
import random
lista_wynikow = []
bp = Blueprint("bpx",__name__)
baza = sqlite3.connect("wyniki.sqlite")
baza2 = baza.cursor()
baza2.execute("""
CREATE TABLE IF NOT EXISTS wyniki (id INTEGER PRIMARY KEY AUTOINCREMENT,
nick TEXT NOT NULL,
wynik INTEGER NOT NULL,
pytanie_1 TEXT NOT NULL,
pytanie_2 TEXT NOT NULL,
pytanie_3 TEXT NOT NULL,
pytanie_4 TEXT NOT NULL,
pytanie_5 TEXT NOT NULL
)
""")
baza.commit()
baza2.execute("SELECT nick, wynik, pytanie_1, pytanie_2, pytanie_3, pytanie_4, pytanie_5 FROM wyniki")
bazax = baza2.fetchall()
lista_wynikow = [{"nick": el[0], "wynik": el[1], "pytanie_1": el[2], "pytanie_2": el[3], "pytanie_3": el[4], "pytanie_4": el[5], "pytanie_5": el[6]} for el in bazax]
baza.close()
def dzialania():
    a = random.randint(0,99)
    b = random.randint(0,99)
    op = ["+", "-", "*", "/"]
    randomop = random.choice(op)
    if randomop == "+":
        odp = a + b
    elif randomop == "-":
        if b > a:
            c = a
            a = b
            b = c
        odp = a - b
    elif randomop == "*":
        while a * b > 200:
            a = random.randint(0, 99)
            b = random.randint(0, 99)
        odp = a * b
    elif randomop == "/":
        while b == 0 or a % b > 0:
            a = random.randint(0, 99)
            b = random.randint(1, 99)
        odp = a // b
    return {"a": a, "b": b, "randomop": randomop, "odp": odp}
@bp.route("/", methods=["GET", "POST"])
def strona_glowna():
    if request.method == "POST":
        nick = request.form.get("nick")
        session["nick"] = nick
        session["nr"] = 0
        session["dzialania"] = [dzialania() for _ in range(6)]
        session["odpowiedzi"] = []
        session["wynik"] = 0
        return redirect(url_for("bpx.konkurs"))
    topka = sorted(lista_wynikow, key=lambda el: el["wynik"], reverse=True)
    return render_template("main.html", topka=topka)
@bp.route("/konkurs", methods=["GET", "POST"])
def konkurs():
    if "nick" not in session:
        return redirect(url_for("bpx.strona_glowna"))
    if request.method == "POST":
        twoja_odp = request.form.get("odpowiedz")
        nr = session["nr"]
        dzialanie = session["dzialania"][nr]
        praw_odp = str(dzialanie["odp"]) == twoja_odp
        if praw_odp:
            session["wynik"] += 1
        session["odpowiedzi"].append({"dzialanie": f"{dzialanie['a']} {dzialanie['randomop']} {dzialanie['b']}",
                                  "twoja_odp": twoja_odp, "praw_odp": praw_odp, "wlasc_odp": dzialanie["odp"]})
    session["nr"] += 1
    if session["nr"] > 5:
        return redirect(url_for("bpx.wynik"))
    nr = session["nr"]
    dzialanie = session["dzialania"][nr]
    dzialaniex = f"{dzialanie['a']} {dzialanie['randomop']} {dzialanie['b']}"
    wynik = session["wynik"]
    return render_template("konkurs.html", dzialaniex=dzialaniex, nr=nr, wynik=wynik)
@bp.route("/wynik", methods=["GET", "POST"])
def wynik():
    global lista_wynikow
    if "nick" not in session:
        return redirect(url_for("bpx.strona_glowna"))
    nick = session["nick"]
    wynik = session["wynik"]
    odpow = session["odpowiedzi"]
    session.clear()
    odpowx = {"nick": nick, "wynik": wynik, "pytanie_1": f"{odpow[0]['dzialanie']} = {odpow[0]['wlasc_odp']}, Twoja odpowiedź: {odpow[0]['twoja_odp']}"
                          ,"pytanie_2": f"{odpow[1]['dzialanie']} = {odpow[1]['wlasc_odp']}, Twoja odpowiedź: {odpow[1]['twoja_odp']}"
                          ,"pytanie_3": f"{odpow[2]['dzialanie']} = {odpow[2]['wlasc_odp']}, Twoja odpowiedź: {odpow[2]['twoja_odp']}"
                          ,"pytanie_4": f"{odpow[3]['dzialanie']} = {odpow[3]['wlasc_odp']}, Twoja odpowiedź: {odpow[3]['twoja_odp']}"
                          ,"pytanie_5": f"{odpow[4]['dzialanie']} = {odpow[4]['wlasc_odp']}, Twoja odpowiedź: {odpow[4]['twoja_odp']}"
                          }
    lista_wynikow.append(odpowx)
    baza = sqlite3.connect("wyniki.sqlite")
    baza2 = baza.cursor()
    baza2.execute("INSERT INTO wyniki (nick, wynik, pytanie_1, pytanie_2, pytanie_3, pytanie_4, pytanie_5) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (odpowx["nick"], odpowx["wynik"], odpowx["pytanie_1"], odpowx["pytanie_2"], odpowx["pytanie_3"], odpowx["pytanie_4"], odpowx["pytanie_5"]))
    baza.commit()
    baza.close()
    return render_template("wynik.html", nick=nick, wynik=wynik, odpowx=odpowx)