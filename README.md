# Vyasa · un tributo

> व्यास — *vyāsa*, el que separa, el que ordena

Una página para darle las gracias a **Vyasa**, que dividió el Veda en cuatro, le dictó el
Mahabharata a Ganesha y vivió dentro de su propio poema.

**Sitio:** https://fabianimv.github.io/vyasa-tribute/

Hermana de [Valmiki · un tributo](https://fabianimv.github.io/valmiki-tribute/), con la misma
acuarela lavada, y de [Ganesha · un tributo](https://fabianimv.github.io/ganesha-tribute/).

## El recorrido

1. **Llegada.** El Yamuna al anochecer, con la luna llena de Ashadha. El botón despierta la música y el agua.
2. **Nacido en una isla, dentro de la niebla.** La niebla se aparta con la mano y deja ver a Satyavati en su barca y al niño en la isla.
3. **El que separa.** Un río de sílabas revueltas se divide en cuatro. Cada cauce lleva, en orden, las primeras palabras de su Veda, y se puede oír.
4. **El pacto con Ganesha.** Un juego breve: dictar dieciocho libros sin quedarse sin aire. Un verso con nudos hace pensar a Ganesha y deja respirar a Vyasa.
5. **Dieciocho libros.** El Mahabharata en dieciocho hojas de palma atadas.
6. **La noche en que volvieron.** Los muertos de la guerra salen del Ganges hasta el amanecer. Tocar el agua llama a uno más.
7. **«Nadie me escucha».** El grito con el que Vyasa cierra el poema, cantado sílaba por sílaba.
8. **Gracias.** Cada palabra de tu mensaje cruza el río en una barca. No se guarda ni se envía.

## Cómo está hecho

Sin frameworks, sin compilación y sin servicios de terceros.

| Archivo | Qué hace |
| --- | --- |
| `pintura/acuarela.py` | Motor de acuarela, el mismo del tributo a Valmiki |
| `pintura/figuras.py` | Vyasa, Ganesha, la barquera, el niño, la barca y los árboles |
| `pintura/escenas.py` | Compone cada pintura y la guarda en `img/` |
| `pintura/miniaturas.py` | Las seis escenas de los dieciocho libros |
| `js/pintura.js` | Lienzos que comparten las coordenadas de la pintura que tienen debajo |
| `js/musica.js` | Una voz de cuerda frotada en raga Megh, tambura, río y truenos, con Web Audio |
| `js/niebla.js` · `js/vedas.js` · `js/dictado.js` · `js/regreso.js` · `js/barcas.js` | Una interacción cada uno |
| `js/principal.js` | Une todo |

Para verlo en local: `python3 -m http.server` y abrir http://localhost:8000.

Para volver a pintar: `pip install numpy scipy pillow skia-python` y `python3 pintura/escenas.py`
(o `python3 pintura/escenas.py cueva` para una sola).

Funciona con teclado, en móvil y con `prefers-reduced-motion`.
Tipografías: [Gotu](https://github.com/EkType/Gotu) y [Tiro Devanagari Sanskrit](https://github.com/TiroTypeworks/Indigo), ambas con licencia SIL OFL (en `fuentes/`).

## Fuentes

- El nacimiento en la isla, la niebla y el nombre: *Mahābhārata*, Ādiparvan 57.
- El reparto de los Vedas entre los cuatro discípulos: *Viṣṇu Purāṇa* 3.4.
- Los versos: *Ṛgveda* 1.1.1, *Vājasaneyi Saṃhitā* 1.1, *Sāmaveda* 1.1 y *Atharvaveda* (Śaunaka) 1.1.1. El Rig suena con sus tres tonos tradicionales; las melodías de los otros tres son una recreación libre.
- «Lo que está aquí puede estar en otra parte»: Ādiparvan 56.
- El dictado a Ganesha es un agregado posterior: la edición crítica del Mahabharata lo deja fuera del texto.
- La noche del Ganges: Āśramavāsikaparvan. El grito final, la *Bhārata Sāvitrī*: Svargārohaṇaparvan 5.

---

ऊर्ध्वबाहुर्विरौम्येष न च कश्चिच्छृणोति मे ।
धर्मादर्थश्च कामश्च स किमर्थं न सेव्यते ॥
