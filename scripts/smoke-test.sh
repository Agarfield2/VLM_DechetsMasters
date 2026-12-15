#!/usr/bin/env bash
# Test de bout en bout sur une pile deja lancee (API PHP + service IA en mode mock + base).
# Usage : scripts/smoke-test.sh [URL_API]   (defaut http://127.0.0.1:8080/api)
# Cree un joueur jetable, parcourt inscription, connexion, catalogue, scan (3 issues), correction,
# collection (doublon, deplacement) puis suppression du compte (RGPD).
set -uo pipefail
API="${1:-http://127.0.0.1:8080/api}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FAIL=0
ok()   { printf '  [ok]   %s\n' "$1"; }
ko()   { printf '  [FAIL] %s\n' "$1"; FAIL=1; }
check() { if [ "$2" = "$3" ]; then ok "$1"; else ko "$1 (attendu '$3', obtenu '$2')"; fi; }
json() { python3 -c "import sys,json
d=json.load(sys.stdin)
for k in sys.argv[1].split('.'):
    d=d.get(k) if isinstance(d,dict) else None
print('' if d is None else d)" "$1"; }

EMAIL="smoke-$(date +%s)-$RANDOM@example.com"
PASS="smoke-password-1"

echo "API : $API"
check "sante de l'API" "$(curl -s "$API/health" | json status)" "ok"
R=$(curl -s -X POST "$API/auth/register" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"username\":\"smoke$RANDOM\",\"password\":\"$PASS\",\"consent\":true}")
check "inscription" "$(echo "$R" | json user.email)" "$EMAIL"
TOKEN=$(curl -s -X POST "$API/auth/login" -H 'Content-Type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"$PASS\"}" | json token)
[ -n "$TOKEN" ] && ok "connexion (jeton recu)" || ko "connexion"
check "route protegee /auth/me" "$(curl -s "$API/auth/me" -H "Authorization: Bearer $TOKEN" | json user.email)" "$EMAIL"
check "catalogue : 30 cartes" "$(curl -s "$API/cards" | json count)" "30"

scan() { curl -s -X POST "$API/scan" -H "Authorization: Bearer $TOKEN" -F consent=true -F "image=@$ROOT/docs/demo/$1;type=image/png"; }
check "scan identifie (megot.png)" "$(scan megot.png | json scan.status)" "identified"
check "scan identifie : bonne carte" "$(scan megot.png | json card.slug)" "megot"
U=$(scan photo-flou.png)
check "scan incertain (photo-flou.png)" "$(echo "$U" | json scan.status)" "uncertain"
UNK=$(scan objet-inconnu.png)
check "scan inconnu (objet-inconnu.png)" "$(echo "$UNK" | json scan.status)" "unknown"
ID=$(echo "$UNK" | json scan.id)
check "correction manuelle" "$(curl -s -X POST "$API/scans/$ID/resolve" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"slug":"pneu"}' | json card.slug)" "pneu"
COLL=$(curl -s "$API/collection" -H "Authorization: Bearer $TOKEN")
check "collection : cartes distinctes (megot, megot, pneu)" "$(echo "$COLL" | json progress.owned)" "2"
check "collection : un doublon (megot x2)" "$(echo "$COLL" | json progress.duplicates)" "1"
check "refus sans consentement" "$(curl -s -X POST "$API/scan" -H "Authorization: Bearer $TOKEN" -F "image=@$ROOT/docs/demo/megot.png;type=image/png" | json fields.consent | head -c 6)" "Accept"
check "refus sans connexion" "$(curl -s -o /dev/null -w '%{http_code}' -X POST "$API/scan" -F consent=true -F "image=@$ROOT/docs/demo/megot.png;type=image/png")" "401"

check "suppression du compte refusee avec un mauvais mot de passe" "$(curl -s -o /dev/null -w '%{http_code}' -X DELETE "$API/auth/me" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"password":"faux-mot-de-passe"}')" "403"
check "suppression du compte (RGPD)" "$(curl -s -X DELETE "$API/auth/me" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "{\"password\":\"$PASS\"}" | json deleted)" "True"
check "le jeton ne marche plus apres suppression" "$(curl -s -o /dev/null -w '%{http_code}' "$API/auth/me" -H "Authorization: Bearer $TOKEN")" "401"

[ "$FAIL" = 0 ] && echo "Tout est OK" || { echo "Des verifications ont echoue"; exit 1; }
