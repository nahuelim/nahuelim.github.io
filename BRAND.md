# Marca · Nahuel Lim

Referencia única de la marca personal. Si algo acá contradice otro lugar (Drive, artifact), manda este archivo.

- **Design system visual (todavía en verde):** https://claude.ai/artifact/NEtMoHjK4t3s2o8z6gNZk8
- **Assets en uso:** carpeta `assets/` de este repo, publicados en `https://nahuelim.com.ar/assets/<archivo>`
- **Copia de respaldo (todavía en verde):** Google Drive → "4. NL" → "Marca · Nahuel Lim" (https://drive.google.com/drive/folders/1EhV_lXqBftSze9Vv0PvPdm5gKXPh-E27) (lockup verde en SVG, monogramas, logo C21 y guía)

## Regla de contraste: AAA

Texto normal 7:1; texto grande (24px+, o 19px+ en negrita) 4,5:1. El `azul` sobre fondos claros da entre 6,1 y 6,8: para texto chico va `azul-profundo`.
Excepción aceptada: CRM, generador, fichas y ACM usan `azul` también en texto chico (cumple AA, 4,5:1).

Válidas a cualquier tamaño: `noche` o `azul-profundo` sobre `fondo`, `blanco` o `celeste-claro`; `gris` sobre `fondo` o `blanco`; `celeste` o `blanco` sobre `noche`; `noche` sobre `celeste`.
`celeste` sobre fondos claros: nunca como texto.

## Color

Desde el 29/12/2026 la marca es azul (antes: verde `#006A4E`, crema `#F7F4EC` y dorado `#BEAF87`).

| Token | Hex | Uso |
|---|---|---|
| azul | `#1A4FD0` | Color de marca: logo, botones, bloques grandes, títulos 24px+ |
| azul-profundo | `#163FA8` | Texto chico en azul, links, botón apretado |
| noche | `#0B1F3A` | Texto principal; fondo de navbar, hero y footer |
| celeste | `#A9C8FF` | Acento sobre noche o azul (reemplaza al dorado) |
| celeste-claro | `#EDF3FE` | Separar secciones, etiquetas |
| fondo | `#F8FAFC` | Fondo por defecto |
| blanco | `#FFFFFF` | Tarjetas |
| gris | `#4A5567` | Texto secundario |
| linea | `#E3E8EF` | Bordes y líneas finas |

Proporción orientativa: 60% fondo/blanco, 30% azul/noche, 10% celeste.

## Tipografía

- **Fraunces 300** para titulares y precios (números alineados, no estilo antiguo). No pasar de 500.
- **Inter** para todo lo demás: texto, etiquetas, botones, direcciones, características de fichas.
- Google Fonts: `family=Fraunces:opsz,wght@9..144,300..500&family=Inter:wght@400;500;600;700`
- No usar Cormorant ni Playfair.

## Logo

- **Lockup** (`nl-lockup-*.svg`, `nl-logo.svg`): monograma NL + "Nahuel Lim" en Inter + "ASESOR INMOBILIARIO" al mismo ancho que el nombre. Vectorizado (no depende de fuentes).
- **Monograma** (`nl-mono-*.svg`): la N y la L como dos edificios.
- Versiones: `azul` sobre claro (principal) · `crema` sobre azul o noche · `tinta` para impresión a un color. `verde` y `dorado`: marca anterior, no usar en piezas nuevas.
- `favicon-azul.svg`: NL blanco sobre cuadrado azul. `favicon.svg` (verde) queda porque lo usan las fichas viejas: no borrarlo.
- No rotar, estirar, ni agregar sombras o degradados. Mínimo 24px de alto.

## Century 21

- Siempre "Century 21 Evolución", nunca "Century 21" solo.
- Logo C21 en sus colores (`c21-*-crema`, `-dorado`, `-tinta`). `c21-evolucion-*` alineado a la izquierda; `c21-evolucion-centro-*` centrado.
- En la web: "Parte de" + logo C21 Evolución.
- Firma legal: **Century 21 Evolución · Karina Carrasquero · CUCICBA 9135**
- El manual de C21 es orientativo, no regla.

## Inventario de `assets/`

| Archivo | Qué es |
|---|---|
| `nl-logo.svg` | Lockup crema (navbar y footer de web/fichas) |
| `nl-lockup-{azul,verde,crema,tinta}.svg` | Lockup en cada color |
| `nl-mono-{azul,verde,crema,tinta,dorado}.svg` | Monograma solo |
| `favicon-azul.svg` | Favicon (`favicon.svg` = verde, fichas viejas) |
| `c21-logo{,-dorado,-tinta}.svg` | Sello C21 solo (`c21-logo.svg` = crema) |
| `c21-evolucion-{crema,dorado,tinta}.svg` | C21 + "Evolución", alineado a izquierda |
| `c21-evolucion-centro-{crema,dorado,tinta}.svg` | Ídem, centrado (tarjeta de contacto en fichas) |
| `hero-nahuel.webp` | Foto del hero de la web |
| `nahuel-perfil.webp` | Retrato de "Sobre mí" |
| `profile.jpg` | Avatar 480px (fichas, todas) |
| `nahuelim{1,2,3}.{jpg,webp}` | Fotos anteriores (jpg originales pesados; webp comprimidos) |

## Dónde se aplica

- `index.html` — web
- `template_ficha.py` (auto_ficha) y `generate.py` (publicar.sh) — fichas nuevas. Las 323 fichas publicadas antes del 29/12/2026 mantienen el verde.
- `acm-form.html` — formulario ACM
- `crm/index.html` — CRM
