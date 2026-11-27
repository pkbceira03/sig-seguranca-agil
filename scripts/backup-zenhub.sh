#!/usr/bin/env bash
###############################################################################
# backup-zenhub.sh
#
# Salva, para cada história de usuário (issue do repositório Doc), o histórico
# de eventos do ZenHub (timelineItems), que contém as movimentações entre os
# pipelines do quadro. Esse histórico é usado para calcular o Cycle Time (M11).
#
# Pré-requisitos:
#   - Ter rodado antes o ./backup-github.sh (ele gera a lista de issues)
#   - gh, jq e curl
#   - Chave pessoal do ZenHub: Dashboard do ZenHub -> API -> gerar Personal API Key
#       export ZENHUB_TOKEN="sua_chave"
#
# Uso:
#   ./backup-zenhub.sh
#
# Saída: ./backup/zenhub/issue-<numero>.json (resposta bruta da API)
###############################################################################
set -uo pipefail

ORG="fga-eps-mds"
DOC_REPO="2026-2-AnatoQuizUp-Doc"
API="https://api.zenhub.com/public/graphql"
ISSUES="backup/github/$DOC_REPO/issues.json"
OUT="backup/zenhub"

[[ -n "${ZENHUB_TOKEN:-}" ]] || { echo "❌ Defina a chave: export ZENHUB_TOKEN=\"sua_chave\""; exit 1; }
[[ -f "$ISSUES" ]] || { echo "❌ $ISSUES não encontrado. Rode ./backup-github.sh primeiro."; exit 1; }
mkdir -p "$OUT"

log() { echo "[$(date +%H:%M:%S)] $*"; }

# O ZenHub identifica o repositório pelo ID numérico do GitHub
REPO_GH_ID=$(gh api "repos/$ORG/$DOC_REPO" --jq .id) \
  || { echo "❌ não foi possível obter o ID do repositório no GitHub"; exit 1; }
log "Repositório $DOC_REPO (ghId $REPO_GH_ID)"

QUERY='query ($repositoryGhId: Int!, $issueNumber: Int!) {
  issueByInfo(repositoryGhId: $repositoryGhId, issueNumber: $issueNumber) {
    id
    number
    title
    state
    timelineItems(first: 100) {
      nodes { id key data createdAt }
    }
  }
}'

consultar() {
  local numero="$1"
  jq -n --arg q "$QUERY" --argjson repo "$REPO_GH_ID" --argjson n "$numero" \
    '{query: $q, variables: {repositoryGhId: $repo, issueNumber: $n}}' \
  | curl -sS -X POST "$API" \
      -H "Authorization: Bearer $ZENHUB_TOKEN" \
      -H "Content-Type: application/json" \
      --data @-
}

# Teste com a primeira issue: mostra o erro da API, se houver, antes do laço
PRIMEIRA=$(jq -r '.[0].number' "$ISSUES")
TESTE=$(consultar "$PRIMEIRA")
if echo "$TESTE" | jq -e '.errors' >/dev/null 2>&1; then
  echo "❌ A API do ZenHub respondeu com erro:"
  echo "$TESTE" | jq '.errors'
  echo "   Copie essa mensagem e a envie para ajustarmos a consulta."
  exit 1
fi
log "Consulta de teste OK (issue #$PRIMEIRA)"

TOTAL=0
jq -r '.[] | "\(.number) \(.state)"' "$ISSUES" | while read -r NUM ESTADO; do
  F="$OUT/issue-$NUM.json"
  # Sempre baixa de novo: uma issue salva quando ainda estava aberta ficaria
  # com o histórico incompleto (sem as movimentações até o fechamento).
  RESP=$(consultar "$NUM")
  if echo "$RESP" | jq -e '.data.issueByInfo' >/dev/null 2>&1; then
    echo "$RESP" > "$F"
    log "  ✓ #$NUM ($(echo "$RESP" | jq '.data.issueByInfo.timelineItems.nodes | length') eventos)"
  else
    log "  ⚠ #$NUM: $(echo "$RESP" | jq -c '.errors // "sem dados (issue fora do workspace?)"')"
  fi
  sleep 0.7   # respeita o limite de requisições da API
done

# Mostra os tipos de evento encontrados, para conferir os nomes dos pipelines
log "Tipos de evento encontrados:"
cat "$OUT"/issue-*.json 2>/dev/null \
  | jq -r '.data.issueByInfo.timelineItems.nodes[]?.key' | sort | uniq -c | sort -rn | head -15
log "✅ Backup do ZenHub concluído em ./$OUT"