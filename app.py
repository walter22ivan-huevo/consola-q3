import os, socket, re, random, string
from flask import Flask, request, redirect, session, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cambia-esto-123")

SERVER_IP = os.environ.get("SERVER_IP", "TU-IP-ACA")
SERVER_PORT = int(os.environ.get("SERVER_PORT", "27960"))
RCON = os.environ.get("RCON_PASSWORD", "")
PIN = os.environ.get("ADMIN_PIN", "1234")

def rcon(cmd, timeout=3):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(timeout)
        pkt = b"\xff\xff\xff\xff" + f"rcon {RCON} {cmd}".encode()
        s.sendto(pkt, (SERVER_IP, SERVER_PORT))
        data = b""
        try:
            while True:
                chunk, _ = s.recvfrom(8192)
                data += chunk
                if len(chunk) < 8192:
                    break
        except socket.timeout:
            pass
        s.close()
        txt = data.decode(errors="ignore")
        txt = txt.replace("\xff\xff\xff\xffprint\n", "").replace("\xff\xff\xff\xffprint", "")
        return txt
    except Exception as e:
        return f"ERROR: {e}"

HTML = """
<h2>Consola Q3 - {{ip}}</h2>
{% if msg %}<p><b>{{msg}}</b></p>{% endif %}
<p><b>Jugadores:</b></p>
<pre>{{status}}</pre>
<form method="post" action="/cmd"><input name="cmd" placeholder="Ej: kick 3 o say Hola" style="width:80%"><button>Enviar</button></form>
<form method="post" action="/kick"><input name="num" placeholder="N° jugador" style="width:40%"><button>Kick</button></form>
<form method="post" action="/cmd"><input type="hidden" name="cmd" value="status"><button>Actualizar STATUS</button></form>
<br><a href="/logout">Salir</a>
"""

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form.get("pin") == PIN:
            session["ok"] = True
            return redirect("/panel")
        return "PIN incorrecto <a href='/'>Volver</a>"
    return '<h2>Consola Q3</h2><form method="post"><input name="pin" placeholder="PIN" type="password"><button>Entrar</button></form>'

@app.route("/panel")
def panel():
    if not session.get("ok"): return redirect("/")
    st = rcon("status")
    return render_template_string(HTML, ip=SERVER_IP, status=st, msg=request.args.get("msg",""))

@app.route("/cmd", methods=["POST"])
def cmd():
    if not session.get("ok"): return redirect("/")
    c = request.form.get("cmd","")
    out = rcon(c)
    return redirect(f"/panel?msg={out[:200]}")

@app.route("/kick", methods=["POST"])
def kick():
    if not session.get("ok"): return redirect("/")
    n = request.form.get("num","")
    out = rcon(f"kick {n}")
    return redirect(f"/panel?msg={out[:200]}")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
