
/* merged_map.js */
const initialView = {center: [-12.12, -77.03], zoom: 17};
let using3D = false;
let leafletMap = null;

function initLeaflet(){
  leafletMap = L.map('map').setView(initialView.center, initialView.zoom);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors'}).addTo(leafletMap);
  loadLotesLeaflet();
}

async function loadLotesLeaflet(){
  try{
    const res = await fetch('/api/lotes');
    const lotes = await res.json();
    if(!leafletMap) return;
    if(window.lotesLayer) window.lotesLayer.clearLayers(); else window.lotesLayer = L.featureGroup().addTo(leafletMap);
    lotes.forEach(l => {
      const latlngs = l.coordinates.map(c=>[c[1], c[0]]);
      const color = l.estado === 'reservado' ? 'orange' : (l.color || '#1abc9c');
      const poly = L.polygon(latlngs, {color: color, fillColor: color, fillOpacity:0.6}).addTo(window.lotesLayer);
      let popupHtml = `<b>${l.nombre}</b><br>Estado: ${l.estado}<br>Altura: ${l.altura} m<br>${l.reservado_por?('Reservado por: '+l.reservado_por):''}<br>`;
      if(l.estado==='disponible'){ popupHtml += `<div style='margin-top:8px'><button class="btn btn-sm btn-primary reservar" data-id="${l.id}">Reservar</button></div>`; }
      poly.bindPopup(popupHtml);
    });
  }catch(e){ console.error(e); }
}

document.addEventListener('click', function(ev){
  if(ev.target && ev.target.matches('.reservar')){
    const id = parseInt(ev.target.getAttribute('data-id'));
    fetch('/api/reservar', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({lote_id:id})}).then(r=>r.json()).then(j=>{
      if(j.ok){ Swal.fire('Reservado','Tu reserva fue creada','success'); loadLotesLeaflet(); }
      else if(j.error==='login_required'){ Swal.fire('Inicia sesión','Debes iniciar sesión para reservar','warning'); }
      else Swal.fire('Error', j.error||'','error');
    });
  }
});

document.getElementById('toggle3d').addEventListener('click', ()=>{
  using3D = !using3D;
  const mapEl = document.querySelector('.tilt-container');
  if(using3D) mapEl.classList.add('tilt-on'); else mapEl.classList.remove('tilt-on');
});

document.getElementById('resetBtn').addEventListener('click', ()=>{
  if(leafletMap) leafletMap.setView(initialView.center, initialView.zoom);
});

window.addEventListener('load', ()=>{ initLeaflet(); setInterval(loadLotesLeaflet,3000); });
