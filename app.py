from flask import Flask, render_template, request, url_for
import math
import json

app = Flask(__name__)

# ---------------------------
# CASO 1 
# ---------------------------
CASE1_POS = [0, 1, 2, 3, 4]
CASE1 = {
    "params": {
        "t": 0.30,      # m
        "b": 1.0,       # m
        "E": 210e9,     # Pa
        "alpha": 12e-6, # 1/°C
        "Tref": 20,     # °C
        "h": 1,         # m
    },
    "Ttop": [35, 33, 30, 28, 27],
    "Tbot": [30, 29, 28, 27, 26],
    "Tavg": [32.5, 31, 29, 27.5, 26.5],
    "dTdy": [16.67, 13.33, 6.67, 3.33, 3.33],                   # °C/m
    "kappa": [-2.0e-4, -1.6e-4, -0.8e-4, -0.4e-4, -0.4e-4],     # 1/m
    "M": [-94500, -75600, -37800, -18900, -18900],              # N·m por metro
}

def build_case1_rows():
    rows = []
    for i, x in enumerate(CASE1_POS):
        rows.append({
            "x": x,
            "Ttop": CASE1["Ttop"][i],
            "Tbot": CASE1["Tbot"][i],
            "Tavg": CASE1["Tavg"][i],
            "dTdy": CASE1["dTdy"][i],
            "kappa": CASE1["kappa"][i],
            "M": CASE1["M"][i]
        })
    return rows

# ---------------------------
# CASO 2 (Integración numérica)
# T(x) = 30 + 5 x^2 e^{-x/2}   en [0, L], L=5
# ---------------------------
def Tfun(x: float) -> float:
    return 30.0 + 5.0 * (x**2) * math.exp(-x / 2.0)

def build_table_case2(n: int, L: float = 5.0):
    n = max(2, int(n))
    h = L / n
    rows = []
    for i in range(n + 1):
        x = i * h
        rows.append({"x": round(x, 6), "T": round(Tfun(x), 4)})
    return h, rows

def trapecio_compuesto(rows, h):
    n = len(rows) - 1
    s = rows[0]["T"] + rows[n]["T"]
    for i in range(1, n):
        s += 2.0 * rows[i]["T"]
    return (h / 2.0) * s

def simpson13_compuesto(rows, h):
    n = len(rows) - 1
    if n % 2 != 0:
        return None
    s0 = rows[0]["T"] + rows[n]["T"]
    s4 = 0.0
    s2 = 0.0
    for i in range(1, n):
        if i % 2 == 1:
            s4 += rows[i]["T"]
        else:
            s2 += rows[i]["T"]
    return (h / 3.0) * (s0 + 4.0 * s4 + 2.0 * s2)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/caso1")
def caso1():
    rows = build_case1_rows()
    # Preparar datos para Chart.js
    chart_labels = [r["x"] for r in rows]
    chart_ttop = [r["Ttop"] for r in rows]
    chart_tbot = [r["Tbot"] for r in rows]
    chart_dTdy = [r["dTdy"] for r in rows]
    chart_M = [r["M"] for r in rows]

    return render_template(
        "caso1.html",
        params=CASE1["params"],
        rows=rows,
        chart_labels=json.dumps(chart_labels),
        chart_ttop=json.dumps(chart_ttop),
        chart_tbot=json.dumps(chart_tbot),
        chart_dTdy=json.dumps(chart_dTdy),
        chart_M=json.dumps(chart_M),
    )


@app.route("/caso2")
def caso2():
    try:
        n = int(request.args.get("n", "10"))
    except ValueError:
        n = 10
    L = 5.0
    h, rows = build_table_case2(n, L=L)
    Itrap = trapecio_compuesto(rows, h)
    Isimp = simpson13_compuesto(rows, h)
    Tprom_trap = Itrap / L
    Tprom_simp = (Isimp / L) if Isimp is not None else None

    chart_labels = [r["x"] for r in rows]
    chart_T = [r["T"] for r in rows]

    return render_template(
        "caso2.html",
        n=n, L=L, h=h,
        rows=rows,
        Itrap=Itrap, Isimp=Isimp,
        Tprom_trap=Tprom_trap, Tprom_simp=Tprom_simp,
        chart_labels=json.dumps(chart_labels),
        chart_T=json.dumps(chart_T),
    )


if __name__ == "__main__":
    # app.run(debug=True)  # Descomenta para desarrollo local
    # Bind 0.0.0.0 si lo vas a correr en un VPS
    app.run(host="0.0.0.0", port=5000, debug=True)
