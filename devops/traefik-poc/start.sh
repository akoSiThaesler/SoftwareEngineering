#!/usr/bin/env bash
# Startet den Traefik-PoC. Voraussetzung: Image math-formulas:v1.1-main (oder API_IMAGE=...) ist gebaut.
# Docker braucht auf dieser Maschine sudo; anders: DOCKER=docker ./start.sh
set -euo pipefail
cd "$(dirname "$0")"
DOCKER=${DOCKER:-sudo docker}
export PUID=$(id -u) PGID=$(id -g)   # Traefik laeuft als dieser Benutzer, nicht als root
PROPS=../src-main/src/main/resources/application.properties

# traefik.yml:8 hat den HTTPS-Port fest (':18443', Ziel des 308); ein anderer HTTPS_PORT wuerde auf den falschen Port umleiten
if [ -n "${HTTPS_PORT:-}" ] && [ "$HTTPS_PORT" != "18443" ]; then
  echo "HTTPS_PORT=$HTTPS_PORT wird nicht unterstuetzt: traefik.yml (web.http.redirections.entryPoint.to) hat ':18443' fest. Zuerst dort anpassen." >&2
  exit 1
fi

# 1. Selbstsigniertes Zertifikat fuer localhost (Demo; Produktion: ACME, siehe README)
if [ ! -f certs/localhost.crt ]; then
  mkdir -p certs
  openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=localhost" \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
    -keyout certs/localhost.key -out certs/localhost.crt 2>/dev/null
  chmod 600 certs/localhost.key
fi

# 2. Zwei getrennte Zugaenge, beide nur in einer generierten, nicht eingecheckten Datei:
#    a) Backend-Zugang (inject-basic): Quelle API_USER/API_PASS oder application.properties der Abgabe.
#       Er verlaesst den Proxy nie Richtung Client.
#    b) Proxy-Zugang (public-auth, basicAuth): Demo-Benutzer, Hash per `openssl passwd -apr1` (Klartext steht
#       nur in .proxy-credential, Rechte 600, fuer check.sh). PROXY_USER/PROXY_PASS ueberschreiben die Vorgabe.
if [ -z "${API_PASS:-}" ]; then
  API_USER=$(sed -n 's/^quarkus\.security\.users\.embedded\.users\.\(.*\)=.*/\1/p' "$PROPS")
  API_PASS=$(sed -n 's/^quarkus\.security\.users\.embedded\.users\..*=\(.*\)$/\1/p' "$PROPS")
fi
[ -n "${API_USER:-}" ] && [ -n "${API_PASS:-}" ] || { echo "API_USER/API_PASS fehlen" >&2; exit 1; }
B64=$(printf '%s:%s' "$API_USER" "$API_PASS" | base64 -w0)
PROXY_USER=${PROXY_USER:-demo}
PROXY_PASS=${PROXY_PASS:-$(openssl rand -hex 12)}
PROXY_HASH=$(printf '%s' "$PROXY_PASS" | openssl passwd -apr1 -stdin)
umask 077
printf '%s:%s\n' "$PROXY_USER" "$PROXY_PASS" > .proxy-credential
cat > dynamic/20-auth.generated.yml <<YML
http:
  middlewares:
    public-auth:
      basicAuth:
        users:
          - "${PROXY_USER}:${PROXY_HASH}"
        removeHeader: true            # Proxy-Zugang geht nicht ans Backend weiter
    inject-basic:
      headers:
        customRequestHeaders:
          Authorization: "Basic ${B64}"
YML
umask 022

# 3. Starten
$DOCKER compose -p ase-traefik up -d
echo
echo "Fertig (nach ca. 10 s erreichbar):"
echo "  https://localhost:${HTTPS_PORT:-18443}/api/v1/triangle   (Proxy-Zugang steht in .proxy-credential: curl -k -u \"\$(cat .proxy-credential)\" ...; das Backend-Passwort setzt der Proxy)"
echo "  http://127.0.0.1:${ADMIN_PORT:-19000}/q/swagger-ui       (nur intern)"
echo "Pruefen: ./check.sh    Beenden: $DOCKER compose -p ase-traefik down"
