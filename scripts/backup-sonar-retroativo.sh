#!/usr/bin/env bash
###############################################################################
# backup-sonar-retroativo.sh
#
# Salva as análises RETROATIVAS do SonarCloud (feitas nos forks pelo workflow
# sonar-retroativo.yml). Cada PR da R1 foi analisado como uma branch "pr-<n>",
# com a main de onde o PR saiu como referência de código novo.
#
# Os arquivos são gravados no MESMO formato do backup-sonar.sh, para o
# processar_metricas.py ler do mesmo jeito (em ./backup/sonar-retroativo/<repo>/):
#   prs.json                  PRs analisados (branches pr-<n>)
#   pr-<n>-measures.json      métricas do código novo do PR
#   pr-<n>-issues.json        vulnerabilidades no código novo do PR (com tags de CWE)
#
# Pré-requisitos: curl e jq. Os projetos são públicos; o token é opcional:
#   export SONAR_TOKEN=seu_token
# Uso:
#   chmod +x backup-sonar-retroativo.sh
#   ./backup-sonar-retroativo.sh
#   python3 processar_metricas.py
###############################################################################
set -uo pipefail

API="https://sonarcloud.io/api"
OUT="backup/sonar-retroativo"

# Chaves dos projetos na sua organização do SonarCloud (confira em Information).
declare -A KEYS=(
  ["2026-2-AnatoQuizUp-Web"]="pkbceira03_2026-2-AnatoQuizUp-Web"
  ["2026-2-AnatoQuizUp-BFF"]="pkbceira03_2026-2-AnatoQuizUp-BFF"
  ["2026-2-AnatoQuizUp-Usuario-Service"]="pkbceira03_2026-2-AnatoQuizUp-Usuario-Service"
  ["2026-2-AnatoQuizUp-Quiz-Service"]="pkbceira03_2026-2-AnatoQuizUp-Quiz-Service"
)

METRICAS_PR="new_security_rating,new_coverage,new_vulnerabilities,new_lines,new_lines_to_cover,new_uncovered_lines,security_rating,coverage,vulnerabilities,ncloc"

AUTH=()
[[ -n "${SONAR_TOKEN:-}" ]] && AUTH=(-u "${SONAR_TOKEN}:")

get() { curl -sS --fail ${AUTH[@]+"${AUTH[@]}"} "$1"; }
log() { echo "[$(date +%H:%M:%S)] $*"; }

command -v jq >/dev/null || { echo "❌ jq não encontrado"; exit 1; }

for REPO in "${!KEYS[@]}"; do
  KEY="${KEYS[$REPO]}"
  DIR="$OUT/$REPO"
  mkdir -p "$DIR"
  log "▶ $REPO ($KEY)"

  if ! BR=$(get "$API/project_branches/list?project=$KEY"); then
    log "  ⚠ não foi possível listar as branches (chave errada?)"
    continue
  fi

  # mesmo formato do project_pull_requests/list
  echo "$BR" | jq '{pullRequests: [ .branches[]
      | select(.name | test("^pr-[0-9]+$"))
      | {key: (.name | sub("^pr-"; "")), branch: .name, title: null,
         analysisDate: .analysisDate,
         status: {qualityGateStatus: (.status.qualityGateStatus // null)}} ]}' > "$DIR/prs.json"
  N=$(jq '.pullRequests | length' "$DIR/prs.json")
  log "  $N PRs analisados: $(jq -r '[.pullRequests[].key] | join(", ")' "$DIR/prs.json")"

  jq -r '.pullRequests[].key' "$DIR/prs.json" | while read -r PR; do
    get "$API/measures/component?component=$KEY&branch=pr-$PR&metricKeys=$METRICAS_PR" \
      > "$DIR/pr-$PR-measures.json" || log "  ⚠ PR $PR: falha nas métricas"
    get "$API/issues/search?componentKeys=$KEY&branch=pr-$PR&types=VULNERABILITY&inNewCodePeriod=true&ps=500" \
      > "$DIR/pr-$PR-issues.json" || log "  ⚠ PR $PR: falha nas vulnerabilidades"
    log "  ✓ PR $PR: security rating (código novo) = $(jq -r '[.component.measures[]? | select(.metric=="new_security_rating") | (.period.value // .value)] | first // "-"' "$DIR/pr-$PR-measures.json"), cobertura do código novo = $(jq -r '[.component.measures[]? | select(.metric=="new_coverage") | (.period.value // .value)] | first // "-"' "$DIR/pr-$PR-measures.json")"
  done
done

log "✅ Backup retroativo concluído em ./$OUT. Agora rode: python3 processar_metricas.py"