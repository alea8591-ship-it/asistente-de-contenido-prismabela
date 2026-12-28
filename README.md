# asistente-de-contenido-prismabela

Scripts usados para producir contenido de Prismabela (historias, carruseles y videos para Instagram).

## Estructura

- `scripts/v2/` – montaje de videos con subtítulos animados y tarjetas tipo máquina de escribir (`lib.py` es la base; `vb.py` arma el video Vision Board 2027, `r26*.py` el Resumen 2026, `inv.py` el de invitados).
- `scripts/ved/` – versiones anteriores del editor de entrevistas.
- `scripts/tr/` – transcripción con faster-whisper y detección de tramos de voz.
- `scripts/nav/` – animaciones navideñas hechas por código (`tree.py`: arbolito tejido en Miyuki).
- `scripts/tools/`, `scripts/mk*.py` – historias y piezas gráficas.
- `scripts/*.js`, `scripts/pano/` – código de edición usado en Canva.

## Notas

- Los scripts tienen rutas absolutas a una carpeta de trabajo temporal; ajústalas antes de usarlos.
- Requieren Python 3 con Pillow, numpy y faster-whisper, más ffmpeg.
- Las fotos, videos y grabaciones originales no están en el repositorio.
