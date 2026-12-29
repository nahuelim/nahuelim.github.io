"""Chequeo de clientes y tanda de links. Planilla, git y mapa simulados: no publica ni escribe nada real.
Correr: python3 test_tanda.py   (--servir PUERTO: abre la pantalla con los mismos datos simulados)"""
import sys, tempfile
from pathlib import Path
import auto_ficha as a

class Hoja:
    title = 'x'
    def __init__(self, filas): self.f = filas
    def get_all_values(self): return [[str(c) for c in r] for r in self.f]
    def append_row(self, r, **k): self.f.append(r)
    def update_cell(self, r, c, v):
        while len(self.f[r-1]) < c: self.f[r-1].append('')
        self.f[r-1][c-1] = v
    def update(self, range_name, values, **k): self.f[int(range_name.split(':')[0][1:]) - 1] = values[0]
    def format(self, *x): pass
    @property
    def row_count(self): return len(self.f)

CAB = ['FECHA','DIRECCIÓN','BARRIO','TIPO','AMB','PRECIO USD','EXPENSAS','COCHERA','APTO CREDITO','LINK NL','LINK OG','CLIENTE','ESTADO','COMENTARIOS','ID','INMOBILIARIA','TEL/WHATSAPP PUBLICADOR']
VIEJA = ['01/12/2026','Vieja 100','Flores','PH','3','150.000','','NO','NO','https://nahuelim.com.ar/fichas/vieja.html','https://www.zonaprop.com.ar/propiedades/vieja-1.html','Ana Paz']
fichas = Hoja([CAB, VIEJA])
inmos = Hoja([a.CAB_INMO])
vistas = Hoja([['CODIGO','CLIENTE','LINK NL','CREADO','VECES','PRIMERA','ULTIMA']])
contactos = Hoja([['ID','NOMBRE','ESTADO'], ['1','Ana Paz - Compra PH 3amb','NUEVO'], ['2','Luis Gil','CLIENTE'], ['3','Luis Gil - Compra Casa','NUEVO'], ['4','Fue Ra','DESCARTADO']])
a.abrir_hoja = lambda *n: {'CONTACTOS': contactos, 'VISTAS': vistas, 'INMOBILIARIAS': inmos}.get(n[0], fichas)
a.FICHAS_DIR = Path(tempfile.mkdtemp()); (a.FICHAS_DIR / 'vieja.html').write_text('<html><body><header></header></body></html>')
subidas, vigiladas = [], []
a.git_push = lambda repo, m: subidas.append(m)
a.vigilar_publicacion = lambda arch, *x: (vigiladas.append(arch), a.ESTADO_PUBLICACION.update({arch: 'online'}))
class R: stdout = b'M x'
a.subprocess.run = lambda *x, **k: R
a.geocodificar = lambda d, b: (None, 'no coincide') if 'Dudosa' in d else ((-34.6, -58.4), '')
a.candidato = lambda d, b: (-34.6, -58.4)
a.mapa_iframe = lambda *x, **k: '<i>mapa</i>'
def prop(url):
    if 'mala' in url: raise ValueError('aviso dado de baja')
    n = 'Dudosa 300' if 'dudosa' in url else 'Nueva 200'
    return {'operacion':'Venta','tipo':'PH','direccion':n,'barrio':'Caballito','precio':'USD 200.000','ambientes':'4','descripcion':'Lindo PH con patio.','badges':[],'inmobiliaria':'C21 Prueba CPI 7224','whatsapp_publicador':'+5491','fotos':['/assets/profile.jpg'] * 5}
a.extraer_zonaprop = prop

if '--servir' in sys.argv:
    a.app.run(port=int(sys.argv[-1]), host='127.0.0.1'); sys.exit()

