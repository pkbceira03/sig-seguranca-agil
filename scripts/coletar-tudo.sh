#!/usr/bin/env bash
###############################################################################
# coletar-tudo.sh — roda a coleta completa, na ordem certa.
#
# Antes da primeira vez:
#   gh auth login
#   pip install pandas openpyxl
#   export ZENHUB_TOKEN="sua_chave_do_zenhub"
#   export SONAR_TOKEN="seu_token_do_sonarcloud"   # opcional
#
# Uso:
#   ./coletar-tudo.sh
###############################################################################
set -u
cd "$(dirname "$0")"

echo "════ 1/4  GitHub (execuções, artefatos, SARIF, PRs, issues)"
./backup-github.sh

echo "════ 2/4  SonarCloud (M1, M2, NCLoC, vulnerabilidades)"
./backup-sonar.sh

echo "════ 3/4  ZenHub (histórico dos cards, para a M11)"
if [[ -n "${ZENHUB_TOKEN:-}" ]]; then
  ./backup-zenhub.sh
else
  echo "⚠ ZENHUB_TOKEN não definido: etapa do ZenHub ignorada"
fi

echo "════ 4/4  Planilha por release"
python3 processar_metricas.py
