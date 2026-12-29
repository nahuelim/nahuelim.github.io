"""template_ficha.py — TEMPLATE de la ficha (extraído de generate.py)."""

TEMPLATE = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:image" content="{foto0}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="{foto0}">
<link rel="icon" type="image/svg+xml" href="https://nahuelim.github.io/assets/favicon-azul.svg">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300..500&family=Inter:wght@400;500;600;700&family=Montserrat:wght@700&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
:root{{
  --primary:#1A4FD0;--primary-dark:#0B1F3A;--dorado:#A9C8FF;
  --orange:#1A4FD0;--orange-lt:#EDF3FE;--orange-dk:#1A4FD0;
  --bg:#F8FAFC;--white:#fff;--text:#0B1F3A;--muted:#4A5567;--border:#E3E8EF;
  --r:10px;--bar-h:62px;
}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--text);-webkit-font-smoothing:antialiased}}
.bar{{background:var(--primary-dark);height:var(--bar-h);padding:0 24px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:200;box-shadow:0 2px 16px rgba(0,0,0,.35)}}
.bar-l{{display:flex;align-items:center;gap:14px;min-width:0;flex:1;overflow:hidden}}
.logo-nl{{height:40px;flex-shrink:0;object-fit:contain}}
.logo-c21{{height:14px;flex-shrink:0;object-fit:contain}}
.bar-sep{{width:1px;height:22px;background:rgba(255,255,255,.2);flex-shrink:0}}
.bar-r{{flex-shrink:0;margin-left:12px}}
.bwa{{display:inline-flex;align-items:center;gap:7px;background:rgba(11,31,58,.30);color:#fff;border:1px solid rgba(255,255,255,.18);padding:9px 14px;border-radius:7px;text-decoration:none;font-weight:700;font-size:13px;transition:background .15s;white-space:nowrap}}
.bwa:hover{{background:rgba(11,31,58,.55)}}
@media(max-width:480px){{.bar{{padding:0 14px}}.logo-nl{{height:24px}}.logo-c21{{height:11px}}.bar-sep{{height:18px}}.bwa{{padding:8px 12px;font-size:12px}}}}
@media(max-width:360px){{.bwa span{{display:none}}.bwa{{padding:9px 12px}}}}
.mosaic{{display:grid;grid-template-columns:60% 1fr;grid-template-rows:1fr;gap:3px;height:480px;background:var(--bg)}}
@media(max-width:700px){{.mosaic{{grid-template-columns:1fr;height:260px}}.mg-right{{display:none}}}}
.mg-main{{background-size:cover;background-position:center;cursor:pointer;position:relative;transition:filter .2s}}
.mg-main:hover{{filter:brightness(.9)}}
.mg-right{{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:3px}}
.mg-cell{{background-size:cover;background-position:center;cursor:pointer;transition:filter .2s}}
.mg-cell:hover{{filter:brightness(.88)}}
.mg-btn{{position:absolute;bottom:14px;right:14px;display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.92);color:var(--text);padding:8px 14px;border-radius:7px;font-size:12px;font-weight:600;border:1px solid var(--border);cursor:pointer;transition:background .15s;backdrop-filter:blur(4px)}}
.mg-btn:hover{{background:#fff}}
.mg-btn-video{{left:14px;right:auto;text-decoration:none}}
.vlb{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:1100;align-items:center;justify-content:center;padding:20px}}
.vlb-frame{{position:relative;width:100%;max-width:1000px;aspect-ratio:16/9}}
.vlb-frame iframe{{position:absolute;inset:0;width:100%;height:100%;border:0;border-radius:10px}}
.lb{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.96);z-index:1000;flex-direction:column;align-items:center;justify-content:center}}
.lb.open{{display:flex}}
.lb-img{{max-width:90vw;max-height:80vh;object-fit:contain;border-radius:3px;user-select:none}}
.lb-close{{position:absolute;top:18px;right:22px;background:none;border:none;color:#fff;font-size:30px;cursor:pointer;opacity:.65;transition:opacity .15s;line-height:1}}
.lb-close:hover{{opacity:1}}
.lb-arrow{{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.1);border:none;color:#fff;width:48px;height:48px;border-radius:50%;font-size:26px;cursor:pointer;transition:background .15s;display:flex;align-items:center;justify-content:center;backdrop-filter:blur(4px)}}
.lb-arrow:hover{{background:rgba(255,255,255,.22)}}
.lb-prev{{left:18px}}.lb-next{{right:18px}}
.lb-bottom{{position:absolute;bottom:0;left:0;right:0;padding:14px 20px;display:flex;flex-direction:column;align-items:center;gap:10px;background:linear-gradient(transparent,rgba(0,0,0,.7))}}
.lb-thumbs{{display:flex;gap:5px;overflow-x:auto;scrollbar-width:none;max-width:90vw}}
.lb-thumbs::-webkit-scrollbar{{display:none}}
.lb-thumbs img{{width:58px;height:42px;object-fit:cover;border-radius:3px;cursor:pointer;opacity:.42;transition:opacity .15s;flex-shrink:0;border:2px solid transparent}}
.lb-thumbs img.on{{opacity:1;border-color:var(--dorado)}}
.lb-cnt{{color:rgba(255,255,255,.85);font-size:12px;letter-spacing:.5px}}
.wrap{{max-width:1080px;margin:0 auto;padding:24px 18px 40px;display:grid;grid-template-columns:1fr 320px;gap:24px;align-items:start}}
@media(max-width:800px){{.wrap{{grid-template-columns:1fr}}}}
.col{{display:flex;flex-direction:column;gap:20px}}
.card{{background:var(--white);border-radius:var(--r);box-shadow:0 1px 4px rgba(0,0,0,.07)}}
.card-body{{padding:24px}}
.sec-title{{font-size:12px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:.8px;margin-bottom:18px;display:flex;align-items:center;gap:10px}}
.sec-title::after{{content:'';flex:1;height:1px;background:var(--border)}}
.optag{{display:inline-block;background:var(--primary);color:#fff;font-size:10px;font-weight:700;padding:3px 10px;border-radius:4px;letter-spacing:.8px;text-transform:uppercase;margin-bottom:10px}}
.prop-address{{font-size:22px;font-weight:700;color:var(--primary);line-height:1.2;margin-bottom:2px}}
.prop-barrio{{font-size:12px;color:var(--muted);margin-bottom:14px;text-transform:uppercase;letter-spacing:.5px}}
.price{{font-family:Montserrat,Inter,system-ui,sans-serif;font-size:40px;font-weight:700;color:var(--primary);letter-spacing:-.5px;line-height:1}}
.exps{{color:var(--muted);font-size:13px;margin-top:7px}}
.exps b{{color:var(--text)}}
.badges{{display:flex;flex-wrap:wrap;gap:7px;margin-top:16px}}
.badge{{background:#EDF3FE;color:#0B1F3A;font-size:12px;font-weight:600;padding:5px 12px;border-radius:20px;border:1px solid #C7D7F7}}
.badge.grn{{background:#EDF3FE;color:#1A4FD0;border-color:#C7D7F7}}
.badge.org{{background:var(--orange-lt);color:var(--orange-dk);border-color:#C7D7F7}}
.fgrid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
@media(max-width:560px){{.fgrid{{grid-template-columns:repeat(2,1fr)}}}}
.fi{{background:#F8FAFC;border-radius:8px;padding:16px 8px;text-align:center;border:1px solid var(--border);display:flex;flex-direction:column;align-items:center;gap:7px}}
.fi-icon{{width:26px;height:26px;object-fit:contain;filter:brightness(0) invert(27%) sepia(83%) saturate(2200%) hue-rotate(213deg) brightness(88%)}}
.fi-val{{font-size:18px;font-weight:700;color:var(--primary)}}
.fi-lbl{{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;line-height:1.3}}
.desc{{font-size:15px;line-height:1.75;color:#0B1F3A}}
.desc p{{margin-bottom:10px}}
.desc ul{{margin:6px 0 10px 18px;display:flex;flex-direction:column;gap:6px}}
.desc-note{{font-size:12px;color:#4A5567;margin-top:16px;padding-top:14px;border-top:1px solid var(--border);line-height:1.65}}
.scard{{background:#fff;border:1px solid var(--border);border-radius:var(--r);padding:26px;box-shadow:0 4px 20px rgba(11,31,58,.22)}}
.agent-photo{{width:74px;height:74px;border-radius:50%;border:2.5px solid var(--dorado);display:block;margin:0 auto 14px;object-fit:cover}}
.scard h3{{color:var(--text);font-family:Inter,system-ui,sans-serif;font-size:19px;font-weight:700;text-align:center}}
.scard-role{{color:var(--muted);font-size:12px;text-align:center;margin-top:3px}}
.scard-logo{{display:flex;justify-content:center;align-items:center;margin:16px 0 0;height:40px}}
.scard-logo img{{height:40px;object-fit:contain}}
.sdivider{{border:none;border-top:1px solid var(--border);margin:18px 0}}
.bwa-big{{display:flex;align-items:center;justify-content:center;gap:10px;background:var(--primary);color:#F8FAFC;padding:14px;border-radius:9px;text-decoration:none;font-weight:700;font-size:15px;width:100%;transition:background .15s}}
.bins-big{{display:flex;align-items:center;justify-content:center;gap:9px;background:#fff;color:var(--primary);border:1.5px solid var(--primary);padding:12px;border-radius:9px;text-decoration:none;font-weight:700;font-size:14px;width:100%;margin-top:10px;transition:all .15s}}
.bins-big:hover{{background:var(--primary);color:#fff}}
.bwa-big:hover{{background:#163FA8}}
.snote{{color:var(--muted);font-size:11px;text-align:center;margin-top:10px}}
.mapcard{{border-radius:var(--r);overflow:hidden;box-shadow:0 4px 20px rgba(11,31,58,.22)}}
.mapcard iframe{{width:100%;height:360px;border:none;display:block}}
.maplbl{{background:#fff;padding:12px 16px;display:flex;align-items:center;gap:8px;border-top:1px solid #E3E8EF}}
.maplbl svg{{flex-shrink:0;color:var(--orange)}}
.maplbl-text b{{display:block;color:#0B1F3A;font-size:13px;font-weight:600;line-height:1.3}}
.maplbl-text span{{color:#4A5567;font-size:11px}}
footer{{background:var(--primary-dark);color:#B6C0CF;text-align:center;padding:24px;font-size:12px;line-height:1.9}}
footer strong{{color:#F8FAFC}}
footer a{{color:var(--dorado);text-decoration:none}}
/* ── Mobile order & sticky bar ───────────────────────────── */
@media(max-width:800px){{
  .wrap{{padding-bottom:24px}}
}}
/* Sticky WA bar — mobile only */
.sticky-wa{{display:none}}
@media(max-width:800px){{
  .sticky-wa{{
    display:none;align-items:center;gap:12px;
    position:fixed;bottom:0;left:0;right:0;z-index:300;
    background:var(--primary-dark);
    padding:10px 16px 14px;
    box-shadow:0 -2px 16px rgba(0,0,0,.35);
  }}
  .sticky-wa-avatar{{
    width:40px;height:40px;border-radius:50%;
    border:2px solid var(--dorado);object-fit:cover;flex-shrink:0;
  }}
  .sticky-wa-btn{{
    flex:1;display:flex;align-items:center;justify-content:center;gap:8px;
    background:var(--primary);color:#F8FAFC;padding:12px 14px;
    border-radius:9px;text-decoration:none;font-weight:700;font-size:15px;
    transition:background .15s;
  }}
  .sticky-wa-btn:hover{{background:#163FA8}}
}}
/* Carrusel de fotos en el celular: se desliza ahí mismo; tocar una foto abre el visor */
.car{{display:none;position:relative;background:var(--bg)}}
@media(max-width:700px){{.mosaic{{display:none}}.car{{display:block}}}}
.car-track{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;height:300px;scrollbar-width:none;-webkit-overflow-scrolling:touch}}
.car-track::-webkit-scrollbar{{display:none}}
.car-track img{{flex:0 0 100%;width:100%;height:100%;object-fit:cover;scroll-snap-align:center;scroll-snap-stop:always;cursor:pointer}}
.car-cnt{{position:absolute;bottom:12px;right:12px;background:rgba(0,0,0,.55);color:#fff;font-size:12px;font-weight:600;padding:4px 10px;border-radius:999px;pointer-events:none}}
.car .mg-btn-video{{bottom:12px}}
</style>
</head>
<body>

<header class="bar">
  <div class="bar-l">
    <img src="https://nahuelim.github.io/assets/nl-logo.svg" alt="Nahuel Lim" class="logo-nl">
    <div class="bar-sep"></div>
    <img src="https://nahuelim.github.io/assets/c21-logo.svg" alt="Century 21" class="logo-c21">
  </div>
  <div class="bar-r">
    <a class="bwa" href="{wa_url}" target="_blank"><svg viewBox="0 0 24 24" fill="currentColor" width="18" height="18" style="flex-shrink:0"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg><span>&nbsp;Consultar</span></a>
  </div>
</header>

<div class="mosaic">
  <div class="mg-main" style="background-image:url('{foto0}')" onclick="openLB(0)">
    <button class="mg-btn" onclick="event.stopPropagation();openLB(0)">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="13" height="13"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
      Ver las {n_fotos} fotos
    </button>
{video_btn}  </div>
  <div class="mg-right">
{mg_cells}
  </div>
</div>

<div class="lb" id="lb" onclick="closeLB()">
  <button class="lb-close" onclick="closeLB()">&#x2715;</button>
  <button class="lb-arrow lb-prev" onclick="event.stopPropagation();lbGo(-1)">&#8249;</button>
  <img class="lb-img" id="lb-img" src="" alt="" onclick="event.stopPropagation()">
  <button class="lb-arrow lb-next" onclick="event.stopPropagation();lbGo(1)">&#8250;</button>
  <div class="lb-bottom" onclick="event.stopPropagation()">
    <div class="lb-thumbs" id="lb-thumbs">
{thumbs}
    </div>
    <div class="lb-cnt" id="lb-cnt"></div>
  </div>
</div>

{video_modal}
<div class="wrap">
  <div class="col col-main">
    <div class="card card-precio"><div class="card-body">
      <div class="optag">{operacion}</div>
      <div class="prop-address">{direccion}</div>
      <div class="prop-barrio">{barrio} · CABA</div>
      <div class="price">{precio}</div>
{expensas_html}
      <div class="badges">
{badges_html}
      </div>
    </div></div>

    <div class="mapcard">
      {mapa_iframe}
      <div class="maplbl">
        <svg viewBox="0 0 24 24" fill="currentColor" width="15" height="15"><path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/></svg>
        <div class="maplbl-text"><b>{direccion}</b><span>{barrio}, CABA</span></div>
      </div>
    </div>

    <div class="card card-caract"><div class="card-body">
      <div class="sec-title">Características</div>
      <div class="fgrid">
{caract_html}
      </div>
    </div></div>

    <div class="card card-desc"><div class="card-body">
      <div class="sec-title">Descripción</div>
      <div class="desc">
{desc_html}
        <p class="desc-note"><strong>Aviso:</strong> La siguiente información se proporciona con fines orientativos para personas en búsqueda de inmuebles, y pueden provenir de terceros. Se recomienda confirmar todos los detalles con la inmobiliaria responsable de la operación.<br>La disponibilidad de la unidad está sujeta a cambios sin previo aviso, al igual que su precio. Las superficies, medidas, expensas y servicios mencionados son aproximados y pueden sufrir modificaciones.<br>Las fotografías y videos tienen carácter ilustrativo y no contractual.</p>
      </div>
    </div></div>
  </div>

  <aside class="col">
    <div class="scard">
      <img src="https://nahuelim.github.io/assets/profile.jpg" alt="Nahuel Lim" class="agent-photo">
      <h3>Nahuel Lim</h3>
      <div class="scard-role">Asesor Inmobiliario</div>
      <div class="scard-logo"><img src="https://nahuelim.github.io/assets/c21-evolucion-centro-tinta.svg" alt="Century 21 Evolución"></div>
      <hr class="sdivider">
      <a class="bwa-big" href="{wa_url}" target="_blank"><svg viewBox="0 0 24 24" fill="currentColor" width="18" height="18" style="flex-shrink:0"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>&nbsp;Consultar por WhatsApp</a>
      <a class="bins-big" href="https://instagram.com/nahuelim" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" width="18" height="18" style="flex-shrink:0"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163C8.741 0 8.332.014 7.052.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z"/></svg>&nbsp;Seguime en Instagram</a>
      <div class="snote">Consultame sin compromiso</div>
    </div>
  </aside>
</div>

<!-- Sticky WA bar — mobile only -->
<div class="sticky-wa">
  <img src="https://nahuelim.github.io/assets/profile.jpg" alt="Nahuel Lim" class="sticky-wa-avatar">
  <a class="sticky-wa-btn" href="{wa_url}" target="_blank">
    <svg viewBox="0 0 24 24" fill="currentColor" width="20" height="20" style="flex-shrink:0"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>
    Consultar por WhatsApp
  </a>
</div>

<footer>
  Ficha preparada por <strong>Nahuel Lim</strong> · Century 21 Evolución Inmobiliaria S.A.<br>
  <a href="https://wa.me/5491178268244">+54 9 11 7826-8244</a><br><br>
  En cumplimiento de las normas legales aplicables, informamos que los agentes NO ejercen el corretaje inmobiliario. Todas las operaciones inmobiliarias son concluidas por los corredores matriculados responsables en cada oficina.<br>
  Karina Carrasquero · CUCICBA 9135
</footer>

<script>
const photos=[
{photos_json}
];
const N=photos.length;
let lbCur=0;
function openLB(i){{lbCur=i;document.getElementById('lb').classList.add('open');document.body.style.overflow='hidden';lbUpd();}}
function closeLB(){{document.getElementById('lb').classList.remove('open');document.body.style.overflow='';}}
function lbGo(d){{lbCur=(lbCur+d+N)%N;lbUpd();}}
function lbGoTo(i){{lbCur=i;lbUpd();}}
function lbUpd(){{
  document.getElementById('lb-img').src=photos[lbCur];
  document.getElementById('lb-cnt').textContent=(lbCur+1)+' / '+N;
  document.querySelectorAll('#lb-thumbs img').forEach((img,i)=>{{img.className=i===lbCur?'on':'';if(i===lbCur)img.scrollIntoView({{behavior:'smooth',block:'nearest',inline:'center'}});}});
}}
document.addEventListener('keydown',e=>{{if(!document.getElementById('lb').classList.contains('open'))return;if(e.key==='ArrowLeft')lbGo(-1);if(e.key==='ArrowRight')lbGo(1);if(e.key==='Escape')closeLB();}});
/* Touch swipe — mosaico principal (abre lightbox) */
(function(){{let x0=null,y0=null;const el=document.querySelector('.mosaic');if(!el)return;el.addEventListener('touchstart',e=>{{x0=e.touches[0].clientX;y0=e.touches[0].clientY;}},{{passive:true}});el.addEventListener('touchend',e=>{{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;const dy=e.changedTouches[0].clientY-y0;if(Math.abs(dx)>Math.abs(dy)&&Math.abs(dx)>40){{if(!document.getElementById('lb').classList.contains('open'))openLB(dx<0?1:0);}}x0=null;y0=null;}},{{passive:true}});}})();
/* Touch swipe — lightbox */
(function(){{let x0=null,y0=null;const el=document.getElementById('lb');if(!el)return;el.addEventListener('touchstart',e=>{{x0=e.touches[0].clientX;y0=e.touches[0].clientY;}},{{passive:true}});el.addEventListener('touchend',e=>{{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;const dy=e.changedTouches[0].clientY-y0;if(Math.abs(dx)>Math.abs(dy)&&Math.abs(dx)>40)lbGo(dx<0?1:-1);x0=null;y0=null;}},{{passive:true}});}})();
</script>
<script>
/* Carrusel de fotos en el celular (se arma con las mismas fotos del visor) */
(function(){{const m=document.querySelector('.mosaic');if(!m||typeof photos==='undefined'||!photos.length)return;
const car=document.createElement('div');car.className='car';const tr=document.createElement('div');tr.className='car-track';
photos.forEach((u,i)=>{{const im=document.createElement('img');im.src=u;im.alt='Foto '+(i+1);if(i>1)im.loading='lazy';im.onclick=()=>openLB(i);tr.appendChild(im);}});
const c=document.createElement('div');c.className='car-cnt';c.textContent='1 / '+photos.length;
tr.addEventListener('scroll',()=>{{c.textContent=(Math.round(tr.scrollLeft/tr.clientWidth)+1)+' / '+photos.length;}},{{passive:true}});
car.append(tr,c);const v=m.querySelector('.mg-btn-video');if(v)car.appendChild(v.cloneNode(true));m.after(car);}})();
</script>
</body>
</html>'''
