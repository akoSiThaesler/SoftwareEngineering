# Traefik-PoC vor math-formulas

Reverse-Proxy (Traefik v3.6.25) vor dem unveränderten Image `math-formulas:v1.1-main` (gebaut aus `git archive main`, 36 Tests grün). Das Image bleibt die bewertete Abgabe; die Härtung liegt im Deployment.

```
Client ──HTTP :18080──► Traefik ──308──► HTTPS (Location: https://localhost:18443/...)
Client ──HTTPS :18443─► Traefik (TLS-Ende, Rate-Limit, Header, Proxy-Login public-auth, Basic-Injektion) ──► api:8888   (nur /api/v1/*)
Admin  ──HTTP 127.0.0.1:19000► Traefik ──► api:8888   (nur /q/*: Swagger, OpenAPI, Health) + Dashboard

Netze:  edge (Traefik, Ports nur an 127.0.0.1)     backend (internal: true; Traefik + api)
```

## Demo in 30 Sekunden

```bash
git clone https://github.com/akoSiThaesler/math-formulas devops/src-main   # einmalig, im Repo-Wurzelordner
sudo docker build -t math-formulas:v1.1-main devops/src-main
cd devops/traefik-poc
./start.sh        # Zertifikat erzeugen, Compose starten (Docker braucht hier sudo)
sleep 12 && ./check.sh   # Status je Pfad, Header, Netz-Beweise, Rate-Limit
sudo docker compose -p ase-traefik down
```

Von Hand (Proxy-Zugang aus `.proxy-credential`, das Backend-Passwort setzt der Proxy):

```bash
curl -k -u "$(cat .proxy-credential)" -X POST -H 'Content-Type: application/json' -d '{"a":3,"b":4,"c":5}' https://localhost:18443/api/v1/triangle
# {"area":6.0,"perimeter":12.0}
curl -k -o /dev/null -w '%{http_code}\n' https://localhost:18443/q/swagger-ui/      # 404
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:19000/q/swagger-ui/       # 200 (nur intern)
```

Voraussetzung: Image gebaut (`sudo docker build -t math-formulas:v1.1-main ../src-main`) oder `API_IMAGE=math-formulas:v1.1 ./start.sh`. Lauf-Beleg: `evidence.txt`.

**Immer `localhost` verwenden, nicht `127.0.0.1`:** der Router matcht `Host(`localhost`)` und die TLS-Optionen setzen `sniStrict: true`; ein Client, der über eine IP-Adresse verbindet, sendet keinen Servernamen (SNI) und wird im Handshake abgewiesen (`check.sh`: Zeile «IP-Literal», Status 000). Der Redirect (308) zeigt deshalb auf `https://localhost:18443/...`, und `curl -L` folgt ihm bis 200 (Zeile «dem 308 folgen»).

**Stand von `evidence.txt`:** neu erzeugt am 2026-12-11 (Lauf 4, nach Fix-Runde 3 mit `admin-headers` ohne CSP für den Admin-Router; Lauf 3 war Fix-Runde 2 mit `public-auth`, `./start.sh` + `./check.sh`, danach `compose down`). `check.sh` pausiert vor jeder Anfrage 2,1 s (Rate-Limit), der Lauf dauert deshalb etwa eine Minute. Neu erzeugen: Stack frisch hochfahren, dann `./check.sh > evidence.txt`.

## Was der PoC zeigt

