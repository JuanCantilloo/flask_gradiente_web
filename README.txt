# Web dinámica – Gradiente térmico en viga (Flask + Bootstrap)

## Cómo ejecutar
```bash
cd flask_gradiente_web
python3 -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Luego abre http://127.0.0.1:5000

## Rutas
- `/` inicio
- `/caso1` Derivadas finitas (gráficas Ttop/Tbot, dT/dy y M(x), tabla)
- `/caso2?n=10` Integración numérica (Trapecio y Simpson 1/3); ajusta `n` en el formulario

## Notas
- Los valores del Caso 1 provienen directamente del documento.
- En el Caso 2, los cálculos se hacen en el servidor y se muestran con Chart.js.
