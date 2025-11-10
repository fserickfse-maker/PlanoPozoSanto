
const map = L.map('map').setView([-12.12, -77.03], 17);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors'}).addTo(map);

const drawnItems = new L.FeatureGroup();
map.addLayer(drawnItems);

const drawControl = new L.Control.Draw({ edit: { featureGroup: drawnItems }, draw: { polygon: true } });
map.addControl(drawControl);

map.on(L.Draw.Event.CREATED, function(e){
  const layer = e.layer; drawnItems.addLayer(layer);
  const latlngs = layer.getLatLngs()[0].map(p=>[parseFloat(p.lng.toFixed(6)), parseFloat(p.lat.toFixed(6))]);
  if(latlngs.length>0 && (latlngs[0][0] !== latlngs[latlngs.length-1][0] || latlngs[0][1] !== latlngs[latlngs.length-1][1])) latlngs.push([latlngs[0][0], latlngs[0][1]]);
  const payload = { nombre: 'Lote nuevo', coordinates: latlngs, altura:20, color:'#1abc9c' };
  fetch('/api/lotes', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)}).then(r=>r.json()).then(j=>{ if(j.ok) alert('Lote creado'); else alert('Error'); });
});

fetch('/api/lotes').then(r=>r.json()).then(lotes=>{ lotes.forEach(l=>{ const latlngs = l.coordinates.map(c=>[c[1], c[0]]); L.polygon(latlngs, {color:l.color||'#1abc9c'}).addTo(drawnItems); }); });
