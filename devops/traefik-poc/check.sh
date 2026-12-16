#!/usr/bin/env bash
# Prueft den laufenden PoC; Ausgabe: Status je Pfad. Gibt nie Zugangsdaten aus.
cd "$(dirname "$0")"
DOCKER=${DOCKER:-sudo docker}
S=https://localhost:${HTTPS_PORT:-18443}; H=http://localhost:${HTTP_PORT:-18080}; A=http://127.0.0.1:${ADMIN_PORT:-19000}
J='Content-Type: application/json'; T='{"a":3,"b":4,"c":5}'
row() { printf '%-62s %-8s %s\n' "$1" "$2" "$3"; }
# Pause vor jeder Anfrage (Rate-Limit 30/min, Burst 5): sonst verfaelschen die vielen Zeilen den Befund. PACE=0 fuer Burst.
code() { sleep "${PACE:-2.1}"; curl -sk -o /dev/null -w '%{http_code}' "$@"; }
# Proxy-Zugang (public-auth) aus start.sh; wird nie ausgegeben
[ -r .proxy-credential ] || { echo ".proxy-credential fehlt: erst ./start.sh" >&2; exit 1; }
CRED=$(cat .proxy-credential); CU=${CRED%%:*}

printf '%-62s %-8s %s\n' "Anfrage" "Status" "erwartet"
row "HTTP  POST /api/v1/triangle (Port ${HTTP_PORT:-18080})" "$(code -X POST $H/api/v1/triangle)" "308 (Redirect auf HTTPS)"
row "       Location-Header" "$(curl -s -o /dev/null -w '%{redirect_url}' -X POST $H/api/v1/triangle)" "https://localhost:<HTTPS_PORT>/..."
row "HTTP  POST /api/v1/triangle mit Proxy-Zugang, dem 308 folgen" "$(sleep 2.1; curl -sk --location-trusted --max-redirs 1 -u "$CRED" -o /dev/null -w '%{http_code}' -X POST -H "$J" -d "$T" $H/api/v1/triangle)" "200 (Redirect-Ziel antwortet, SNI localhost)"
row "HTTPS POST ueber IP-Literal 127.0.0.1 (kein SNI, sniStrict)" "$(code -X POST -H "$J" -d "$T" https://127.0.0.1:${HTTPS_PORT:-18443}/api/v1/triangle)" "000 (Handshake abgelehnt; Demo nur mit localhost)"
row "HTTPS POST /api/v1/triangle ohne Authorization (public-auth)" "$(code -X POST -H "$J" -d "$T" $S/api/v1/triangle)" "401 (kein Proxy-Zugang)"
row "HTTPS POST /api/v1/triangle, Proxy-Benutzer, falsches Passwort" "$(code -X POST -H "$J" -u "$CU:falsch" -d "$T" $S/api/v1/triangle)" "401"
row "HTTPS POST /api/v1/triangle, fremder Benutzer foo:bar" "$(code -X POST -H "$J" -u foo:bar -d "$T" $S/api/v1/triangle)" "401"
row "HTTPS POST /api/v1/triangle mit Proxy-Zugang" "$(code -X POST -H "$J" -u "$CRED" -d "$T" $S/api/v1/triangle)" "200 (Proxy setzt danach das Backend-Basic)"
row "HTTPS GET  /api/v1/triangle/doc mit Proxy-Zugang" "$(code -u "$CRED" $S/api/v1/triangle/doc)" "200"
row "HTTPS GET  /api/v1/triangle/doc ohne Zugang" "$(code $S/api/v1/triangle/doc)" "401"
row "HTTPS GET  /q/health" "$(code $S/q/health)" "404"
row "HTTPS GET  /q/openapi" "$(code $S/q/openapi)" "404"
row "HTTPS GET  /q/swagger-ui/" "$(code $S/q/swagger-ui/)" "404"
row "HTTPS GET  /api/q/health (Prefix-Trick)" "$(code $S/api/q/health)" "404"
row "HTTPS GET  /api/v1/../q/health (--path-as-is)" "$(code --path-as-is $S/api/v1/../q/health)" "404"
row "HTTPS GET  /api/v1/%2e%2e/q/health" "$(code --path-as-is $S/api/v1/%2e%2e/q/health)" "404"
row "HTTPS POST Body > 4 KiB" "$(head -c 6000 /dev/zero | tr '\0' 'x' | curl -sk -o /dev/null -w '%{http_code}' -X POST -H "$J" --data-binary @- $S/api/v1/triangle)" "413"
row "TLS 1.1 (openssl s_client, SECLEVEL=0)" "$(echo | openssl s_client -connect 127.0.0.1:${HTTPS_PORT:-18443} -servername localhost -tls1_1 -cipher 'ALL:@SECLEVEL=0' 2>&1 | grep -o 'alert protocol version' | head -1)" "alert protocol version (Server lehnt ab)"
row "TLS 1.2 (openssl s_client)" "$(echo | openssl s_client -connect 127.0.0.1:${HTTPS_PORT:-18443} -servername localhost -tls1_2 2>&1 | grep -o 'Protocol *: TLSv1.2' | head -1 | tr -s ' ')" "Protocol: TLSv1.2"
TOPC=$($DOCKER compose -p ase-traefik ps -q traefik 2>/dev/null)
row "Proxy-Prozess: Benutzer (docker top, Spalte UID)" "$($DOCKER top "$TOPC" 2>/dev/null | awk 'NR>1{print $1}' | sort -u | tr '\n' ' ')" "nicht root (Compose: user PUID:PGID)"
row "ADMIN GET  /q/health  (127.0.0.1:${ADMIN_PORT:-19000})" "$(code $A/q/health)" "200"
row "ADMIN GET  /q/openapi" "$(code $A/q/openapi)" "200 oder 401"
row "ADMIN GET  /q/swagger-ui/" "$(code $A/q/swagger-ui/)" "200"
row "ADMIN GET  /q/swagger-ui/ CSP-Header (Anzahl)" "$(sleep "${PACE:-2.1}"; curl -sI $A/q/swagger-ui/ | grep -ic content-security-policy)" "0 (sonst bleibt Swagger UI leer)"
row "ADMIN GET  /dashboard/" "$(code $A/dashboard/)" "200"
echo; sleep 12   # Rate-Limit-Token wieder auffuellen
echo "--- Header einer HTTPS-Antwort ---"
curl -sk -D - -o /dev/null -X POST -H "$J" -u "$CRED" -d "$T" $S/api/v1/triangle | tr -d '\r'
echo "--- Body (mit Proxy-Zugang) ---"; curl -sk -X POST -H "$J" -u "$CRED" -d "$T" $S/api/v1/triangle; echo
echo "--- Antwort ohne Zugang: Header (WWW-Authenticate erwartet, kein Backend-Zugang) ---"
curl -sk -D - -o /dev/null -X POST -H "$J" -d "$T" $S/api/v1/triangle | tr -d '\r' | grep -iE '^(HTTP|www-authenticate)'
echo "--- Netz: api direkt aus dem internen Netz, ohne Basic (erwartet 401), und Ausgang ins Internet (erwartet Fehler) ---"
NET=ase-traefik_backend
$DOCKER run --rm --network $NET alpine:3 sh -c 'wget -S -qO- --post-data="{\"a\":3,\"b\":4,\"c\":5}" --header="Content-Type: application/json" http://api:8888/v1/triangle 2>&1 | head -1; echo "internet:"; wget -T 3 -qO- http://1.1.1.1 2>&1 | head -1' 2>&1
echo "--- Port 8888 auf dem Host (erwartet: kein Listener) ---"
curl -s -o /dev/null -w '%{http_code}\n' --max-time 2 http://127.0.0.1:8888/q/health || echo "keine Verbindung (curl exit $?)"
echo "--- Rate-Limit (30/min, burst 5): 12 schnelle Anfragen nach 12 s Pause ---"
sleep 12
for i in $(seq 1 12); do PACE=0 code -X POST -H "$J" -u "$CRED" -d "$T" $S/api/v1/triangle; echo -n " "; done; echo
