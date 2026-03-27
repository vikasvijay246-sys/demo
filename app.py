from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)

# In-memory "database"
items = {}
counter = 1

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Flask CRUD</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap" rel="stylesheet"/>
  <style>
    :root {
      --bg: #0d0d0d;
      --surface: #161616;
      --border: #2a2a2a;
      --accent: #00e5a0;
      --accent-dim: #00e5a020;
      --text: #e8e8e8;
      --muted: #666;
      --danger: #ff4d4d;
      --warn: #ffa500;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'IBM Plex Sans', sans-serif;
      min-height: 100vh;
      padding: 2rem;
    }
    header {
      border-bottom: 1px solid var(--border);
      padding-bottom: 1.5rem;
      margin-bottom: 2rem;
      display: flex;
      align-items: baseline;
      gap: 1rem;
    }
    header h1 {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 1.6rem;
      color: var(--accent);
      letter-spacing: -0.5px;
    }
    header span {
      font-size: 0.78rem;
      color: var(--muted);
      font-family: 'IBM Plex Mono', monospace;
    }
    .layout { display: grid; grid-template-columns: 380px 1fr; gap: 2rem; }
    @media(max-width: 800px) { .layout { grid-template-columns: 1fr; } }
    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 1.5rem;
    }
    .panel h2 {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.85rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 2px;
      margin-bottom: 1.2rem;
    }
    label {
      display: block;
      font-size: 0.78rem;
      color: var(--muted);
      font-family: 'IBM Plex Mono', monospace;
      margin-bottom: 0.35rem;
      text-transform: uppercase;
      letter-spacing: 1px;
    }
    input, textarea {
      width: 100%;
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 0.65rem 0.8rem;
      border-radius: 3px;
      font-family: 'IBM Plex Sans', sans-serif;
      font-size: 0.9rem;
      margin-bottom: 1rem;
      transition: border-color 0.15s;
      outline: none;
    }
    input:focus, textarea:focus { border-color: var(--accent); }
    textarea { resize: vertical; min-height: 80px; }
    .btn-row { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-top: 0.5rem; }
    button {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.8rem;
      font-weight: 600;
      padding: 0.6rem 1.2rem;
      border-radius: 3px;
      border: none;
      cursor: pointer;
      transition: opacity 0.15s, transform 0.1s;
      letter-spacing: 0.5px;
    }
    button:hover { opacity: 0.85; }
    button:active { transform: scale(0.97); }
    .btn-primary { background: var(--accent); color: #000; }
    .btn-secondary { background: transparent; color: var(--accent); border: 1px solid var(--accent); }
    .btn-danger { background: transparent; color: var(--danger); border: 1px solid var(--danger); }
    .btn-warn { background: transparent; color: var(--warn); border: 1px solid var(--warn); }
    /* Table */
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
    thead tr { border-bottom: 1px solid var(--border); }
    th {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.72rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 1.5px;
      padding: 0.6rem 0.8rem;
      text-align: left;
    }
    td { padding: 0.75rem 0.8rem; border-bottom: 1px solid var(--border); vertical-align: middle; }
    tr:last-child td { border-bottom: none; }
    tr:hover td { background: var(--accent-dim); }
    .id-badge {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.75rem;
      color: var(--accent);
      background: var(--accent-dim);
      padding: 2px 8px;
      border-radius: 2px;
    }
    .actions { display: flex; gap: 0.4rem; }
    .actions button { padding: 0.35rem 0.7rem; font-size: 0.72rem; }
    .empty {
      text-align: center;
      padding: 3rem;
      color: var(--muted);
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.85rem;
    }
    .toast {
      position: fixed; bottom: 1.5rem; right: 1.5rem;
      background: var(--surface);
      border: 1px solid var(--accent);
      color: var(--accent);
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.82rem;
      padding: 0.7rem 1.2rem;
      border-radius: 4px;
      opacity: 0;
      transition: opacity 0.3s;
      pointer-events: none;
      z-index: 999;
    }
    .toast.show { opacity: 1; }
    .modal-backdrop {
      display: none;
      position: fixed; inset: 0;
      background: #00000088;
      z-index: 100;
      align-items: center;
      justify-content: center;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 2rem;
      width: 400px;
      max-width: 95vw;
    }
    .modal h3 {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.9rem;
      color: var(--warn);
      margin-bottom: 1.2rem;
    }
    .modal .btn-row { margin-top: 1.5rem; }
    .stats-bar {
      display: flex; gap: 1.5rem;
      margin-bottom: 1.5rem;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.8rem;
      color: var(--muted);
    }
    .stats-bar span b { color: var(--accent); }
  </style>
</head>
<body>
  <header>
    <h1>// CRUD_APP</h1>
    <span>flask · in-memory store</span>
  </header>

  <div class="layout">
    <!-- Form Panel -->
    <div class="panel">
      <h2 id="form-mode-label">➕ New Item</h2>
      <label>Name *</label>
      <input type="text" id="field-name" placeholder="e.g. Widget Alpha" />
      <label>Description</label>
      <textarea id="field-desc" placeholder="Optional description..."></textarea>
      <label>Category</label>
      <input type="text" id="field-cat" placeholder="e.g. hardware" />
      <input type="hidden" id="edit-id" />
      <div class="btn-row">
        <button class="btn-primary" onclick="submitForm()">SUBMIT</button>
        <button class="btn-secondary" onclick="resetForm()">RESET</button>
      </div>
    </div>

    <!-- List Panel -->
    <div class="panel">
      <h2>📋 Records</h2>
      <div class="stats-bar">
        <span>Total: <b id="stat-count">0</b></span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th><th>Name</th><th>Description</th><th>Category</th><th>Created</th><th>Actions</th>
            </tr>
          </thead>
          <tbody id="items-body">
            <tr><td colspan="6" class="empty">No records yet. Add one →</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- Delete confirmation modal -->
  <div class="modal-backdrop" id="modal">
    <div class="modal">
      <h3>⚠ Confirm Delete</h3>
      <p style="font-size:0.88rem;color:var(--text)">Delete item <b id="modal-item-name" style="color:var(--danger)"></b>? This cannot be undone.</p>
      <div class="btn-row">
        <button class="btn-danger" onclick="confirmDelete()">DELETE</button>
        <button class="btn-secondary" onclick="closeModal()">CANCEL</button>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    let pendingDeleteId = null;

    async function fetchItems() {
      const res = await fetch('/api/items');
      const data = await res.json();
      const tbody = document.getElementById('items-body');
      document.getElementById('stat-count').textContent = data.length;
      if (!data.length) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty">No records yet. Add one →</td></tr>';
        return;
      }
      tbody.innerHTML = data.map(item => `
        <tr>
          <td><span class="id-badge">#${item.id}</span></td>
          <td><b>${esc(item.name)}</b></td>
          <td style="color:var(--muted);max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(item.description || '—')}</td>
          <td style="font-family:'IBM Plex Mono',monospace;font-size:0.78rem">${esc(item.category || '—')}</td>
          <td style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:var(--muted)">${item.created_at}</td>
          <td>
            <div class="actions">
              <button class="btn-warn" onclick="editItem(${item.id})">EDIT</button>
              <button class="btn-danger" onclick="openModal(${item.id}, '${esc(item.name)}')">DEL</button>
            </div>
          </td>
        </tr>`).join('');
    }

    async function submitForm() {
      const name = document.getElementById('field-name').value.trim();
      const description = document.getElementById('field-desc').value.trim();
      const category = document.getElementById('field-cat').value.trim();
      const editId = document.getElementById('edit-id').value;
      if (!name) { toast('Name is required', true); return; }

      const payload = { name, description, category };
      let res;
      if (editId) {
        res = await fetch(`/api/items/${editId}`, { method: 'PUT', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload) });
        toast(res.ok ? 'Item updated ✓' : 'Update failed');
      } else {
        res = await fetch('/api/items', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload) });
        toast(res.ok ? 'Item created ✓' : 'Create failed');
      }
      if (res.ok) { resetForm(); fetchItems(); }
    }

    async function editItem(id) {
      const res = await fetch(`/api/items/${id}`);
      const item = await res.json();
      document.getElementById('field-name').value = item.name;
      document.getElementById('field-desc').value = item.description || '';
      document.getElementById('field-cat').value = item.category || '';
      document.getElementById('edit-id').value = id;
      document.getElementById('form-mode-label').textContent = `✏️ Edit Item #${id}`;
      window.scrollTo({top: 0, behavior: 'smooth'});
    }

    function openModal(id, name) {
      pendingDeleteId = id;
      document.getElementById('modal-item-name').textContent = name;
      document.getElementById('modal').classList.add('open');
    }

    function closeModal() {
      pendingDeleteId = null;
      document.getElementById('modal').classList.remove('open');
    }

    async function confirmDelete() {
      if (!pendingDeleteId) return;
      const res = await fetch(`/api/items/${pendingDeleteId}`, { method: 'DELETE' });
      toast(res.ok ? 'Item deleted' : 'Delete failed');
      closeModal();
      fetchItems();
    }

    function resetForm() {
      ['field-name','field-desc','field-cat','edit-id'].forEach(id => document.getElementById(id).value = '');
      document.getElementById('form-mode-label').textContent = '➕ New Item';
    }

    function esc(str) {
      return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }

    let toastTimer;
    function toast(msg, isErr) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.style.borderColor = isErr ? 'var(--danger)' : 'var(--accent)';
      el.style.color = isErr ? 'var(--danger)' : 'var(--accent)';
      el.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => el.classList.remove('show'), 2500);
    }

    fetchItems();
  </script>
</body>
</html>
"""

# ─── Routes ───────────────────────────────────────────────

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

# CREATE
@app.route("/api/items", methods=["POST"])
def create_item():
    global counter
    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "name is required"}), 400
    item = {
        "id": counter,
        "name": data["name"],
        "description": data.get("description", ""),
        "category": data.get("category", ""),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    items[counter] = item
    counter += 1
    return jsonify(item), 201

# READ ALL
@app.route("/api/items", methods=["GET"])
def get_items():
    return jsonify(list(items.values()))

# READ ONE
@app.route("/api/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = items.get(item_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify(item)

# UPDATE
@app.route("/api/items/<int:item_id>", methods=["PUT"])
def update_item(item_id):
    item = items.get(item_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    if data.get("name"):
        item["name"] = data["name"]
    if "description" in data:
        item["description"] = data["description"]
    if "category" in data:
        item["category"] = data["category"]
    return jsonify(item)

# DELETE
@app.route("/api/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    if item_id not in items:
        return jsonify({"error": "Not found"}), 404
    del items[item_id]
    return jsonify({"message": f"Item {item_id} deleted"})


if __name__ == "__main__":
    app.run(debug=True)
