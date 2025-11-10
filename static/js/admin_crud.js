
document.getElementById('btnNew').addEventListener('click', ()=>{
  document.getElementById('editId').value='';
  document.getElementById('editNombre').value='Nuevo Lote';
  document.getElementById('editAltura').value='20';
  document.getElementById('editColor').value='#1abc9c';
  document.getElementById('editCoords').value='[[-77.0300,-12.1219],[-77.0296,-12.1219],[-77.0296,-12.1215],[-77.0300,-12.1215],[-77.0300,-12.1219]]';
  new bootstrap.Modal(document.getElementById('editModal')).show();
});

document.querySelectorAll('.editBtn').forEach(b=> b.addEventListener('click', (e)=>{
  const tr = e.target.closest('tr'); const id = tr.dataset.id; fetch('/api/lotes').then(r=>r.json()).then(lotes=>{ const lote = lotes.find(x=>x.id==id); if(lote){ document.getElementById('editId').value=lote.id; document.getElementById('editNombre').value=lote.nombre; document.getElementById('editAltura').value=lote.altura; document.getElementById('editColor').value=lote.color; document.getElementById('editCoords').value=JSON.stringify(lote.coordinates); new bootstrap.Modal(document.getElementById('editModal')).show(); } });
}));

document.getElementById('saveEdit').addEventListener('click', ()=>{
  const id = document.getElementById('editId').value;
  const payload = { nombre: document.getElementById('editNombre').value, altura: parseInt(document.getElementById('editAltura').value||20), color: document.getElementById('editColor').value, coordinates: JSON.parse(document.getElementById('editCoords').value||'[]') };
  if(id){
    fetch('/api/lotes/'+id, {method:'PUT', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)}).then(r=>r.json()).then(j=>{ if(j.ok) location.reload(); else alert('Error'); });
  } else {
    fetch('/api/lotes', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)}).then(r=>r.json()).then(j=>{ if(j.ok) location.reload(); else alert('Error'); });
  }
});

document.querySelectorAll('.delBtn').forEach(b=> b.addEventListener('click', (e)=>{
  const tr = e.target.closest('tr'); const id = tr.dataset.id;
  if(confirm('Eliminar lote '+id+'?')){ fetch('/api/lotes/'+id, {method:'DELETE'}).then(r=>r.json()).then(j=>{ if(j.ok) location.reload(); else alert('Error'); }); }
}));

document.querySelectorAll('.liberarBtn').forEach(b=> b.addEventListener('click', (e)=>{
  const tr = e.target.closest('tr'); const id = tr.dataset.id;
  if(confirm('Liberar lote '+id+'?')){ fetch('/api/liberar', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({lote_id: parseInt(id)})}).then(r=>r.json()).then(j=>{ if(j.ok) location.reload(); else alert('Error'); }); }
}));
