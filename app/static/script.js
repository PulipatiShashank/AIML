async function checkHealth() {
  try {
    const res = await fetch('/api/health');
    const data = await res.json();
    const el = document.getElementById('health');
    el.textContent = data.index_present ? 'Index: Ready' : 'Index: Not ready (please ingest PDF)';
  } catch (e) {
    document.getElementById('health').textContent = 'Health check failed';
  }
}

async function ingestPDF() {
  const fileInput = document.getElementById('pdfFile');
  const status = document.getElementById('ingestStatus');
  const file = fileInput.files[0];
  if (!file) {
    status.textContent = 'Please choose a PDF file';
    return;
  }
  const form = new FormData();
  form.append('file', file);
  form.append('replace', 'true');

  status.textContent = 'Ingesting... This may take a few minutes.';
  try {
    const res = await fetch('/api/ingest', { method: 'POST', body: form });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Ingest failed');
    status.textContent = `Ingested: ${data.num_pages} pages, ${data.num_chunks} chunks`;
    document.getElementById('health').textContent = 'Index: Ready';
  } catch (e) {
    status.textContent = 'Error: ' + e.message;
  }
}

function renderAnswer(data) {
  const container = document.getElementById('answer');
  container.innerHTML = '';

  const p = document.createElement('p');
  p.textContent = data.answer || '';
  container.appendChild(p);

  if (Array.isArray(data.steps) && data.steps.length) {
    const h = document.createElement('h3');
    h.textContent = 'Steps';
    container.appendChild(h);
    const ol = document.createElement('ol');
    data.steps.forEach(s => {
      const li = document.createElement('li');
      li.textContent = s;
      ol.appendChild(li);
    });
    container.appendChild(ol);
  }

  if (Array.isArray(data.citations) && data.citations.length) {
    const h = document.createElement('h3');
    h.textContent = 'Citations';
    container.appendChild(h);
    const ul = document.createElement('ul');
    data.citations.forEach(c => {
      const li = document.createElement('li');
      li.className = 'citation';
      li.textContent = `${c.article || 'Article ?'} (p. ${c.page || '?'}) — "${c.quote || ''}"`;
      ul.appendChild(li);
    });
    container.appendChild(ul);
  }
}

async function askQuestion() {
  const q = document.getElementById('question').value.trim();
  const topk = parseInt(document.getElementById('topk').value || '5', 10);
  if (!q) {
    alert('Please enter a question');
    return;
  }
  const btn = document.getElementById('askBtn');
  btn.disabled = true;
  btn.textContent = 'Asking...';
  try {
    const res = await fetch('/api/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: q, top_k: topk })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Query failed');
    renderAnswer(data);

    // update history
    const li = document.createElement('li');
    li.textContent = q;
    document.getElementById('historyList').prepend(li);
  } catch (e) {
    document.getElementById('answer').textContent = 'Error: ' + e.message;
  } finally {
    btn.disabled = false;
    btn.textContent = 'Ask';
  }
}

document.getElementById('ingestBtn').addEventListener('click', ingestPDF);
document.getElementById('askBtn').addEventListener('click', askQuestion);

window.addEventListener('load', checkHealth); 