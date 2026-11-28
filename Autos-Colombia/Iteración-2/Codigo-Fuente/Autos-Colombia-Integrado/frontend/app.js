const api='http://127.0.0.1:8000';
const names={'/vehiculos':'Vehículos','/usuarios':'Usuarios','/celdas':'Celdas','/estancias':'Entradas y salidas','/contratos':'Contratos y tarifas','/pagos':'Pagos'};
document.querySelectorAll('button[data-path]').forEach(b=>b.addEventListener('click',async()=>{
 const p=b.dataset.path, msg=document.querySelector('#msg'), data=document.querySelector('#data');
 document.querySelector('#title').textContent=names[p];msg.textContent='Consultando...';data.replaceChildren();
 try{const r=await fetch(api+p);if(!r.ok)throw new Error('HTTP '+r.status);const rows=await r.json();
 if(!rows.length){msg.textContent='No hay registros todavía. Puedes crearlos desde Swagger.';return}
 const table=document.createElement('table'), head=document.createElement('tr');
 Object.keys(rows[0]).forEach(k=>{const th=document.createElement('th');th.textContent=k;head.append(th)});table.append(head);
 rows.forEach(row=>{const tr=document.createElement('tr');Object.keys(rows[0]).forEach(k=>{const td=document.createElement('td');td.textContent=row[k]??'—';tr.append(td)});table.append(tr)});
 data.append(table);msg.textContent=`${rows.length} registro(s).`;
 }catch(e){msg.textContent='No se pudo conectar. Verifica que el backend esté activo en http://127.0.0.1:8000.'}
}));
