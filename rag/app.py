import os
from typing import Optional

import chromadb
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel


CHROMA_HOST = os.getenv("CHROMA_HOST", "chroma")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION", "rag_memory")

app = FastAPI(title="RAG Admin UI")

client = chromadb.HttpClient(
    host=CHROMA_HOST,
    port=CHROMA_PORT,
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"description": "Memoria RAG para Ollama"}
)


class AddItemRequest(BaseModel):
    id: str
    text: str
    source: Optional[str] = "manual"


class SearchRequest(BaseModel):
    query: str
    n_results: int = 3


@app.get("/", response_class=HTMLResponse)
def ui():
    return """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>RAG Admin - ChromaDB</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 30px; background: #111; color: #eee; }
    h1, h2 { color: #fff; }
    input, textarea { width: 100%; padding: 10px; margin: 6px 0 12px; background: #222; color: #eee; border: 1px solid #444; border-radius: 6px; }
    textarea { min-height: 110px; }
    button { padding: 10px 14px; border: 0; border-radius: 6px; cursor: pointer; margin-right: 8px; }
    .add { background: #2e7d32; color: white; }
    .delete { background: #b71c1c; color: white; }
    .search { background: #1565c0; color: white; }
    .card { background: #1b1b1b; padding: 14px; border-radius: 10px; margin: 12px 0; border: 1px solid #333; }
    .id { color: #90caf9; font-weight: bold; }
    .meta { color: #aaa; font-size: 13px; }
    pre { white-space: pre-wrap; background: #090909; padding: 12px; border-radius: 8px; }
  </style>
</head>
<body>
  <h1>RAG Admin - ChromaDB</h1>

  <h2>Agregar dato</h2>
  <input id="docId" placeholder="ID. Ej: video3-lab-info">
  <textarea id="docText" placeholder="Texto que querés guardar en la memoria RAG"></textarea>
  <input id="docSource" placeholder="Source. Ej: manual, video3, nota, doc">
  <button class="add" onclick="addItem()">Agregar / Actualizar</button>

  <h2>Buscar contexto</h2>
  <input id="query" placeholder="Pregunta. Ej: ¿Cuál es el objetivo del video 3?">
  <button class="search" onclick="searchItems()">Buscar</button>
  <pre id="searchResult"></pre>

  <h2>Documentos existentes</h2>
  <button onclick="loadItems()">Recargar</button>
  <div id="items"></div>

<script>
async function loadItems() {
  const res = await fetch('/api/items');
  const data = await res.json();
  const container = document.getElementById('items');
  container.innerHTML = '';

  if (!data.items.length) {
    container.innerHTML = '<p>No hay documentos cargados.</p>';
    return;
  }

  data.items.forEach(item => {
    const div = document.createElement('div');
    div.className = 'card';

    const id = document.createElement('div');
    id.className = 'id';
    id.textContent = item.id;

    const meta = document.createElement('div');
    meta.className = 'meta';
    meta.textContent = 'source: ' + (item.metadata?.source || '-');

    const documentText = document.createElement('p');
    documentText.textContent = item.document;

    const deleteButton = document.createElement('button');
    deleteButton.className = 'delete';
    deleteButton.textContent = 'Eliminar';
    deleteButton.addEventListener('click', () => deleteItem(item.id));

    div.appendChild(id);
    div.appendChild(meta);
    div.appendChild(documentText);
    div.appendChild(deleteButton);
    container.appendChild(div);
  });
}

async function addItem() {
  const id = document.getElementById('docId').value.trim();
  const text = document.getElementById('docText').value.trim();
  const source = document.getElementById('docSource').value.trim() || 'manual';

  if (!id || !text) {
    alert('ID y texto son obligatorios');
    return;
  }

  await fetch('/api/items', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({id, text, source})
  });

  document.getElementById('docId').value = '';
  document.getElementById('docText').value = '';
  document.getElementById('docSource').value = '';

  await loadItems();
}

async function deleteItem(id) {
  if (!confirm('¿Eliminar ' + id + '?')) return;

  await fetch('/api/items/' + encodeURIComponent(id), {
    method: 'DELETE'
  });

  await loadItems();
}

async function searchItems() {
  const query = document.getElementById('query').value.trim();

  if (!query) {
    alert('Ingresá una pregunta');
    return;
  }

  const res = await fetch('/api/search', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query, n_results: 3})
  });

  const data = await res.json();
  document.getElementById('searchResult').textContent = JSON.stringify(data, null, 2);
}

loadItems();
</script>
</body>
</html>
"""


@app.get("/api/items")
def list_items():
    data = collection.get(include=["documents", "metadatas"])

    items = []
    for idx, doc_id in enumerate(data.get("ids", [])):
        items.append({
            "id": doc_id,
            "document": data["documents"][idx],
            "metadata": data["metadatas"][idx],
        })

    return {
        "collection": COLLECTION_NAME,
        "count": len(items),
        "items": items,
    }


@app.post("/api/items")
def add_item(req: AddItemRequest):
    collection.upsert(
        ids=[req.id],
        documents=[req.text],
        metadatas=[{"source": req.source}],
    )

    return {
        "status": "ok",
        "id": req.id,
        "chars": len(req.text),
    }


@app.delete("/api/items/{doc_id}")
def delete_item(doc_id: str):
    collection.delete(ids=[doc_id])

    return {
        "status": "deleted",
        "id": doc_id,
    }


@app.post("/api/search")
def search(req: SearchRequest):
    result = collection.query(
        query_texts=[req.query],
        n_results=req.n_results,
        include=["documents", "metadatas", "distances"],
    )

    return result
