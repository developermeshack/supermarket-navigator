const $ = (id) => document.getElementById(id);
const store = window.STORE;
const chosen = new Set();
const key = (cell) => cell.join(",");

function drawMap(path = [], stops = []) {
  const walked = new Set(path.map(key));
  const numbers = new Map(
    stops.map((name, i) => [key(store.products.find((p) => p.name === name).cell), i + 1])
  );
  const map = $("map");
  map.style.gridTemplateColumns = `repeat(${store.grid[0].length}, 1fr)`;
  map.replaceChildren();
  store.grid.forEach((line, row) => {
    [...line].forEach((symbol, col) => {
      const id = key([row, col]);
      const cell = document.createElement("span");
      if (symbol === "#") cell.className = "shelf";
      else if (walked.has(id)) cell.className = "walked";
      if (numbers.has(id)) {
        cell.className = "stop";
        cell.textContent = numbers.get(id);
      }
      if (id === key(store.entrance)) cell.textContent = "In";
      if (id === key(store.checkout)) cell.textContent = "Pay";
      map.append(cell);
    });
  });
}

async function search() {
  const query = $("search").value;
  const response = await fetch(`/api/products?q=${encodeURIComponent(query)}`);
  const products = await response.json();
  if (query !== $("search").value) return; // a newer search has started
  $("products").replaceChildren(
    ...products.map((product) => {
      const label = document.createElement("label");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = chosen.has(product.name);
      box.addEventListener("change", () => {
        box.checked ? chosen.add(product.name) : chosen.delete(product.name);
      });
      label.append(box, ` ${product.name} (${product.section})`);
      const item = document.createElement("li");
      item.append(label);
      return item;
    })
  );
}

async function showRoute() {
  const response = await fetch("/api/route", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ products: [...chosen] }),
  });
  const data = await response.json();
  $("order").replaceChildren();
  if (!response.ok) {
    $("status").textContent = chosen.size ? data.error : "Tick at least one product.";
    drawMap();
    return;
  }
  $("status").textContent = `${data.steps} steps in total.`;
  data.order.forEach((name) => {
    const item = document.createElement("li");
    item.textContent = name;
    $("order").append(item);
  });
  drawMap(data.path, data.order);
}

$("search").addEventListener("input", search);
$("go").addEventListener("click", showRoute);
drawMap();
search();
