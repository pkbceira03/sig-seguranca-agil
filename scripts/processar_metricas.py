#!/usr/bin/env python3
"""
processar_metricas.py

Lê os dados brutos salvos por backup-github.sh e backup-sonar.sh e gera uma
planilha Excel com as métricas do protocolo organizadas por release
(R1, R2, R3, RF) e por repositório.

Nenhum dado é baixado aqui: tudo vem da pasta ./backup. Por isso o script pode
ser executado quantas vezes for preciso, mesmo depois que os artefatos expirarem
no GitHub.

Uso:
    pip install pandas openpyxl
    python3 processar_metricas.py              # gera metricas-por-release.xlsx

Arquivos manuais (pasta ./manual):
    manual/ac_sig.csv      colunas: issue,n_ac_sig  (critérios vindos do SIG, M10)
                           -> preenchido pelo pesquisador; obrigatório para a M10
    manual/cenarios.csv    colunas: issue,n_cenarios  (opcional)
                           -> corrige a contagem de cenários de aceitação de uma
                              issue quando a detecção automática errar
    manual/vinculos.csv    colunas: repositorio,pr,issues  (opcional)
                           -> liga um PR a uma issue quando o PR não cita a
                              issue; repositorio = Web, BFF, Usuario-Service ou
                              Quiz-Service; issues separadas por espaço
    manual/cycle_time.csv  colunas: issue,cycle_time_dias  (opcional)
                           -> só se quiser substituir o valor calculado a partir
                              do backup do ZenHub (backup-zenhub.sh)

Regras de agregação (devem constar no protocolo):
  * Métricas de ESTADO (M1, M2, M3, M5, M6, M7): valor da última execução (ou
    análise) de cada repositório dentro da release, agregado entre repositórios.
  * Métricas de FLUXO (M4, M8, M9-M12): eventos ocorridos dentro da release.
  * M2 em duas formas: m2_cobertura (cobertura do código novo do último PR da
    release com código a cobrir) e m2_cobertura_release (todo o código novo da
    release: linhas cobertas / linhas a cobrir somadas em todos os PRs analisados;
    no produto, somadas em todos os repositórios). A segunda é cobertura de linhas.
  * Um PR pertence à release em que ocorreu a sua última execução.
  * Execuções canceladas (concurrency) são desconsideradas.
  * Datas convertidas de UTC para o horário de Brasília antes da atribuição.
  * M3 e M7 usam o npm audit e o Trivy. Uma vulnerabilidade do Trivy é a mesma
    do npm audit quando o pacote já foi reportado pelo npm audit (não é contada
    duas vezes). O total de dependências (denominador da M3) vem do npm audit.
  * SonarCloud: os PRs da R1 sem análise na época (chave do projeto
    desatualizada) usam a análise retroativa de backup/sonar-retroativo
    (coluna fonte = "retroativa" na aba sonar), com a data e a release da última
    execução válida do PR. Análise original sempre tem prioridade.
  * M11 também é calculada pelos commits (complementar): do primeiro commit dos
    PRs ligados à issue até o fechamento da issue (backup-pr-commits.sh).
    Versão combinada (M11_combinado_*): para cada card, usa o Cycle Time do
    ZenHub quando existe e, só quando não existe, o valor pelos commits
    (coluna fonte_cycle_time_combinado na aba issues).
  * M9, M11 e M12 são calculadas em duas versões:
      - pela label "security" registrada pela equipe;
      - pela classificação do pesquisador: o card é de segurança quando tem pelo
        menos um critério de aceitação vindo do SIG (n_ac_sig > 0 no
        manual/ac_sig.csv). As colunas dessa versão terminam em "_pesquisador".
"""
from __future__ import annotations

import csv
import json
import re
import statistics
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

# ----------------------------------------------------------------------------
# Configuração
# ----------------------------------------------------------------------------
BACKUP = Path("backup")
MANUAL = Path("manual")
SAIDA = Path("metricas-por-release.xlsx")
BRT = timezone(timedelta(hours=-3))  # Brasília (sem horário de verão desde 2019)

# Períodos por release (datas inclusivas, horário de Brasília).
# Ajuste o início de R1 se o estudo tiver começado em outra data.
PERIODOS = [
    ("R1", date(2026, 9, 14), date(2026, 9, 28)),
    ("R2", date(2026, 9, 29), date(2026, 10, 26)),
    ("R3", date(2026, 10, 27), date(2026, 11, 13)),
]

REPOS = {
    "2026-2-AnatoQuizUp-Web": "Web",
    "2026-2-AnatoQuizUp-BFF": "BFF",
    "2026-2-AnatoQuizUp-Usuario-Service": "Usuario-Service",
    "2026-2-AnatoQuizUp-Quiz-Service": "Quiz-Service",
}
REPOS_DAST = {"Web", "BFF"}
DOC_REPO = "2026-2-AnatoQuizUp-Doc"
LABEL_SEGURANCA = "security"

# Nomes dos pipelines do quadro do ZenHub usados no Cycle Time (M11):
# início = primeira entrada em um pipeline de INICIO; fim = primeira entrada
# posterior em um pipeline de FIM (ou o fechamento da issue no GitHub).
# Ajuste para os nomes exatos do quadro da equipe (comparação sem maiúsculas).
PIPELINES_INICIO = ["In Progress", "Em Andamento", "Em Progresso", "Doing"]
PIPELINES_FIM = ["Done", "Closed", "Concluído", "Concluido", "Pronto"]

JOBS = {
    "SAST - SonarCloud": "job_sonar",
    "SAST - CodeQL": "job_codeql",
    "SCA - npm audit + Trivy": "job_sca",
    "Secrets - Gitleaks": "job_gitleaks",
    "DAST - OWASP ZAP": "job_zap",
    "Security Gate": "job_gate",
}

# Tabela 6 do protocolo (unificação de severidades) e escala do npm audit
P_ZAP = {0: 2.5, 1: 5.0, 2: 7.5, 3: 10.0}
P_SONAR = {"INFO": 2, "MINOR": 4, "MAJOR": 6, "CRITICAL": 8, "BLOCKER": 10}
P_CODEQL = {"low": 2.5, "medium": 5.0, "high": 7.5, "critical": 10.0}
P_NPM = {"info": 0.0, "low": 2.5, "moderate": 5.0, "high": 7.5, "critical": 10.0}
RATING = {1: "A", 2: "B", 3: "C", 4: "D", 5: "E"}


# ----------------------------------------------------------------------------
# Utilitários
# ----------------------------------------------------------------------------
def ler_json(caminho: Path, padrao=None):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return padrao


def para_brt(iso: str | None) -> datetime | None:
    if not iso:
        return None
    iso = iso.replace("Z", "+00:00")
    # SonarCloud usa +0000 (sem dois-pontos)
    iso = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", iso)
    return datetime.fromisoformat(iso).astimezone(BRT)


