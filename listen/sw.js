/* GitHub Pages can't send the two headers a browser needs before a page may use several processor cores.
   This adds them to the page itself, so Heart can prepare speech faster. It stores nothing. */
addEventListener('install',()=>skipWaiting());
addEventListener('activate',e=>e.waitUntil(clients.claim()));
addEventListener('fetch',e=>{const r=e.request;if(r.mode!=='navigate')return;
  e.respondWith(fetch(r).then(x=>{if(x.status===0||x.type==='opaqueredirect')return x;const h=new Headers(x.headers);h.set('Cross-Origin-Embedder-Policy','require-corp');h.set('Cross-Origin-Opener-Policy','same-origin');return new Response(x.body,{status:x.status,statusText:x.statusText,headers:h})}))});
