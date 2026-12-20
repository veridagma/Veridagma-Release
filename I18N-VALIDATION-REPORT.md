# Informe de pruebas realmente ejecutadas

Archivo de entrega de la internacionalización de VERIDAGMA (EN, ES, DE, FR, PT, IT, ZH, JA). No se ha publicado nada en GitHub. No se han simulado resultados de navegador: las líneas PASS salen de procesos Playwright que abrieron el HTML construido.

El motor matemático y criptográfico no se ha modificado. `typescript/src/`, `typescript/dist/`, `python/povp/`, los ejemplos, `specification/`, `security-tests/`, `trust-tests/`, `BENCHMARKS.md` y `SECURITY.md` conservan el SHA-256 del manifiesto anterior. La CSP del verificador sigue siendo `default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; worker-src blob:; connect-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'`.

## Entorno de esta ejecución

| Pieza | Versión observada |
| --- | --- |
| Node | v22.24.0 (OpenSSL 3.5.10) |
| Python del runner de navegador | 3.10.22 |
| Playwright (Python) | 1.66.0 |
| Chromium | 160.0.8195.19 (`chrome-linux64/chrome`) |
| Firefox | 162.0 |
| WebKit | 27.2 |

No es el entorno bloqueado de `validate-updated-linux.sh` (Python 3.13.18 y rueda `cryptography` 51.0.1). En esta máquina `import cryptography` falla con `ModuleNotFoundError`. Ese script y `python -m unittest` **no se han ejecutado**. No se afirma que hayan pasado.

WebKit 27.2 arrancaba el proceso UI y moría en `WPEWebProcess` con el texto interno `Could not create EGL display: no supported platform available`. Los `swrast_dri.so` del sistema eran archivos de 0 bytes. La ejecución que sí pasó usó el ICD Mesa 22.3.6-1+deb12u2 (libro Debian bookworm `libgl1-mesa-dri`), `LIBGL_ALWAYS_SOFTWARE=1`, `__EGL_VENDOR_LIBRARY_FILENAMES` apuntando a `50_mesa.json`, y en el host `WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1` porque no hay `bwrap`. Eso no cambia el verificador ni desactiva comprobaciones de firma.

## Comandos y resultado

1. Controladores de UI en Node (DOM simulado, verificador real empaquetado):

```text
node tests/ui-controller-test.mjs
node tests/ui-controller-en-test.mjs
node tests/ui-controller-i18n-test.mjs
node tests/test.mjs
node tests/bundled-worker-test.mjs
node tests/compression-compare.mjs
```

Resultado: 12 grupos ES, 12 grupos EN, 11 grupos de idioma (8 idiomas más clave revocada en de/zh/ja), `TOTAL 74` en `test.mjs`, `TOTAL 6` en el worker empaquetado, `PASS 108 valid compression streams + 108 trailing byte cases`. `node build-browser.mjs` reprodujo byte a byte `verifier-offline.html` y `verifier-offline-en.html` (`cmp`).

2. Script histórico solo en Chromium, fuera de línea, 1280×1000 y 390×844:

```text
CHROMIUM=/opt/pw-browsers/chromium-1259/chrome-linux64/chrome python typescript/tests/browser-test.py
```

```text
PASS browser synthetic fixtures {'width': 1280, 'height': 1000}
PASS browser synthetic fixtures {'width': 390, 'height': 844}
```

Incluye dual, precisión 18, packed, partition-5000 (ÓPTIMO), feasible (FACTIBLE, brecha `1`), descarga `veridagma-resultado-local.json`, pines históricos `VERIFIED_HISTORICAL`, sin desbordamiento horizontal, sin errores de página y sin peticiones http(s).

3. Matriz real Chromium, Firefox y WebKit (`typescript/tests/browser-i18n.py`), contextos `offline=True`:

```text
PASS browser-i18n chromium,firefox,webkit
```

Por cada motor: la matriz española en los dos viewports; el archivo inglés por defecto (dual → `OPTIMAL`, descarga `veridagma-local-result.json`); y los ocho idiomas. En cada idioma se comprobó la etiqueta de ejecución, `lang` del documento, el lema `Verify before you execute.`, dual, feasible con brecha `1` y firma `Unsigned` traducida, el código técnico `VALID_UNSIGNED_REPORT` sin traducir, el nombre de descarga, el certificado v1 (`Unsupported certificate version: use Python for PoVP v1`, y en los idiomas distintos del inglés también ` — ` más ese texto) y un registro con clave emisora revocada (`Revoked key: issuer`, con el prefijo traducido y el diagnóstico inglés detrás del em dash salvo en inglés).

Salida observada, en este orden:

```text
BROWSER chromium 160.0.8195.19
PASS es-matrix {'width': 1280, 'height': 1000}
PASS es-matrix {'width': 390, 'height': 844}
PASS en-file
PASS lang en
PASS lang es
PASS lang de
PASS lang fr
PASS lang pt
PASS lang it
PASS lang zh
PASS lang ja
PASS browser chromium
BROWSER firefox 162.0
PASS es-matrix {'width': 1280, 'height': 1000}
PASS es-matrix {'width': 390, 'height': 844}
PASS en-file
PASS lang en
PASS lang es
PASS lang de
PASS lang fr
PASS lang pt
PASS lang it
PASS lang zh
PASS lang ja
PASS browser firefox
BROWSER webkit 27.2
PASS es-matrix {'width': 1280, 'height': 1000}
PASS es-matrix {'width': 390, 'height': 844}
PASS en-file
PASS lang en
PASS lang es
PASS lang de
PASS lang fr
PASS lang pt
PASS lang it
PASS lang zh
PASS lang ja
PASS browser webkit
PASS browser-i18n chromium,firefox,webkit
```

Código de salida: 0.

## Confidencialidad

Barrido del árbol de trabajo con los patrones de `release-controls/check_tree.py` (PEM privado, tokens de GitHub, AKIA/ASIA, Slack `xox*`, forma `sk-`) y las rutas prohibidas de ese script. No usa el historial git: este árbol no se ha publicado y el script de historial no se presenta como ejecutado. Resultado del barrido final, después de borrar `__pycache__` y de escribir este informe: PASS, sin hallazgos. No es una prueba de ausencia de secretos ni una auditoría de derechos.

`typescript/browser-template-en.html` se eliminó. Las dos ediciones HTML salen de `browser-template.html`.