def periodo_de(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    d = dt.date()
    for nome, ini, fim in PERIODOS:
        if ini <= d <= fim:
            return nome
    return "fora"


def sem_fuso(dt: datetime | None):
    """Excel não aceita datas com fuso: grava no horário de Brasília."""
    return dt.replace(tzinfo=None) if dt else None


def sev_codeql(score: float) -> str | None:
    if score >= 9.0:
        return "critical"
    if score >= 7.0:
        return "high"
    if score >= 4.0:
        return "medium"
    if score > 0:
        return "low"
    return None


def cwes_de_tags(tags) -> list[str]:
    out = []
    for t in tags or []:
        m = re.search(r"cwe[-/](\d+)", str(t), re.I)
        if m:
            out.append(f"CWE-{int(m.group(1))}")
    return sorted(set(out))


def mediana(valores):
    # ignora vazios (None e NaN); com NaN na lista, a mediana viraria NaN
    valores = [v for v in valores if v is not None and not pd.isna(v)]
    return statistics.median(valores) if valores else None


# ----------------------------------------------------------------------------
# Leitura dos artefatos de cada execução
# ----------------------------------------------------------------------------
def ler_npm_audit(dir_artefatos: Path) -> dict:
    arquivos = list(dir_artefatos.rglob("npm-audit-report.json"))
    if not arquivos:
        return {"m3_status": "sem_artefato"}
    dados = ler_json(arquivos[0], {})
    if not isinstance(dados, dict) or "error" in dados or "metadata" not in dados:
        return {"m3_status": "relatorio_invalido"}
    meta = dados.get("metadata", {})
    vuln_meta = meta.get("vulnerabilities", {})
    total_deps = (meta.get("dependencies") or {}).get("total") or meta.get("totalDependencies") or 0
    pacotes = dados.get("vulnerabilities") or {}
    if isinstance(pacotes, dict) and pacotes:
        d_vuln = len(pacotes)
    else:  # formato antigo (npm 6)
        d_vuln = sum(v for k, v in vuln_meta.items() if k not in ("total", "info"))
    # riscos para a M7: um por advisory (via com 'source'), sem duplicar
    riscos = {}
    for nome, info in (pacotes.items() if isinstance(pacotes, dict) else []):
        for via in info.get("via", []):
            if isinstance(via, dict) and via.get("source") is not None:
                score = (via.get("cvss") or {}).get("score") or 0
                if not score:
                    score = P_NPM.get(str(via.get("severity", "")).lower(), 0)
                riscos[via["source"]] = float(score)
    return {
        "m3_status": "ok",
        "m3_deps_total": total_deps,
        "m3_deps_vulneraveis": d_vuln,
        "m3_razao": (d_vuln / total_deps) if total_deps else None,
        "npm_critical": vuln_meta.get("critical", 0),
        "npm_high": vuln_meta.get("high", 0),
        "npm_moderate": vuln_meta.get("moderate", 0),
        "npm_low": vuln_meta.get("low", 0),
        "_riscos_npm": list(riscos.values()),
        "_pacotes_npm": set(pacotes.keys()) if isinstance(pacotes, dict) else set(),
    }


def ler_zap(dir_artefatos: Path, repo_curto: str, achados: list, contexto: dict) -> dict:
    if repo_curto not in REPOS_DAST:
        return {"m5_status": "nao_se_aplica"}
    arquivos = [p for p in dir_artefatos.rglob("*.json") if "zap" in str(p).lower()]
    contagem = {0: 0, 1: 0, 2: 0, 3: 0}
    lidos = 0
    riscos = []
    for arq in arquivos:
        dados = ler_json(arq, {})
        if not isinstance(dados, dict) or "site" not in dados:
            continue
        lidos += 1
        alvo = arq.parent.name
        for site in dados.get("site") or []:
            for alerta in site.get("alerts") or []:
                rc = int(alerta.get("riskcode", 0))
                contagem[rc] = contagem.get(rc, 0) + 1
                riscos.append(P_ZAP.get(rc, 0))
                cwe = alerta.get("cweid")
                achados.append({
                    **contexto, "ferramenta": "OWASP ZAP", "alvo": alvo,
                    "regra": alerta.get("name") or alerta.get("alert"),
                    "severidade": {0: "Informational", 1: "Low", 2: "Medium", 3: "High"}.get(rc),
                    "cwe": f"CWE-{cwe}" if cwe and str(cwe) not in ("-1", "0") else None,
                })
    if lidos == 0:
        return {"m5_status": "sem_artefato"}
    return {
        "m5_status": "ok", "m5_high": contagem[3], "m5_medium": contagem[2],
        "m5_low": contagem[1], "m5_info": contagem[0], "_riscos_zap": riscos,
    }


def indexar_analises(dir_repo: Path) -> list[dict]:
    """Lista das análises de code scanning que têm SARIF salvo."""
    out = []
    for a in ler_json(dir_repo / "analyses.json", []) or []:
        sarif = dir_repo / "sarif" / f"{a.get('id')}.sarif"
        if not sarif.exists():
            continue
        out.append({
            "ferramenta": ((a.get("tool") or {}).get("name") or "").lower(),
            "commit": a.get("commit_sha"),
            "ref": a.get("ref") or "",
            "data": para_brt(a.get("created_at")),
            "sarif": sarif,
        })
    return out


def achar_analise(analises: list[dict], ferramenta: str, pr, sha, inicio, fim) -> Path | None:
    """Em execuções de pull request, a análise fica associada ao commit de merge
    (refs/pull/<n>/merge), e não ao commit do PR. Por isso a busca é feita pelo
    commit do PR ou, na falta dele, pela ref do PR e pela janela de tempo da execução."""
    candidatas = [a for a in analises if a["ferramenta"] == ferramenta]
    exatas = [a for a in candidatas if a["commit"] == sha]
    if exatas:
        return max(exatas, key=lambda a: a["data"])["sarif"]
    if pr is None or inicio is None:
        return None
    ref = f"refs/pull/{int(pr)}/merge"
    limite = (fim or inicio) + timedelta(minutes=30)
    na_janela = [a for a in candidatas
                 if a["ref"] == ref and a["data"] and inicio <= a["data"] <= limite]
    if not na_janela:
        return None
    return min(na_janela, key=lambda a: a["data"] - inicio)["sarif"]


def ler_sarif(caminho: Path | None):
    if caminho is None:
        return None
    dados = ler_json(caminho)
    if not isinstance(dados, dict):
        return None
    resultados = []
    for run in dados.get("runs") or []:
        regras = {}
        driver = (run.get("tool") or {}).get("driver") or {}
        for r in driver.get("rules") or []:
            regras[r.get("id")] = r
        for ext in (run.get("tool") or {}).get("extensions") or []:
            for r in ext.get("rules") or []:
                regras[r.get("id")] = r
        for res in run.get("results") or []:
            regra = regras.get(res.get("ruleId"), {})
            props = regra.get("properties") or {}
            resultados.append({
                "regra": res.get("ruleId"),
                "security_severity": float(props.get("security-severity") or 0),
                "cwes": cwes_de_tags(props.get("tags")),
                "tags": props.get("tags") or [],
                "mensagem": (res.get("message") or {}).get("text") or "",
            })
    return resultados


RE_PACOTE = re.compile(r"Package:\s*(\S+)")
SEV_TRIVY = {"CRITICAL": 10.0, "HIGH": 7.5, "MEDIUM": 5.0, "LOW": 2.5}


def ler_trivy(resultados):
    """Vulnerabilidades de dependências do SARIF do Trivy (ignora segredos e
    configurações). Retorna {pacote: {id_da_vulnerabilidade: pontuação}}.
    A pontuação é o CVSS (security-severity); na falta dele, a severidade."""
    if resultados is None:
        return None
    pacotes = {}
    for res in resultados:
        tags = [str(t).upper() for t in res["tags"]]
        vid = res["regra"] or ""
        if "VULNERABILITY" not in tags and not re.match(r"^(CVE|GHSA)-", vid, re.I):
            continue
        m = RE_PACOTE.search(res["mensagem"])
        pacote = m.group(1) if m else f"?{vid}"   # '?' = pacote não identificado
        score = res["security_severity"]
        if not score:
            score = next((SEV_TRIVY[t] for t in tags if t in SEV_TRIVY), 0.0)
        pacotes.setdefault(pacote, {})[vid] = score
    return pacotes


# ----------------------------------------------------------------------------
# Execuções (aba runs)
# ----------------------------------------------------------------------------
def coletar_runs():
    linhas, achados, riscos_por_run = [], [], {}
    for repo, curto in REPOS.items():
        dir_repo = BACKUP / "github" / repo
        runs = ler_json(dir_repo / "runs.json", []) or []
        prs = ler_json(dir_repo / "prs.json", []) or []
        pr_por_branch = {p.get("headRefName"): p.get("number") for p in prs}
        analises = indexar_analises(dir_repo)

        for r in runs:
            if r.get("status") != "completed":
                continue
            rid = r["databaseId"]
            dir_run = dir_repo / "runs" / str(rid)
            det = ler_json(dir_run / "run.json", {}) or {}
            pr_num = None
            if det.get("pull_requests"):
                pr_num = det["pull_requests"][0].get("number")
            if pr_num is None:
                pr_num = pr_por_branch.get(r.get("headBranch"))
            criado = para_brt(r.get("createdAt"))
            linha = {
                "repositorio": curto, "run_id": rid, "pr": pr_num,
                "branch": r.get("headBranch"), "titulo": r.get("displayTitle"),
                "commit": r.get("headSha"), "data_brt": sem_fuso(criado),
                "release": periodo_de(criado), "resultado": r.get("conclusion"),
                "url": r.get("url"),
            }
            jobs = (ler_json(dir_run / "jobs.json", {}) or {}).get("jobs") or []
            for j in jobs:
                coluna = JOBS.get(j.get("name"))
                if coluna:
                    linha[coluna] = j.get("conclusion")

            contexto = {"repositorio": curto, "run_id": rid, "pr": pr_num,
                        "release": linha["release"], "data_brt": linha["data_brt"]}
            dir_art = dir_run / "artifacts"
            npm = ler_npm_audit(dir_art)
            zap = ler_zap(dir_art, curto, achados, contexto)
            if r.get("conclusion") == "cancelled":
                npm["m3_status"] = "cancelada"
                zap["m5_status"] = "cancelada" if zap["m5_status"] != "nao_se_aplica" else "nao_se_aplica"

            # SARIF: CodeQL (M6), Gitleaks (M4), Trivy (complementar)
            sha = r.get("headSha")
            fim_run = para_brt(r.get("updatedAt"))
            codeql = ler_sarif(achar_analise(analises, "codeql", pr_num, sha, criado, fim_run))
            gitleaks = ler_sarif(achar_analise(analises, "gitleaks", pr_num, sha, criado, fim_run))
            trivy = ler_sarif(achar_analise(analises, "trivy", pr_num, sha, criado, fim_run))

            riscos_codeql = []
            if codeql is None:
                linha["m6_status"] = "sem_analise"
            else:
                linha["m6_status"] = "ok"
                sev = {"critical": 0, "high": 0, "medium": 0, "low": 0}
                qualidade = 0
                for res in codeql:
                    s = sev_codeql(res["security_severity"])
                    if s is None:
                        qualidade += 1
                        continue
                    sev[s] += 1
                    riscos_codeql.append(P_CODEQL[s])
                    achados.append({**contexto, "ferramenta": "CodeQL", "alvo": None,
                                    "regra": res["regra"], "severidade": s,
                                    "cwe": ", ".join(res["cwes"]) or None})
                linha.update({f"m6_{k}": v for k, v in sev.items()})
                linha["m6_total_seguranca"] = sum(sev.values())
                linha["codeql_qualidade"] = qualidade

            if gitleaks is None:
                linha["m4_status"] = "sem_analise"
            else:
                linha["m4_status"] = "ok"
                linha["m4_segredos"] = len(gitleaks)

            # Trivy: entra na M3 e na M7. Uma vulnerabilidade do Trivy é
            # considerada a mesma do npm audit quando o pacote já foi reportado
            # pelo npm audit; assim ela não é contada duas vezes.
            trivy_pac = ler_trivy(trivy)
            pac_npm = npm.get("_pacotes_npm", set())
            so_trivy = set(trivy_pac or {}) - pac_npm
            if trivy_pac is None:
                linha["trivy_status"] = "sem_analise"
            else:
                linha["trivy_status"] = "ok"
                linha["trivy_vulnerabilidades"] = sum(len(v) for v in trivy_pac.values())
                linha["trivy_pacotes"] = len(trivy_pac)
                linha["trivy_pacote_nao_identificado"] = sum(1 for p in trivy_pac if p.startswith("?"))
            if npm.get("m3_status") == "ok":
                so_npm = npm["m3_deps_vulneraveis"]
                npm["m3_deps_vulneraveis_npm"] = so_npm
                npm["m3_deps_so_trivy"] = len(so_trivy)
                npm["m3_deps_vulneraveis"] = so_npm + len(so_trivy)
                total = npm["m3_deps_total"]
                npm["m3_razao"] = (npm["m3_deps_vulneraveis"] / total) if total else None
                npm["m3_fonte"] = "npm audit + Trivy" if trivy_pac is not None else "só npm audit"
            riscos_trivy = [s for p in so_trivy for s in trivy_pac[p].values()]

            for k, v in {**npm, **zap}.items():
                if not k.startswith("_"):
                    linha[k] = v
            riscos_por_run[(curto, rid)] = {
                "npm": npm.get("_riscos_npm", []),
                "zap": zap.get("_riscos_zap", []),
                "codeql": riscos_codeql,
                "trivy": riscos_trivy,
            }
            linhas.append(linha)
    df = pd.DataFrame(linhas)
    if not df.empty:
        df = df.sort_values(["repositorio", "data_brt"]).reset_index(drop=True)
    return df, pd.DataFrame(achados), riscos_por_run


# ----------------------------------------------------------------------------
# Pull requests (aba prs)
# ----------------------------------------------------------------------------
def numeros_issue(pr: dict) -> tuple[list[int], str]:
    refs = pr.get("closingIssuesReferences") or []
    nums = []
    for ref in refs:
        url = ref.get("url") or ""
        if DOC_REPO.lower() in url.lower() or not url:
            if ref.get("number"):
                nums.append(int(ref["number"]))
    if nums:
        return sorted(set(nums)), "closing_reference"
    m = re.match(r"^[\w.-]+/(\d+)", pr.get("headRefName") or "")
    if m:
        return [int(m.group(1))], "nome_da_branch"
    m = re.search(r"#(\d+)", pr.get("title") or "")
    if m:
        return [int(m.group(1))], "titulo"
    # link para a issue do repositório Doc escrito na descrição do PR
    nums = re.findall(re.escape(DOC_REPO) + r"/issues/(\d+)", pr.get("body") or "", re.I)
    if nums:
        return sorted({int(n) for n in nums}), "descricao"
    return [], "sem_vinculo"


def ler_vinculos_manuais() -> dict:
    """manual/vinculos.csv (opcional): repositorio,pr,issues.
    Vínculo PR -> issue feito pelo pesquisador quando o PR não cita a issue
    (nem na descrição, nem no título, nem no nome da branch). Em "issues",
    vários números separados por espaço. Tem prioridade sobre a detecção
    automática."""
    caminho = MANUAL / "vinculos.csv"
    out = {}
    if caminho.exists():
        with open(caminho, encoding="utf-8") as f:
            for l in csv.DictReader(f):
                try:
                    nums = [int(n) for n in re.findall(r"\d+", l["issues"])]
                    if nums:
                        out[(l["repositorio"].strip(), int(l["pr"]))] = nums
                except (KeyError, ValueError, TypeError):
                    continue
    return out


def coletar_prs(runs: pd.DataFrame, issues_seg: set[int], issues_seg_pesq: set[int]) -> pd.DataFrame:
    linhas = []
    manuais = ler_vinculos_manuais()
    for repo, curto in REPOS.items():
        prs = ler_json(BACKUP / "github" / repo / "prs.json", []) or []
        info_pr = {p["number"]: p for p in prs if "number" in p}
        if runs.empty:
            continue
        sub = runs[(runs["repositorio"] == curto) & runs["pr"].notna()
                   & (runs["resultado"] != "cancelled")]
        for pr_num, grupo in sub.groupby("pr"):
            grupo = grupo.sort_values("data_brt")
            ultima = grupo.iloc[-1]
            p = info_pr.get(int(pr_num), {})
            issues, fonte = numeros_issue(p) if p else ([], "sem_vinculo")
            if (curto, int(pr_num)) in manuais:
                issues, fonte = manuais[(curto, int(pr_num))], "manual"
            linhas.append({
                "repositorio": curto, "pr": int(pr_num),
                "titulo": p.get("title") or ultima["titulo"],
                "estado": p.get("state"),
                "criado_brt": sem_fuso(para_brt(p.get("createdAt"))),
                "integrado_brt": sem_fuso(para_brt(p.get("mergedAt"))),
                "release": ultima["release"],
                "n_execucoes": len(grupo),
                "n_reprovadas": int((grupo["resultado"] == "failure").sum()),
                "ultimo_resultado": ultima["resultado"],
                "aprovado_no_gate": ultima["resultado"] == "success",
                "bloqueado_alguma_vez": bool((grupo["resultado"] == "failure").any()),
                "issues_vinculadas": ", ".join(map(str, issues)) or None,
                "fonte_vinculo": fonte,
                "vinculado_a_issue_security": any(i in issues_seg for i in issues),
                "vinculado_a_issue_security_pesquisador": any(i in issues_seg_pesq for i in issues),
                "integrado_mesmo_reprovado": bool(p.get("mergedAt")) and ultima["resultado"] != "success",
            })
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------
# SonarCloud (aba sonar)
# ----------------------------------------------------------------------------
def valor_medida(m: dict):
    v = m.get("value")
    if v is None and isinstance(m.get("period"), dict):
        v = m["period"].get("value")
    if v is None and m.get("periods"):
        v = m["periods"][0].get("value")
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def ler_codeql_log() -> dict:
    """manual/codeql_log.csv (opcional): repositorio,run_id,achados_high_critical.
    Número de achados High/Critical do log do job do CodeQL (linha
    "Achados CodeQL High/Critical: N"), usado quando a análise salva no GitHub
    não trouxe os resultados."""
    caminho = MANUAL / "codeql_log.csv"
    out = {}
    if caminho.exists():
        with open(caminho, encoding="utf-8") as f:
            for l in csv.DictReader(f):
                try:
                    out[(l["repositorio"].strip(), int(l["run_id"]))] = int(l["achados_high_critical"])
                except (KeyError, ValueError):
                    continue
    return out


CODEQL_LOG: dict = {}


def coletar_sonar(achados: list, runs: pd.DataFrame | None = None) -> tuple[pd.DataFrame, dict]:
    """Análises de PR do SonarCloud.

    Fonte "original": backup/sonar/<repo> (projeto da equipe, análise feita na época).
    Fonte "retroativa": backup/sonar-retroativo/<repo> (análise refeita depois,
    num projeto separado, sobre o commit da última execução do PR; ver
    backup-sonar-retroativo.sh). Como a data dessa análise é posterior, a data e a
    release usadas são as da última execução válida do PR no pipeline. Uma análise
    retroativa só é usada quando o PR não tem análise original."""
    linhas, riscos = [], {}
    ultima_run = {}
    if runs is not None and not runs.empty:
        validas = runs[runs["resultado"] != "cancelled"].sort_values("data_brt")
        for (rep, pr), g in validas.groupby(["repositorio", "pr"]):
            u = g.iloc[-1]
            ultima_run[(rep, int(pr))] = (u["data_brt"], u["release"], u["titulo"])

    for fonte, pasta in (("original", "sonar"), ("retroativa", "sonar-retroativo")):
        for repo, curto in REPOS.items():
            dir_s = BACKUP / pasta / repo
            prs = (ler_json(dir_s / "prs.json", {}) or {}).get("pullRequests") or []
            for p in prs:
                chave = p.get("key")
                pr_num = int(chave) if str(chave).isdigit() else chave
                if fonte == "retroativa" and (curto, pr_num) in riscos:
                    continue   # já tem análise original
                medidas = ((ler_json(dir_s / f"pr-{chave}-measures.json", {}) or {})
                           .get("component") or {}).get("measures") or []
                m = {x["metric"]: valor_medida(x) for x in medidas}
                titulo = p.get("title")
                if fonte == "retroativa":
                    info = ultima_run.get((curto, pr_num))
                    if info is None:
                        continue
                    analise, release, titulo = info
                else:
                    data = para_brt(p.get("analysisDate"))
                    analise, release = sem_fuso(data), periodo_de(data)
                rating = m.get("new_security_rating") or m.get("security_rating")
                linha = {
                    "repositorio": curto, "pr": pr_num,
                    "titulo": titulo, "analise_brt": analise,
                    "release": release, "fonte": fonte,
                    "quality_gate": (p.get("status") or {}).get("qualityGateStatus"),
                    "m1_security_rating": RATING.get(int(round(rating))) if rating else None,
                    "m1_valor": rating,
                    "m2_cobertura_codigo_novo": m.get("new_coverage"),
                    "linhas_a_cobrir_novas": m.get("new_lines_to_cover"),
                    "linhas_descobertas_novas": m.get("new_uncovered_lines"),
                    "ncloc": m.get("ncloc"),
                    "vulnerabilidades_novas": m.get("new_vulnerabilities"),
                }
                iss = (ler_json(dir_s / f"pr-{chave}-issues.json", {}) or {}).get("issues") or []
                r = []
                for i in iss:
                    if i.get("status") in ("CLOSED", "RESOLVED"):
                        continue
                    r.append(P_SONAR.get(i.get("severity"), 0))
                    achados.append({"repositorio": curto, "run_id": None, "pr": linha["pr"],
                                    "release": linha["release"], "data_brt": linha["analise_brt"],
                                    "ferramenta": "SonarCloud", "alvo": None, "regra": i.get("rule"),
                                    "severidade": i.get("severity"),
                                    "cwe": ", ".join(cwes_de_tags(i.get("tags"))) or None})
                riscos[(curto, linha["pr"])] = r
                linhas.append(linha)
    df = pd.DataFrame(linhas)
    if not df.empty:
        df = df.sort_values(["repositorio", "analise_brt"]).reset_index(drop=True)
    return df, riscos


# ----------------------------------------------------------------------------
# Issues / histórias de usuário (aba issues)
# ----------------------------------------------------------------------------
def ler_csv_manual(nome: str, coluna: str) -> dict[int, float]:
    caminho = MANUAL / nome
    if not caminho.exists():
        return {}
    out = {}
    with open(caminho, encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            try:
                out[int(linha["issue"])] = float(linha[coluna])
            except (KeyError, ValueError):
                continue
    return out


def destino_pipeline(dado) -> str | None:
    """Procura, nos dados de um evento do ZenHub, o nome do pipeline de destino."""
    if isinstance(dado, str):
        try:
            dado = json.loads(dado)
        except json.JSONDecodeError:
            return None
    if isinstance(dado, dict):
        for chave, valor in dado.items():
            if re.fullmatch(r"(to_?pipeline(_name)?|destination_?pipeline)", chave, re.I):
                if isinstance(valor, dict):
                    return valor.get("name")
                if isinstance(valor, str):
                    return valor
        for valor in dado.values():
            achado = destino_pipeline(valor) if isinstance(valor, (dict, list)) else None
            if achado:
                return achado
    if isinstance(dado, list):
        for valor in dado:
            achado = destino_pipeline(valor)
            if achado:
                return achado
    return None


def eventos_zenhub(numero: int) -> list[dict]:
    dados = ler_json(BACKUP / "zenhub" / f"issue-{numero}.json", {}) or {}
    nos = ((((dados.get("data") or {}).get("issueByInfo") or {})
            .get("timelineItems") or {}).get("nodes")) or []
    eventos = []
    for n in nos:
        eventos.append({"issue": numero, "tipo": n.get("key"),
                        "data_brt": para_brt(n.get("createdAt")),
                        "pipeline_destino": destino_pipeline(n.get("data")),
                        "dados": json.dumps(n.get("data"), ensure_ascii=False)[:500]})
    return sorted(eventos, key=lambda e: e["data_brt"] or datetime.min.replace(tzinfo=BRT))


def cycle_time_zenhub(eventos: list[dict], fechada: datetime | None) -> float | None:
    inicio_nomes = {p.lower() for p in PIPELINES_INICIO}
    fim_nomes = {p.lower() for p in PIPELINES_FIM}
    inicio = None
    for e in eventos:
        destino = (e["pipeline_destino"] or "").lower()
        if inicio is None and destino in inicio_nomes:
            inicio = e["data_brt"]
        elif inicio is not None and destino in fim_nomes:
            return (e["data_brt"] - inicio).total_seconds() / 86400
    if inicio is not None and fechada is not None and fechada > inicio:
        return (fechada - inicio).total_seconds() / 86400
    return None


EVENTOS_ZENHUB: list[dict] = []

# Linha de cenário: aceita marcações de Markdown antes (#, -, *, >, número) e
# variações como "Cenário 1:", "**Cenário:**", "Cenário - título", "Scenario:".
RE_CENARIO = re.compile(r"^[\s>#*\-+\d.)]*\**\s*(cen[aá]rio|scenario)\b", re.I | re.M)
RE_DADO = re.compile(r"^[\s>#*\-+\d.)]*\**\s*(dado|given)\b", re.I | re.M)


def contar_cenarios(corpo: str) -> int:
    """Conta os cenários de aceitação. Se não houver a palavra "Cenário", conta
    as linhas que começam com "Dado"/"Given" (uma por cenário em Gherkin)."""
    n = len(RE_CENARIO.findall(corpo))
    return n if n else len(RE_DADO.findall(corpo))


def coletar_issues() -> pd.DataFrame:
    issues = ler_json(BACKUP / "github" / DOC_REPO / "issues.json", []) or []
    ac_sig = ler_csv_manual("ac_sig.csv", "n_ac_sig")
    cycle = ler_csv_manual("cycle_time.csv", "cycle_time_dias")
    cenarios_manual = ler_csv_manual("cenarios.csv", "n_cenarios")
    linhas = []
    for i in issues:
        labels = [l.get("name", "") for l in i.get("labels") or []]
        corpo = i.get("body") or ""
        n_cenarios = contar_cenarios(corpo)
        if i.get("number") in cenarios_manual:
            n_cenarios = int(cenarios_manual[i.get("number")])
        fechado = para_brt(i.get("closedAt"))
        eventos = eventos_zenhub(i.get("number"))
        EVENTOS_ZENHUB.extend(eventos)
        ct_zenhub = cycle_time_zenhub(eventos, fechado)
        ct_manual = cycle.get(i.get("number"))
        n_sig = ac_sig.get(i.get("number"))
        linhas.append({
            "issue": i.get("number"), "titulo": i.get("title"), "estado": i.get("state"),
            "labels": ", ".join(labels),
            "security": LABEL_SEGURANCA in [l.lower() for l in labels],
            "criada_brt": sem_fuso(para_brt(i.get("createdAt"))),
            "fechada_brt": sem_fuso(fechado), "release_fechamento": periodo_de(fechado),
            "n_cenarios_aceitacao": n_cenarios,
            "n_ac_sig": n_sig,
            "security_pesquisador": bool(n_sig and n_sig > 0),
            "cycle_time_dias": ct_manual if ct_manual is not None else ct_zenhub,
            "fonte_cycle_time": "manual" if ct_manual is not None else ("zenhub" if ct_zenhub is not None else None),
            "eventos_zenhub": len(eventos),
            "url": i.get("url"),
        })
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------
# Resumos
# ----------------------------------------------------------------------------
def ultima_valida(df: pd.DataFrame, status_col: str):
    if df.empty or status_col not in df:
        return None
    ok = df[df[status_col] == "ok"].sort_values("data_brt")
    return ok.iloc[-1] if not ok.empty else None


def fim_periodo(nome: str) -> date:
    return next(f for n, _, f in PERIODOS if n == nome)


def ncloc_repositorio(curto: str, fim: date, sonar: pd.DataFrame):
    """Tamanho do repositório (NCLoC) até o fim da release, usado como peso da M2.
    Prioridade: histórico da branch principal no SonarCloud; na falta dele, o
    maior NCLoC entre os PRs do repositório analisados até o fim da release."""
    repo = next(r for r, c in REPOS.items() if c == curto)
    hist = ler_json(BACKUP / "sonar" / repo / "history-main.json", {}) or {}
    for medida in hist.get("measures") or []:
        if medida.get("metric") != "ncloc":
            continue
        pontos = [(para_brt(h.get("date")), h.get("value")) for h in medida.get("history") or []
                  if h.get("value") not in (None, "")]
        pontos = [(d, float(v)) for d, v in pontos if d and d.date() <= fim]
        if pontos:
            return max(pontos)[1], "branch principal"
    if sonar.empty:
        return None, None
    s = sonar[(sonar["repositorio"] == curto) & sonar["ncloc"].notna()]
    s = s[s["analise_brt"].dt.date <= fim] if not s.empty else s
    if s.empty:
        return None, None
    return s["ncloc"].max(), "maior NCLoC entre os PRs"


def resumo_por_repositorio(runs, prs, sonar, riscos_run, riscos_sonar):
    linhas = []
    for nome, _, _ in PERIODOS:
        for curto in REPOS.values():
            r = runs[(runs["repositorio"] == curto) & (runs["release"] == nome)] if not runs.empty else runs
            r_validas = r[r["resultado"] != "cancelled"] if not r.empty else r
            p = prs[(prs["repositorio"] == curto) & (prs["release"] == nome)] if not prs.empty else prs
            s = sonar[(sonar["repositorio"] == curto) & (sonar["release"] == nome)] if not sonar.empty else sonar
            linha = {"release": nome, "repositorio": curto,
                     "n_execucoes": len(r_validas),
                     "n_execucoes_canceladas": int((r["resultado"] == "cancelled").sum()) if not r.empty else 0,
                     "n_prs": len(p),
                     "n_prs_aprovados": int(p["aprovado_no_gate"].sum()) if not p.empty else 0,
                     "n_prs_integrados_reprovados": int(p["integrado_mesmo_reprovado"].sum()) if not p.empty else 0}
            linha["m8_taxa_aprovacao"] = (linha["n_prs_aprovados"] / linha["n_prs"]) if linha["n_prs"] else None

            u3 = ultima_valida(r_validas, "m3_status")
            for k in ("m3_deps_vulneraveis", "m3_deps_vulneraveis_npm", "m3_deps_so_trivy",
                      "m3_deps_total", "m3_razao", "m3_fonte"):
                linha[k] = u3.get(k) if u3 is not None else None
            u5 = ultima_valida(r_validas, "m5_status")
            for k in ("m5_high", "m5_medium", "m5_low", "m5_info"):
                linha[k] = u5[k] if u5 is not None else None
            u6 = ultima_valida(r_validas, "m6_status")
            linha["m6_alertas_seguranca"] = u6["m6_total_seguranca"] if u6 is not None else None

            # M4: soma dos segredos da última execução de cada PR (o Gitleaks
            # analisa todos os commits do PR, então a última execução cobre o PR)
            m4 = 0
            tem_m4 = False
            if not r_validas.empty and "m4_status" in r_validas:
                for _, g in r_validas[r_validas["m4_status"] == "ok"].groupby("pr"):
                    m4 += int(g.sort_values("data_brt").iloc[-1]["m4_segredos"])
                    tem_m4 = True
            linha["m4_segredos"] = m4 if tem_m4 else None

            us = s.sort_values("analise_brt").iloc[-1] if not s.empty else None
            linha["m1_security_rating"] = us["m1_security_rating"] if us is not None else None
            linha["m1_valor"] = us["m1_valor"] if us is not None else None
            # M2: último PR da release que tem cobertura calculada (PRs sem linhas
            # novas a cobrir, como mudanças de documentação, não têm valor)
            com_cob = s[s["m2_cobertura_codigo_novo"].notna()].sort_values("analise_brt") if not s.empty else s
            uc = com_cob.iloc[-1] if not com_cob.empty else None
            linha["m2_cobertura"] = uc["m2_cobertura_codigo_novo"] if uc is not None else None
            linha["m2_pr_usado"] = uc["pr"] if uc is not None else None
            # M2 da release: todo o código novo dos PRs da release
            # (linhas cobertas / linhas a cobrir, somando todos os PRs analisados)
            if not s.empty:
                lc = pd.to_numeric(s["linhas_a_cobrir_novas"], errors="coerce").fillna(0)
                ld = pd.to_numeric(s["linhas_descobertas_novas"], errors="coerce").fillna(0)
                tot = lc[lc > 0].sum()
                linha["m2_linhas_a_cobrir_release"] = tot
                linha["m2_linhas_cobertas_release"] = tot - ld[lc > 0].sum()
                linha["m2_prs_com_codigo_novo"] = int((lc > 0).sum())
                linha["m2_cobertura_release"] = 100 * (tot - ld[lc > 0].sum()) / tot if tot > 0 else None
            else:
                linha["m2_linhas_a_cobrir_release"] = linha["m2_linhas_cobertas_release"] = None
                linha["m2_prs_com_codigo_novo"] = linha["m2_cobertura_release"] = None
            linha["ncloc"], linha["fonte_ncloc"] = ncloc_repositorio(curto, fim_periodo(nome), sonar)

            # M7 (preliminar): riscos não resolvidos no estado final da release
            m7 = 0.0
            for u, chave in ((u3, "npm"), (u3, "trivy"), (u5, "zap"), (u6, "codeql")):
                if u is not None:
                    m7 += sum(riscos_run.get((curto, u["run_id"]), {}).get(chave, []))
            if us is not None:
                m7 += sum(riscos_sonar.get((curto, us["pr"]), []))
            linha["m7_pontos_risco_preliminar"] = m7 if any(x is not None for x in (u3, u5, u6, us)) else None
            # CodeQL pelo log do job (manual/codeql_log.csv): quando a análise salva
            # não trouxe os achados, a M7 é dada em dois valores, com todos os
            # achados High/Critical do log contados como high (7,5) ou critical (10).
            n_log = CODEQL_LOG.get((curto, int(u6["run_id"]))) if u6 is not None else None
            linha["m6_codeql_log_high_critical"] = n_log
            if n_log and linha["m7_pontos_risco_preliminar"] is not None:
                linha["m7_com_codeql_high"] = m7 + n_log * P_CODEQL["high"]
                linha["m7_com_codeql_critical"] = m7 + n_log * P_CODEQL["critical"]
            else:
                linha["m7_com_codeql_high"] = linha["m7_com_codeql_critical"] = linha["m7_pontos_risco_preliminar"]
            linhas.append(linha)
    return pd.DataFrame(linhas)


def cycle_time_commits(issues: pd.DataFrame, prs: pd.DataFrame) -> pd.DataFrame:
    """M11 complementar: do primeiro commit dos PRs ligados à issue até o
    fechamento da issue (backup/github/<repo>/pr-commits/<pr>.json, gerado pelo
    backup-pr-commits.sh). Usa a data de autoria do commit, que marca quando o
    código foi escrito, mesmo antes da abertura do PR."""
    issues = issues.copy()
    issues["primeiro_commit_brt"] = None
    issues["cycle_time_commit_dias"] = None
    if issues.empty or prs.empty:
        return issues
    curto_para_repo = {v: k for k, v in REPOS.items()}
    inicio: dict[int, datetime] = {}
    for _, pr in prs.iterrows():
        vinc = re.findall(r"\d+", str(pr.get("issues_vinculadas") or ""))
        repo = curto_para_repo.get(pr["repositorio"])
        if not vinc or repo is None or pd.isna(pr["pr"]):
            continue
        commits = ler_json(BACKUP / "github" / repo / "pr-commits" / f"{int(pr['pr'])}.json", []) or []
        datas = [para_brt(((c.get("commit") or {}).get("author") or {}).get("date")) for c in commits]
        datas = [sem_fuso(d) for d in datas if d is not None]
        if not datas:
            continue
        d0 = min(datas)
        for n in vinc:
            n = int(n)
            if n not in inicio or d0 < inicio[n]:
                inicio[n] = d0
    for idx, row in issues.iterrows():
        d0 = inicio.get(int(row["issue"]))
        fim = row.get("fechada_brt")
        if d0 is None:
            continue
        issues.at[idx, "primeiro_commit_brt"] = d0
        if fim is not None and not pd.isna(fim) and pd.Timestamp(fim) > pd.Timestamp(d0):
            issues.at[idx, "cycle_time_commit_dias"] = (pd.Timestamp(fim) - pd.Timestamp(d0)).total_seconds() / 86400
    issues["cycle_time_commit_dias"] = pd.to_numeric(issues["cycle_time_commit_dias"], errors="coerce")
    # M11 combinada: ZenHub quando existe; senão, pelos commits
    zh = pd.to_numeric(issues["cycle_time_dias"], errors="coerce")
    issues["cycle_time_combinado_dias"] = zh.combine_first(issues["cycle_time_commit_dias"])
    issues["fonte_cycle_time_combinado"] = None
    issues.loc[issues["cycle_time_commit_dias"].notna(), "fonte_cycle_time_combinado"] = "commits"
    issues.loc[zh.notna(), "fonte_cycle_time_combinado"] = "zenhub"
    return issues


def resumo_produto(por_repo: pd.DataFrame, prs: pd.DataFrame, issues: pd.DataFrame):
    linhas = []
    for nome, ini, fim in PERIODOS:
        rr = por_repo[por_repo["release"] == nome]
        linha = {"release": nome, "inicio": ini, "fim": fim,
                 "n_execucoes": int(rr["n_execucoes"].sum()),
                 "n_prs": int(rr["n_prs"].sum()),
                 "n_prs_aprovados": int(rr["n_prs_aprovados"].sum())}

        ratings = rr["m1_valor"].dropna()
        linha["M1_security_rating_pior"] = RATING.get(int(round(ratings.max()))) if not ratings.empty else None

        cob = rr[["m2_cobertura", "ncloc"]].dropna(subset=["m2_cobertura"])
        if cob.empty:
            linha["M2_cobertura"] = None
        elif cob["ncloc"].notna().all() and cob["ncloc"].sum() > 0:
            linha["M2_cobertura"] = (cob["m2_cobertura"] * cob["ncloc"]).sum() / cob["ncloc"].sum()
        else:
            linha["M2_cobertura"] = cob["m2_cobertura"].mean()
            linha["obs_M2"] = "média simples (NCLoC indisponível)"

        lc_tot = rr["m2_linhas_a_cobrir_release"].dropna().sum()
        # protocolo: média dos repositórios ponderada pelo NCLoC
        cr = rr[["m2_cobertura_release", "ncloc"]].dropna()
        linha["M2_cobertura_release"] = ((cr["m2_cobertura_release"] * cr["ncloc"]).sum() / cr["ncloc"].sum()
                                         if not cr.empty and cr["ncloc"].sum() > 0 else None)
        # alternativa: todas as linhas do produto somadas
        linha["M2_cobertura_release_linhas_somadas"] = (100 * rr["m2_linhas_cobertas_release"].dropna().sum() / lc_tot
                                                         if lc_tot > 0 else None)
        linha["M2_linhas_cobertas"] = rr["m2_linhas_cobertas_release"].dropna().sum() if lc_tot > 0 else None
        linha["M2_linhas_a_cobrir"] = lc_tot if lc_tot > 0 else None

        d = rr[["m3_deps_vulneraveis", "m3_deps_total"]].dropna()
        linha["M3_razao_dependencias_vulneraveis"] = (
            d["m3_deps_vulneraveis"].sum() / d["m3_deps_total"].sum()
            if not d.empty and d["m3_deps_total"].sum() else None)
        linha["M4_segredos"] = rr["m4_segredos"].dropna().sum() if rr["m4_segredos"].notna().any() else None
        for k in ("m5_high", "m5_medium", "m5_low", "m5_info"):
            linha["M5_" + k[3:]] = rr[k].dropna().sum() if rr[k].notna().any() else None
        linha["M6_alertas_codeql"] = rr["m6_alertas_seguranca"].dropna().sum() if rr["m6_alertas_seguranca"].notna().any() else None
        linha["M7_pontos_risco_preliminar"] = rr["m7_pontos_risco_preliminar"].dropna().sum() if rr["m7_pontos_risco_preliminar"].notna().any() else None
        for col in ("m7_com_codeql_high", "m7_com_codeql_critical"):
            linha["M7_" + col[3:]] = rr[col].dropna().sum() if rr[col].notna().any() else None
        linha["M8_taxa_aprovacao"] = (linha["n_prs_aprovados"] / linha["n_prs"]) if linha["n_prs"] else None

        it = issues[issues["release_fechamento"] == nome] if not issues.empty else issues
        linha["issues_fechadas"] = len(it)
        # M10 não depende da label: usa todas as issues fechadas na release
        if not it.empty and it["n_ac_sig"].notna().any() and it["n_cenarios_aceitacao"].sum():
            linha["M10_densidade_ac_sig"] = it["n_ac_sig"].fillna(0).sum() / it["n_cenarios_aceitacao"].sum()
        else:
            linha["M10_densidade_ac_sig"] = None

        # M9 e M11 em duas versões: pela label da equipe e pela classificação do pesquisador
        for col_seg, sufixo in (("security", ""), ("security_pesquisador", "_pesquisador")):
            n_seg = int(it[col_seg].sum()) if not it.empty else 0
            linha["issues_fechadas_security" + sufixo] = n_seg
            linha["M9_proporcao_cards_security" + sufixo] = (n_seg / len(it)) if len(it) else None
            m11 = None
            if not it.empty and it["cycle_time_dias"].notna().any():
                a = mediana(it[it[col_seg]]["cycle_time_dias"].tolist())
                b = mediana(it[~it[col_seg]]["cycle_time_dias"].tolist())
                m11 = (a - b) if a is not None and b is not None else None
            linha["M11_diferenca_cycle_time_dias" + sufixo] = m11
            # versão complementar: do primeiro commit até o fechamento da issue
            m11c = None
            if not it.empty and "cycle_time_commit_dias" in it and it["cycle_time_commit_dias"].notna().any():
                a = mediana(it[it[col_seg]]["cycle_time_commit_dias"].tolist())
                b = mediana(it[~it[col_seg]]["cycle_time_commit_dias"].tolist())
                m11c = (a - b) if a is not None and b is not None else None
            linha["M11_commits_diferenca_dias" + sufixo] = m11c
            # versão combinada: ZenHub com prioridade; commits só quando falta o ZenHub
            m11j = None
            if not it.empty and "cycle_time_combinado_dias" in it and it["cycle_time_combinado_dias"].notna().any():
                a = mediana(it[it[col_seg]]["cycle_time_combinado_dias"].tolist())
                b = mediana(it[~it[col_seg]]["cycle_time_combinado_dias"].tolist())
                m11j = (a - b) if a is not None and b is not None else None
            linha["M11_combinado_diferenca_dias" + sufixo] = m11j

        # Avisos: repositórios sem dado na release (o valor do produto fica parcial)
        def faltando(col, repos=None):
            alvo = rr if repos is None else rr[rr["repositorio"].isin(repos)]
            nomes = alvo.loc[alvo[col].isna(), "repositorio"].tolist()
            return ", ".join(nomes) or None
        if linha["n_execucoes"]:
            linha["sem_dado_M1_M2"] = faltando("m1_valor")
            linha["sem_dado_M3"] = faltando("m3_razao")
            linha["sem_dado_M5"] = faltando("m5_high", REPOS_DAST)
            linha["sem_dado_M6"] = faltando("m6_alertas_seguranca")

        pp = prs[prs["release"] == nome] if not prs.empty else prs
        if not pp.empty:
            # M12 em duas versões: pela label da equipe e pela classificação do pesquisador
            for col_vinc, sufixo in (("vinculado_a_issue_security", ""),
                                     ("vinculado_a_issue_security_pesquisador", "_pesquisador")):
                sec = pp[pp[col_vinc]]
                sem = pp[~pp[col_vinc]]
                linha["M12_bloqueio_prs_security" + sufixo] = sec["bloqueado_alguma_vez"].mean() if len(sec) else None
                linha["M12_bloqueio_prs_sem_label" + sufixo] = sem["bloqueado_alguma_vez"].mean() if len(sem) else None
                linha["prs_security" + sufixo] = len(sec)
        linhas.append(linha)
    return pd.DataFrame(linhas)


def tabela_periodos():
    return pd.DataFrame([{"release": n, "inicio": i, "fim": f} for n, i, f in PERIODOS])


def qualidade_dos_dados(runs: pd.DataFrame) -> pd.DataFrame:
    if runs.empty:
        return pd.DataFrame()
    linhas = []
    for col in ("m3_status", "trivy_status", "m4_status", "m5_status", "m6_status"):
        if col not in runs:
            continue
        for (repo, status), g in runs.groupby(["repositorio", col], dropna=False):
            linhas.append({"metrica": col.split("_")[0].upper(), "repositorio": repo,
                           "status": status, "n_execucoes": len(g)})
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------
def main():
    if not BACKUP.exists():
        raise SystemExit("❌ Pasta ./backup não encontrada. Rode backup-github.sh e backup-sonar.sh antes.")

    CODEQL_LOG.update(ler_codeql_log())
    runs, achados_df, riscos_run = coletar_runs()
    achados = achados_df.to_dict("records") if not achados_df.empty else []
    sonar, riscos_sonar = coletar_sonar(achados, runs)
    issues = coletar_issues()
    issues_seg = set(issues.loc[issues["security"], "issue"].tolist()) if not issues.empty else set()
    issues_seg_pesq = (set(issues.loc[issues["security_pesquisador"], "issue"].tolist())
                       if not issues.empty else set())
    prs = coletar_prs(runs, issues_seg, issues_seg_pesq)
    issues = cycle_time_commits(issues, prs)
    por_repo = resumo_por_repositorio(runs, prs, sonar, riscos_run, riscos_sonar)
    produto = resumo_produto(por_repo, prs, issues)
    achados_df = pd.DataFrame(achados)

    abas = {
        "resumo_produto": produto,
        "resumo_repositorio": por_repo,
        "periodos": tabela_periodos(),
        "prs": prs,
        "runs": runs,
        "sonar": sonar,
        "issues": issues,
        "achados_cwe": achados_df,
        "zenhub_eventos": pd.DataFrame([{**e, "data_brt": sem_fuso(e["data_brt"])} for e in EVENTOS_ZENHUB]),
        "qualidade_dados": qualidade_dos_dados(runs),
    }
    with pd.ExcelWriter(SAIDA, engine="openpyxl") as w:
        for nome, df in abas.items():
            (df if not df.empty else pd.DataFrame({"aviso": ["sem dados"]})).to_excel(w, sheet_name=nome, index=False)
            ws = w.sheets[nome]
            ws.freeze_panes = "A2"
            for col in ws.columns:
                largura = max(len(str(c.value)) if c.value is not None else 0 for c in col[:200])
                ws.column_dimensions[col[0].column_letter].width = min(max(10, largura + 2), 60)

    print(f"✅ Planilha gerada: {SAIDA}")
    print(f"   {len(runs)} execuções, {len(prs)} PRs, {len(sonar)} análises do SonarCloud, "
          f"{len(issues)} issues, {len(achados_df)} achados com severidade/CWE")
    if not runs.empty:
        faltando = runs[runs.get("m3_status", pd.Series(dtype=str)).isin(["sem_artefato", "relatorio_invalido"])]
        if len(faltando):
            print(f"   ⚠ {len(faltando)} execuções sem relatório do npm audit (ver aba qualidade_dados)")


if __name__ == "__main__":
    main()