| Regel | Umsetzung | Beleg in `evidence.txt` |
|---|---|---|
| TLS-Ende am Proxy, HTTP -> HTTPS | Entrypoint `web` mit Redirect (308), `websecure` mit selbstsigniertem Zertifikat, TLS >= 1.2 | 308; TLS 1.1 vom Server abgelehnt |
| Zwei Zugänge, getrennt | `public-auth` (`basicAuth`, Demo-Benutzer, Hash per `openssl passwd -apr1`, `removeHeader: true`) prüft den Client; erst danach setzt `inject-basic` das Backend-Basic. Beide in `dynamic/20-auth.generated.yml` (von `start.sh` erzeugt, nicht eingecheckt), Klartext des Proxy-Zugangs nur in `.proxy-credential` (Rechte 600, git-ignoriert) | 401 ohne Authorization, 401 bei falschem Passwort, 401 bei fremdem Benutzer, 200 mit Proxy-Zugang; direkt am api 401; Access-Log: 0 Treffer auf beide Passwörter (einmalige Handprobe mit `grep -cF` auf `docker logs`, nicht Teil von `check.sh`) |
| `/q/swagger-ui`, `/q/openapi`, `/q/health` nicht von aussen | öffentlicher Router matcht nur `PathPrefix(/api/v1/)`; `/q/*` hängt am Entrypoint `admin` (nur 127.0.0.1) | 404 auf allen sechs Umgehungsversuchen, 200 am Admin-Port |
| Rate-Limit | `rateLimit` 30/min, Burst 5, je Quell-IP des Proxys (`ipStrategy` nicht gesetzt): hinter einem Load-Balancer sähe Traefik nur dessen Adresse; dort braucht es `ipStrategy` (Middleware `rateLimit`, `sourceCriterion`; Schlüssel aus dem Gedächtnis der Doku, nicht getestet) und `entryPoints.<name>.forwardedHeaders.trustedIPs` (Schlüssel im `--help` von v3.6.25 vorhanden, Verhalten nicht getestet) | 5x 200, danach 429 |
| Request-Grösse, Header | `buffering` 4 KiB; am öffentlichen Router HSTS, nosniff, frame-deny, CSP, no-store; der Admin-Router (`admin-headers`) setzt nur nosniff und Referrer-Policy, sonst bleibt Swagger UI leer | 413; Header-Block; Zeile «ADMIN … CSP-Header» = 0 |
| api nur im internen Netz | `internal: true`, kein `ports:`, kein Label | Container aus `backend` erreicht 1.1.1.1 nicht; Port 8888 am Host: kein Listener |
| Proxy ohne Rechte | läuft als normaler Benutzer, `cap_drop: ALL`, kein `docker.sock` (File-Provider statt Docker-Provider) | `check.sh`, Zeile «Proxy-Prozess»: `docker top` zeigt Benutzer `jth`, nicht root |

## Dateien

- `docker-compose.yml`: zwei Dienste, zwei Netze, Ports nur an `127.0.0.1`.
- `traefik.yml`: statische Konfiguration (Entrypoints, Redirect, File-Provider).
- `dynamic/10-routes.yml`: Router, Service mit aktivem Health-Check (`/q/health`), Middlewares, TLS-Optionen.
- `dynamic/20-auth.generated.yml`: von `start.sh` erzeugt (Hash des Proxy-Zugangs `public-auth` und Basic-Header aus `application.properties` der Abgabe), per `.gitignore` ausgeschlossen. Fehlt die Datei, kennt Traefik `public-auth` nicht und der Router `api-public` wird nicht geladen (404, nicht offen; nicht getestet).
- `.proxy-credential`: Klartext des Demo-Proxy-Zugangs, von `start.sh` erzeugt, git-ignoriert, wird von `check.sh` gelesen und nie ausgegeben.
- `start.sh`, `check.sh`, `evidence.txt`.

## Grenzen (bewusst)

- Selbstsigniertes Zertifikat (`curl -k`); Produktion: ACME (zum Beispiel Let's Encrypt).
- Der Redirect-Port `:18443` steht in `traefik.yml`; wer `HTTPS_PORT` ändert, passt ihn dort an.
- **Der öffentliche Eintritt hat jetzt einen gemeinsamen Proxy-Zugang, mehr nicht:** ohne gültiges Login `401`; mit dem Proxy-Login handelt der Aufrufer als `restUser` (Backend-Zugang, verlässt den Proxy nie). Es gibt zwei Zugangsdaten: Proxy-Login (Client ↔ Proxy) und Backend-Basic (Proxy ↔ api). Das Proxy-Login ist ein **einziges geteiltes Passwort**, keine Identität je Aufrufer: wer es hat, ist `restUser`, ein Entzug trifft alle. Für Produktion `forwardAuth` (Token/OIDC) oder mTLS statt eines geteilten Passworts, dazu `ipAllowList`. Im PoC nicht gebaut: `ipAllowList` (feste Subnetze nötig; die Quelladresse eines Host-Aufrufs ist vermutlich die Bridge-Adresse statt `127.0.0.1`, Annahme, nicht getestet). Das Rate-Limit steht vor `public-auth`, damit auch 401-Versuche zählen (Passwort-Raten ist so auf 30/min je Quell-IP begrenzt; im Lauf nur das Limit selbst belegt, nicht Raten gegen `public-auth`).
- Ein 429 oder 413 des Proxys ist Klartext, kein JSON; das Frontend muss es wie ein 502 behandeln.
- Traefik-Image: Tag `v3.6.25`, ID `31267173a15b`, Digest `sha256:31267173a15b4944e797a76ffd9c419707c8d8b32fe5b610f80cd0cfa05f372d` (Ausgabe von `docker pull traefik:v3.6.25`).
