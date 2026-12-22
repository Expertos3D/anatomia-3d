# Generador de modelos anatómicos y de biología 3D

Genera **huesos, órganos y modelos de biología** listos para imprimir en 3D: elige la estructura, córtala para ver el interior, añade una base con el nombre en español y latín, y descarga el **STL** o un **3MF** con colores. Funciona en el navegador, sin instalar nada y sin cuenta.

![Cráneo, corazón, virus y célula animal hechos con el generador](portada.jpg)

👉 **Úsalo online:** https://expertos3d.com/aplicaciones/anatomia-3d (con guía, consejos de impresión y preguntas frecuentes)

## Qué hace

**Anatomía humana** (`index.html`), 30 estructuras:

- Cráneo y columna: cráneo sin mandíbula, mandíbula, atlas, axis, vértebras C5, T6 y L3, sacro.
- Tórax y extremidades: costilla, clavícula, escápula, esternón, caja torácica, húmero, radio, cúbito, mano, pelvis, hueso coxal, fémur, rótula, tibia, peroné, pie.
- Órganos: corazón, encéfalo, cerebelo, hígado, riñón, estómago.

Opciones: escala (25–100 % o medida en mm), lado derecho o izquierdo, corte sagital, frontal o transversal, colocación plana o anatómica, piezas sueltas para los modelos de varios huesos, y base con el nombre en relieve o grabado.

**Biología** (`biologia.html`), modelos generados por código:

- ADN en forma B con la secuencia que escribas (4–60 pares de bases), un color por base.
- Virus con cápside icosaédrica T = 1, 3, 4 o 9, con o sin espículas, entero o cortado.
- Célula animal y célula vegetal con un octante cortado para ver los orgánulos.

## Limitaciones

- **Material didáctico.** No sirve para diagnóstico ni para planificar tratamientos.
- El corazón no tiene paredes de los ventrículos en BodyParts3D: el corte muestra el interior macizo. El encéfalo también es macizo por dentro.
- No hay pulmones: BodyParts3D solo tiene los bronquios y los vasos.
- Las ramas coronarias más finas miden unos 2 mm a tamaño real; por debajo del 75 % pueden no imprimirse en FDM.
- Los modelos no se han probado impresos de forma sistemática: revisa cada archivo en tu laminador.

## Usarlo en tu ordenador

Descarga `index.html`, `biologia.html` y `archivos.js` en la misma carpeta y abre `index.html` en el navegador. Necesita conexión: carga three.js, Manifold y la fuente Inter desde jsDelivr, y las mallas anatómicas desde [anatomia-3d-modelos](https://github.com/Expertos3D/anatomia-3d-modelos). Tus archivos se generan en el navegador y no se envían a ningún servidor.

Para usar tus propias mallas, define `window.MODELOS` con la URL de la carpeta antes de cargar la página. `herramientas/preparar.py` es el script que creó las mallas a partir del archivo oficial de BodyParts3D 4.0.

## Licencias

- **Código** (este repositorio): licencia MIT, ver [LICENSE](LICENSE).
- **Mallas anatómicas:** BodyParts3D, © The Database Center for Life Science, licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Están en [anatomia-3d-modelos](https://github.com/Expertos3D/anatomia-3d-modelos), donde se detalla qué se modificó.
- Bibliotecas, no incluidas en el repositorio: [three.js](https://github.com/mrdoob/three.js) 0.187.0 (MIT), [Manifold](https://github.com/elalish/manifold) 4.0.0 (Apache 2.0), [opentype.js](https://github.com/opentypejs/opentype.js) (MIT) y la fuente [Inter](https://github.com/rsms/inter) (SIL OFL 1.1).

Hecho por [EXPERTOS3D](https://expertos3d.com), guías de impresión 3D en español.

---

**EN:** Browser-based generator of 3D-printable anatomy and biology models: 30 human bones and organs (BodyParts3D, CC BY 4.0), B-DNA from your sequence, icosahedral viruses and cut-away cells. Sagittal, frontal or transverse cuts, a base with the Spanish and Latin name, STL and coloured 3MF export. Spanish interface, no account, nothing leaves your browser. Educational use only, not for diagnosis. Online: https://expertos3d.com/aplicaciones/anatomia-3d
