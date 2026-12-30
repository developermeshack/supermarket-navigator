# Supermarket Navigator

Pick the products you need and get a walking route from the entrance to the checkout, drawn on a map of the store.

**Built with:** Python, Flask, JavaScript

## Run it

```
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000.

## Test it

```
pytest
```

## How it works

- `store.json` holds the map as a grid, where `#` is a shelf, plus the products and where they are. Change it to describe another store.
- `route.py` uses breadth-first search to find the shortest path between two points. It then visits the nearest remaining product each time.
- `app.py` serves the page and two JSON endpoints: `GET /api/products?q=` and `POST /api/route`.

**Limits:** choosing the nearest product each time is fast, but it doesn't always give the shortest possible trip. The store and products are sample data.
