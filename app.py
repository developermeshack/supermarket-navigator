"""Supermarket Navigator: pick products and get a walking route through the store."""
import json
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from route import plan

app = Flask(__name__)
STORE = json.loads((Path(__file__).parent / "store.json").read_text())
PRODUCTS = {product["name"]: product for product in STORE["products"]}


@app.get("/")
def home():
    return render_template("index.html", store=STORE)


@app.get("/api/products")
def products():
    query = request.args.get("q", "").strip().lower()
    return jsonify([
        product for product in STORE["products"]
        if query in product["name"].lower() or query in product["section"].lower()
    ])


@app.post("/api/route")
def route():
    data = request.get_json(silent=True)
    names = data.get("products") if isinstance(data, dict) else None
    if not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
        return jsonify(error="Send a list of product names."), 400
    names = list(dict.fromkeys(names))
    unknown = [name for name in names if name not in PRODUCTS]
    if unknown:
        return jsonify(error=f"Not in this store: {', '.join(unknown)}"), 404

    stops = [(name, tuple(PRODUCTS[name]["cell"])) for name in names]
    try:
        order, path = plan(STORE["grid"], tuple(STORE["entrance"]), tuple(STORE["checkout"]), stops)
    except ValueError as error:
        return jsonify(error=str(error)), 422
    return jsonify(order=order, path=path, steps=len(path) - 1)


if __name__ == "__main__":
    app.run()
