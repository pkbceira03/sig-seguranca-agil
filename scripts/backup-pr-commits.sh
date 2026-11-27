#!/usr/bin/env bash
###############################################################################
# backup-github.sh
#
# Salva os DADOS BRUTOS do estudo de caso que estão no GitHub, sem calcular nada.
# Pode ser executado várias vezes: o que já foi baixado não é baixado de novo.
#
# O que é salvo (em ./backup/github/<repositorio>/):
#   runs.json              lista de execuções do workflow tcc-security-gate
#   runs/<id>/run.json     detalhes da execução (inclui o número do PR)
#   runs/<id>/jobs.json    resultado de cada job (SonarCloud, CodeQL, SCA, ...)
#   runs/<id>/artifacts/   artefatos (npm audit, ZAP)  <- EXPIRAM EM 30 DIAS
#   analyses.json          análises da aba Security (CodeQL, Trivy, Gitleaks)
#   sarif/<id>.sarif       relatório SARIF completo de cada análise
#   alerts-main.json       alertas da branch principal (fotografia de hoje)
#   prs.json               todos os pull requests
# E em ./backup/github/<repositorio-doc>/issues.json: todas as issues (histórias
# de usuário), incluindo o texto com os critérios de aceitação.
#
# Pré-requisitos: gh (autenticado com `gh auth login`) e jq.
# Uso:
#   chmod +x backup-github.sh
#   ./backup-github.sh
###############################################################################
set -uo pipefail

ORG="fga-eps-mds"
REPOS=(
  "2026-2-AnatoQuizUp-Web"
  "2026-2-AnatoQuizUp-BFF"
  "2026-2-AnatoQuizUp-Usuario-Service"
  "2026-2-AnatoQuizUp-Quiz-Service"
)
DOC_REPO="2026-2-AnatoQuizUp-Doc"
WORKFLOW="tcc-security-gate.yml"
OUT="backup/github"

command -v gh >/dev/null || { echo "❌ gh não encontrado"; exit 1; }
command -v jq >/dev/null || { echo "❌ jq não encontrado"; exit 1; }

log() { echo "[$(date +%H:%M:%S)] $*"; }

for REPO in "${REPOS[@]}"; do
  FULL="$ORG/$REPO"
  DIR="$OUT/$REPO"
  mkdir -p "$DIR/runs" "$DIR/sarif"
  log "▶ $REPO"

  # ---------- execuções do workflow ----------
  if ! gh run list -R "$FULL" -w "$WORKFLOW" --limit 1000 \
      --json databaseId,number,attempt,status,conclusion,createdAt,updatedAt,headBranch,headSha,event,displayTitle,url \
      > "$DIR/runs.json.tmp"; then
    log "  ⚠ não foi possível listar as execuções"; rm -f "$DIR/runs.json.tmp"
  else
    mv "$DIR/runs.json.tmp" "$DIR/runs.json"
  fi

  if [[ -f "$DIR/runs.json" ]]; then
    TOTAL=$(jq 'length' "$DIR/runs.json")
    log "  $TOTAL execuções encontradas"
    jq -r '.[] | select(.status == "completed") | .databaseId' "$DIR/runs.json" | while read -r ID; do
      RD="$DIR/runs/$ID"
      [[ -f "$RD/.ok" ]] && continue
      mkdir -p "$RD"
      gh api "repos/$FULL/actions/runs/$ID" > "$RD/run.json" 2>/dev/null \
        || log "  ⚠ run $ID: falha ao obter detalhes"
      gh api --paginate "repos/$FULL/actions/runs/$ID/jobs?per_page=100" 2>/dev/null \
        | jq -s '{jobs: (map(.jobs) | add)}' > "$RD/jobs.json" \
        || log "  ⚠ run $ID: falha ao obter jobs"
      if gh run download "$ID" -R "$FULL" -D "$RD/artifacts" >/dev/null 2>&1; then
        :
      else
        echo "Sem artefatos disponíveis em $(date -Iseconds) (expirados ou não gerados)" > "$RD/sem-artefatos.txt"
      fi
      touch "$RD/.ok"
      log "  ✓ run $ID"
    done
  fi

  # ---------- análises da aba Security (CodeQL, Trivy, Gitleaks) ----------
  if gh api --paginate "repos/$FULL/code-scanning/analyses?per_page=100" 2>/dev/null \
      | jq -s 'add // []' > "$DIR/analyses.json.tmp"; then
    mv "$DIR/analyses.json.tmp" "$DIR/analyses.json"
    N=$(jq 'length' "$DIR/analyses.json")
    log "  $N análises de code scanning"
    jq -r '.[].id' "$DIR/analyses.json" | while read -r AID; do
      F="$DIR/sarif/$AID.sarif"
      [[ -s "$F" ]] && continue
      gh api -H "Accept: application/sarif+json" "repos/$FULL/code-scanning/analyses/$AID" > "$F" 2>/dev/null \
        || { rm -f "$F"; log "  ⚠ análise $AID: falha ao baixar SARIF"; }
    done
  else
    rm -f "$DIR/analyses.json.tmp"
    log "  ⚠ sem acesso às análises de code scanning (verifique sua permissão no repositório)"
  fi

  gh api --paginate "repos/$FULL/code-scanning/alerts?per_page=100&state=open" 2>/dev/null \
    | jq -s 'add // []' > "$DIR/alerts-main.json" || true

  # ---------- pull requests ----------
  if ! gh pr list -R "$FULL" --state all --limit 1000 \
      --json number,title,body,state,createdAt,closedAt,mergedAt,headRefName,baseRefName,url,closingIssuesReferences \
      > "$DIR/prs.json" 2>/dev/null; then
    gh pr list -R "$FULL" --state all --limit 1000 \
      --json number,title,body,state,createdAt,closedAt,mergedAt,headRefName,baseRefName,url \
      > "$DIR/prs.json" || log "  ⚠ falha ao listar PRs"
  fi
  log "  $(jq 'length' "$DIR/prs.json" 2>/dev/null || echo '?') PRs"
done

# ---------- issues (histórias de usuário) do repositório de documentação ----------
mkdir -p "$OUT/$DOC_REPO"
SNAP="$OUT/$DOC_REPO/issues-$(date +%Y-%m-%d).json"
if gh issue list -R "$ORG/$DOC_REPO" --state all --limit 2000 \
    --json number,title,body,labels,state,createdAt,closedAt,url,milestone \
    > "$SNAP"; then
  cp "$SNAP" "$OUT/$DOC_REPO/issues.json"
  log "▶ $DOC_REPO: $(jq 'length' "$SNAP") issues salvas (cópia datada em $SNAP)"
else
  log "⚠ falha ao listar as issues de $DOC_REPO"
fi

log "✅ Backup do GitHub concluído em ./$OUT"