c = a.app.test_client(); post = lambda r, d: c.post(r, json=d).get_json()
assert c.get('/clientes').get_json() == [{'nombre':'Ana Paz','rep':1}, {'nombre':'Luis Gil','rep':2}]
Z = 'https://www.zonaprop.com.ar/propiedades/'
ya = post('/existentes', {'urls': [Z + 'vieja-1.html?n_src=Listado', Z + 'nueva-2.html', '/Users/x/a.html']})
assert list(ya) == [Z + 'vieja-1.html?n_src=Listado'] and ya[Z + 'vieja-1.html?n_src=Listado']['clientes'] == 'Ana Paz'
assert a.clave_url('https://propio.com.ar/x?id=1') != a.clave_url('https://propio.com.ar/x?id=2')
# nueva, dentro de una tanda: no sube sola, anota a los clientes y el nombre no queda en la página
d = post('/extraer', {'url': Z + 'nueva-2.html'})
r = post('/generar', {**d, 'url_original': Z + 'nueva-2.html', 'clientes': ['Ana Paz', 'Luis Gil', 'ana paz'], 'tanda': True})
assert r['sheet_ok'] and not subidas and fichas.f[-1][11] == 'Ana Paz, Luis Gil'
html = (a.FICHAS_DIR / r['archivo']).read_text(); assert 'para-cliente' in html and 'Ana Paz' not in html and html.count('</body>') == 1
assert 'confirmar_mapa' in post('/generar', {**prop('dudosa'), 'portal': 'zonaprop', 'tanda': True})
# ya existía: suma el cliente sin repetir, y le agrega el "Selección para" una sola vez
for _ in 1, 2: assert post('/sumar', {'link': VIEJA[9], 'clientes': ['Luis Gil', 'ana paz']})['url'] == VIEJA[9]
assert fichas.f[1][11] == 'Ana Paz, Luis Gil' and (a.FICHAS_DIR / 'vieja.html').read_text().count('para-cliente') == 1
assert 'error' in post('/sumar', {'link': 'https://nahuelim.com.ar/fichas/no.html', 'clientes': []})
assert post('/publicar', {'nuevas': [r['archivo']]}) == {'push_error': '', 'vigilar': r['archivo']} and len(subidas) == 1 and vigiladas == [r['archivo']]
# códigos de "vio la ficha": uno por cliente y ficha, se reusan, y no quedan en la página
cod = r['codigos']; assert set(cod) == {'Ana Paz', 'Luis Gil', 'ana paz'} and cod['Ana Paz'] == cod['ana paz'] != cod['Luis Gil'] and all(len(x) == 10 and x.isalpha() for x in cod.values())
assert len(vistas.f) == 5 and a.codigos_vista(r['url'], ['Ana Paz']) == {'Ana Paz': cod['Ana Paz']} and cod['Ana Paz'] not in html
# el cliente no ve ningún aviso de registro, ni de la inmobiliaria
assert 'registra' not in html and 'C21 Prueba' not in html and fichas.f[-1][16] == '' and fichas.f[-1][15] == 'C21 Prueba CPI 7224'
# inmobiliarias: misma clave que el CRM (test_inmos.js), se anota una sola vez por oficina y se valida
assert [a.clave_inmo(x) for x in ['C21 BARRERO   CPI 7224 - Koleff  CMCPDJLP 7414', "Century 21 D'Adam C.U.C.I.C.B.A 6943/CMCPSI 6371", 'RE/MAX Uno IV Colegiales', 'Remax Unó iv colegiales', 'MARTIN PROPIEDADES  C.S.I 4513']] == ['century21barrero', 'century21dadam', 'remaxunoivcolegiales', 'remaxunoivcolegiales', 'martinpropiedades']
I = lambda n, **k: post('/inmobiliaria', {'nombre': n, **k})
assert I('C21 Prueba')['comparte'] == '' and I('C21 Prueba', guardar=True, comparte='SI', pct=1.5, contacto='=x')['pct'] == 1.5 and I('Century 21 Prueba CPI 1')['pct'] == 1.5
assert I('century 21 prueba', guardar=True, comparte='SI', pct=3.5)['pct'] == 3.5 and len(inmos.f) == 2 and I('C21 Prueba', guardar=True, comparte='NO')['comparte'] == 'no'
assert all('error' in I('C21 Prueba', guardar=True, comparte='SI', pct=p) for p in (0, 11, 'x')) and 'error' in I(' ')
inmos.f.append(['Z', 'Sí', '1,50%']); assert I('z')['pct'] == 1.5
# de a una: sigue subiendo sola
n = post('/generar', {**d, 'url_original': '', 'clientes': []}); assert len(subidas) == 2 and fichas.f[-1][11] == '' and n['archivo'] != r['archivo']
print('ok')
