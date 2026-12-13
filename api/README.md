# Prototyp mit echter Volumen-API

`docker compose -f api/docker-compose.yml up`, dann http://localhost:8080/app/ öffnen.

- `api`: math-formulas (Volumen-API des Kurses) mit `POST /v1/cuboid/volume`, Image `math-formulas-hcd:cuboid`,
  gebaut aus dem math-formulas-Checkout (Branch `feature/cuboid-volume`, Pfad `MATH_FORMULAS_DIR`). Kein veröffentlichter Port.
- `web`: Caddy liefert `docs/` aus und gibt nur `POST /lagerraum-api/v1/cuboid/volume` frei; Caddy ergänzt den Basic-Zugang
  (`MF_BASIC`), der Browser sieht ihn nie. Gleiche Herkunft, daher kein CORS.
- Die App erkennt den Stack an `localhost:8080` und ruft dann die echte API; auf GitHub Pages und in den Tests (`?test`) simuliert sie.
  Anderer Port: `PORT=8090 docker compose -f api/docker-compose.yml up`, dann `?api=live` an die URL hängen.
- Prüfung: `tests/live-api.mjs` (Protokoll `tests/protokolle/2026-12-13-live-api.txt`).
