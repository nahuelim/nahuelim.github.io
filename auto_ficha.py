#!/usr/bin/env python3
"""
auto_ficha.py — Generador automático de fichas para nahuelim.github.io
Uso: python auto_ficha.py
Abre: http://localhost:5050
"""

import json
import os
import re
import sys
import subprocess
import hashlib
import time
import shutil
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlparse
import html as _html_esc
from datetime import date as _date, datetime as _datetime
from collections import Counter as _Counter

from flask import Flask, render_template_string, request, jsonify
import requests
from mapa import mapa_iframe, geocodificar, candidato
from bs4 import BeautifulSoup

# ─── CONFIG ────────────────────────────────────────────────────────────────────
REPO_PATH = Path(__file__).resolve().parent
FICHAS_DIR = REPO_PATH / "fichas"
FOTOS_DIR  = REPO_PATH / "assets" / "fotos"
GITHUB_BASE = "https://nahuelim.github.io"
PORT = 5050

app = Flask(__name__)

# ─── TEMPLATE HTML ─────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Generador de Fichas · Nahuel Lim</title>
<link rel="icon" type="image/svg+xml" href="/assets/favicon-azul.svg">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300..500&family=Inter:wght@400;500;600;700&display=swap');
  /* Marca Nahuel Lim, en azul (los nombres de las variables quedaron de la versión verde) */
  :root {
    --tinta:        #0B1F3A;
    --tinta-suave:  #4A5567;
    --verde:        #1A4FD0;
    --verde-prof:   #1A4FD0;
    --verde-claro:  #EDF3FE;
    --crema:        #F8FAFC;
    --dorado:       #A9C8FF;
    --dorado-osc:   #1A4FD0;
    --linea:        #E3E8EF;

    --primary: var(--verde-prof);
    --orange:  var(--verde-prof);
    --bg:      var(--crema);
    --white:   #fff;
    --muted:   var(--tinta-suave);
    --border:  var(--linea);
    --green:   var(--verde-prof);
    --red:     #8F1D1D;
    --mono:    ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', sans-serif; background: var(--bg); color: var(--tinta); min-height: 100vh; }

  /* NAV */
  nav {
    background: var(--tinta);
    padding: 0 28px;
    height: 54px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  nav .brand {
    color: var(--crema);
    font-weight: 600;
    font-size: 14px;
    letter-spacing: .04em;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  nav .brand img { height: 26px; width: auto; display: block; }
  nav .badge {
    background: transparent;
    border: 1px solid var(--dorado);
    color: var(--dorado);
    font-size: 10px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 20px;
    letter-spacing: .06em;
    text-transform: uppercase;
  }

  /* MAIN */
  main {
    max-width: 700px;
    margin: 48px auto;
    padding: 0 20px;
  }

  h1 {
    font-family: 'Fraunces', serif;
    font-variant-numeric: lining-nums;
    font-size: 30px;
    font-weight: 300;
    color: var(--tinta);
    margin-bottom: 6px;
  }
  .subtitle {
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 32px;
  }

  /* URL INPUT CARD */
  .card {
    background: var(--white);
    border-radius: 12px;
    padding: 24px;
    border: 1px solid var(--linea);
    margin-bottom: 20px;
  }

  label {
    display: block;
    font-size: 12px;
    font-weight: 600;
    color: var(--primary);
    text-transform: uppercase;
    letter-spacing: .06em;
    margin-bottom: 8px;
  }

  .url-row {
    display: flex;
    gap: 10px;
  }
  input[type=text], input[type=number], select, textarea {
    width: 100%;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    padding: 11px 14px;
    font-size: 14px;
    font-family: 'Inter', sans-serif;
    outline: none;
    transition: border-color .15s;
    background: #fff;
  }
  input[type=text]:focus, input[type=number]:focus, select:focus, textarea:focus {
    border-color: var(--primary);
  }
  textarea { resize: vertical; min-height: 120px; font-family: var(--mono); font-size: 13px; }

  .btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 11px 20px;
    border-radius: 8px;
    border: none;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity .15s, transform .1s;
    white-space: nowrap;
  }
  .btn:hover { opacity: .88; transform: translateY(-1px); }
  .btn:active { transform: translateY(0); }
  .btn-primary   { background: var(--verde-prof); color: var(--crema); }
  .btn-orange    { background: var(--verde-prof); color: var(--crema); }
  .btn-outline   { background: transparent; border: 1.5px solid var(--linea); color: var(--tinta); }
  .btn-green     { background: var(--verde-prof); color: var(--crema); }
  .btn-sm        { padding: 7px 14px; font-size: 13px; }

  /* PORTAL PILLS */
  .portal-pills {
    display: flex;
    gap: 8px;
    margin-bottom: 18px;
    flex-wrap: wrap;
  }
  .pill {
    padding: 6px 16px;
    border-radius: 20px;
    border: 1.5px solid var(--border);
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all .15s;
    background: #fff;
    color: var(--muted);
  }
  .pill.active {
    background: var(--verde-prof);
    border-color: var(--verde-prof);
    color: var(--crema);
  }

  /* FORM GRID */
  .form-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }
  .form-grid .full { grid-column: 1 / -1; }

  /* STATUS */
  .status {
    padding: 12px 16px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    margin-top: 16px;
    display: none;
  }
  .status.info    { background: #fff; color: var(--tinta); border: 1px solid var(--linea); }
  .status.success { background: var(--verde-claro); color: var(--verde-prof); border: 1px solid #C7D7F7; }
  .status.error   { background: #FBEDEA; color: var(--red); border: 1px solid #EBC7C0; }

  /* RESULT LINK */
  .result-box {
    margin-top: 20px;
    padding: 18px 20px;
    background: var(--tinta);
    border-radius: 10px;
    display: none;
  }
  .result-box .lbl { color: var(--dorado); font-size: 12px; margin-bottom: 6px; }
  .result-link {
    font-family: var(--mono);
    font-size: 14px;
    color: var(--crema);
    word-break: break-all;
  }
  .result-actions {
    display: flex;
    gap: 10px;
    margin-top: 14px;
    flex-wrap: wrap;
  }

  /* FOTOS PENDIENTES */
  .fotos-info {
    background: #fff;
    border: 1px solid var(--dorado);
    border-radius: 8px;
    padding: 14px 16px;
    font-size: 13px;
    color: var(--dorado-osc);
    margin-top: 14px;
    display: none;
  }
  .fotos-info code {
    font-family: var(--mono);
    background: var(--crema);
    padding: 1px 6px;
    border-radius: 4px;
  }

  /* LOADER */
  .loader {
    display: inline-block;
    width: 16px;
    height: 16px;
    border: 2.5px solid rgba(255,255,255,.3);
    border-top-color: var(--crema);
    border-radius: 50%;
    animation: spin .6s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  .sep { border: none; border-top: 1px solid var(--border); margin: 20px 0; }
  .field-hint { font-size: 11px; color: var(--muted); margin-top: 5px; }
  .section-title { font-size: 12px; font-weight: 600; color: var(--primary); text-transform: uppercase; letter-spacing: .06em; margin-bottom: 14px; }

  /* BADGES INPUT */
  .badges-row { display: flex; gap: 8px; flex-wrap: wrap; }
  .badges-row input { flex: 1; min-width: 140px; }

  /* MacBook Pro 14" */
  @media screen and (max-width: 1400px) {
    nav { padding: 0 18px; height: 48px; }
    main { margin: 28px auto; }
    h1 { font-size: 26px; }
    .card { padding: 18px; }
    .btn { padding: 9px 16px; font-size: 13px; }
  }
  /* iPhone: Safari hace zoom al tocar campos con letra < 16px y la página queda bailando de costado */
  @media (max-width: 700px) {
    input, select, textarea { font-size: 16px !important; }
  }
</style>
</head>
<body>

<nav>
  <span class="brand"><img src="/assets/nl-mono-crema.svg" alt="NL">Generador de Fichas</span>
  <div style="display:flex;align-items:center;gap:14px">
    <a href="/" style="color:var(--crema);font-size:13px;font-weight:500;text-decoration:none">Fichas</a>
    <span class="badge">Internal Tool</span>
  </div>
</nav>

<main>
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
    <h1 style="margin-bottom:0">Generador de Fichas</h1>
    <button class="btn btn-outline btn-sm" onclick="resetTodo()">↺ Nueva ficha</button>
  </div>
  <p class="subtitle">Pegá una URL o completá los datos manualmente para publicar una ficha en nahuelim.com.ar</p>
  <p class="field-hint" style="margin-top:-6px">Aviso al celular cuando la ficha está online: en la app <strong>ntfy</strong>, suscribite al tema <code>{{ ntfy }}</code></p>

  <!-- PASO 1: URL o modo manual -->
  <div class="card">
    <div class="section-title">Origen</div>
    <div class="portal-pills">
      <div class="pill active" onclick="setPortal('auto')">Desde un link</div>
      <div class="pill" onclick="setPortal('tanda')">Varios links</div>
      <div class="pill" onclick="setPortal('manual')">Manual</div>
    </div>

    <div id="url-section">
      <label>URL del aviso</label>
      <div class="url-row">
        <input type="text" id="url-input" id="url-input" placeholder="https://www.zonaprop.com.ar/propiedades/... o /Users/tu/archivo.html" />
        <button class="btn btn-primary" onclick="extraerDatos()">
          <span id="btn-extraer-txt">Extraer</span>
          <span id="btn-extraer-loader" class="loader" style="display:none"></span>
        </button>
      </div>
      <p class="field-hint" id="url-hint">Pegá el link de ZonaProp, MercadoLibre, Argenprop, Century 21, Propio o Roomix: el portal se detecta solo. Si el portal bloquea, guardá la página con Cmd+S y pegá el path del archivo.</p>
    </div>

    <div id="tanda-section" style="display:none">
      <label for="t-links">Links de los avisos (uno por renglón)</label>
      <textarea id="t-links" style="min-height:120px;font-size:13px" placeholder="https://www.zonaprop.com.ar/propiedades/...&#10;https://www.argenprop.com/..."></textarea>
      <div style="margin-top:14px"><label for="t-cli">Clientes (opcional)</label><div id="t-clientes"></div></div>
      <button class="btn btn-primary" id="t-leer" style="margin-top:14px" onclick="leerTanda()">Leer los links</button>
      <div id="t-status" class="status" role="status"></div>
      <div id="t-lista"></div>
      <button class="btn btn-orange" id="t-generar" style="width:100%;display:none;margin-top:14px" onclick="generarTanda()"></button>
      <div id="t-mensajes"></div>
    </div>
  </div>
  <datalist id="lista-clientes"></datalist>

  <!-- PASO 2: Formulario de datos -->
  <div class="card" id="form-card" style="display:none">
    <div class="section-title">Datos de la propiedad</div>

    <div class="form-grid">
      <div>
        <label>Operación</label>
        <select id="f-operacion">
          <option>Venta</option>
          <option>Alquiler</option>
          <option>Alquiler temporal</option>
        </select>
      </div>
      <div>
        <label>Tipo</label>
        <select id="f-tipo">
          <option>Departamento</option>
          <option>PH</option>
          <option>Casa</option>
          <option>Local</option>
          <option>Oficina</option>
          <option>Terreno</option>
        </select>
      </div>
      <div>
        <label>Dirección</label>
        <input type="text" id="f-direccion" placeholder="Av. Corrientes 1234">
      </div>
      <div>
        <label>Barrio</label>
        <input type="text" id="f-barrio" placeholder="Palermo">
      </div>
      <div>
        <label>Precio</label>
        <input type="text" id="f-precio" placeholder="USD 150.000">
      </div>
      <div>
        <label>Expensas</label>
        <input type="text" id="f-expensas" placeholder="$ 80.000 (opcional)">
      </div>
      <div>
        <label>Ambientes</label>
        <input type="number" id="f-ambientes" min="1" max="20">
      </div>
      <div>
        <label>Dormitorios</label>
        <input type="number" id="f-dormitorios" min="0" max="20">
      </div>
      <div>
        <label>Baños</label>
        <input type="number" id="f-banos" min="0" max="20">
      </div>
      <div>
        <label>Toilette</label>
        <input type="number" id="f-toilette" min="0" max="10">
      </div>
      <div>
        <label>Sup. Total (m²)</label>
        <input type="number" id="f-sup-total" min="0">
      </div>
      <div>
        <label>Sup. Cubierta (m²)</label>
        <input type="number" id="f-sup-cubierta" min="0">
      </div>
      <div>
        <label>Antigüedad (años)</label>
        <input type="number" id="f-antiguedad" min="0">
      </div>
      <div>
        <label>Disposición</label>
        <select id="f-disposicion">
          <option value="">—</option>
          <option>Frente</option>
          <option>Contrafrente</option>
          <option>Lateral</option>
          <option>Interno</option>
        </select>
      </div>
      <div>
        <label>Orientación</label>
        <select id="f-orientacion">
          <option value="">—</option>
          <option>Norte</option>
          <option>Sur</option>
          <option>Este</option>
          <option>Oeste</option>
          <option>Noreste</option>
          <option>Noroeste</option>
          <option>Sureste</option>
          <option>Suroeste</option>
        </select>
      </div>

      <div class="full">
        <label>Badges / Amenities (hasta 6 — se detectan automáticamente)</label>
        <div class="badges-row">
          <input type="text" id="f-badge1" placeholder="Cochera">
          <input type="text" id="f-badge2" placeholder="Apto mascota">
          <input type="text" id="f-badge3" placeholder="Parrilla">
          <input type="text" id="f-badge4" placeholder="">
          <input type="text" id="f-badge5" placeholder="">
          <input type="text" id="f-badge6" placeholder="">
        </div>
      </div>

      <div class="full">
        <label>Video (opcional)</label>
        <input type="text" id="f-video" placeholder="https://youtube.com/...  (o Instagram, Drive, etc.)">
        <small style="display:block;margin-top:4px;color:var(--tinta-suave);font-size:12px">Pegá el link normal de YouTube o Vimeo (se reproduce en un popup). Otras URLs abren en pestaña nueva.</small>
      </div>

      <div class="full">
        <label>Descripción</label>
        <textarea id="f-descripcion" placeholder="Descripción del inmueble..." onfocus="ajustarDesc()" oninput="ajustarDesc()"></textarea>
        <div id="limpieza-box" style="display:none;margin-top:8px;padding:10px 12px;background:#FFF6D6;border:1px solid #E8D48A;border-radius:8px;font-size:12.5px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px">
            <strong>Se sacó de la descripción (datos de la inmobiliaria, disclaimers, contacto):</strong>
            <button type="button" class="btn btn-outline btn-sm" onclick="deshacerLimpieza()">Deshacer limpieza</button>
          </div>
          <div id="limpieza-lista"></div>
          <small style="color:var(--tinta-suave)">"Restaurar" agrega la frase al final de la descripción; movela a mano si va en otro lado.</small>
        </div>
      </div>
    </div>

    <!-- Fotos -->
    <hr class="sep">
    <div class="section-title">Fotos</div>

    <div id="fotos-zp-section" style="display:none">
      <label>URLs de fotos (una por línea — extraídas automáticamente)</label>
      <textarea id="f-fotos" style="min-height:100px; font-size:12px;" placeholder="https://..."></textarea>
      <p class="field-hint">Podés editar, agregar o quitar URLs.</p>
    </div>

    <div id="fotos-manual-section" style="display:none">
      <div class="fotos-info" style="display:block">
        <strong>Fotos manuales:</strong> Copiá las fotos a la carpeta
        <code id="fotos-carpeta-path">assets/fotos/slug/</code>
        antes de generar la ficha.<br><br>
        Las fotos deben llamarse <code>foto-1.webp</code>, <code>foto-2.webp</code>, etc.<br>
        También podés pegar URLs externas directamente abajo.
      </div>
      <br>
      <label>URLs de fotos (una por línea)</label>
      <textarea id="f-fotos-manual" style="min-height:80px; font-size:12px;" placeholder="Pegá URLs externas, o dejá vacío si ya copiaste las fotos a la carpeta"></textarea>
    </div>

    <hr class="sep">
    <label>Inmobiliaria y qué comparte (solo lo ves vos)</label>
    <div id="f-inmo" style="margin-bottom:16px"></div>

    <label for="f-cli">Clientes (opcional)</label>
    <div id="f-clientes" style="margin-bottom:16px"></div>

    <button class="btn btn-orange" style="width:100%" onclick="generarFicha()">
      <span id="btn-generar-txt">✦ Generar y publicar ficha</span>
      <span id="btn-generar-loader" class="loader" style="display:none"></span>
    </button>

    <div id="status-msg" class="status"></div>
    <div id="mapa-confirm" style="display:none;margin-top:12px"></div>

    <div class="result-box" id="result-box">
      <div class="lbl" id="result-lbl">Ficha publicada en</div>
      <div class="result-link" id="result-link"></div>
      <div class="result-actions">
        <button class="btn btn-sm btn-outline" style="background:transparent;color:var(--crema);border-color:rgba(255,255,255,.35)" onclick="copiarLink()">Copiar link</button>
        <button id="result-share" class="btn btn-sm btn-outline" style="display:none;background:transparent;color:var(--crema);border-color:rgba(255,255,255,.35)" onclick="compartirLink()">Compartir</button>
        <a id="result-open" href="#" target="_blank" class="btn btn-sm" style="background:var(--crema);color:var(--tinta);text-decoration:none">Abrir ficha →</a>
      </div>
    </div>
    <div id="f-mensajes"></div>
  </div>
</main>

<script>
let portalActual = 'auto';
let fotosZP = [];

function setPortal(p) {
  portalActual = p;
  document.querySelectorAll('.pill').forEach(el => el.classList.remove('active'));
  event.target.classList.add('active');

  const urlSection = document.getElementById('url-section');
  document.getElementById('tanda-section').style.display = p === 'tanda' ? 'block' : 'none';

  if (p === 'tanda') {
    urlSection.style.display = 'none';
    document.getElementById('form-card').style.display = 'none';
  } else if (p === 'manual') {
    urlSection.style.display = 'none';
    mostrarFormulario({});
  } else {
    urlSection.style.display = 'block';
  }
}

async function extraerDatos() {
  const url = document.getElementById('url-input').value.trim();
  if (!url) { showStatus('Ingresá una URL primero.', 'error'); return; }

  setBtnLoading('btn-extraer', true);
  showStatus('Extrayendo datos...', 'info');

  try {
    const resp = await fetch('/extraer', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ url, portal: 'auto' })
    });
    const data = await resp.json();
    if (data.error) { showStatus(data.error, 'error'); return; }
    portalActual = data.portal;  // lo detecta el servidor
    const NOMBRES = { zonaprop: 'ZonaProp', ml: 'MercadoLibre', c21: 'Century 21', propio: 'Propio', roomix: 'Roomix', argenprop: 'Argenprop' };
    showStatus('✓ Datos extraídos de ' + (NOMBRES[data.portal] || data.portal) + '. Revisá y completá lo que falte.', 'success');
    mostrarFormulario(data);
  } catch(e) {
    showStatus('Error al conectar con el servidor.', 'error');
  } finally {
    setBtnLoading('btn-extraer', false);
  }
}

function mostrarFormulario(d) {
  document.getElementById('form-card').style.display = 'block';
  document.getElementById('form-card').scrollIntoView({ behavior: 'smooth', block: 'start' });

  if (d.operacion) setSelect('f-operacion', d.operacion);
  if (d.tipo) setSelect('f-tipo', d.tipo);
  if (d.direccion) document.getElementById('f-direccion').value = d.direccion;
  if (d.barrio) document.getElementById('f-barrio').value = d.barrio;
  if (d.precio) document.getElementById('f-precio').value = d.precio;
  if (d.expensas) document.getElementById('f-expensas').value = d.expensas;
  if (d.ambientes) document.getElementById('f-ambientes').value = d.ambientes;
  if (d.dormitorios) document.getElementById('f-dormitorios').value = d.dormitorios;
  if (d.banos) document.getElementById('f-banos').value = d.banos;
  if (d.toilette) document.getElementById('f-toilette').value = d.toilette;
  if (d.sup_total) document.getElementById('f-sup-total').value = d.sup_total;
  if (d.sup_cubierta) document.getElementById('f-sup-cubierta').value = d.sup_cubierta;
  if (d.antiguedad) document.getElementById('f-antiguedad').value = d.antiguedad;
  if (d.disposicion) setSelect('f-disposicion', d.disposicion);
  if (d.orientacion) setSelect('f-orientacion', d.orientacion);
  if (d.descripcion) document.getElementById('f-descripcion').value = d.descripcion;
  mostrarLimpieza(d.desc_sacado || [], d.desc_original || '');
  if (d.video) document.getElementById('f-video').value = d.video;
  window.fichaInmo = { inmobiliaria: d.inmobiliaria || '' };
  document.getElementById('f-inmo').replaceChildren(campoInmo(window.fichaInmo));
  window.scrapedWa = d.whatsapp_publicador || '';

  // Badges
  const badges = d.badges || [];
  ['f-badge1','f-badge2','f-badge3','f-badge4','f-badge5','f-badge6'].forEach((id, i) => {
    document.getElementById(id).value = badges[i] || '';
  });

  // Fotos
  const zpSec = document.getElementById('fotos-zp-section');
  const manSec = document.getElementById('fotos-manual-section');

  if (portalActual !== 'manual' && d.fotos && d.fotos.length) {
    zpSec.style.display = 'block';
    manSec.style.display = 'none';
    document.getElementById('f-fotos').value = d.fotos.join('\n');
    fotosZP = d.fotos;
  } else if (portalActual === 'manual') {
    zpSec.style.display = 'block';
    manSec.style.display = 'none';
    document.getElementById('f-fotos').value = '';
  } else {
    zpSec.style.display = 'none';
    manSec.style.display = 'block';
    // Mostrar path esperado de carpeta
    const slug = slugify((d.barrio || '') + '-' + (d.direccion || ''));
    document.getElementById('fotos-carpeta-path').textContent = 'assets/fotos/' + slug + '/';
  }
}

// Celular: al tocar la descripción, la caja crece hasta mostrar todo el texto (en la Mac no cambia)
function ajustarDesc() {
  const ta = document.getElementById('f-descripcion');
  if (!window.matchMedia('(max-width: 700px)').matches) return;
  ta.style.height = 'auto';
  ta.style.height = ta.scrollHeight + 'px';
}

let descOriginal = '';
function mostrarLimpieza(sacado, original) {
  descOriginal = original;
  const box = document.getElementById('limpieza-box');
  const lista = document.getElementById('limpieza-lista');
  lista.innerHTML = '';
  sacado.forEach(frase => {
    const fila = document.createElement('div');
    fila.style.cssText = 'display:flex;gap:8px;align-items:flex-start;padding:3px 0;border-top:1px dashed #E8D48A';
    const txt = document.createElement('span');
    txt.style.flex = '1';
    txt.textContent = '✂ ' + frase;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn btn-outline btn-sm';
    btn.style.cssText = 'padding:2px 10px;font-size:12px';
    btn.textContent = 'Restaurar';
    btn.onclick = () => {
      const ta = document.getElementById('f-descripcion');
      ta.value = ta.value.trimEnd() + '\n' + frase;
      if (ta.style.height) ajustarDesc();
      fila.remove();
      if (!lista.children.length) box.style.display = 'none';
    };
    fila.append(txt, btn);
    lista.appendChild(fila);
  });
  box.style.display = sacado.length ? 'block' : 'none';
}
function deshacerLimpieza() {
  if (!confirm('¿Volver a la descripción original del portal? Se pierden los cambios que hayas hecho a mano en la descripción.')) return;
  document.getElementById('f-descripcion').value = descOriginal;
  if (document.getElementById('f-descripcion').style.height) ajustarDesc();
  document.getElementById('limpieza-box').style.display = 'none';
}

function setSelect(id, val) {
  const sel = document.getElementById(id);
  for (let opt of sel.options) {
    if (opt.value.toLowerCase() === val.toLowerCase() || opt.text.toLowerCase() === val.toLowerCase()) {
      sel.value = opt.value;
      break;
    }
  }
}

function slugify(s) {
  return s.toLowerCase()
    .replace(/[áàä]/g,'a').replace(/[éèë]/g,'e')
    .replace(/[íìï]/g,'i').replace(/[óòö]/g,'o')
    .replace(/[úùü]/g,'u').replace(/ñ/g,'n')
    .replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
}

async function generarFicha(modo = 'auto') {
  document.getElementById('mapa-confirm').style.display = 'none';
  const dir = document.getElementById('f-direccion').value.trim();
  const bar = document.getElementById('f-barrio').value.trim();
  if (!dir || !bar) { showStatus('Dirección y barrio son obligatorios.', 'error'); return; }

  // Recopilar fotos
  let fotos = [];
  if (document.getElementById('fotos-zp-section').style.display !== 'none') {
    const txt = document.getElementById('f-fotos').value.trim();
    fotos = txt ? txt.split('\n').map(l => l.trim()).filter(l => l.startsWith('http')) : [];
  } else {
    const txt = document.getElementById('f-fotos-manual').value.trim();
    fotos = txt ? txt.split('\n').map(l => l.trim()).filter(l => l.startsWith('http')) : [];
  }

  const payload = {
    portal: portalActual,
    url_original: portalActual !== 'manual' ? document.getElementById('url-input').value.trim() : '',
    operacion: document.getElementById('f-operacion').value,
    tipo: document.getElementById('f-tipo').value,
    direccion: dir,
    barrio: bar,
    precio: document.getElementById('f-precio').value,
    expensas: document.getElementById('f-expensas').value,
    ambientes: document.getElementById('f-ambientes').value,
    dormitorios: document.getElementById('f-dormitorios').value,
    banos: document.getElementById('f-banos').value,
    toilette: document.getElementById('f-toilette').value,
    sup_total: document.getElementById('f-sup-total').value,
    sup_cubierta: document.getElementById('f-sup-cubierta').value,
    antiguedad: document.getElementById('f-antiguedad').value,
    disposicion: document.getElementById('f-disposicion').value,
    orientacion: document.getElementById('f-orientacion').value,
    badges: [
      document.getElementById('f-badge1').value,
      document.getElementById('f-badge2').value,
      document.getElementById('f-badge3').value,
      document.getElementById('f-badge4').value,
      document.getElementById('f-badge5').value,
      document.getElementById('f-badge6').value,
    ].filter(b => b.trim()),
    descripcion: document.getElementById('f-descripcion').value,
    video: document.getElementById('f-video').value,
    inmobiliaria: (window.fichaInmo || {}).inmobiliaria || '',
    whatsapp_publicador: window.scrapedWa || '',
    fotos: fotos,
    clientes: cliFicha.nombres(),
    mapa_modo: modo,
  };

  setBtnLoading('btn-generar', true);
  showStatus('Generando ficha y subiendo a GitHub...', 'info');

  try {
    const resp = await fetch('/generar', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    const data = await resp.json();
    if (data.error) { showStatus('Error: ' + data.error, 'error'); return; }
    if (data.confirmar_mapa) {
      const c = data.confirmar_mapa;
      showStatus('⚠ Todavía NO se publicó. ' + c.aviso, 'error');
      const box = document.getElementById('mapa-confirm');
      box.innerHTML = '<p style="margin:0 0 8px">¿Es esta la ubicación de <b>' + dir + '</b>?</p>' +
        '<iframe src="https://maps.google.com/maps?q=' + Number(c.lat) + ',' + Number(c.lng) + '&z=17&output=embed" ' +
        'style="width:100%;height:280px;border:0;border-radius:8px"></iframe>' +
        '<div style="display:flex;gap:8px;margin-top:8px">' +
        '<button class="btn btn-orange" style="flex:1" onclick="generarFicha(\'forzar\')">Sí, publicar con este mapa</button>' +
        '<button class="btn" style="flex:1" onclick="document.getElementById(\'mapa-confirm\').style.display=\'none\';document.getElementById(\'f-direccion\').focus()">Corregir dirección</button>' +
        '<button class="btn" style="flex:1" onclick="generarFicha(\'sin\')">Publicar sin mapa</button></div>';
      box.style.display = 'block';
      box.scrollIntoView({ behavior: 'smooth' });
      return;
    }

    if (data.push_error) showStatus('✗ La ficha se generó en tu Mac pero NO se subió a GitHub (el link no va a andar): ' + data.push_error, 'error');
    else if (data.aviso) showStatus('⚠ Ficha publicada, pero revisá el mapa: ' + data.aviso, 'error');
    else showStatus('✓ Ficha subida. Esperando que esté online (suele tardar entre 30 segundos y 2 minutos)…', 'info');
    const box = document.getElementById('result-box');
    box.style.display = 'block';
    document.getElementById('result-link').textContent = data.url;
    document.getElementById('result-open').href = data.url;
    document.getElementById('result-share').style.display = navigator.share ? 'inline-flex' : 'none';
    box.scrollIntoView({ behavior: 'smooth' });
    pintarMensajes(document.getElementById('f-mensajes'), cliFicha.nombres().map(n => [n, [{ ...payload, link: data.url, codigos: data.codigos }]]));
    if (!data.sheet_ok) showStatus('⚠ La ficha se generó, pero no pude anotarla en la planilla: agregala a mano.', 'error');
    if (!data.push_error) esperarOnline(data.archivo);
  } catch(e) {
    showStatus('Error al generar la ficha: ' + e.message + '. Mirá la ventana de Terminal del generador (¿se cerró el servidor?).', 'error');
  } finally {
    setBtnLoading('btn-generar', false);
  }
}

let esperaTimer = null;
function esperarOnline(archivo) {
  const lbl = document.getElementById('result-lbl');
  lbl.textContent = '⏳ Publicando… todavía no la mandes';
  clearInterval(esperaTimer);
  esperaTimer = setInterval(async () => {
    try {
      const r = await (await fetch('/estado/' + encodeURIComponent(archivo))).json();
      if (r.estado === 'online') {
        clearInterval(esperaTimer);
        lbl.textContent = '✓ Ya está online — lista para mandar';
        showStatus('✓ La ficha ya está online. Copiala o compartila.', 'success');
      } else if (r.estado === 'demorado') {
        clearInterval(esperaTimer);
        lbl.textContent = '⚠ Tarda más de lo normal — abrila para revisar';
      }
    } catch (e) { /* el servidor no respondió; reintenta en el próximo ciclo */ }
  }, 5000);
}

function compartirLink() {
  const link = document.getElementById('result-link').textContent;
  navigator.share({ url: link }).catch(() => {});
}

function copiarLink() {
  const link = document.getElementById('result-link').textContent;
  navigator.clipboard.writeText(link).then(() => {
    showStatus('✓ Link copiado al portapapeles.', 'success');
  });
}

function showStatus(msg, type) {
  const el = document.getElementById('status-msg');
  // el mensaje vive en el formulario; si el formulario está oculto (falló Extraer), mostrarlo bajo el link
  if (document.getElementById('form-card').style.display === 'none') document.getElementById('url-hint').after(el);
  else document.getElementById('mapa-confirm').before(el);
  el.textContent = msg;
  el.className = 'status ' + type;
  el.style.display = 'block';
}

function setBtnLoading(btnId, loading) {
  document.getElementById(btnId + '-txt').style.display = loading ? 'none' : '';
  document.getElementById(btnId + '-loader').style.display = loading ? 'inline-block' : 'none';
}

function resetTodo() {
  // Reset portal
  portalActual = 'auto';
  fotosZP = [];
  document.querySelectorAll('.pill').forEach(el => el.classList.remove('active'));
  document.querySelector('.pill').classList.add('active');
  document.getElementById('url-section').style.display = 'block';
  document.getElementById('tanda-section').style.display = 'none';
  cliFicha.vaciar(); document.getElementById('f-mensajes').replaceChildren();
  document.getElementById('url-hint').textContent = 'Pegá el link de ZonaProp, MercadoLibre, Argenprop, Century 21, Propio o Roomix: el portal se detecta solo. Si el portal bloquea, guardá la página con Cmd+S y pegá el path del archivo.';

  // Limpiar URL
  document.getElementById('url-input').value = '';

  // Ocultar formulario y resultados
  document.getElementById('limpieza-box').style.display = 'none';
  document.getElementById('f-descripcion').style.height = '';
  clearInterval(esperaTimer);
  document.getElementById('form-card').style.display = 'none';
  document.getElementById('result-box').style.display = 'none';
  document.getElementById('status-msg').style.display = 'none';

  // Limpiar todos los campos
  ['f-direccion','f-barrio','f-precio','f-expensas',
   'f-badge1','f-badge2','f-badge3','f-badge4','f-badge5','f-badge6','f-descripcion','f-video',
   'f-fotos','f-fotos-manual'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  ['f-ambientes','f-dormitorios','f-banos','f-toilette',
   'f-sup-total','f-sup-cubierta','f-antiguedad'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  document.getElementById('f-operacion').selectedIndex = 0;
  document.getElementById('f-tipo').selectedIndex = 0;
  document.getElementById('f-disposicion').selectedIndex = 0;
  document.getElementById('f-orientacion').selectedIndex = 0;

  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ─── CLIENTES (salen del CRM: el nombre tiene que ser el mismo para que lo marque como enviado) ───
const h = (tag, at = {}, ...hijos) => {
  const e = document.createElement(tag);
  Object.entries(at).forEach(([k, v]) => k.startsWith('on') ? e.addEventListener(k.slice(2), v) : k === 'style' ? e.style.cssText = v : k in e && k !== 'list' ? e[k] = v : e.setAttribute(k, v));
  e.append(...hijos.filter(x => x !== null && x !== '')); return e;
};
const post = async (ruta, datos) => (await fetch(ruta, { method:'POST', headers:{ 'Content-Type':'application/json' }, body: JSON.stringify(datos) })).json();
let CRM = null;   // null = todavía no cargó o falló
const cargarClientes = fetch('/clientes').then(r => r.json()).then(xs => {
  if (!Array.isArray(xs)) return;
  CRM = new Map(xs.map(x => [slugify(x.nombre), x]));
  document.getElementById('lista-clientes').replaceChildren(...xs.map(x => h('option', { value: x.nombre })));
}).catch(() => {});

function selectorClientes(cajaId, inputId, alCambiar = () => {}) {
  let xs = [];
  const chips = h('div', { style:'display:flex;flex-wrap:wrap;gap:6px' }), aviso = h('p', { className:'field-hint', role:'status', style:'color:var(--red)' });
  const inp = h('input', { type:'text', id: inputId, list:'lista-clientes', autocomplete:'off', placeholder:'Escribí y elegí de tu CRM. Podés poner varios.', style:'margin-top:6px' });
  const pintar = () => {
    chips.replaceChildren(...xs.map(n => h('button', { type:'button', className:'btn btn-outline btn-sm', title:'Quitar', 'aria-label':'Quitar a ' + n, onclick: () => { xs = xs.filter(y => y !== n); pintar(); } }, n + ' ×')));
    const fuera = CRM ? xs.filter(n => !CRM.has(slugify(n))) : [], rep = CRM ? xs.filter(n => (CRM.get(slugify(n)) || {}).rep > 1) : [];
    aviso.textContent = [CRM ? '' : xs.length ? 'No pude leer tu CRM: escribí el nombre igual que ahí.' : '', fuera.length ? 'No está en el CRM: ' + fuera.join(', ') + '. No lo va a marcar como enviado hasta que lo crees con ese nombre.' : '',
      rep.length ? 'Hay más de una persona con este nombre en el CRM: ' + rep.join(', ') + '. Se marca en todas.' : ''].filter(Boolean).join(' ');
    alCambiar();
  };
  const sumar = t => { t.split(',').map(x => x.trim()).filter(Boolean).forEach(x => { const n = CRM && CRM.has(slugify(x)) ? CRM.get(slugify(x)).nombre : x; if (!xs.some(y => slugify(y) === slugify(n))) xs.push(n); }); inp.value = ''; pintar(); };
  inp.addEventListener('input', e => { if (CRM && !(e.inputType || '').match(/^(insertText|delete)/) && CRM.has(slugify(inp.value))) sumar(inp.value); });   // eligió de la lista
  inp.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); sumar(inp.value); } });
  inp.addEventListener('change', () => sumar(inp.value));
  document.getElementById(cajaId).append(chips, inp, aviso);
  cargarClientes.then(() => xs.length && pintar());
  return { nombres: () => { if (inp.value.trim()) sumar(inp.value); return [...xs]; }, lista: () => xs, vaciar: () => { xs = []; inp.value = ''; pintar(); } };
}
const cliFicha = selectorClientes('f-clientes', 'f-cli');
const cliTanda = selectorClientes('t-clientes', 't-cli', () => pintarTanda());

// Un mensaje por cliente, con el nombre de pila en cada link. grupos: [[cliente, [propiedades]]]
const pila = n => n.trim().split(/\s+/)[0];
function mensaje(cliente, props) {
  const linea = x => [x.tipo + (x.ambientes ? ' ' + x.ambientes + ' amb' : ''), [x.direccion, x.barrio].filter(Boolean).join(', '), x.precio].filter(Boolean).join(' · ');
  return 'Hola ' + pila(cliente) + '! ' + (props.length > 1 ? 'Te paso estas opciones:' : 'Te paso esta opción:') + '\n\n' + props.map(x => linea(x) + '\n' + x.link + '?para=' + encodeURIComponent(pila(cliente)) + ((x.codigos || {})[cliente] ? '&v=' + x.codigos[cliente] : '')).join('\n\n');
}
function pintarMensajes(caja, grupos) {
  caja.replaceChildren(...grupos.filter(g => g[1].length).map(([n, props]) => {
    const t = h('textarea', { style:'min-height:110px;font-size:13px', 'aria-label':'Mensaje para ' + n }); t.value = mensaje(n, props);
    const b = h('button', { type:'button', className:'btn btn-primary btn-sm', onclick: () => navigator.clipboard.writeText(t.value).then(() => { b.textContent = '✓ Copiado'; setTimeout(() => b.textContent = 'Copiar mensaje', 2000); }) }, 'Copiar mensaje');
    return h('div', { style:'margin-top:14px;border-top:1px solid var(--linea);padding-top:12px' }, h('div', { style:'display:flex;justify-content:space-between;align-items:center;margin-bottom:6px' }, h('strong', {}, n + ' (' + props.length + ')'), b), t);
  }));
}

// ─── TANDA DE LINKS ───
// estado de cada una: leyendo · listo · error · mapa (falta confirmar) · generando · hecha
let tanda = [], corriendo = false;
const tStatus = (m, t) => { const e = document.getElementById('t-status'); e.textContent = m; e.className = 'status ' + t; e.style.display = m ? 'block' : 'none'; };
const para = x => cliTanda.lista().filter(n => !x.sin.has(n));

async function leerTanda() {
  if (corriendo) return;
  const urls = [...new Set(document.getElementById('t-links').value.split('\n').map(l => l.trim()).filter(Boolean))];
  if (!urls.length) return tStatus('Pegá al menos un link.', 'error');
  if (tanda.some(x => x.estado !== 'hecha' && x.d) && !confirm('¿Leer de nuevo? Se pierden los cambios que hiciste en la lista.')) return;
  cliTanda.nombres(); corriendo = true;
  tanda = urls.map(url => ({ url, estado:'leyendo', sin: new Set() })); document.getElementById('t-mensajes').replaceChildren(); pintarTanda();
  let ya = {}, sinPlanilla = false;
  try { ya = await post('/existentes', { urls }); if (ya.error) throw 0; } catch (e) { ya = {}; sinPlanilla = true; }
  for (const [i, x] of tanda.entries()) {
    tStatus('Leyendo ' + (i + 1) + ' de ' + tanda.length + '…', 'info');
    if (ya[x.url]) { x.ya = ya[x.url]; x.d = ya[x.url]; x.estado = 'listo'; } else await leerUna(x);
    pintarTanda();
  }
  corriendo = false; pintarTanda();
  const mal = tanda.filter(x => x.estado === 'error').length;
  tStatus((mal ? mal + (mal === 1 ? ' link no se pudo leer' : ' links no se pudieron leer') + '; el resto está listo. ' : '✓ Listo. ') + 'Revisá la lista antes de generar.' + (sinPlanilla ? ' No pude leer la planilla: no sé si alguna ya tenía ficha.' : ''), mal || sinPlanilla ? 'error' : 'success');
}
async function leerUna(x) {
  x.estado = 'leyendo'; x.ya = null; x.msg = '';
  try { const d = await post('/extraer', { url: x.url, portal:'auto' }); if (d.error) { x.estado = 'error'; x.msg = d.error; } else { x.d = d; x.estado = 'listo'; } }
  catch (e) { x.estado = 'error'; x.msg = 'No hay conexión con el generador.'; }
}
const falta = x => x.ya ? '' : !x.d ? 'los datos' : [!String(x.d.direccion || '').trim() && 'dirección', !String(x.d.barrio || '').trim() && 'barrio', !(x.d.fotos || []).length && x.d.portal !== 'c21' && 'fotos'].filter(Boolean).join(' y ');

// Inmobiliaria de cada aviso y qué comparte: lo que se guarda vale para todas las fichas de esa oficina (y se ve en el CRM)
const yaInmo = {};
function campoInmo(d, fija) {
  const nom = h('input', { type:'text', value: d.inmobiliaria || '', disabled: !!fija, placeholder:'Inmobiliaria y oficina', 'aria-label':'Inmobiliaria y oficina' });
  const que = h('select', { 'aria-label':'Cuánto comparte' }, ...[['', 'Sin averiguar'], ['NO', 'No comparte'], ['1', '1%'], ['1.5', '1,5%'], ['2', '2%'], ['OTRO', 'Otro…']].map(([v, t]) => h('option', { value: v }, t)));
  const otro = h('input', { type:'text', inputMode:'decimal', placeholder:'Ej.: 3,5', 'aria-label':'Porcentaje que comparte' }), con = h('input', { type:'text', placeholder:'Con quién hablé (opcional)', 'aria-label':'Con quién hablé' });
  const nota = h('span', { className:'field-hint', role:'status', style:'flex:1 1 100%' }), ver = () => { otro.style.display = que.value === 'OTRO' ? '' : 'none'; };
  const poner = c => { que.value = c.comparte === 'no' ? 'NO' : !c.pct ? '' : [1, 1.5, 2].includes(c.pct) ? String(c.pct) : 'OTRO'; otro.value = que.value === 'OTRO' ? String(c.pct).replace('.', ',') : ''; con.value = c.contacto || ''; nota.textContent = c.fecha ? 'Averiguado el ' + c.fecha : ''; ver(); };
  const buscar = async () => { const n = nom.value.trim(); d.inmobiliaria = n; poner({}); if (!n) return;
    try { const c = await (yaInmo[n] = yaInmo[n] || post('/inmobiliaria', { nombre: n })); if (nom.value.trim() === n && !que.value) poner(c); } catch (e) { delete yaInmo[n]; nota.textContent = 'No pude leer qué comparte.'; } };
  const guardar = h('button', { type:'button', className:'btn btn-sm btn-outline', onclick: async () => {
    const n = nom.value.trim(), pct = que.value === 'OTRO' ? Number(otro.value.replace('%', '').replace(',', '.').trim()) : Number(que.value) || 0;
    if (!n) { nota.textContent = 'Falta la inmobiliaria.'; return nom.focus(); }
    if (que.value === 'OTRO' && !(pct > 0 && pct <= 10)) { nota.textContent = 'Poné un porcentaje, por ejemplo 3 o 3,5.'; return otro.focus(); }
    guardar.disabled = true;
    try { const c = await post('/inmobiliaria', { nombre: n, guardar: true, comparte: que.value === 'NO' ? 'NO' : que.value ? 'SI' : '', pct, contacto: con.value.trim() });
      if (c.error) nota.textContent = c.error; else { Object.keys(yaInmo).forEach(k => delete yaInmo[k]); document.querySelectorAll('.inmo').forEach(x => x !== caja && x.releer(c.clave)); nota.textContent = '✓ Guardado para todas las de esta oficina.'; caja.clave = c.clave; } }
    catch (e) { nota.textContent = 'No se guardó: no hay conexión con el generador.'; }
    guardar.disabled = false;
  } }, 'Guardar');
  const caja = h('div', { className:'inmo', style:'display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px' }, nom, que, otro, con, guardar, nota);
  nom.style.flex = '2 1 200px'; que.style.cssText = 'flex:1 1 130px;width:auto'; otro.style.cssText = 'flex:0 1 90px'; con.style.flex = '1 1 180px';
  caja.releer = () => { if (!con.matches(':focus') && !otro.matches(':focus')) buscar(); };
  nom.addEventListener('change', buscar); que.addEventListener('change', () => { ver(); if (que.value === 'OTRO') otro.focus(); }); ver(); buscar();
  return caja;
}

function tarjetaTanda(x) {
  const d = x.d || {}, fija = x.ya || ['hecha', 'generando'].includes(x.estado);
  const campo = (k, t, ancho) => h('label', { style:'flex:1 1 ' + ancho + 'px;margin:0' }, t, h('input', { type:'text', value: d[k] || '', disabled: !!fija, onchange: e => { const antes = falta(x); d[k] = e.target.value.trim(); const m = x.estado === 'mapa'; if (m) { x.estado = 'listo'; x.modo = 'auto'; } if (m || antes !== falta(x)) pintarTanda(); } }));
  const boton = (t, f, cls = 'btn-outline') => h('button', { type:'button', className:'btn btn-sm ' + cls, onclick: f }, t);
  const nota = { leyendo:'Leyendo…', generando:'Generando…', hecha:'✓ Hecha', error: x.msg || '', mapa:'¿La ubicación es correcta? ' + ((x.mapa || {}).aviso || ''), listo: falta(x) ? 'Falta ' + falta(x) : x.msg || '' }[x.estado];
  const foto = (d.fotos || [])[0];
  return h('div', { style:'border:1px solid var(--linea);border-radius:10px;padding:12px;margin-top:12px;background:#fff' },
    h('div', { style:'display:flex;gap:12px' },
      foto ? h('img', { src: foto, alt:'', referrerPolicy:'no-referrer', style:'width:88px;height:88px;object-fit:cover;border-radius:8px;flex:none' }) : '',
      h('div', { style:'flex:1;min-width:0' },
        x.d ? h('div', { style:'display:flex;flex-wrap:wrap;gap:8px' }, campo('direccion', 'Dirección', 180), campo('barrio', 'Barrio', 120), campo('precio', 'Precio', 140), campo('ambientes', 'Amb.', 50)) : '',
        h('a', { href: x.url.startsWith('http') ? x.url : '#', target:'_blank', rel:'noopener', style:'display:block;margin-top:6px;font-size:12px;color:var(--tinta-suave);overflow:hidden;text-overflow:ellipsis;white-space:nowrap' }, x.url))),
    x.ya ? h('p', { className:'field-hint' }, 'Ya tiene ficha, del ' + x.ya.fecha + (x.ya.clientes ? ', para ' + x.ya.clientes : '') + '. Se usa esa; fijate que el precio siga igual.') : '',
    nota ? h('p', { className:'field-hint', style: x.estado === 'error' || x.estado === 'mapa' || (x.estado === 'listo' && nota) ? 'color:var(--red)' : '' }, nota) : '',
    x.estado === 'mapa' ? h('iframe', { src:'https://maps.google.com/maps?q=' + Number(x.mapa.lat) + ',' + Number(x.mapa.lng) + '&z=17&output=embed', title:'Mapa', style:'width:100%;height:200px;border:0;border-radius:8px;margin-top:8px' }) : '',
    x.d && !x.ya ? h('details', { open: !!x.abierta, ontoggle: e => x.abierta = e.target.open, style:'margin-top:8px;font-size:13px' }, h('summary', { style:'cursor:pointer' }, 'Descripción'),
      h('textarea', { value: d.descripcion || '', disabled: !!fija, style:'min-height:140px;font-size:13px;margin-top:6px', onchange: e => d.descripcion = e.target.value })) : '',
    x.d ? (x.inmo && x.inmoDe === x.d ? x.inmo : (x.inmoDe = x.d, x.inmo = campoInmo(x.d, x.ya))) : '',
    x.d && cliTanda.lista().length ? h('div', { style:'display:flex;flex-wrap:wrap;gap:12px;margin-top:10px' }, ...cliTanda.lista().map(n => h('label', { style:'display:flex;gap:6px;align-items:center;margin:0;font-size:13px;text-transform:none;letter-spacing:0' },
      h('input', { type:'checkbox', checked: !x.sin.has(n), disabled: ['hecha', 'generando'].includes(x.estado), style:'width:auto', onchange: e => { e.target.checked ? x.sin.delete(n) : x.sin.add(n); } }), n))) : '',
    h('div', { style:'display:flex;flex-wrap:wrap;gap:8px;margin-top:10px' },
      x.estado === 'mapa' ? boton('Sí, es ahí', () => decidir(x, 'forzar'), 'btn-primary') : '', x.estado === 'mapa' ? boton('Sin mapa', () => decidir(x, 'sin')) : '',
      x.estado === 'error' && !corriendo ? boton('Reintentar', async () => { await leerUna(x); pintarTanda(); }) : '',
      x.ya && x.estado === 'listo' && !corriendo ? boton('Hacer una nueva', async () => { x.d = null; const p = leerUna(x); pintarTanda(); await p; pintarTanda(); }) : '',
      !['hecha', 'generando'].includes(x.estado) && !corriendo ? boton('Quitar', () => { tanda = tanda.filter(y => y !== x); pintarTanda(); }) : ''));
}
function pintarTanda() {
  document.getElementById('t-lista').replaceChildren(...tanda.map(tarjetaTanda));
  const n = tanda.filter(x => x.estado === 'listo' && !falta(x)).length, b = document.getElementById('t-generar');
  b.style.display = n || corriendo ? 'block' : 'none'; b.disabled = corriendo; document.getElementById('t-leer').disabled = corriendo;
  b.textContent = corriendo ? 'Trabajando…' : n === 1 ? 'Generar y publicar 1' : 'Generar y publicar las ' + n;
}
function decidir(x, modo) { x.modo = modo; x.estado = 'listo'; pintarTanda(); generarTanda(); }

async function generarTanda() {
  if (corriendo) return;   // si está corriendo, el ciclo de abajo la toma sola
  cliTanda.nombres(); corriendo = true;
  document.getElementById('t-status').scrollIntoView({ behavior:'smooth', block:'center' });
  const nuevas = []; let x, algo = false;
  while ((x = tanda.find(y => y.estado === 'listo' && !falta(y) && !y.fallo))) {
    x.estado = 'generando'; x.msg = ''; pintarTanda();
    tStatus('Generando ' + (x.d.direccion || '') + '…', 'info');
    try {
      const r = x.ya ? await post('/sumar', { link: x.ya.link, clientes: para(x) })
        : await post('/generar', { ...x.d, url_original: x.url, clientes: para(x), mapa_modo: x.modo || 'auto', tanda: true });
      if (r.confirmar_mapa) { x.mapa = r.confirmar_mapa; x.estado = 'mapa'; }
      else if (r.error) { x.estado = 'listo'; x.fallo = true; x.msg = r.error; }
      else { x.estado = 'hecha'; x.link = r.url; x.codigos = r.codigos || {}; x.sinPlanilla = !r.sheet_ok; algo = true; if (!x.ya) nuevas.push(r.archivo); }
    } catch (e) { x.estado = 'listo'; x.fallo = true; x.msg = 'Se cortó la conexión con el generador.'; }
    pintarTanda();
  }
  let pub = {};
  if (algo) { tStatus('Subiendo todo junto…', 'info'); try { pub = await post('/publicar', { nuevas }); if (pub.error) pub.push_error = pub.error; } catch (e) { pub = { push_error:'se cortó la conexión con el generador' }; } }
  tanda.forEach(y => delete y.fallo); corriendo = false; pintarTanda();
  const hechas = tanda.filter(y => y.estado === 'hecha'), quedan = tanda.length - hechas.length, sinP = hechas.filter(y => y.sinPlanilla);
  pintarMensajes(document.getElementById('t-mensajes'), cliTanda.lista().map(n => [n, hechas.filter(y => !y.sin.has(n)).map(y => ({ ...y.d, link: y.link, codigos: y.codigos }))]));
  if (!cliTanda.lista().length) document.getElementById('t-mensajes').replaceChildren(...hechas.map(y => h('a', { href: y.link, target:'_blank', rel:'noopener', style:'display:block;margin-top:8px;font-size:13px;word-break:break-all' }, y.link)));
  const resto = (quedan ? (quedan === 1 ? ' Queda 1' : ' Quedan ' + quedan) + ' sin generar: fijate en la lista.' : '') + (sinP.length ? ' No pude anotar en la planilla: ' + sinP.map(y => y.d.direccion).join(', ') + '.' : '') + (hechas.some(y => para(y).some(n => !(y.codigos || {})[n])) ? ' Algunos links salieron sin el aviso de vista.' : '');
  if (pub.push_error) return tStatus('✗ Se generaron en tu Mac pero NO se subieron (los links no van a andar): ' + pub.push_error, 'error');
  if (!hechas.length) return tStatus('No se generó ninguna.' + resto, 'error');
  if (!pub.vigilar) return tStatus('✓ Listas para mandar.' + resto, resto ? 'error' : 'success');
  tStatus('Publicando… todavía no las mandes (30 segundos a 2 minutos).' + resto, 'info');
  clearInterval(esperaTimer);
  esperaTimer = setInterval(async () => {
    const e = await fetch('/estado/' + encodeURIComponent(pub.vigilar)).then(r => r.json()).catch(() => ({}));
    if (e.estado === 'online') { clearInterval(esperaTimer); tStatus('✓ Ya están online: listas para mandar.' + resto, 'success'); }
    else if (e.estado === 'demorado') { clearInterval(esperaTimer); tStatus('⚠ Tarda más de lo normal: abrí una antes de mandarlas.' + resto, 'error'); }
  }, 5000);
}
</script>
</body>
</html>"""

# ─── DETECCIÓN AUTOMÁTICA DE BADGES ───────────────────────────────────────────
BADGE_RULES = [
    # (lista de keywords, badge a mostrar, clase css)
    (['apto crédito', 'apto credito', 'apto al crédito', 'apto al credito'], 'Apto crédito', 'grn'),
    (['apto mascota', 'apto mascotas', 'mascotas permitidas'], 'Apto mascota', ''),
    (['apto profesional'], 'Apto profesional', ''),
    (['parrilla'], 'Parrilla', ''),
    (['quincho'], 'Quincho', ''),
    (['cochera', 'garage', 'garaje', 'guarda coche', 'guardacoche', 'coche'], 'Cochera', ''),
    (['amenities', 'sum ', ' sum,', 'pileta', 'gimnasio', 'piscina'], 'Amenities', ''),
    (['muy luminoso', 'luminoso', 'mucha luz', 'excelente luminosidad'], 'Luminoso', ''),
    (['terraza'], 'Terraza', ''),
    (['jardín', 'jardin'], 'Jardín', ''),
    (['seguridad 24', 'vigilancia', 'seguridad las 24'], 'Seguridad 24hs', ''),
    (['a estrenar', 'estrenar'], 'A estrenar', 'org'),
]
MAX_BADGES = 6

def detectar_badges(datos: dict) -> list:
    """
    Detecta badges automáticamente desde descripción + título + atributos.
    Devuelve lista de strings, máximo MAX_BADGES.
    Respeta badges ya seteados manualmente si vienen en datos['badges'].
    """
    # Texto base para buscar
    texto = ' '.join([
        datos.get('descripcion', ''),
        datos.get('titulo', ''),
        datos.get('tipo', ''),
        datos.get('disposicion', ''),
        str(datos.get('ambientes', '')),
        datos.get('tags', ''),
    ]).lower()

    encontrados = []
    for keywords, badge, _ in BADGE_RULES:
        for kw in keywords:
            if kw in texto and not re.search(r'\bno (?:es )?' + re.escape(kw), texto):   # "no es apto crédito"
                # ponytail: si el texto dice "no es X" y "X" en otro lado, gana el "no"; editable a mano en el form
                encontrados.append(badge)
                break  # no duplicar si hay múltiples keywords del mismo badge

    # Respetar badges manuales existentes, agregar detectados sin duplicar
    manuales = [b for b in datos.get('badges', []) if b and b.strip()]
    vistos = set(b.lower() for b in manuales)
    for b in encontrados:
        if b.lower() not in vistos and len(manuales) < MAX_BADGES:
            manuales.append(b)
            vistos.add(b.lower())

    return manuales[:MAX_BADGES]


# ─── EXTRACCIÓN ZONAPROP ────────────────────────────────────────────────────────
def extraer_zonaprop(url: str) -> dict:
    html = _leer_html(url)  # link o archivo guardado con Cmd+S

    # Extraer JSON avisoInfo embebido
    m = re.search(r'const avisoInfo\s*=\s*(\{.*?\})\s*\n\s*const dataLayerInfo', html, re.DOTALL)
    if not m:
        raise ValueError("No se encontró avisoInfo en la página. ZonaProp puede estar bloqueando el scraping.")

    # Limpiar y parsear JSON (tiene trailing commas a veces)
    raw = m.group(1)
    # Extraer campos específicos con regex más robusto
    datos = {}

    # Precio
    pm = re.search(r"'price'\s*:\s*'([^']+)'", raw)
    datos['precio'] = pm.group(1).strip() if pm else ''

    # Operación
    om = re.search(r"'operationType'\s*:\s*'([^']+)'", html)
    datos['operacion'] = om.group(1).capitalize() if om else 'Venta'

    # Tipo de propiedad — tipoDePropiedad es el campo más confiable
    tm = re.search(r"'tipoDePropiedad'\s*:\s*'([^']+)'", html)
    if not tm:
        tm = re.search(r"'realEstateType'\s*:\s*\{\"name\":\"([^\"]+)\"", raw)
    if not tm:
        tm = re.search(r"'propertyType'\s*:\s*'([^']+)'", html)
    datos['tipo'] = tm.group(1).strip() if tm else 'Departamento'

    # Dirección
    dm = re.search(r'"name"\s*:\s*"([^"]+)","visibility"', raw)
    datos['direccion'] = dm.group(1) if dm else ''

    # Barrio — múltiples fuentes de fallback
    bm = re.search(r"'terminoUbicacion'\s*:\s*'([^']+)'", html)
    if not bm:
        bm = re.search(r"locationName\s*=\s*\"([^\"]+)\"", html)
    if not bm:
        bm = re.search(r"'ciudad'\s*:\s*'([^']+)'", html)
    datos['barrio'] = bm.group(1).strip() if bm else ''

    # Descripción — el campo usa comillas dobles en el HTML de ZonaProp
    desc_m = re.search(r"'description'\s*:\s*\"(.*?)\",\s*\n", raw, re.DOTALL)
    if not desc_m:
        desc_m = re.search(r"'description'\s*:\s*'(.*?)',\s*\n", raw, re.DOTALL)
    if desc_m:
        desc = desc_m.group(1)
        desc = re.sub(r'<span[^>]*>.*?</span>', '', desc, flags=re.DOTALL)
        desc = re.sub(r'<[^>]+>', '\n', desc)
        desc = re.sub(r'\\n', '\n', desc)
        desc = re.sub(r'\n{3,}', '\n\n', desc)
        datos['descripcion'] = desc.strip()
    else:
        datos['descripcion'] = ''

    # Main features
    mf_m = re.search(r"'mainFeatures'\s*:\s*(\{.*?\}),\s*\n", raw, re.DOTALL)
    if mf_m:
        mf_raw = mf_m.group(1)
        def feat(key):
            m = re.search(rf'"{key}"\s*:\s*\{{[^}}]*"value"\s*:\s*"([^"]+)"', mf_raw)
            return m.group(1) if m else ''
        datos['ambientes']    = feat('CFT1')
        datos['dormitorios']  = feat('CFT2')
        datos['banos']        = feat('CFT3')
        datos['toilette']     = feat('CFT4') or ''
        datos['sup_total']    = feat('CFT100')
        datos['sup_cubierta'] = feat('CFT101')
        datos['antiguedad']   = feat('CFT5')
        datos['disposicion']  = feat('1000019')
        datos['orientacion']  = feat('1000027') or ''

    # Expensas
    exp_m = re.search(r"'expenses'\s*:\s*'([^']+)'", raw)
    if not exp_m:
        exp_m = re.search(r'"expenses"\s*:\s*"([^"]+)"', raw)
    if not exp_m:
        exp_m = re.search(r"'expenses'\s*:\s*(\d+)", raw)
    if exp_m:
        exp_val = exp_m.group(1).strip()
        if exp_val and exp_val != '0':
            if exp_val.isdigit():
                datos['expensas'] = f"$ {int(exp_val):,}".replace(',', '.')
            else:
                datos['expensas'] = exp_val
        else:
            datos['expensas'] = ''
    else:
        datos['expensas'] = ''

    # Fotos (pictures array)
    pics_m = re.search(r"'pictures'\s*:\s*(\[.*?\]),\s*\n\s*\n", raw, re.DOTALL)
    fotos = []
    if pics_m:
        urls = re.findall(r'"url1200x1200"\s*:\s*"([^"]+)"', pics_m.group(1))
        fotos = [u for u in urls if u]
    datos['fotos'] = fotos

    # Tags/flags de ZonaProp (flagsFeatures) — incluye "Apto crédito", etc.
    flags_m = re.search(r"'flagsFeatures'\s*:\s*(\[.*?\])", raw, re.DOTALL)
    if flags_m:
        labels = re.findall(r'"label"\s*:\s*"([^"]+)"', flags_m.group(1))
        datos['tags'] = ' '.join(labels).lower()
    else:
        datos['tags'] = ''

    # Inmobiliaria/publisher
    pub_m = re.search(r"'publisher'\s*:\s*\{[^}]*?'name'\s*:\s*'((?:\\.|[^'\\])+)'", raw)
    if not pub_m:
        pub_m = re.search(r'"realEstateAgency"\s*:\s*\{[^}]*"name"\s*:\s*"([^"]+)"', raw)
    if not pub_m:
        pub_m = re.search(r'"advertiser"\s*:\s*\{[^}]*"name"\s*:\s*"([^"]+)"', raw)
    datos['inmobiliaria'] = re.sub(r'\\(.)', r'\1', pub_m.group(1)).strip() if pub_m else ''   # viene escapado: D\'Adam

    # WhatsApp / teléfono — fallback chain
    wa_m = re.search(r"'whatsApp'\s*:\s*'([^']+)'", raw)
    if wa_m:
        datos['whatsapp_publicador'] = wa_m.group(1).strip()
    else:
        ph_m = re.search(r"'phone'\s*:\s*'([^']+)'", raw)
        if ph_m:
            datos['whatsapp_publicador'] = ph_m.group(1).strip()
        else:
            pp_m = re.search(r"'partialPhone'\s*:\s*'([^']+)'", raw)
            datos['whatsapp_publicador'] = pp_m.group(1).strip() if pp_m else ''

    # Fecha real de publicacion
    fp_m = re.search(r"'publicationDateFormatted'\s*:\s*'([^']+)'", raw)
    datos['fecha_publicacion'] = fp_m.group(1).strip() if fp_m else ''

    # video del aviso: bloque ld+json VideoObject; si no hay, un link de YouTube en la descripción
    vm = (re.search(r'"@type"\s*:\s*"VideoObject".{0,300}?"contentUrl"\s*:\s*"([^"]+)"', html, re.S)
          or re.search(r'(https?://(?:www\.)?(?:youtube\.com/(?:shorts/|watch\?v=)|youtu\.be/)[\w-]{11})', datos.get('descripcion', '')))
    datos['video'] = vm.group(1) if vm else ''

    datos['badges'] = detectar_badges(datos)
    return datos
def _parse_ml_html(html: str) -> dict:
    """Extrae datos del HTML de un aviso de MercadoLibre (specs, precio, fotos, badges)."""
    datos = {'operacion': 'Venta', 'fotos': []}
    def og(p):
        m = re.search(r'<meta property="' + re.escape(p) + r'" content="([^"]*)"', html)
        return _html_esc.unescape(m.group(1)) if m else ''
    title = og('og:title')
    pm = re.search(r'-\s*(US\$|U\$S|\$)\s*([\d.,]+)\s*$', title)
    datos['precio'] = (("USD" if pm.group(1).upper() in ('US$', 'U$S') else "$") + " " + pm.group(2)) if pm else ''
    attrs = {}
    for k, v in re.findall(r'\{"id":"([^"]+)","text":"([^"]*)"\}', html):
        attrs.setdefault(k, _html_esc.unescape(v))
    g = lambda k: attrs.get(k, '')
    def num(s):
        m = re.search(r'[\d.]+', (s or '').replace(' ', ''))
        return m.group(0) if m else ''
    datos['tipo'] = g('Tipo de departamento') or 'Departamento'
    datos['ambientes'] = g('Ambientes')
    datos['dormitorios'] = g('Dormitorios')
    datos['banos'] = g('Baños')
    datos['sup_total'] = num(g('Superficie total'))
    datos['sup_cubierta'] = num(g('Superficie cubierta'))
    datos['antiguedad'] = num(g('Antigüedad'))
    datos['orientacion'] = g('Orientación')
    datos['disposicion'] = g('Disposición')
    datos['expensas'] = num(g('Expensas')) if g('Expensas') else ''
    nb = re.search(r'"neighborhood":"([^"]+)"', html)
    datos['barrio'] = nb.group(1) if nb else ''
    datos['direccion'] = ''
    datos['descripcion'] = og('og:description')
    pics = []
    for u in re.findall(r'https://http2\.mlstatic\.com/(D_NQ_NP_[\w-]+\.webp)', html):
        full = 'https://http2.mlstatic.com/' + re.sub(r'^D_NQ_NP_', 'D_NQ_NP_2X_', u)
        if full not in pics:
            pics.append(full)
    datos['fotos'] = pics
    tl = (title + ' ' + datos['descripcion']).lower()
    badges = []
    if any(w in tl for w in ['apto cred', 'apto créd', 'crédito', 'credito']):
        badges.append('Apto crédito')
    for spec, lbl in [('Balcón', 'Balcón'), ('Ascensor', 'Ascensor'), ('Pileta', 'Pileta'), ('Parrilla', 'Parrilla'), ('Terraza', 'Terraza'), ('Seguridad', 'Seguridad'), ('Aire acondicionado', 'Aire acondicionado'), ('Dormitorio en suite', 'Suite')]:
        if g(spec).strip().lower() in ('sí', 'si'):
            badges.append(lbl)
    if num(g('Cocheras')) not in ('', '0'):
        badges.append('Cochera')
    datos['badges'] = badges[:6]
    datos['inmobiliaria'] = ''
    datos['whatsapp_publicador'] = ''
    return datos


def extraer_ml(url_or_path: str) -> dict:
    """Extrae un aviso de MercadoLibre desde su página HTML.
    Acepta la URL del aviso (la descarga) o el path a la página guardada con Cmd+S.
    (ML cerró el acceso libre a su API, por eso se lee la página en vez de la API.)"""
    src = (url_or_path or '').strip()
    p = Path(src.replace('file://', ''))
    if p.exists() and p.is_file():
        html = p.read_text(encoding='utf-8', errors='ignore')
    else:
        if not re.search(r'MLA-?\d+', src):
            raise ValueError("Pegá la URL del aviso de ML (debe contener MLAxxxxxxxx) o el path de la página guardada con Cmd+S.")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept-Language': 'es-AR,es;q=0.9',
        }
        try:
            r = requests.get(src, headers=headers, timeout=15)
            r.raise_for_status()
            html = r.text
        except Exception:
            raise ValueError("No pude descargar la página de ML (a veces bloquea pedidos automáticos). Abrí el aviso, guardalo con Cmd+S («Página web, solo HTML») y pegá el path del archivo acá. También podés usar la pestaña Manual.")
    datos = _parse_ml_html(html)
    if not (datos.get('precio') or datos.get('ambientes') or datos.get('barrio')):
        raise ValueError("No pude leer los datos del aviso de ML. Guardá la página con Cmd+S y pegá el path del archivo, o usá la pestaña Manual.")
    return datos


def extraer_c21(html_path_or_url: str) -> dict:
    """C21 es SPA — extrae desde meta OG tags. Acepta HTML guardado o URL."""
    from pathlib import Path as _Path
    if _Path(html_path_or_url).exists():
        html = _Path(html_path_or_url).read_text(encoding='utf-8', errors='ignore')
    else:
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        r = requests.get(html_path_or_url, headers=headers, timeout=20)
        r.raise_for_status()
        html = r.text

    if 'c21arg.urbanube.com' in html:
        return _c21_nuevo(html)

    soup = BeautifulSoup(html, 'html.parser')
    datos = {'operacion': 'Venta', 'fotos': []}

    # Meta OG
    og = {}
    for meta in soup.find_all('meta'):
        prop = meta.get('property','') or meta.get('name','')
        content = meta.get('content','')
        if prop and content:
            og[prop] = content

    titulo = og.get('og:title', '')
    descripcion = og.get('og:description', '')

    # Tipo desde título
    TIPO_MAP = {'ph': 'PH', 'departamento': 'Departamento', 'casa': 'Casa',
                'local': 'Local', 'oficina': 'Oficina', 'terreno': 'Terreno'}
    datos['tipo'] = 'Departamento'
    for k, v in TIPO_MAP.items():
        if k in titulo.lower():
            datos['tipo'] = v
            break

    # Operación desde título
    datos['operacion'] = 'Alquiler' if 'alquiler' in titulo.lower() else 'Venta'

    # Barrio desde título — último token antes de "Argentina"
    barrio_m = re.search(r'en\s+([\w\s]+?)(?:\s+\w+)?\s+Argentina', titulo, re.I)
    datos['barrio'] = barrio_m.group(1).strip() if barrio_m else ''

    # Dirección desde descripción — primera línea suele tenerla
    datos['direccion'] = ''
    dir_m = re.search(r'(?:calle|av[.]|avenida|entre)\s+([^.\n]+)', descripcion, re.I)
    if dir_m:
        datos['direccion'] = dir_m.group(1).strip()

    # Precio — C21 SPA no lo incluye en el HTML estático, dejamos vacío para completar
    datos['precio'] = ''

    # Descripción limpia
    datos['descripcion'] = descripcion.strip()

    # Dormitorios desde título
    dorm_m = re.search(r'(\d+)\s+[Dd]ormitorios?', titulo)
    datos['dormitorios'] = dorm_m.group(1) if dorm_m else ''

    # Fotos desde meta og:image (solo las que hay — resto manual)
    fotos = []
    for meta in soup.find_all('meta', property='og:image:secure_url'):
        url = meta.get('content','')
        if url and url not in fotos:
            fotos.append(url)
    if not fotos:
        for meta in soup.find_all('meta', property='og:image'):
            url = meta.get('content','')
            if url and url.startswith('http') and url not in fotos:
                fotos.append(url)
    # También buscar en CDN
    cdn_urls = re.findall(r"https://cdn\.21online\.lat[^\s\"'<>]+\.(?:jpg|jpeg|png|webp)", html, re.I)
    for u in cdn_urls:
        if u not in fotos:
            fotos.append(u)
    datos['fotos'] = fotos

    # Inmobiliaria — C21 SPA no expone este dato en meta OG, se deja vacío
    datos['inmobiliaria'] = ''
    datos['whatsapp_publicador'] = ''
    datos['fecha_publicacion'] = ''

    datos['badges'] = detectar_badges(datos)
    return datos

# ─── LIMPIEZA DE DESCRIPCIÓN (datos de otras inmobiliarias, disclaimers, CTAs) ───
# Siempre se conserva (datos de la operación, no del colega)
CONSERVAR = re.compile(r'apto\s+cr[eé]dito|2371|permuta|accesib|discapacidad', re.I)
# Señal fuerte: se borra en cualquier parte del texto
FUERTE = re.compile('|'.join([
    r'(?:\+?54\s*9?\s*)?\(?\b(?:11|15)\)?[\s.-]*\d{4}[\s.-]*\d{4}\b',          # teléfono
    r'\S+@\S+\.\w+', r'https?://|www\.',                                        # email, link
    r'\b(?:C\.?U\.?C\.?I\.?C\.?B\.?A|CPI|CSI|CMCPSI|C\.?M\.?C\.?P\.?D\.?J\.?L\.?M|CPMCAL|C\.?U\.?I\.?T)\b',
    r'\bmatr[ií]cula|\bcolegiad[oa]s?\b|\bmartilleros?\b',
    r'corredor(?:a|es)?\s+(?:responsable|p[uú]blico|inmobiliario|colegiado)',
    r'^\s*-?\s*contacto\s*:', r'corretaje|intermediaci[oó]n',
    r'©|derechos reservados|marcas? de servicio',
    r'RAU S\.?R\.?L|RE/?MAX|Coldwell|Mudafy|KiteProp|Tokko|Lendar|\bKP - T -|century\s*21|\bc21\b',
    r'\baproximad[oa]s\b|orientativ|contractual|sujet[oa]s? a verificaci|t[ií]tulo de propiedad',
    r'\bcomisi[oó]n|oficinas? (?:inmobiliaria|adherida|de la red)|red de servicios|\bley (?:nacional )?\d',
]), re.I | re.M)
# Señal débil: solo se borra al principio o al final del texto
DEBIL = re.compile(r'consult[aá](?:nos|me)|contact[aá](?:me|nos)|escrib[ií](?:me|nos)|llam[aá](?:me|nos)'
                   r'|coordin\w* (?:una|tu|la) visita|agend[aá]|ven[ií]? a conocer|no te pierdas'
                   r'|si ten[eé]s que vender|vend[eé]s para comprar|te asesoramos|operaci[oó]n simult[aá]nea|m[aá]s info', re.I)
BASURA = re.compile(r'^[\W_]*$')
# "El equipo de Century21 vende DEPARTAMENTO 3 AMBIENTES." → se saca solo el comienzo, queda la propiedad
PREFIJO = re.compile(r'^\s*(?:(?:el|nuestro)\s+equipo\s+de\s+[^.\n]{1,40}?|(?:inmobiliaria\s+)?(?:century\s*21|c21|re/?max|coldwell banker)[^.\n]{0,25}?)'
                     r'\s+(?:vende|ofrece|presenta|comercializa|te\s+ofrece)\s+', re.I)  # líneas sin letras ni números ("--", "-", "̳")


def _frases(linea):
    return [f for f in re.split(r'(?<=[.!?])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])', linea.strip()) if f]


def separar_frases(texto: str, largo_min: int = 250) -> str:
    """Líneas larguísimas (descripciones aplanadas en un solo párrafo, con viñetas '•' o ' * ') se separan
    en frases y viñetas: se leen mejor y la limpieza trabaja frase por frase en vez de borrar el párrafo entero."""
    def partir(l):
        l = re.sub(r'\s*•\s*', '\n• ', l)
        l = re.sub(r'\s+\*\s+', '\n* ', l)
        # corta en fin de frase, salvo después de abreviaturas cortas ("Av.", "J. B.", "Dr.")
        return re.sub(r'(?<=[.!?])\s+(?=[¿¡A-ZÁÉÍÓÚÑ"“])',
                      lambda m: ' ' if re.search(r'(?:^|[\s(])(?:[A-ZÁÉÍÓÚÑ]|Av|Avda|Dr|Dra|Sr|Sra|Ing|Arq|Lic|Gral|Pte|Pje|Nro|N[º°]|Ej|aprox)\.$',
                                                 l[:m.start()], re.I) else '\n', l)
    lineas = texto.strip().split('\n')
    aplanada = lambda l: len(l) > largo_min and (len(lineas) == 1 or len(re.findall(r'•|\s\*\s', l)) >= 3)
    # ponytail: los párrafos normales (largos pero con saltos de línea y sin viñetas) quedan como están
    return '\n'.join(partir(l) if aplanada(l) else l for l in lineas).strip()


def limpiar_descripcion(texto, inmobiliaria=''):
    """Devuelve (texto_limpio, lo_que_se_sacó). Borra datos de inmobiliarias/agentes, disclaimers y CTAs.
    Bordes (principio/final): se borra con señal fuerte o débil. Medio: solo con señal fuerte.
    ponytail: reglas armadas con 9 avisos reales de ZonaProp; si se escapa algo, sumar el patrón a FUERTE/DEBIL."""
    marcas = FUERTE
    palabra = (inmobiliaria or '').split()[:1]
    if palabra and len(palabra[0]) >= 5:   # "Pallarols", "ROILANDS", "TIZADO"; no "RED"
        marcas = re.compile(FUERTE.pattern + '|' + r'\b' + re.escape(palabra[0]) + r'\b', re.I | re.M)
    texto = separar_frases(texto)
    lineas, sacado = texto.split('\n'), []
    for i, l in enumerate(lineas):                   # primera línea con texto: sacar "El equipo de X vende"
        if l.strip():
            m = PREFIJO.match(l)
            if m:
                sacado.append(m.group(0).strip())
                resto = l[m.end():]
                lineas[i] = resto[:1].upper() + resto[1:]
            break

    def tiene_marca(l, debil):
        return bool(marcas.search(l) or (debil and DEBIL.search(l)))

    def recortar_borde(idx):
        # recorre desde el borde hacia adentro; frena en la primera línea "de la propiedad".
        # Pasar por una línea que se conserva ("Apto crédito") apaga las señales débiles hasta
        # volver a entrar en un bloque legal (señal fuerte).
        debil = True
        for i in idx:
            l = lineas[i]
            if l is None:          # ya lo sacó la otra pasada
                continue
            if BASURA.match(l):
                lineas[i] = None
                continue
            if not tiene_marca(l, debil):
                if CONSERVAR.search(l):
                    debil = False
                    continue
                return
            if marcas.search(l):
                debil = True
            rescatar = [f for f in _frases(l) if CONSERVAR.search(f)]
            sacado.extend(f for f in _frases(l) if f not in rescatar)
            lineas[i] = ' '.join(rescatar) if rescatar else None

    recortar_borde(range(len(lineas) - 1, -1, -1))   # desde abajo
    recortar_borde(range(len(lineas)))               # desde arriba
    for i, l in enumerate(lineas):                   # en el medio: solo señales fuertes, frase por frase
        if l is None:
            continue
        if BASURA.match(l) and l.strip():
            lineas[i] = None
            continue
        quedan = []
        for f in _frases(l):
            if marcas.search(f) and not CONSERVAR.search(f):
                sacado.append(f)
            else:
                quedan.append(f)
        lineas[i] = ' '.join(quedan) if (quedan or not l.strip()) else None
    limpio = '\n'.join(l for l in lineas if l is not None)
    sacado.sort(key=texto.find)  # en el orden en que aparecían
    return re.sub(r'\n{3,}', '\n\n', limpio).strip(), sacado


def normalizar_texto(t: str) -> str:
    """Entidades HTML (&#x1d400;, &#xa9;) → caracteres, y letras 'decoradas' (negritas/itálicas
    Unicode tipo 𝐀𝐔𝐑𝐀) → letras comunes. Solo toca ese bloque Unicode: m², 7º, ½ quedan igual."""
    import unicodedata
    t = _html_esc.unescape(t or '')
    t = ''.join(unicodedata.normalize('NFKC', c) if 0x1D400 <= ord(c) <= 0x1D7FF else c for c in t)
    return unicodedata.normalize('NFC', t)  # junta la tilde suelta con su letra: 'A' + '́' → 'Á'


# dominio → portal. Orden importa: una ficha de Propio puede nombrar a "Century 21" en el texto.
_PORTALES = [('propio.com.ar', 'propio'), ('tokkobroker', 'propio'), ('roomix', 'roomix'), ('zonaprop', 'zonaprop'),
             ('mercadolibre', 'ml'), ('argenprop', 'argenprop'), ('century21', 'c21'), ('21online', 'c21'), ('c21arg', 'c21')]


def detectar_portal(url_o_path: str) -> str:
    """Link → por el dominio. Archivo guardado con Cmd+S → por su URL canónica (o el contenido)."""
    from urllib.parse import urlparse
    p = Path(url_o_path).expanduser()
    if p.exists():
        html = p.read_text(encoding='utf-8', errors='ignore')
        m = re.search(r'<(?:link[^>]+rel="canonical"[^>]+href|meta[^>]+property="og:url"[^>]+content)="([^"]+)"', html)
        texto = (m.group(1) if m else '') or html
    else:
        texto = urlparse(url_o_path if '://' in url_o_path else 'https://' + url_o_path).netloc.lower()
    for clave, portal in _PORTALES:
        if clave in texto.lower():
            return portal
    sitio = texto if not p.exists() else 'ese archivo'
    raise ValueError(f'Link no soportado: el generador no sabe leer {sitio}. Solo funciona con ZonaProp, MercadoLibre, '
                     'Argenprop, Century 21, Propio y Roomix. Para este, cargala con "Manual" (o pedí que se agregue el portal).')


_UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
       'Accept-Language': 'es-AR,es;q=0.9'}
_TIPOS = {'ph': 'PH', 'departamento': 'Departamento', 'casa': 'Casa', 'local': 'Local',
          'oficina': 'Oficina', 'terreno': 'Terreno', 'duplex': 'Duplex', 'dúplex': 'Duplex', 'loft': 'Loft'}


def _leer_html(url_o_path: str) -> str:
    p = Path(url_o_path).expanduser()
    if p.exists():
        return p.read_text(encoding='utf-8', errors='ignore')
    r = requests.get(url_o_path, headers=_UA, timeout=20)
    r.raise_for_status()
    return r.text


def _texto(soup) -> str:
    for t in soup(['script', 'style', 'svg']):
        t.decompose()
    return soup.get_text('\n', strip=True)


def _specs(txt: str, datos: dict):
    """Bloque '3 / ambientes / 2 / dormitorios / 1 / baño / 145 m² totales / 74 m² cubiertos'
    (mismo formato en Propio y en C21 nuevo). Toma la primera aparición = la propiedad, no las similares."""
    def n(pat):
        m = re.search(pat, txt, re.I)
        return m.group(1) if m else ''
    datos['ambientes']    = n(r'(\d+)\s+ambientes?\b')
    datos['dormitorios']  = n(r'(\d+)\s+dormitorios?\b')
    datos['banos']        = n(r'(\d+)\s+baños?\b')
    datos['sup_total']    = n(r'(\d+)\s*m²\s+totales')
    datos['sup_cubierta'] = n(r'(\d+)\s*m²\s+cubiertos')
    datos['disposicion']  = n(r'\nDisposición\n([^\n]+)')


def _tipo_operacion(titulo: str, datos: dict):
    t = titulo.lower()
    datos['tipo'] = next((v for k, v in _TIPOS.items() if re.search(rf'\b{k}\b', t)), 'Departamento')
    datos['operacion'] = 'Alquiler' if 'alquiler' in t else 'Venta'


def _precio(txt: str) -> str:
    m = re.search(r'(USD|US\$|U\$S|\$)\s*\n?\s*([\d.]+)', txt)
    if not m:
        return ''
    return ('$' if m.group(1) == '$' else 'USD') + ' ' + m.group(2)


def _c21_nuevo(html: str) -> dict:
    """century21.com.ar/propiedades/ID — server-rendered: ld+json (fotos, descripción) + texto visible."""
    import json as _json
    ld = {}
    for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            j = _json.loads(m)
        except ValueError:
            continue
        if j.get('@type') == 'Product':
            ld = j
            break
    soup = BeautifulSoup(html, 'html.parser')
    og_desc = (soup.find('meta', property='og:description') or {}).get('content', '')
    txt = _texto(soup)
    datos = {}
    titulo = ld.get('name', '')
    _tipo_operacion(titulo, datos)
    # og:description = "Floresta, Buenos Aires, CABA · *US$ 109.000* · *Inmobiliaria*"
    partes = [x.strip(' *') for x in og_desc.split('·')]
    datos['barrio'] = partes[0].split(',')[0].strip() if partes else ''
    datos['inmobiliaria'] = partes[2] if len(partes) > 2 else ''
    # dirección: la línea "Avenida Rivadavia 8338, 7°57, Floresta, ..."
    dm = re.search(r'\n([^\n,]+\d[^\n,]*),[^\n]*' + re.escape(datos['barrio']) + ',', txt) if datos['barrio'] else None
    datos['direccion'] = dm.group(1).strip() if dm else ''
    datos['precio'] = _precio(txt)
    _specs(txt, datos)
    em = re.search(r'\nExpensas\n([\d.]+)', txt)
    datos['expensas'] = f'$ {em.group(1)}' if em else ''
    am = re.search(r'Año de Construcción\n([\d.]+)', txt)
    anio = int(am.group(1).replace('.', '')) if am else 0
    datos['antiguedad'] = str(time.localtime().tm_year - anio) if 1800 < anio <= time.localtime().tm_year else ''
    om = re.search(r'\nOrientaci[oó]n[^\n]*\n(Norte|Sur|Este|Oeste|Noreste|Noroeste|Sudeste|Sudoeste)\b', txt)
    datos['orientacion'] = om.group(1) if om else ''
    datos['toilette'] = '1' if '\nToilette\n' in txt else ''
    # el ld+json corta la descripción a ~500 caracteres: el texto visible la tiene completa
    dm = re.search(r'\nDescripción\n(.*?)\nVer más\n', txt, re.S)
    datos['descripcion'] = (dm.group(1) if dm else ld.get('description') or '').strip()
    imgs = ld.get('image') or []
    datos['fotos'] = list(dict.fromkeys(imgs if isinstance(imgs, list) else [imgs]))
    # el video viene en su propio campo del payload (escapado); si no, buscarlo en la descripción
    yid = re.search(r'youtubeVideoId\\?":\\?"([\w-]{11})', html)
    vm = re.search(r'https?://(?:www\.)?(?:youtube\.com/(?:shorts/|watch\?v=)|youtu\.be/)[\w-]{11}', datos['descripcion'])
    datos['video'] = f'https://www.youtube.com/watch?v={yid.group(1)}' if yid else (vm.group(0) if vm else '')
    datos['whatsapp_publicador'] = ''
    datos['fecha_publicacion'] = ''
    datos['badges'] = detectar_badges(datos)
    return datos


def extraer_roomix(url_o_path: str) -> dict:
    """roomix.ai/propiedad/... — agregador. ld+json RealEstateListing + texto visible."""
    import json as _json
    html = _leer_html(url_o_path)
    ld = {}
    for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            j = _json.loads(m)
        except ValueError:
            continue
        if isinstance(j, dict) and j.get('@type') == 'RealEstateListing':
            ld = j
            break
    me, of = ld.get('mainEntity') or {}, ld.get('offers') or {}
    dire = me.get('address') or {}
    soup = BeautifulSoup(html, 'html.parser')
    titulo = (soup.find('meta', property='og:title') or {}).get('content', '') or ld.get('name', '')
    txt = _texto(soup)
    datos = {}
    _tipo_operacion(titulo, datos)
    calle = (dire.get('streetAddress') or '').split(',')[0]
    datos['direccion'] = calle.split(' - ')[0].strip()          # "Calasanz 400 - P3" → "Calasanz 400"
    datos['barrio'] = dire.get('addressLocality', '')
    precio = of.get('price')
    datos['precio'] = (('$' if of.get('priceCurrency') == 'ARS' else 'USD') + ' ' + f'{int(precio):,}'.replace(',', '.')) if precio else _precio(txt)
    _specs(txt, datos)
    for k, campo in (('ambientes', 'numberOfRooms'), ('dormitorios', 'numberOfBedrooms'), ('banos', 'numberOfBathroomsTotal')):
        if me.get(campo):
            datos[k] = str(me[campo])
    if (me.get('floorSize') or {}).get('value'):
        datos['sup_total'] = str(me['floorSize']['value'])
    dm = re.search(r'\n(Al frente|Contrafrente|Lateral|Interno)\n', txt)
    datos['disposicion'] = {'Al frente': 'Frente'}.get(dm.group(1), dm.group(1)) if dm else ''
    om = re.search(r'\nOrientación\n(norte|sur|este|oeste|noreste|noroeste|sudeste|sudoeste)\n', txt, re.I)
    datos['orientacion'] = om.group(1).capitalize() if om else ''
    am = re.search(r'\nAntigüedad\n(\d+)', txt)
    datos['antiguedad'] = am.group(1) if am else ''
    em = re.search(r'\nExpensas\n\$\s*([\d.]+)', txt)
    datos['expensas'] = f'$ {em.group(1)}' if em else ''
    datos['toilette'] = ''
    # descripción: Roomix la aplana en un solo párrafo → se separa en frases y viñetas para que se lea
    # (y para que la limpieza trabaje frase por frase en lugar de borrar el párrafo entero)
    dm = re.search(r'\nDescripción\n(.*?)\n(?:Título original del aviso:|Hacé click para interactuar)', txt, re.S)
    datos['descripcion'] = separar_frases((dm.group(1) if dm else ld.get('description', '')).strip(), largo_min=0)
    # fotos: solo las de esta propiedad (la página también muestra similares), en tamaño completo
    imgs = ld.get('image') or []
    base = re.match(r'(https://cdn\.roomix\.ai/\d+/\d+/\d+/)', imgs[0]) if imgs else None
    if base:
        ids = re.findall(re.escape(base.group(1)) + r'(\d+)(?:_\w+)?\.(?:jpe?g|webp|png)', html)
        datos['fotos'] = [f'{base.group(1)}{i}.jpg' for i in dict.fromkeys(ids)]
    else:
        datos['fotos'] = imgs
    vm = re.search(r'videosIds\\?":\[\\?"([\w-]{11})', html)
    datos['video'] = f'https://www.youtube.com/watch?v={vm.group(1)}' if vm else ''
    pm = re.search(r'\nPublicado por\n([^\n]+)', txt)  # sección "Publicado por"
    datos['inmobiliaria'] = pm.group(1).strip() if pm else ''
    datos['whatsapp_publicador'] = ''  # Roomix no lo pone en la página: lo pide al tocar "Contactar"
    datos['fecha_publicacion'] = ''
    datos['badges'] = detectar_badges(datos)
    return datos


def extraer_argenprop(url_o_path: str) -> dict:
    """argenprop.com/...--ID — ld+json (dirección, barrio) + bloque 'Etiqueta:\nvalor' + galería aparte (28 fotos)."""
    import json as _json
    html = _leer_html(url_o_path)
    ld = {}
    for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            j = _json.loads(m)
        except ValueError:
            continue
        if isinstance(j, dict) and (j.get('address') or j.get('numberOfRooms')):
            ld = j
            break
    soup = BeautifulSoup(html, 'html.parser')
    titulo = soup.title.get_text() if soup.title else ''
    txt = _texto(soup)
    ficha = txt[txt.find('\nCaracterísticas\n'):txt.find('\nCódigo de aviso')]   # solo esta propiedad, no las similares
    def campo(etiqueta):
        m = re.search(r'\n' + etiqueta + r':\n([^\n]+)', ficha, re.I)
        return m.group(1).strip() if m else ''
    def m2(s):   # "74,50  m2" → "75": el campo del form es numérico y los otros portales dan enteros
        m = re.search(r'\d[\d.]*(?:,\d+)?', s)
        return str(int(float(m.group(0).replace('.', '').replace(',', '.')) + 0.5)) if m else ''
    datos = {}
    _tipo_operacion(titulo + ' ' + campo('Tipo de operación'), datos)
    dire = ld.get('address') or {}
    datos['direccion'] = (dire.get('streetAddress') or '').split(',')[0].strip()
    datos['barrio'] = dire.get('addressRegion', '')
    datos['precio'] = _precio(campo('Precio')) or _precio(txt)
    datos['ambientes'] = campo('Cant. Ambientes')
    datos['dormitorios'] = campo('Cant. Dormitorios')
    datos['banos'] = campo('Cant. Baños')
    datos['toilette'] = campo('Cant. Toilettes')
    datos['sup_total'] = m2(campo('Sup. Total'))
    datos['sup_cubierta'] = m2(campo('Sup. Cubierta'))
    datos['disposicion'] = campo('Disposición')
    datos['orientacion'] = {'N': 'Norte', 'S': 'Sur', 'E': 'Este', 'O': 'Oeste', 'NE': 'Noreste', 'NO': 'Noroeste',
                            'SE': 'Sudeste', 'SO': 'Sudoeste'}.get(campo('Orientación').upper(), campo('Orientación'))
    ant = campo('Antig[üu]edad')
    datos['antiguedad'] = ant if ant.isdigit() else ''   # a veces publican "-2" (en construcción)
    exp = campo('Expensas')
    datos['expensas'] = ('$ ' + re.sub(r'[^\d.]', '', exp)) if re.search(r'\d', exp) else ''
    dm = re.search(r'\nDescripción\n(.*?)\n(?:Comprá la casa que querés|Leer descripción completa)', txt, re.S)
    datos['descripcion'] = (dm.group(1) if dm else ld.get('description', '')).strip()
    # amenities sueltos (Balcón, Pileta, Gimnasio...) para los badges
    datos['tags'] = ' '.join(l for l in ficha.split('\n') if l and not l.endswith(':') and not re.search(r'\d', l))
    # fotos: la página trae 5; la galería completa viene de otro pedido. Tamaño completo = sin sufijo _u_*
    idm = re.search(r'idAviso=(\d+)', html)
    gal = html
    if idm:
        try:
            gal = _leer_html(f'https://www.argenprop.com/aviso/gallerypartial?idAviso={idm.group(1)}')
        except Exception:
            pass   # ponytail: si falla la galería quedan las 5 fotos de la página
    ids = re.findall(r'static-content/(\d+/[\w-]+?)(?:_u_\w+)?\.jpg', gal)
    datos['fotos'] = [f'https://www.argenprop.com/static-content/{i}.jpg' for i in dict.fromkeys(ids)]
    datos['video'] = ''
    pm = re.search(r'\nContactá al anunciante\n([^\n]+)', txt)
    datos['inmobiliaria'] = pm.group(1).strip() if pm else ''
    datos['whatsapp_publicador'] = ''
    datos['fecha_publicacion'] = ''
    datos['badges'] = detectar_badges(datos)
    return datos


def extraer_propio(url_o_path: str) -> dict:
    """ficha.propio.com.ar/XXXX — Next.js server-rendered, fotos de Tokko."""
    html = _leer_html(url_o_path)
    soup = BeautifulSoup(html, 'html.parser')
    h1 = soup.find('h1')
    titulo = h1.get_text(' ', strip=True) if h1 else ''   # "PH 3 ambientes en Venta, Villa Devoto"
    p = h1.find_next('p') if h1 else None
    ubic = p.get_text('', strip=True) if p else ''        # 'Joaquin V. Gonzalez 4861 "1", Villa Devoto'
    header = soup.find('header')
    inmo = header.find('span') if header else None
    # fotos y video viven en el payload del script, no en el texto visible
    fotos = list(dict.fromkeys(re.findall(r'https://static\.tokkobroker\.com/pictures/[^"\\\s]+?\.(?:jpe?g|png|webp)', html)))
    vm = re.search(r'video\\?":\\?"(https://www\.youtube\.com/embed/[\w-]{11})', html)  # viene escapado en el payload
    txt = _texto(soup)
    datos = {}
    _tipo_operacion(titulo, datos)
    dir_, _, barrio = ubic.rpartition(',')
    datos['direccion'] = re.sub(r'\s*"[^"]*"', '', dir_).strip() if dir_ else ubic
    datos['barrio'] = barrio.strip() or (titulo.rpartition(',')[2].strip())
    datos['precio'] = _precio(txt)
    _specs(txt, datos)
    am = re.search(r'\nAntigüedad\n(\d+)', txt)
    datos['antiguedad'] = am.group(1) if am else ''
    dm = re.search(r'\nDescripción\n(.*?)\n(?:Características destacadas|Información adicional|Contacto)\n', txt, re.S)
    datos['descripcion'] = dm.group(1).strip() if dm else ''
    em = re.search(r'Expensas\s*:?\s*\$\s*([\d.]+)', datos['descripcion'], re.I)
    datos['expensas'] = f'$ {em.group(1)}' if em and em.group(1).strip('0.') else ''
    datos['orientacion'] = ''
    datos['toilette'] = ''
    datos['fotos'] = fotos
    datos['video'] = vm.group(1).replace('/embed/', '/watch?v=') if vm else ''
    datos['inmobiliaria'] = inmo.get_text(strip=True) if inmo else ''
    datos['whatsapp_publicador'] = ''
    datos['fecha_publicacion'] = ''
    datos['badges'] = detectar_badges(datos)
    return datos

CDN = "https://img10.naventcdn.com/ficha/RPFICv5.401.1-RC1"
ICONOS = {
    "ambientes":    f"{CDN}/ambientes.9e33dd.svg",
    "dormitorios":  f"{CDN}/dormitorio.349d35.svg",
    "banos":        f"{CDN}/banos.827612.svg",
    "toilette":     f"{CDN}/toilete.f725dc.svg",
    "sup_total":    f"{CDN}/stotal.38e4f4.svg",
    "sup_cubierta": f"{CDN}/scubierta.695fb2.svg",
    "antiguedad":   f"{CDN}/antiguedad.eb15bc.svg",
    "disposicion":  f"{CDN}/disposicion.2ba2d5.svg",
    "orientacion":  f"{CDN}/orientacion.3a91e2.svg",
}
LABELS = {
    "ambientes":    "Ambientes",
    "dormitorios":  "Dormitorios",
    "banos":        "Baños",
    "toilette":     "Toilette",
    "sup_total":    "Sup. Total",
    "sup_cubierta": "Sup. Cubierta",
    "antiguedad":   "Antigüedad",
    "disposicion":  "Disposición",
    "orientacion":  "Orientación",
}

TEMPLATE = open(Path(__file__).parent / "template_ficha.html").read() if (Path(__file__).parent / "template_ficha.html").exists() else None

def slugify(texto: str) -> str:
    texto = texto.lower().strip()
    for src, dst in [('á','a'),('é','e'),('í','i'),('ó','o'),('ú','u'),('ñ','n'),
                     ('à','a'),('è','e'),('ì','i'),('ò','o'),('ù','u'),
                     ('ä','a'),('ë','e'),('ï','i'),('ö','o'),('ü','u')]:
        texto = texto.replace(src, dst)
    texto = re.sub(r'[^a-z0-9]+', '-', texto)
    return texto.strip('-')

def wa_url(direccion: str) -> str:
    msg = f"Hola, vi la ficha de {direccion} y quiero más información."
    return f"https://wa.me/5491178268244?text={quote(msg)}"


def nombre_unico(directorio: Path, nombre_base: str) -> Path:
    path = directorio / f"{nombre_base}.html"
    if not path.exists():
        return path
    h = hashlib.md5(str(time.time()).encode()).hexdigest()[:4]
    return directorio / f"{nombre_base}-{h}.html"


# ─── AVISO "YA ESTÁ ONLINE" (pantalla + notificación ntfy al celular) ─────────────
# El tema vive FUERA del repo (el repo es público).
NTFY_FILE = REPO_PATH.parent / '.ntfy_topic'
ESTADO_PUBLICACION = {}  # archivo -> 'publicando' | 'online' | 'demorado'


def ntfy_topic() -> str:
    if NTFY_FILE.exists():
        return NTFY_FILE.read_text().strip()
    import secrets
    t = 'fichas-nahuel-' + secrets.token_hex(4)
    try:
        NTFY_FILE.write_text(t)
    except OSError:
        pass
    return t


def avisar_celular(titulo: str, mensaje: str, link: str):
    try:
        requests.post('https://ntfy.sh/', json={'topic': ntfy_topic(), 'title': titulo, 'message': mensaje,
                                                'click': link, 'tags': ['house']}, timeout=10)
    except Exception as e:
        print(f'[ntfy] no se pudo avisar: {e}', flush=True)


def vigilar_publicacion(archivo: str, url: str, descripcion: str, max_seg: int = 600):
    """Revisa la URL pública cada 10 s hasta que GitHub Pages la sirva; entonces avisa.
    ponytail: un hilo por ficha, sin cola; alcanza para un solo usuario."""
    import threading

    def loop():
        inicio = time.time()
        while time.time() - inicio < max_seg:
            try:
                # el ?v= evita la caché del CDN, que puede guardar el 404 de antes de publicar
                if requests.get(f'{url}?v={int(time.time())}', headers=_UA, timeout=15).status_code == 200:
                    ESTADO_PUBLICACION[archivo] = 'online'
                    avisar_celular('✓ Ficha online', f'{descripcion}\n{url}', url)
                    return
            except Exception:
                pass
            time.sleep(10)
        ESTADO_PUBLICACION[archivo] = 'demorado'
        avisar_celular('⚠ La ficha todavía no aparece', f'{descripcion}: pasaron {max_seg // 60} min. Revisala.', url)

    ESTADO_PUBLICACION[archivo] = 'publicando'
    threading.Thread(target=loop, daemon=True).start()


@app.route('/estado/<archivo>')
def estado_publicacion(archivo):
    return jsonify({'estado': ESTADO_PUBLICACION.get(archivo, 'desconocido')})


def git_push(repo: Path, mensaje: str):
    # ponytail: limpia un index.lock viejo antes de operar (single-user, no hay git concurrente)
    lock = repo / '.git' / 'index.lock'
    if lock.exists():
        try: lock.unlink()
        except OSError: pass
    # Solo lo que genera el generador: fichas y fotos. Nunca `git add .` (el repo es público y en la carpeta
    # de la Mac puede haber archivos privados, como una copia del Code.gs con el ID del Sheet).
    rutas = [r for r in ('fichas', 'assets/fotos') if (repo / r).exists()]   # git falla si una ruta no existe
    subprocess.run(['git', 'add', '-A', '--', *rutas], cwd=repo, check=True, capture_output=True)
    subprocess.run(['git', 'commit', '-m', mensaje], cwd=repo, check=True, capture_output=True)
    # si se editó algo desde GitHub web, el push sin pull es rechazado (non-fast-forward)
    subprocess.run(['git', 'pull', '--rebase', '--autostash'], cwd=repo, check=True, capture_output=True)
    subprocess.run(['git', 'push'], cwd=repo, check=True, capture_output=True)




# ─── GOOGLE SHEETS (registro de fichas) ─────────────────────────────────────────
SHEET_ID      = '1LEBztjtgGCj0PzpRnpcZezQaM0rmdycHVCHr4aZTjmw'
CREDS_PATH    = REPO_PATH.parent / 'zonaprop_scraper' / 'google_credentials.json'
SHEETS_SCOPES = [
    'https://spreadsheets.google.com/feeds',
    'https://www.googleapis.com/auth/drive',
]

def abrir_hoja(*nombres):
    """Primera solapa que exista de la planilla del CRM (acepta nombres viejos)."""
    import gspread
    from google.oauth2.service_account import Credentials
    creds = Credentials.from_service_account_file(str(CREDS_PATH), scopes=SHEETS_SCOPES)
    sh = gspread.authorize(creds).open_by_key(SHEET_ID)
    for n in nombres:
        try:
            return sh.worksheet(n)
        except gspread.exceptions.WorksheetNotFound:
            continue
    raise RuntimeError(f'No encontré la solapa {nombres[0]} en la planilla')


def nombre_base(n: str) -> str:
    """Solo el nombre, sin "- Compra ...". Igual que nombreBase_ del CRM: así matchea la columna CLIENTE."""
    n = re.sub(r'\s+-\s*$', '', str(n or '').split(' - ')[0]).strip()
    n = re.sub(r'^compra\s+', '', n, flags=re.I)
    m = re.search(r'\s(compra|vende)\s|\s(ph|dto|depto|departamento|casa)\b|\s\d+(/\d+)?\s?amb', n, re.I)
    return (n[:m.start()] if m and m.start() > 0 else n).strip()


def unir_clientes(*listas) -> str:
    """"Ana Paz, Luis Gil": sin repetidos (ignora mayúsculas y acentos). La coma separa clientes en el CRM."""
    out = {}
    for n in (x for l in listas for x in l):
        n = ' '.join(str(n).replace(',', ' ').split())
        if n:
            out.setdefault(slugify(n), n)
    return ', '.join(out.values())


def clave_url(u: str) -> str:
    """Para reconocer el mismo aviso aunque el link traiga ?n_src=... (solo en los portales donde el aviso va en la ruta)."""
    u = str(u or '').strip()
    if not u.startswith('http'):
        return ''
    x = urlparse(u)
    host = x.netloc.lower().removeprefix('www.')
    q = '' if re.search(r'zonaprop|mercadolibre|argenprop', host) else x.query
    return host + x.path.rstrip('/') + ('?' + q if q else '')


# "Selección para Ana": el nombre viaja en el link (?para=Ana) y nunca se guarda en la ficha, que es pública.
# &v=código avisa al CRM que se abrió. En los navegadores donde usás el CRM no cuenta: comparten localStorage.
# La dirección es una publicación aparte del mismo script: se puede apagar sin tocar la del CRM.
VISTAS_URL = 'https://script.google.com/macros/s/AKfycbxaK0oNcRelYYy1cg_nqSX6n2-oodE_s-3A4vc8-hoNk9lp0QuHe0FHMiyL6qoABYhFVg/exec'
PARA_JS = """<script id="para-cliente">
(function(){const q=new URLSearchParams(location.search),v=q.get('v')||'',n=(q.get('para')||'').trim();
if(/^[a-z]{10}$/.test(v)){
let mia=false;try{mia=!!localStorage.getItem('crm_key')}catch(e){}
const avisar=()=>{if(document.visibilityState!=='visible')return;document.removeEventListener('visibilitychange',avisar);navigator.sendBeacon('VISTAS_URL',JSON.stringify({v:v}))};
if(!mia){document.addEventListener('visibilitychange',avisar);avisar()}}
if(n.length>30||!/^\\p{L}[\\p{L} .'’-]*$/u.test(n))return;
const d=document.createElement('div');d.textContent='Selección para '+n;
d.style.cssText='background:var(--primary,#1A4FD0);color:#fff;text-align:center;font-weight:600;font-size:14px;padding:9px 16px';
const h=document.querySelector('header');h?h.after(d):document.body.prepend(d);})();
</script>
""".replace('VISTAS_URL', VISTAS_URL)

def con_para(html: str) -> str:
    if 'id="para-cliente"' in html or '</body>' not in html:
        return html
    i = html.rindex('</body>')
    return html[:i] + PARA_JS + html[i:]


def codigos_vista(link: str, clientes: list) -> dict:
    """{cliente: código} para saber quién abrió la ficha. Reusa el que ya tenga. Si falla, los links salen sin código."""
    import secrets
    if not clientes:
        return {}
    try:
        try:
            ws = abrir_hoja('VISTAS')
        except RuntimeError:   # primera vez
            ws = abrir_hoja('FICHAS', 'Fichas').spreadsheet.add_worksheet('VISTAS', rows=1, cols=7)
            ws.append_row(['CODIGO', 'CLIENTE', 'LINK NL', 'CREADO', 'VECES', 'PRIMERA', 'ULTIMA'])
        ya = {(slugify(f[1]), f[2]): f[0] for f in ws.get_all_values()[1:]}
        out = {}
        for n in clientes:
            k = (slugify(unir_clientes([n])), link)
            if k not in ya:
                ya[k] = ''.join(secrets.choice('abcdefghijkmnpqrstuvwxyz') for _ in range(10))
                ws.append_row([ya[k], unir_clientes([n]), link, _datetime.now().strftime('%d/%m/%Y %H:%M'), 0, '', ''], value_input_option='USER_ENTERED')
            out[n] = ya[k]
        return out
    except Exception as e:
        print(f'[Vistas] no pude crear los códigos: {type(e).__name__}: {e}', flush=True)
        return {}


def agregar_ficha_a_sheets(d: dict, link_nl: str, link_og: str, ficha_id: str):
    """
    Agrega una fila en la solapa 'FICHAS' (o 'Fichas', el nombre viejo) del Google Sheet.
    Si falla la conexión, logea el error pero NO interrumpe el flujo. Devuelve si quedó anotada.
    """
    import traceback
    print(f'[Sheets] Iniciando — ficha_id={ficha_id!r}', flush=True)
    print(f'[Sheets] CREDS_PATH={CREDS_PATH} exists={CREDS_PATH.exists()}', flush=True)
    try:
        from datetime import date
        ws = abrir_hoja('FICHAS', 'Fichas')
        print(f'[Sheets] Worksheet: {ws.title!r}', flush=True)

        fecha = date.today().strftime('%d/%m/%Y')

        precio_raw = d.get('precio', '')
        precio_usd = re.sub(r'^(USD|U\$S|US\$|\$)\s*', '', precio_raw, flags=re.IGNORECASE).strip()

        badges_lower = [b.lower() for b in d.get('badges', [])]
        descripcion_lower = d.get('descripcion', '').lower()

        cochera_keywords = ['cochera', 'garage', 'garaje', 'guarda coche', 'guardacoche', 'coche']
        cochera = 'SI' if (any('cochera' in b for b in badges_lower) or
                           any(k in descripcion_lower for k in cochera_keywords)) else 'NO'

        credito_keywords = ['apto crédito', 'apto credito', 'apto al crédito', 'apto al credito', 'crédito', 'credito']
        apto_credito = 'SI' if (any('apto cr' in b for b in badges_lower) or
                                any(k in descripcion_lower for k in credito_keywords)) else 'NO'

        tel = str(d.get('whatsapp_publicador') or '').strip().lstrip('+=')   # con "+" adelante la planilla lo toma como cuenta
        fila = [
            fecha,                   # FECHA
            d.get('direccion', ''),  # DIRECCIÓN
            d.get('barrio', ''),     # BARRIO
            d.get('tipo', ''),       # TIPO
            d.get('ambientes', ''),  # AMB
            precio_usd,              # PRECIO USD
            d.get('expensas', ''),   # EXPENSAS
            cochera,                 # COCHERA
            apto_credito,            # APTO CREDITO
            link_nl,                 # LINK NL
            link_og,                 # LINK OG
            unir_clientes(d.get('clientes') or []),   # CLIENTE (el CRM la marca como "Ficha ya enviada" para esos nombres)
            '',                      # ESTADO
            '',                      # COMENTARIOS
            ficha_id,                # ID
            d.get('inmobiliaria', ''),         # INMOBILIARIA
            tel if len(re.sub(r'\D', '', tel)) >= 8 else '',   # WHATSAPP/TEL PUBLICADOR (Zonaprop a veces da solo "+5491")
        ]

        print(f'[Sheets] Fila a escribir: {fila}', flush=True)
        resultado = ws.append_row(fila, value_input_option='USER_ENTERED')
        print(f'[Sheets] Respuesta de la API: {resultado}', flush=True)
        print(f'[Sheets] OK — fila agregada: {ficha_id}', flush=True)

        # ── Dedup check: marcar en amarillo si la dirección ya existía ──────
        try:
            nueva_fila_idx = ws.row_count  # fila recién agregada
            dir_nueva = str(d.get('direccion', '')).strip().lower()
            if dir_nueva:
                todas = ws.get_all_values()
                headers = todas[0] if todas else []
                col_dir = next((i for i, h in enumerate(headers) if 'DIRECCI' in h.upper()), None)
                if col_dir is not None:
                    # Buscar dirección igual en filas anteriores (excluir la recién agregada)
                    duplicados = [
                        i + 2  # +1 por header, +1 por base-1
                        for i, row in enumerate(todas[1:-1])  # excluir última fila (la nueva)
                        if len(row) > col_dir and row[col_dir].strip().lower() == dir_nueva
                    ]
                    if duplicados:
                        # Pintar DIRECCIÓN de la fila nueva en amarillo
                        ultima_fila = len(todas)
                        ws.format(
                            f'{chr(65 + col_dir)}{ultima_fila}',
                            {'backgroundColor': {'red': 1.0, 'green': 0.95, 'blue': 0.0}}
                        )
                        print(f'[Sheets] ⚠️  Posible duplicado — dirección ya existe en fila(s): {duplicados}', flush=True)
                    else:
                        print(f'[Sheets] ✅ Sin duplicados detectados', flush=True)
        except Exception as dedup_err:
            print(f'[Sheets] Dedup check falló (no crítico): {dedup_err}', flush=True)
        return True

    except Exception as e:
        print(f'[Sheets] EXCEPCIÓN: {type(e).__name__}: {e}', flush=True)
        print(traceback.format_exc(), flush=True)
        return False



# ─── ROUTES ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template_string(HTML, ntfy=ntfy_topic())


@app.route('/assets/<path:fname>')
def brand_assets(fname):
    from flask import send_from_directory
    return send_from_directory(REPO_PATH / "assets", fname)


@app.errorhandler(Exception)
def _error_json(e):
    """Cualquier excepción no prevista vuelve como JSON con el motivo (antes: página 500 → 'Error al generar la ficha.' sin detalle)."""
    import traceback
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return e
    print(traceback.format_exc(), flush=True)
    return jsonify({'error': f'{type(e).__name__}: {e} (el detalle quedó en la ventana de Terminal del generador)'}), 500


@app.route('/extraer', methods=['POST'])
def extraer():
    body = request.get_json()
    url = body.get('url', '').strip()
    portal = body.get('portal', 'auto')

    try:
        if portal == 'auto':
            portal = detectar_portal(url)
        if portal == 'zonaprop':
            datos = extraer_zonaprop(url)
        elif portal == 'ml':
            datos = extraer_ml(url)
        elif portal == 'c21':
            datos = extraer_c21(url)
        elif portal == 'propio':
            datos = extraer_propio(url)
        elif portal == 'roomix':
            datos = extraer_roomix(url)
        elif portal == 'argenprop':
            datos = extraer_argenprop(url)
        else:
            datos = {}
        if datos.get('descripcion'):
            original = normalizar_texto(datos['descripcion'])
            datos['descripcion'], datos['desc_sacado'] = limpiar_descripcion(original, datos.get('inmobiliaria', ''))
            datos['desc_original'] = original
        datos['portal'] = portal
        return jsonify(datos)
    except requests.RequestException as e:   # portal soportado, pero no se pudo abrir la página
        codigo = getattr(e.response, 'status_code', None)
        return jsonify({'error': f'El portal es soportado, pero no pude abrir la página'
                                 + (f' (respondió {codigo}: probablemente bloqueó al generador)' if codigo else ' (¿sin internet o el portal bloqueó?)')
                                 + '. Abrila en el navegador, guardala con Cmd+S y pegá acá la ruta del archivo.'}), 400
    except Exception as e:
        import traceback
        traceback.print_exc()   # detalle completo en la ventana de Terminal del generador
        tb = [f for f in traceback.extract_tb(e.__traceback__) if f.filename.endswith('auto_ficha.py')][-1]
        return jsonify({'error': f'{e} (en {tb.name}, línea {tb.lineno} de auto_ficha.py — pasale este mensaje a Claude)'}), 400


@app.route('/generar', methods=['POST'])
def generar():
    d = request.get_json()
    fotos = d.get('fotos', [])

    # Para C21 sin fotos externas: buscar fotos locales en la carpeta
    portal = d.get('portal', 'zonaprop')
    if portal == 'c21' and not fotos:
        slug_dir = slugify(d.get('barrio','') + '-' + d.get('direccion',''))
        carpeta = FOTOS_DIR / slug_dir
        if carpeta.exists():
            fotos_locales = sorted(carpeta.glob('*.webp')) + sorted(carpeta.glob('*.jpg')) + sorted(carpeta.glob('*.jpeg')) + sorted(carpeta.glob('*.png'))
            fotos = [f'{GITHUB_BASE}/assets/fotos/{slug_dir}/{f.name}' for f in fotos_locales]

    if not fotos:
        error_msg = 'No hay fotos. Para C21 copiá las imágenes a assets/fotos/slug/ antes de generar.' if portal == 'c21' else 'No hay fotos disponibles.'
        return jsonify({'error': error_msg}), 400

    # Mapa: si Google devuelve algo que no valida, NO publicar todavía: el usuario ve el preview y decide
    modo_mapa = d.get('mapa_modo', 'auto')  # auto | forzar (publicar con el mapa mostrado) | sin
    dir_q, bar_q = d.get('direccion', '').strip(), d.get('barrio', '').strip()
    if modo_mapa == 'auto':
        coords, av = geocodificar(dir_q, bar_q)
        cand = None if coords else candidato(dir_q, bar_q)
        if cand:
            return jsonify({'confirmar_mapa': {'lat': cand[0], 'lng': cand[1], 'aviso': av}})

    # Generar nombre de archivo — formato: tipo-direccion-Xamb[-hash]
    TIPO_SLUG = {
        'Departamento': 'dto', 'PH': 'ph', 'Casa': 'casa',
        'Local': 'local', 'Oficina': 'oficina', 'Terreno': 'terreno',
        'Duplex': 'duplex', 'Loft': 'loft',
    }
    tipo_raw  = d.get('tipo', 'Departamento')
    tipo_slug  = TIPO_SLUG.get(tipo_raw, slugify(tipo_raw))
    barrio_slug = slugify(d.get('barrio', ''))
    direccion  = slugify(d.get('direccion', 'sin-direccion'))
    ambientes = str(d.get('ambientes', '')).strip()
    slug_amb  = f'-{ambientes}amb' if ambientes else ''
    nombre_base = f'{tipo_slug}-{barrio_slug}-{direccion}{slug_amb}'

    FICHAS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = nombre_unico(FICHAS_DIR, nombre_base)

    try:
        # Importar template
        sys.path.insert(0, str(Path(__file__).parent))
        from template_ficha import TEMPLATE as TPL
    except ImportError:
        return jsonify({'error': 'No se encontró template_ficha.py. Asegurate de tenerlo en la misma carpeta.'}), 500

    # Generar HTML
    html = con_para(_render(d, fotos, TPL))
    out_path.write_text(html, encoding='utf-8')

    # Git push (no-fatal: si falla —sin internet o sin .git en modo test— la ficha
    # igual quedó escrita en fichas/ y se registró en Sheets)
    push_error = ''
    tanda = bool(d.get('tanda'))   # en una tanda se sube todo junto al final (/publicar)
    try:
        if not tanda:
            git_push(REPO_PATH, f'ficha: {out_path.name}')
    except subprocess.CalledProcessError as e:
        push_error = (e.stderr or b'').decode(errors='replace').strip() or str(e)
    except Exception as e:
        push_error = str(e)
    if push_error:
        print(f'[git] push falló: {push_error}', flush=True)

    url_publica = f'{GITHUB_BASE}/fichas/{out_path.name}'
    url_sheets  = f'https://nahuelim.com.ar/fichas/{out_path.name}'
    ficha_id = hashlib.md5(nombre_base.encode()).hexdigest()[:5]
    sheet_ok = agregar_ficha_a_sheets(d, url_sheets, d.get('url_original', ''), ficha_id)
    _, aviso = geocodificar(dir_q, bar_q)  # cacheado: sin 2ª llamada
    if modo_mapa != 'auto':
        aviso = ''  # el usuario ya decidió con el preview a la vista
    if not push_error and not tanda:
        tipo_dir = ' · '.join(x for x in (d.get('tipo', ''), d.get('direccion', ''), d.get('barrio', '')) if x)
        vigilar_publicacion(out_path.name, url_sheets, tipo_dir)
    return jsonify({'url': url_sheets, 'archivo': out_path.name, 'aviso': aviso, 'push_error': push_error, 'sheet_ok': sheet_ok,
                    'codigos': codigos_vista(url_sheets, d.get('clientes') or [])})


# ─── CLIENTES Y TANDA DE LINKS ─────────────────────────────────────────────────
@app.route('/clientes')
def clientes():
    """Nombres del CRM tal como los reconoce la columna CLIENTE. rep = cuántas personas comparten ese nombre."""
    filas = abrir_hoja('CONTACTOS').get_all_values()
    h = filas[0]; i_nom, i_est = h.index('NOMBRE'), h.index('ESTADO')
    nombres = [(nombre_base(f[i_nom]), f[i_est]) for f in filas[1:]]
    rep = _Counter(slugify(n) for n, _ in nombres)
    out = {slugify(n): {'nombre': n, 'rep': rep[slugify(n)]} for n, est in nombres if n and est != 'DESCARTADO'}
    return jsonify(sorted(out.values(), key=lambda x: slugify(x['nombre'])))


CAB_INMO = ['OFICINA', 'COMPARTE', '%', 'HABLE CON', 'AVERIGUADO', 'SOLO ESTA FICHA']

def clave_inmo(nombre: str) -> str:
    """Igual que inmoN_ del CRM: "C21 X" = "Century 21 X", y sin matrículas."""
    import unicodedata
    s = ''.join(c for c in unicodedata.normalize('NFD', str(nombre or '').lower()) if not unicodedata.combining(c)).strip()
    s = re.sub(r'\s*[-–]?\s*\b(c\.?u\.?c\.?i\.?c\.?b\.?a|cmcp[a-z]+|cpi|c\.?s\.?i)\b\W*\d.*$', '', s)
    return re.sub(r'^c21', 'century21', re.sub(r'[^a-z0-9]+', '', s))


@app.route('/inmobiliaria', methods=['POST'])
def inmobiliaria():
    """Qué comparte una oficina (pestaña INMOBILIARIAS, la misma que usa el CRM). Con guardar=True lo anota."""
    d = request.get_json()
    limpio = lambda x: str(x or '').strip()[:120].lstrip('=+-@')
    nombre = limpio(d.get('nombre')); k = clave_inmo(nombre)
    if not k:
        return jsonify({'error': 'Falta la inmobiliaria.'}), 400
    try:
        ws = abrir_hoja('INMOBILIARIAS')
    except RuntimeError:
        ws = None
    filas = ws.get_all_values() if ws else []
    n = next((i for i, f in enumerate(filas) if i and clave_inmo(f[0]) == k and not (f + [''] * 6)[5]), 0)
    if d.get('guardar'):
        com, pct = d.get('comparte'), d.get('pct') or 0
        if com not in ('', 'SI', 'NO') or (com == 'SI' and not (isinstance(pct, (int, float)) and 0 < pct <= 10)):
            return jsonify({'error': 'Poné cuánto comparte (hasta 10%).'}), 400
        if not ws:
            ws = abrir_hoja('FICHAS', 'Fichas').spreadsheet.add_worksheet('INMOBILIARIAS', rows=1, cols=6)
            ws.append_row(CAB_INMO)
        fila = [nombre, com, pct if com == 'SI' else '', limpio(d.get('contacto')), _datetime.now().strftime('%d/%m/%Y'), '']
        if n:
            ws.update(range_name=f'A{n + 1}:F{n + 1}', values=[fila], value_input_option='RAW')
        else:
            ws.append_row(fila, value_input_option='RAW')
        f = [str(x) for x in fila]
    else:
        f = (filas[n] + [''] * 6)[:6] if n else [''] * 6
    com = clave_inmo(f[1])   # "Sí" = "si"
    try:
        pct = float(f[2].replace('%', '').replace(',', '.').strip() or 0) if com == 'si' else 0
    except ValueError:
        pct = 0
    if 0 < pct < 0.2:   # 1,5% escrito a mano con formato de número
        pct = round(pct * 100, 2)
    return jsonify({'clave': k, 'comparte': com if com in ('si', 'no') else '', 'pct': pct, 'contacto': f[3], 'fecha': f[4]})


@app.route('/existentes', methods=['POST'])
def existentes():
    """Avisos que ya tienen ficha: {link pedido: datos de la ficha}. Si hay varias del mismo aviso, vale la última."""
    pedidas = {clave_url(u): u for u in request.get_json()['urls'] if clave_url(u)}
    filas = abrir_hoja('FICHAS', 'Fichas').get_all_values()
    h = filas[0]; val = lambda f, k: f[h.index(k)] if h.index(k) < len(f) else ''
    out = {}
    for f in filas[1:]:
        u = pedidas.get(clave_url(val(f, 'LINK OG')))
        if u and val(f, 'LINK NL'):
            out[u] = {'link': val(f, 'LINK NL'), 'fecha': val(f, 'FECHA'), 'tipo': val(f, 'TIPO'), 'ambientes': val(f, 'AMB'), 'direccion': val(f, 'DIRECCIÓN'),
                      'barrio': val(f, 'BARRIO'), 'precio': 'USD ' + val(f, 'PRECIO USD') if val(f, 'PRECIO USD') else '', 'clientes': val(f, 'CLIENTE'), 'inmobiliaria': val(f, 'INMOBILIARIA')}
    return jsonify(out)


@app.route('/sumar', methods=['POST'])
def sumar():
    """Suma clientes a una ficha que ya existe (planilla) y le agrega el "Selección para" si es de antes. Se sube con /publicar."""
    d = request.get_json()
    ws = abrir_hoja('FICHAS', 'Fichas')
    filas = ws.get_all_values(); h = filas[0]
    i_nl, i_cl = h.index('LINK NL'), h.index('CLIENTE')
    n = max((i for i, f in enumerate(filas) if len(f) > i_nl and f[i_nl] == d['link']), default=0)
    if not n:
        return jsonify({'error': 'No encontré esa ficha en la planilla.'}), 400
    actual = filas[n][i_cl] if len(filas[n]) > i_cl else ''
    ws.update_cell(n + 1, i_cl + 1, unir_clientes(actual.split(','), d.get('clientes') or []))
    archivo = FICHAS_DIR / Path(urlparse(d['link']).path).name
    if archivo.is_file():
        html = archivo.read_text(encoding='utf-8')
        if con_para(html) != html:
            archivo.write_text(con_para(html), encoding='utf-8')
    return jsonify({'url': d['link'], 'archivo': archivo.name, 'sheet_ok': True, 'codigos': codigos_vista(d['link'], d.get('clientes') or [])})


@app.route('/publicar', methods=['POST'])
def publicar():
    """Sube junto todo lo que generó la tanda. GitHub publica el commit entero: alcanza con vigilar una."""
    d = request.get_json()
    nuevas = d.get('nuevas') or []
    if not subprocess.run(['git', 'status', '--porcelain', '--', 'fichas'], cwd=REPO_PATH, capture_output=True).stdout.strip():
        return jsonify({'push_error': '', 'vigilar': ''})   # solo se sumaron clientes a fichas que ya estaban listas
    try:
        git_push(REPO_PATH, f'fichas: tanda de {len(nuevas)}' if nuevas else 'fichas: selección por cliente')
    except subprocess.CalledProcessError as e:
        return jsonify({'push_error': (e.stderr or b'').decode(errors='replace').strip() or str(e)})
    if nuevas:
        vigilar_publicacion(nuevas[-1], f'https://nahuelim.com.ar/fichas/{nuevas[-1]}', f'{len(nuevas)} fichas de la tanda' if len(nuevas) > 1 else 'La ficha de la tanda')
    return jsonify({'push_error': '', 'vigilar': nuevas[-1] if nuevas else ''})


def _video_embed_src(url: str):
    """URL /embed (con autoplay) de YouTube o Vimeo, o None si no es embebible."""
    url = (url or '').strip()
    if not url:
        return None
    yt = re.search(r'(?:youtu\.be/|youtube\.com/(?:watch\?v=|embed/|shorts/|live/))([\w-]{11})', url)
    if yt:
        return f'https://www.youtube.com/embed/{yt.group(1)}?autoplay=1&rel=0'
    vi = re.search(r'vimeo\.com/(?:video/)?(\d+)', url)
    if vi:
        return f'https://player.vimeo.com/video/{vi.group(1)}?autoplay=1'
    return None


_VIDEO_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
               'width="13" height="13" style="flex-shrink:0"><polygon points="6 4 20 12 6 20 6 4"/></svg>')


def _video_button(url: str) -> str:
    """Botón 'Ver video' sobre el hero (abajo-izq). Abre modal si es YouTube/Vimeo;
    para cualquier otra URL abre en pestaña nueva. Vacío si no hay video."""
    url = (url or '').strip()
    if not url:
        return ''
    if _video_embed_src(url):
        return ('    <button class="mg-btn mg-btn-video" onclick="event.stopPropagation();openVideo()">'
                f'{_VIDEO_ICON} Ver video</button>\n')
    safe = _html_esc.escape(url, quote=True)
    return (f'    <a class="mg-btn mg-btn-video" href="{safe}" target="_blank" rel="noopener" '
            f'onclick="event.stopPropagation()">{_VIDEO_ICON} Ver video</a>\n')


def _video_modal(url: str) -> str:
    """Modal (lightbox) que reproduce el video embebido. Solo YouTube/Vimeo; vacío si no."""
    src = _video_embed_src(url)
    if not src:
        return ''
    return (
        '<div class="vlb" id="vlb" onclick="closeVideo()">'
        '<button class="lb-close" onclick="closeVideo()">&#x2715;</button>'
        '<div class="vlb-frame" onclick="event.stopPropagation()">'
        '<iframe id="vlb-iframe" src="" allow="autoplay; fullscreen; encrypted-media" '
        'allowfullscreen title="Video"></iframe>'
        '</div></div>\n'
        '<script>'
        f'var VLB_SRC={json.dumps(src)};'
        'function openVideo(){document.getElementById("vlb-iframe").src=VLB_SRC;'
        'document.getElementById("vlb").style.display="flex";document.body.style.overflow="hidden";}'
        'function closeVideo(){document.getElementById("vlb").style.display="none";'
        'document.getElementById("vlb-iframe").src="";document.body.style.overflow="";}'
        'document.addEventListener("keydown",function(e){if(e.key==="Escape")closeVideo();});'
        '</script>\n'
    )


def _render(d: dict, fotos: list, TPL: str) -> str:
    """Renderiza el HTML de la ficha usando el template de generate.py"""
    direccion   = d.get('direccion', '').strip()
    barrio      = d.get('barrio', '').strip()
    operacion   = d.get('operacion', 'Venta').strip()
    tipo        = d.get('tipo', 'Departamento').strip()
    precio      = d.get('precio', '').strip()
    expensas    = d.get('expensas', '').strip()
    descripcion = d.get('descripcion', '').strip()
    ambientes   = str(d.get('ambientes', '')).strip()
    badges_raw  = d.get('badges', [])

    title = f"{operacion} {ambientes} Ambientes – {direccion}, {barrio}" if ambientes else f"{operacion} {tipo} – {direccion}, {barrio}"

    foto0 = fotos[0] if fotos else ''
    mg_cells = ''
    for i in range(1, 5):
        url = fotos[i] if i < len(fotos) else (fotos[0] if fotos else '')
        mg_cells += f'    <div class="mg-cell" style="background-image:url(\'{url}\')" onclick="openLB({i})"></div>\n'

    thumbs = ''.join(f'      <img src="{url}" onclick="lbGoTo({i})">\n' for i, url in enumerate(fotos))
    photos_json = ',\n'.join(f'  "{u}"' for u in fotos)

    expensas_html = f'      <div class="exps">Expensas: <b>{expensas}</b></div>' if expensas else ''

    badge_clases = {'a estrenar': 'org', 'apto crédito': 'grn', 'apto credito': 'grn'}
    badges_html = ''
    if tipo:
        badges_html += f'        <span class="badge">{tipo}</span>\n'
    if ambientes:
        badges_html += f'        <span class="badge">{ambientes} ambientes</span>\n'
    for b in badges_raw:
        b = str(b).strip()
        if not b:
            continue
        cls = badge_clases.get(b.lower(), '')
        cls_str = f' class="badge {cls}"' if cls else ' class="badge"'
        badges_html += f'        <span{cls_str}>{b}</span>\n'

    CARACT_KEYS = ['ambientes','dormitorios','banos','toilette',
                   'sup_total','sup_cubierta','antiguedad','disposicion','orientacion']
    caract_html = ''
    for key in CARACT_KEYS:
        val = str(d.get(key, '')).strip()
        if not val:
            continue
        if key in ('sup_total', 'sup_cubierta'):
            val = f"{val} m²"
        if key == 'antiguedad':
            val = f"{val} años"
        caract_html += f'''        <div class="fi">
          <img class="fi-icon" src="{ICONOS[key]}" alt="{LABELS[key]}">
          <div class="fi-val">{val}</div>
          <div class="fi-lbl">{LABELS[key]}</div>
        </div>\n'''

    if descripcion:
        parrafos = [p.strip() for p in descripcion.split('\n\n') if p.strip()]
        if not parrafos:
            parrafos = [descripcion]
        desc_html = '\n'.join(f'        <p>{p.replace(chr(10), "<br>")}</p>' for p in parrafos)
    else:
        desc_html = '        <p>Consultá más información sobre esta propiedad.</p>'

    _og_parts = [tipo, f"{ambientes} amb" if ambientes else "", f"{barrio}, CABA" if barrio else "", precio]
    og_desc = _html_esc.escape(" · ".join(p for p in _og_parts if p), quote=True)

    return TPL.format(
        title=title,
        og_desc=og_desc,
        wa_url=wa_url(direccion),
        mapa_iframe='' if d.get('mapa_modo') == 'sin' else mapa_iframe(direccion, barrio, forzar=d.get('mapa_modo') == 'forzar'),
        operacion=operacion,
        precio=precio,
        expensas_html=expensas_html,
        badges_html=badges_html,
        caract_html=caract_html,
        video_btn=_video_button(d.get('video', '')),
        video_modal=_video_modal(d.get('video', '')),
        desc_html=desc_html,
        foto0=foto0,
        mg_cells=mg_cells,
        n_fotos=len(fotos),
        thumbs=thumbs,
        photos_json=photos_json,
        direccion=direccion,
        barrio=barrio,
    )



if __name__ == '__main__':
    print(f"\n✓ Generador de fichas corriendo en http://localhost:{PORT}\n")
    app.run(debug=False, port=PORT, host="127.0.0.1")
