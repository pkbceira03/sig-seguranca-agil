#!/usr/bin/env bash
###############################################################################
# backup-sonar.sh
#
# Salva os dados brutos do SonarCloud (M1, M2, NCLoC e vulnerabilidades com CWE)
# de todos os pull requests analisados. Rode o quanto antes: o SonarCloud pode
# apagar análises de PRs inativos depois de um período.
#
# O que é salvo (em ./backup/sonar/<repositorio>/):
#   prs.json                  PRs analisados (com a data da análise)
#   pr-<n>-measures.json      métricas do código novo do PR
#   pr-<n>-issues.json        vulnerabilidades do PR (com tags de CWE)
#   history-main.json         histórico de métricas da branch principal
#   issues-main.json          vulnerabilidades atuais da branch principal
#
# Pré-requisitos: curl e jq. Opcional: export SONAR_TOKEN=seu_token
# Uso:
#   chmod +x backup-sonar.sh
#   ./backup-sonar.sh
###############################################################################
set -uo pipefail

API="https://sonarcloud.io/api"
OUT="backup/sonar"
DESDE="2026-09-01"

# Confira as chaves no arquivo sonar-project.properties de cada repositório
# (propriedade sonar.projectKey) e ajuste se necessário.
declare -A KEYS=(
  ["2026-2-AnatoQuizUp-Web"]="fga-eps-mds_2026-2-AnatoQuizUp-Web"
  ["2026-2-AnatoQuizUp-BFF"]="fga-eps-mds_2026-2-AnatoQuizUp-BFF"
  ["2026-2-AnatoQuizUp-Usuario-Service"]="fga-eps-mds_2026-2-AnatoQuizUp-Usuario-Service"
  ["2026-2-AnatoQuizUp-Quiz-Service"]="fga-eps-mds_2026-2-AnatoQuizUp-Quiz-Service"
)

METRICAS_PR="new_security_rating,new_coverage,new_vulnerabilities,new_lines,new_lines_to_cover,new_uncovered_lines,security_rating,coverage,vulnerabilities,ncloc"
METRICAS_HIST="security_rating,coverage,vulnerabilities,ncloc"

AUTH=()
[[ -n "${SONAR_TOKEN:-}" ]] && AUTH=(-u "${SONAR_TOKEN}:")

get() { curl -sS --fail ${AUTH[@]+"${AUTH[@]}"} "$1"; }
log() { echo "[$(date +%H:%M:%S)] $*"; }

for REPO in "${!KEYS[@]}"; do
  KEY="${KEYS[$REPO]}"
  DIR="$OUT/$REPO"
  mkdir -p "$DIR"
  log "▶ $REPO ($KEY)"

  if ! get "$API/project_pull_requests/list?project=$KEY" > "$DIR/prs.json"; then
    log "  ⚠ não foi possível listar os PRs (chave errada ou projeto privado sem SONAR_TOKEN?)"
    continue
  fi
  N=$(jq '.pullRequests | length' "$DIR/prs.json")
  log "  $N PRs analisados"

  jq -r '.pullRequests[].key' "$DIR/prs.json" | while read -r PR; do
    get "$API/measures/component?component=$KEY&pullRequest=$PR&metricKeys=$METRICAS_PR" \
      > "$DIR/pr-$PR-measures.json" || log "  ⚠ PR $PR: falha nas métricas"
    get "$API/issues/search?componentKeys=$KEY&pullRequest=$PR&types=VULNERABILITY&ps=500" \
      > "$DIR/pr-$PR-issues.json" || log "  ⚠ PR $PR: falha nas vulnerabilidades"
  done

  get "$API/measures/search_history?component=$KEY&metrics=$METRICAS_HIST&from=$DESDE&ps=1000" \
    > "$DIR/history-main.json" || log "  ⚠ sem histórico da branch principal"
  get "$API/issues/search?componentKeys=$KEY&types=VULNERABILITY&ps=500" \
    > "$DIR/issues-main.json" || true
done

log "✅ Backup do SonarCloud concluído em ./$OUT"
