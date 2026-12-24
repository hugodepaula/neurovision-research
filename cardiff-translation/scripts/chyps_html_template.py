"""Interactive HTML report generator for CHYPS-V BR CFA and Price (2025) replication."""
from __future__ import annotations

import csv
import json
from pathlib import Path


def _read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _read_phi_matrix(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        rows = list(csv.reader(f))
    labels = rows[0][1:]
    matrix = [[float(x) if x != "NA" else None for x in r[1:]] for r in rows[1:]]
    return {"labels": labels, "matrix": matrix}


def collect_aggregate_payload(out_dir: Path) -> dict:
    """Collect strictly aggregate JSON/CSV data for the interactive HTML report."""
    prep = json.loads((out_dir / "prep_summary.json").read_text(encoding="utf-8"))
    cfa = json.loads((out_dir / "cfa_summary.json").read_text(encoding="utf-8"))
    trans = json.loads((out_dir / "transdiagnostic_summary.json").read_text(encoding="utf-8"))

    by_scenario = {}
    for sc in ("primary", "adults_only"):
        by_scenario[sc] = {
            "bifactor_loadings": _read_csv(out_dir / f"cfa_bifactor_loadings_{sc}.csv"),
            "f4_loadings": _read_csv(out_dir / f"cfa_4factor_loadings_{sc}.csv"),
            "f4_correlations": _read_csv(out_dir / f"cfa_4factor_correlations_{sc}.csv"),
            "item_diagnostics": _read_csv(out_dir / f"item_diagnostics_{sc}.csv"),
            "zscores": _read_csv(out_dir / f"zscores_{sc}.csv"),
            "phi_hitop": _read_phi_matrix(out_dir / f"comorbidity_phi_hitop_{sc}.csv"),
            "phi_raw": _read_phi_matrix(out_dir / f"comorbidity_phi_raw_{sc}.csv"),
            "reg_powered": _read_csv(out_dir / f"regression_powered_{sc}.csv"),
            "reg_all_obs": _read_csv(out_dir / f"regression_all_obs_{sc}.csv"),
            "reg_with_sex": _read_csv(out_dir / f"regression_with_sex_{sc}.csv"),
        }

    return {
        "prep": prep,
        "cfa": cfa,
        "trans": trans,
        "details": by_scenario,
    }


def render_interactive_html(out_dir: Path) -> str:
    payload = collect_aggregate_payload(out_dir)
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CHYPS-V BR — AFC e Replicação Price et al. (2025)</title>
<style>
:root {{
  --bg: #f4f7f9;
  --surface: #ffffff;
  --surface-alt: #f8fafc;
  --ink: #162a36;
  --muted: #546a76;
  --border: #d8e2e8;
  --accent: #185a8a;
  --accent-soft: #e6f0f7;
  --ok-bg: #e7f6ed;
  --ok-ink: #166534;
  --warn-bg: #fef7e0;
  --warn-ink: #92400e;
  --bad-bg: #fdecec;
  --bad-ink: #991b1b;
  --bri: #f5e6a3;
  --pat: #b6d7a8;
  --str: #f3ced6;
  --ive: #b9cbe3;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ margin: 0; color: var(--ink); background: var(--bg); line-height: 1.6; }}
.layout {{ display: grid; grid-template-columns: 270px minmax(0, 1fr); min-height: 100vh; }}
aside {{
  position: sticky; top: 0; height: 100vh; overflow-y: auto;
  background: #122634; color: #e2ecf2; padding: 1.4rem 1.1rem;
  border-right: 1px solid #0d1c26;
}}
aside .brand {{ font-size: .78rem; letter-spacing: .06em; text-transform: uppercase; color: #8cb4ce; font-weight: 700; }}
aside h2 {{ font-size: 1.12rem; margin: .35rem 0 1rem; line-height: 1.3; color: #ffffff; }}
.nav-links {{ list-style: none; padding: 0; margin: 0 0 1.4rem; }}
.nav-links a {{
  display: block; padding: .45rem .65rem; border-radius: 7px; color: #cfe0eb;
  text-decoration: none; font-size: .9rem; margin-bottom: .15rem;
}}
.nav-links a:hover, .nav-links a.active {{ background: #1e3b4f; color: #ffffff; }}
.side-box {{
  background: #1a3345; border-radius: 9px; padding: .8rem; font-size: .84rem;
  border: 1px solid #284960; margin-bottom: .9rem;
}}
.side-box label {{ display: block; color: #9fc3da; font-weight: 600; margin-bottom: .35rem; font-size: .78rem; text-transform: uppercase; }}
.seg-btns {{ display: grid; grid-template-columns: 1fr 1fr; gap: .35rem; }}
.seg-btns button {{
  border: 1px solid #355d77; background: #132735; color: #d7e6f0; padding: .4rem .5rem;
  border-radius: 6px; cursor: pointer; font-size: .82rem; font-weight: 600;
}}
.seg-btns button.active {{ background: #2b7bb3; border-color: #5ca9dd; color: #ffffff; }}
main {{ padding: 1.8rem 2.2rem 4rem; max-width: 1180px; width: 100%; }}
header.hero {{
  background: linear-gradient(135deg, #16374d 0%, #1f5a8a 100%);
  color: #ffffff; padding: 1.8rem 2rem; border-radius: 14px; margin-bottom: 1.4rem;
}}
header.hero h1 {{ margin: 0 0 .5rem; font-size: 1.85rem; line-height: 1.2; }}
header.hero p {{ margin: 0; color: #dceaf4; max-width: 860px; font-size: .98rem; }}
.privacy-banner {{
  background: #eef6fb; border: 1px solid #c3dced; border-left: 5px solid var(--accent);
  padding: .85rem 1.1rem; border-radius: 8px; margin-bottom: 1.3rem; font-size: .9rem;
}}
.kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: .85rem; margin: 1rem 0 1.4rem; }}
.kpi {{
  background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
  padding: .95rem 1.05rem;
}}
.kpi .label {{ font-size: .78rem; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); font-weight: 700; }}
.kpi .val {{ font-size: 1.55rem; font-weight: 800; color: var(--ink); margin: .15rem 0; }}
.kpi .sub {{ font-size: .82rem; color: var(--muted); }}
section.card {{
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  padding: 1.45rem 1.6rem; margin-bottom: 1.3rem;
}}
section.card h2 {{ margin: 0 0 .7rem; font-size: 1.35rem; color: #123144; border-bottom: 2px solid #edf2f5; padding-bottom: .45rem; }}
section.card h3 {{ margin: 1.3rem 0 .55rem; font-size: 1.06rem; color: #1d4966; }}
.controls {{ display: flex; flex-wrap: wrap; gap: .65rem; align-items: center; margin: .7rem 0 1rem; }}
.controls input, .controls select {{
  padding: .45rem .7rem; border: 1px solid #c3d2db; border-radius: 7px; font-size: .9rem; background: #fff;
}}
.pill-row {{ display: flex; flex-wrap: wrap; gap: .4rem; }}
.pill {{
  border: 1px solid #c5d4dd; background: #f8fbfd; color: var(--ink);
  padding: .34rem .72rem; border-radius: 999px; font-size: .83rem; cursor: pointer; font-weight: 600;
}}
.pill.active {{ background: var(--accent); border-color: var(--accent); color: #ffffff; }}
.table-wrap {{ overflow-x: auto; margin: .7rem 0; }}
table {{ width: 100%; border-collapse: collapse; font-size: .88rem; }}
th, td {{ padding: .52rem .62rem; border-bottom: 1px solid #e5edf1; text-align: left; vertical-align: top; }}
th {{ background: #f3f7fa; font-weight: 700; color: #1d3949; position: sticky; top: 0; white-space: nowrap; }}
th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
tr:hover td {{ background: #f9fcfe; }}
.badge {{ display: inline-block; padding: .12rem .5rem; border-radius: 999px; font-size: .76rem; font-weight: 700; white-space: nowrap; }}
.b-ok {{ background: var(--ok-bg); color: var(--ok-ink); }}
.b-warn {{ background: var(--warn-bg); color: var(--warn-ink); }}
.b-bad {{ background: var(--bad-bg); color: var(--bad-ink); }}
.b-sub {{ border: 1px solid rgba(0,0,0,.15); color: #111; }}
.callout {{
  background: var(--surface-alt); border: 1px solid var(--border); border-left: 4px solid #2b7bb3;
  padding: .85rem 1rem; border-radius: 8px; margin: .9rem 0; font-size: .92rem;
}}
.radar-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(205px, 1fr)); gap: .85rem; margin: 1rem 0; }}
.radar-card {{
  border: 1px solid var(--border); border-radius: 10px; padding: .75rem; background: #fcfdfe; text-align: center;
}}
.radar-card h4 {{ margin: 0 0 .25rem; font-size: .95rem; }}
.radar-card .meta {{ font-size: .78rem; color: var(--muted); margin-bottom: .35rem; }}
.fig-box {{ border: 1px solid var(--border); border-radius: 10px; padding: .8rem; background: #fff; margin: 1rem 0; text-align: center; }}
.fig-box img {{ max-width: 100%; height: auto; cursor: zoom-in; border-radius: 6px; }}
.fig-cap {{ font-size: .84rem; color: var(--muted); margin-top: .45rem; }}
.bar-cell {{ display: flex; align-items: center; gap: .45rem; }}
.bar-track {{ width: 70px; height: 8px; background: #e8eff4; border-radius: 4px; overflow: hidden; flex-shrink: 0; }}
.bar-fill-g {{ height: 100%; background: #1f5a8a; }}
.bar-fill-s {{ height: 100%; background: #2e7d5b; }}
.phi-table td, .phi-table th {{ text-align: center; font-size: .8rem; padding: .42rem .35rem; }}
.lightbox {{
  display: none; position: fixed; inset: 0; background: rgba(10, 20, 28, .88);
  z-index: 999; align-items: center; justify-content: center; padding: 1.5rem; cursor: zoom-out;
}}
.lightbox.open {{ display: flex; }}
.lightbox img {{ max-width: 96vw; max-height: 92vh; background: #fff; border-radius: 8px; padding: .5rem; }}
@media (max-width: 940px) {{
  .layout {{ grid-template-columns: 1fr; }}
  aside {{ position: static; height: auto; }}
  main {{ padding: 1.1rem; }}
}}
</style>
</head>
<body>
<div class="layout">
  <aside>
    <div class="brand">NeuroVision · CHYPS-V BR</div>
    <h2>AFC &amp; Replicação Price (2025)</h2>
    <div class="side-box">
      <label>Recorte amostral</label>
      <div class="seg-btns" id="scenarioSwitch">
        <button data-sc="primary" class="active">Primária (423)</button>
        <button data-sc="adults_only">Adultos (359)</button>
      </div>
    </div>
    <ul class="nav-links" id="navLinks">
      <li><a href="#sec-overview">1. Visão Geral &amp; Amostra</a></li>
      <li><a href="#sec-glossary">2. Guia de Parâmetros &amp; Siglas</a></li>
      <li><a href="#sec-validation">3. Validação Price (Coorte 5)</a></li>
      <li><a href="#sec-cfa">4. AFC &amp; Estrutura Latente</a></li>
      <li><a href="#sec-items">5. Itens &amp; Fidedignidade</a></li>
      <li><a href="#sec-transdiag">6. Subtipos Transdiagnósticos</a></li>
      <li><a href="#sec-regression">7. Regressões (Comorbidade)</a></li>
      <li><a href="#sec-synthesis">8. Síntese &amp; Limitações</a></li>
    </ul>
    <div class="side-box">
      <label>Arquivos relacionados</label>
      <div style="display:flex;flex-direction:column;gap:.35rem;font-size:.82rem;">
        <a href="report.md" style="color:#8fd0fa;text-decoration:none;">Relatório Markdown (report.md)</a>
        <a href="cfa_summary.json" style="color:#8fd0fa;text-decoration:none;">cfa_summary.json</a>
        <a href="transdiagnostic_summary.json" style="color:#8fd0fa;text-decoration:none;">transdiagnostic_summary.json</a>
      </div>
    </div>
  </aside>

  <main>
    <header class="hero">
      <h1>Análise Fatorial Confirmatória (CHYPS-V BR) e Replicação de Price et al. (2025)</h1>
      <p>Painel interativo dos resultados psicométricos (estrutura bifactor e fidedignidade) e da replicação transdiagnóstica em neurodivergência, neurologia e saúde mental na coleta brasileira NeuroVision.</p>
    </header>

    <div class="privacy-banner">
      <strong>Conformidade de privacidade (LGPD):</strong> Esta página contém exclusivamente estatísticas agregadas e parâmetros de modelos. Dados brutos de respondentes e tabelas individuais permanecem fora do repositório Git.
    </div>

    <div class="kpi-grid" id="kpiGrid"></div>

    <section class="card" id="sec-overview">
      <h2>1. Visão Geral e Funil da Amostra</h2>
      <p>A preparação seguiu critérios determinísticos pré-especificados: checagem de compreensão física do desconforto (<code>TR1</code>), preenchimento completo de <code>Q1</code>–<code>Q20</code>, data de nascimento válida na data da submissão e remoção de duplicatas mantendo o envio mais recente.</p>
      <div class="table-wrap" id="funnelTable"></div>
      <div class="callout" id="demoSummary"></div>
    </section>

    <section class="card" id="sec-glossary">
      <h2>2. Guia de Leitura: Parâmetros, Índices e Siglas</h2>
      <p>Use a busca ou os filtros abaixo para consultar rapidamente o significado e os pontos de corte de qualquer sigla utilizada neste estudo.</p>
      <div class="controls">
        <input type="search" id="glossarySearch" placeholder="Buscar termo (ex.: ECV, WLSMV, HC3, Heywood, HiTOP)..." style="min-width:290px;">
        <div class="pill-row" id="glossaryTabs">
          <button class="pill active" data-cat="all">Todos</button>
          <button class="pill" data-cat="inst">Instrumento &amp; Grupos</button>
          <button class="pill" data-cat="cfa">AFC &amp; Fidedignidade</button>
          <button class="pill" data-cat="trans">Transdiagnóstico &amp; Regressão</button>
        </div>
      </div>
      <div class="table-wrap" id="glossaryTable"></div>
    </section>

    <section class="card" id="sec-validation">
      <h2>3. Validação do Pipeline na Coorte 5 de Price (2025a)</h2>
      <p>Antes de rodar a AFC nos dados brasileiros, validamos o código em <code>lavaan</code> (<code>WLSMV</code>, itens ordinais, <code>orthogonal = TRUE</code>) sobre o banco público original de Price (Coorte 5, <em>n</em> = 1817) e em 30 reamostragens de <em>n</em> = 423.</p>
      <div class="table-wrap" id="valTable"></div>
    </section>

    <section class="card" id="sec-cfa">
      <h2>4. Análise Fatorial Confirmatória (CHYPS-V BR)</h2>
      <div id="adequacyBanner" class="callout"></div>
      <h3>Arquitetura do Modelo Principal: Bifactor Ortogonal (df = 150)</h3>
      <div class="fig-box" style="overflow-x:auto;">
        <svg viewBox="0 0 860 320" width="840" height="310" style="max-width:100%;height:auto;margin:auto;" aria-label="Diagrama estrutural do modelo Bifactor Ortogonal">
          <defs>
            <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#355d77"/>
            </marker>
          </defs>
          <ellipse cx="430" cy="48" rx="150" ry="30" fill="#eef3f7" stroke="#355d77" stroke-width="2"/>
          <text x="430" y="44" text-anchor="middle" font-size="13" font-weight="700" fill="#122634">Fator Geral (g)</text>
          <text x="430" y="61" text-anchor="middle" font-size="11" fill="#546a76">Hipersensibilidade Visual (20 cargas)</text>

          <line x1="350" y1="74" x2="120" y2="148" stroke="#355d77" stroke-width="1.6" marker-end="url(#arr)"/>
          <line x1="400" y1="78" x2="325" y2="148" stroke="#355d77" stroke-width="1.6" marker-end="url(#arr)"/>
          <line x1="460" y1="78" x2="535" y2="148" stroke="#355d77" stroke-width="1.6" marker-end="url(#arr)"/>
          <line x1="510" y1="74" x2="740" y2="148" stroke="#355d77" stroke-width="1.6" marker-end="url(#arr)"/>

          <rect x="25" y="152" width="190" height="58" rx="8" fill="#f5e6a3" stroke="#9e8211" stroke-width="1.5"/>
          <text x="120" y="175" text-anchor="middle" font-size="13" font-weight="700" fill="#111">Brilho (Brightness)</text>
          <text x="120" y="195" text-anchor="middle" font-size="11" fill="#333">Q3, Q7, Q9, Q14, Q19</text>

          <rect x="230" y="152" width="190" height="58" rx="8" fill="#b6d7a8" stroke="#2e7d32" stroke-width="1.5"/>
          <text x="325" y="175" text-anchor="middle" font-size="13" font-weight="700" fill="#111">Padrão (Pattern)</text>
          <text x="325" y="195" text-anchor="middle" font-size="11" fill="#333">Q1, Q5, Q12, Q15, Q20</text>

          <rect x="440" y="152" width="190" height="58" rx="8" fill="#f3ced6" stroke="#ad1457" stroke-width="1.5"/>
          <text x="535" y="175" text-anchor="middle" font-size="13" font-weight="700" fill="#111">Estroboscópico</text>
          <text x="535" y="195" text-anchor="middle" font-size="11" fill="#333">Q2, Q6, Q10, Q16, Q18</text>

          <rect x="645" y="152" width="190" height="58" rx="8" fill="#b9cbe3" stroke="#1565c0" stroke-width="1.5"/>
          <text x="740" y="175" text-anchor="middle" font-size="13" font-weight="700" fill="#111">IVE</text>
          <text x="740" y="195" text-anchor="middle" font-size="11" fill="#333">Q4, Q8, Q11, Q13, Q17</text>

          <ellipse cx="120" cy="268" rx="74" ry="22" fill="#fff9db" stroke="#9e8211" stroke-width="1.5"/>
          <text x="120" y="272" text-anchor="middle" font-size="11.5" font-weight="600" fill="#111">Específico Brilho</text>
          <line x1="120" y1="246" x2="120" y2="213" stroke="#9e8211" stroke-width="1.6" marker-end="url(#arr)"/>

          <ellipse cx="325" cy="268" rx="74" ry="22" fill="#e8f5e9" stroke="#2e7d32" stroke-width="1.5"/>
          <text x="325" y="272" text-anchor="middle" font-size="11.5" font-weight="600" fill="#111">Específico Padrão</text>
          <line x1="325" y1="246" x2="325" y2="213" stroke="#2e7d32" stroke-width="1.6" marker-end="url(#arr)"/>

          <ellipse cx="535" cy="268" rx="76" ry="22" fill="#fce4ec" stroke="#ad1457" stroke-width="1.5"/>
          <text x="535" y="272" text-anchor="middle" font-size="11.5" font-weight="600" fill="#111">Específico Estrobo.</text>
          <line x1="535" y1="246" x2="535" y2="213" stroke="#ad1457" stroke-width="1.6" marker-end="url(#arr)"/>

          <ellipse cx="740" cy="268" rx="70" ry="22" fill="#e3f2fd" stroke="#1565c0" stroke-width="1.5"/>
          <text x="740" y="272" text-anchor="middle" font-size="11.5" font-weight="600" fill="#111">Específico IVE</text>
          <line x1="740" y1="246" x2="740" y2="213" stroke="#1565c0" stroke-width="1.6" marker-end="url(#arr)"/>

          <text x="430" y="310" text-anchor="middle" font-size="11.5" fill="#546a76">Fatores ortogonais (covariâncias = 0): 190 correlações entre itens − 40 cargas livres = 150 df</text>
        </svg>
      </div>

      <h3>Comparação de Modelos e Cenários de Sensibilidade</h3>
      <div class="controls">
        <label><input type="checkbox" id="showAllScenarios"> Mostrar todos os 5 cenários de sensibilidade (incl. duplicatas, sem idênticos-20 e sem filtro TR1)</label>
      </div>
      <div class="table-wrap" id="cfaModelsTable"></div>
      <div class="callout" id="bifactorMetricsBox"></div>
      <div class="fig-box">
        <img src="figures/fig01_cfa_loadings_comparison.png" alt="Comparação de cargas fatoriais" class="zoomable">
        <div class="fig-cap">Figura 1 — Cargas padronizadas do modelo Bifactor (CHYPS-V BR vs. Tabela S9 de Price et al., 2025a). Clique para ampliar.</div>
      </div>
    </section>

    <section class="card" id="sec-items">
      <h2>5. Diagnóstico dos 20 Itens e Fidedignidade</h2>
      <div class="controls">
        <div class="pill-row" id="subscaleFilter">
          <button class="pill active" data-sub="all">Todas as subescalas</button>
          <button class="pill" data-sub="Brightness">Brilho</button>
          <button class="pill" data-sub="Pattern">Padrão</button>
          <button class="pill" data-sub="Strobing">Estroboscópico</button>
          <button class="pill" data-sub="IVE">IVE</button>
        </div>
        <input type="search" id="itemSearch" placeholder="Filtrar item (ex.: Q8, Q11)...">
      </div>
      <div class="table-wrap" id="itemsTable"></div>
      <h3>Fidedignidade e Descritivas das Escalas</h3>
      <div class="table-wrap" id="reliabilityTable"></div>
      <div class="callout" id="f4CorrBox"></div>
    </section>

    <section class="card" id="sec-transdiag">
      <h2>6. Replicação Transdiagnóstica (Price et al., 2025b)</h2>
      <p>Padronização dos escores em relação ao grupo controle sem diagnósticos (<code>Nenhum</code> exclusivo). Valores positivos de <em>z</em> indicam quantos desvios-padrão o grupo se situa acima dos controles.</p>
      <div class="controls">
        <label><input type="checkbox" id="showExploratoryGroups" checked> Incluir grupos exploratórios (<em>n</em> &lt; 23)</label>
      </div>
      <div class="radar-grid" id="interactiveRadars"></div>
      <div class="table-wrap" id="zscoresTable"></div>

      <h3>Comorbidade entre Condições (Coeficiente φ)</h3>
      <div class="controls">
        <div class="pill-row" id="phiMode">
          <button class="pill active" data-phi="phi_hitop">Agrupado HiTOP</button>
          <button class="pill" data-phi="phi_raw">Diagnósticos originais (pré-HiTOP)</button>
        </div>
      </div>
      <div class="table-wrap" id="phiMatrixTable"></div>
      <div class="fig-box">
        <img src="figures/fig02_zscores_radar.png" alt="Radar de escores z" class="zoomable">
        <div class="fig-cap">Figura 2 — Escores <em>z</em> por subescala na amostra primária (formato Price Fig. 1). Clique para ampliar.</div>
      </div>
    </section>

    <section class="card" id="sec-regression">
      <h2>7. Regressões Múltiplas (Controlando Comorbidade e Idade)</h2>
      <div class="controls">
        <label>Especificação:
          <select id="regModelSelect">
            <option value="reg_powered">5 grupos com poder (n ≥ 23) + Idade (modelo principal)</option>
            <option value="reg_all_obs">Todos os grupos observados (n ≥ 3) + Idade</option>
            <option value="reg_with_sex">5 grupos com poder + Idade + Sexo biológico</option>
          </select>
        </label>
        <div class="pill-row" id="seMode">
          <button class="pill active" data-se="ols">EP Clássico (OLS)</button>
          <button class="pill" data-se="hc3">EP Robusto (HC3)</button>
        </div>
      </div>
      <div class="table-wrap" id="regFitTable"></div>
      <div class="table-wrap" id="regCoefTable"></div>
      <div class="fig-box">
        <img src="figures/fig04_regression_coefficients.png" alt="Coeficientes de regressão" class="zoomable">
        <div class="fig-cap">Figura 4 — Coeficientes <em>B</em> (± IC 95% OLS e HC3) comparados à Tabela 1 de Price et al. (2025b). Clique para ampliar.</div>
      </div>
    </section>

    <section class="card" id="sec-synthesis">
      <h2>8. Síntese Comparativa e Limitações</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Aspecto</th><th>Price et al. (2025a / 2025b)</th><th>Replicação CHYPS-V BR</th><th>Concordância</th></tr></thead>
          <tbody>
            <tr><td>Convergência AFC bifactor (df = 150)</td><td>Solução própria (n = 909 / 1817)</td><td>Solução própria em N = 423 e N = 359</td><td><span class="badge b-ok">Sim</span></td></tr>
            <tr><td>Ajuste AFC bifactor</td><td>CFI robust 0,95; RMSEA 0,09; SRMR 0,03</td><td>Scaled CFI 0,977, RMSEA 0,054; Robust CFI 0,904, RMSEA 0,098, SRMR 0,051</td><td><span class="badge b-warn">Parcial</span></td></tr>
            <tr><td>Dominância do fator geral (g)</td><td>ECV 0,64–0,71; 4 específicos sólidos</td><td>ECV 0,80, ω_h = 0,92; Brilho e Padrão sólidos; Estrobo/IVE colapsam em g</td><td><span class="badge b-warn">Parcial</span></td></tr>
            <tr><td>Consistência interna (α / ω)</td><td>Total 0,94; subescalas 0,84–0,90</td><td>Total 0,925 / 0,966; subescalas ω = 0,845–0,914 (IVE α = 0,744)</td><td><span class="badge b-ok">Sim</span></td></tr>
            <tr><td>Elevação transdiagnóstica (escores z)</td><td>Todos os 4 fatores elevados em todos os grupos</td><td>Todos os 4 fatores elevados nos 5 grupos (p Holm ≤ 0,002)</td><td><span class="badge b-ok">Sim (replicado)</span></td></tr>
            <tr><td>Regressões múltiplas (Tabela 1)</td><td>R² = 0,15–0,19; TEA e Migrânea em todos; TDAH só IVE</td><td>R² = 0,14–0,19; Fear, Migrânea e TEA fortes; TDAH em IVE/Brilho; Distress em IVE</td><td><span class="badge b-ok">Substancial</span></td></tr>
          </tbody>
        </table>
      </div>
      <ul>
        <li><strong>Grupos com baixo N:</strong> Dislexia (5), Fibromialgia (5), Patologia Alimentar (6), Sinestesia (3), PPPD (1) e Dispraxia (0) ainda não atingem poder (n ≥ 23) para inferência na regressão.</li>
        <li><strong>Faixa etária:</strong> A coleta brasileira é mais jovem (mediana 24,4 anos vs. média 58,1 em Price) e inclui 64 menores; o recorte apenas adultos (N = 359) reproduz os mesmos achados.</li>
        <li><strong>Assimetria e heterocedasticidade:</strong> O efeito-chão nas subescalas motiva o uso paralelo dos erros-padrão robustos <code>HC3</code>, nos quais os achados principais permanecem estáveis.</li>
      </ul>
    </section>
  </main>
</div>

<div class="lightbox" id="lightbox"><img id="lightboxImg" alt="Visualização ampliada"></div>

<script type="application/json" id="report-data">{payload_json}</script>
<script>
const DATA = JSON.parse(document.getElementById("report-data").textContent);

const SUB_PT = {{ Brightness: "Brilho", Pattern: "Padrão", Strobing: "Estroboscópico", IVE: "IVE", CHYPS_Total: "Total", Total: "Total" }};
const SUB_COL = {{ Brightness: "#f5e6a3", Pattern: "#b6d7a8", Strobing: "#f3ced6", IVE: "#b9cbe3" }};
const GRP_PT = {{
  Distress: "Distress (HiTOP)", ADHD: "TDAH (ADHD)", Fear: "Fear (HiTOP)",
  Migraine: "Migrânea", Autism: "TEA (Autism)", Eating_Pathology: "Pat. Alimentar*",
  Dyslexia: "Dislexia*", Fibromyalgia: "Fibromialgia*", Synaesthesia: "Sinestesia*", PPPD: "PPPD*"
}};
const GLOSSARY = [
  {{ cat: "inst", term: "CHYPS-V BR", desc: "Cardiff Hypersensitivity Scale – Visual em português brasileiro (20 itens, escala 0–3, total 0–60). Mede desconforto físico visual (dor, cansaço ou tensão ocular/cefaleia)." }},
  {{ cat: "inst", term: "Subescalas (4 fatores)", desc: "Brilho (Q3, Q7, Q9, Q14, Q19), Padrão (Q1, Q5, Q12, Q15, Q20), Estroboscópico (Q2, Q6, Q10, Q16, Q18) e IVE — Ambientes Visualmente Intensos (Q4, Q8, Q11, Q13, Q17)." }},
  {{ cat: "inst", term: "TR1", desc: "Pergunta inicial de checagem de compreensão. Exclui quem marca distratores emocionais em vez de desconforto físico nos olhos/cabeça." }},
  {{ cat: "inst", term: "HiTOP", desc: "Hierarchical Taxonomy of Psychopathology: agrupa Distress (Depressão, TAG, TEPT), Fear (Ansiedade Social, Pânico, TOC, Agorafobia) e Patologia Alimentar para reduzir colinearidade." }},
  {{ cat: "cfa", term: "KMO e Bartlett", desc: "Adequação fatorial prévia: KMO ≥ 0,90 é excelente; Bartlett p < 0,05 confirma que há correlações suficientes entre os itens." }},
  {{ cat: "cfa", term: "Policórica / WLSMV", desc: "Correlações policóricas e estimador WLSMV são próprios para itens ordinais (0–3) no lavaan (equivalente ao DWLS robusto de Price)." }},
  {{ cat: "cfa", term: "Bifactor ortogonal (df = 150)", desc: "Modelo com 1 fator geral (g) em todos os 20 itens e 4 fatores específicos não correlacionados (190 correlações − 40 cargas = 150 graus de liberdade)." }},
  {{ cat: "cfa", term: "Solução própria vs. Heywood", desc: "Solução própria = convergiu sem avisos e sem variâncias residuais negativas ou cargas > 1 (casos de Heywood)." }},
  {{ cat: "cfa", term: "Scaled vs. Robust", desc: "Índices scaled aplicam correção tradicional de qui-quadrado; índices robust aplicam correção amostral mais rigorosa (a métrica reportada por Price)." }},
  {{ cat: "cfa", term: "CFI, TLI, RMSEA, SRMR, SRMR/R²", desc: "Referências: CFI/TLI > 0,95 ótimo (> 0,90 aceitável); RMSEA < 0,06 bom (< 0,08 aceitável; Price obteve 0,09); SRMR < 0,08; SRMR/R̄² < 0,05." }},
  {{ cat: "cfa", term: "ECV, PUC, ω_h", desc: "ECV > 0,70 e ω_h > 0,80 indicam forte predominância do fator geral g sobre os fatores específicos." }},
  {{ cat: "cfa", term: "α de Cronbach, α ordinal e ω", desc: "Consistência interna: ≥ 0,70 razoável, ≥ 0,80 boa, ≥ 0,90 excelente. ω (ômega) e α ordinal são menos enviesados em escalas ordinais assimétricas." }},
  {{ cat: "trans", term: "Escore z e d de Cohen", desc: "z = (média grupo − média controle) / DP controle. d de Cohen mede magnitude padronizada (0,2 pequeno; 0,5 médio; 0,8 grande)." }},
  {{ cat: "trans", term: "Teste de Welch e Holm", desc: "Welch compara médias sem assumir variâncias iguais; correção de Holm ajusta p-valores contra falsos positivos em testes múltiplos." }},
  {{ cat: "trans", term: "Coeficiente φ (phi)", desc: "Correlação entre variáveis binárias (0/1), medindo o grau de comorbidade entre condições." }},
  {{ cat: "trans", term: "Regressão, B, HC3 e VIF", desc: "B = efeito único de cada diagnóstico controlando comorbidades e idade. HC3 corrige erros-padrão sob heterocedasticidade (Breusch-Pagan). VIF < 5 garante baixa colinearidade." }}
];

let state = {{
  scenario: "primary",
  subscaleFilter: "all",
  itemQuery: "",
  showAllScenarios: false,
  showExploratory: true,
  phiMode: "phi_hitop",
  regModel: "reg_powered",
  seMode: "ols",
  glossaryCat: "all",
  glossaryQuery: ""
}};

const fmt = (v, d = 3) => {{
  if (v === null || v === undefined || v === "" || v === "NA" || Number.isNaN(Number(v))) return "NA";
  return Number(v).toFixed(d).replace(".", ",");
}};
const fmtP = (p) => {{
  if (p === null || p === undefined || p === "" || p === "NA" || Number.isNaN(Number(p))) return "NA";
  const x = Number(p);
  return x < 0.001 ? "< 0,001" : x.toFixed(3).replace(".", ",");
}};

function renderKPIs() {{
  const sc = state.scenario;
  const prepSc = DATA.prep.scenarios[sc];
  const cfaSc = DATA.cfa.scenarios[sc];
  const trSc = DATA.trans[sc];
  const bi = cfaSc.bifactor.fit_measures;
  const rel = cfaSc.reliability_and_scales.Total;
  const r2Vals = Object.values(trSc.regression_powered_stats).map(x => x.r2);
  const r2Min = Math.min(...r2Vals), r2Max = Math.max(...r2Vals);
  document.getElementById("kpiGrid").innerHTML = `
    <div class="kpi"><div class="label">Amostra Analisada</div><div class="val">N = ${{prepSc.n}}</div><div class="sub">${{ (prepSc.n/20).toFixed(1).replace(".",",") }} respondentes/item · ${{trSc.n_controls_nenhum_only}} controles</div></div>
    <div class="kpi"><div class="label">AFC Bifactor (df = ${{bi.df}})</div><div class="val">${{cfaSc.bifactor.proper_solution ? "Convergiu" : "Instável"}}</div><div class="sub">CFI rob. ${{fmt(bi["cfi.robust"])}} · scaled ${{fmt(bi["cfi.scaled"])}} · SRMR ${{fmt(bi.srmr)}}</div></div>
    <div class="kpi"><div class="label">Fidedignidade Total</div><div class="val">α = ${{fmt(rel.cronbach_alpha)}}</div><div class="sub">α ord. ${{fmt(rel.ordinal_alpha)}} · ω = ${{fmt(rel.mcdonald_omega_cfa)}}</div></div>
    <div class="kpi"><div class="label">Regressões (R²)</div><div class="val">${{fmt(r2Min,2)}}–${{fmt(r2Max,2)}}</div><div class="sub">N = ${{trSc.n_diag_complete}} com status diagnóstico completo</div></div>
  `;
}}

function renderOverview() {{
  const f = DATA.prep.funnel_primary;
  const prepSc = DATA.prep.scenarios[state.scenario];
  const trSc = DATA.trans[state.scenario];
  document.getElementById("funnelTable").innerHTML = `
    <table>
      <thead><tr><th>Etapa do funil (amostra total)</th><th class="num">Removidos</th><th class="num">N restante</th></tr></thead>
      <tbody>
        <tr><td>Submissões brutas no export</td><td class="num">0</td><td class="num">${{f.raw_submissions}}</td></tr>
        <tr><td>Exclusão por erro na checagem de compreensão (<code>TR1</code>)</td><td class="num">${{f.removed_tr1}}</td><td class="num">${{f.after_tr1}}</td></tr>
        <tr><td>Respostas completas nos 20 itens e data de nascimento válida</td><td class="num">${{f.removed_q_incomplete + f.removed_invalid_dob}}</td><td class="num">${{f.after_valid_dob}}</td></tr>
        <tr><td>Remoção de duplicatas (mantida a submissão mais recente)</td><td class="num">${{f.removed_duplicates}}</td><td class="num"><strong>${{f.after_dedup_keep_latest}}</strong></td></tr>
      </tbody>
    </table>`;
  document.getElementById("demoSummary").innerHTML = `
    <strong>Recorte selecionado (${{state.scenario === "primary" ? "Primária" : "Adultos ≥ 18"}}):</strong>
    N = <strong>${{prepSc.n}}</strong> · Idade média = <strong>${{fmt(prepSc.age_mean,2)}}</strong> anos (DP = ${{fmt(prepSc.age_sd,2)}}, mediana = ${{fmt(prepSc.age_median,2)}}, faixa ${{fmt(prepSc.age_min,1)}}–${{fmt(prepSc.age_max,1)}}) ·
    Sexo feminino = ${{prepSc.sex["Feminino"] || 0}} (${{ (100*(prepSc.sex["Feminino"]||0)/prepSc.n).toFixed(1).replace(".",",") }}%) ·
    Controles exclusivos = <strong>${{trSc.n_controls_nenhum_only}}</strong> · Com diagnóstico/condição = <strong>${{prepSc.any_price_condition}}</strong> · Recusas = ${{trSc.n_declined_diag}}.`;
}}

function renderGlossary() {{
  const q = state.glossaryQuery.trim().toLowerCase();
  const rows = GLOSSARY.filter(g => (state.glossaryCat === "all" || g.cat === state.glossaryCat) && (!q || g.term.toLowerCase().includes(q) || g.desc.toLowerCase().includes(q)));
  document.getElementById("glossaryTable").innerHTML = `
    <table><thead><tr><th style="width:240px;">Sigla / Termo</th><th>Definição e interpretação</th></tr></thead>
    <tbody>${{rows.map(r => `<tr><td><strong>${{r.term}}</strong></td><td>${{r.desc}}</td></tr>`).join("")}}</tbody></table>`;
}}

function renderValidation() {{
  const c5 = DATA.cfa.price_cohort5_validation;
  const bi = c5.bifactor.fit_measures;
  const sub = c5.subsamples_n423_30reps;
  document.getElementById("valTable").innerHTML = `
    <table>
      <thead><tr><th>Referência / Amostra</th><th class="num">n</th><th>Soluções próprias</th><th class="num">df</th><th class="num">CFI robust</th><th class="num">TLI robust</th><th class="num">RMSEA robust</th><th class="num">SRMR</th><th class="num">Corr. Tabela S9</th></tr></thead>
      <tbody>
        <tr><td>Price et al. (2025a) — metade confirmatória</td><td class="num">909</td><td>—</td><td class="num">150</td><td class="num">0,950</td><td class="num">0,930</td><td class="num">0,090</td><td class="num">0,030</td><td class="num">Referência</td></tr>
        <tr><td>Nossa validação — Coorte 5 inteira</td><td class="num">${{c5.n}}</td><td><span class="badge b-ok">1/1</span></td><td class="num">${{bi.df}}</td><td class="num">${{fmt(bi["cfi.robust"])}}</td><td class="num">${{fmt(bi["tli.robust"])}}</td><td class="num">${{fmt(bi["rmsea.robust"])}}</td><td class="num">${{fmt(bi.srmr)}}</td><td class="num">g=${{fmt(c5.corr_g_vs_s9)}} · esp=${{fmt(c5.corr_spec_vs_s9)}}</td></tr>
        <tr><td>Benchmark Coorte 5 em n = 423 (30 sorteios)</td><td class="num">423</td><td><span class="badge b-warn">${{sub.proper_count}}/30</span></td><td class="num">150</td><td class="num">${{fmt(sub.cfi_robust_median)}} [${{fmt(sub.cfi_robust_min,2)}}–${{fmt(sub.cfi_robust_max,2)}}]</td><td class="num">${{fmt(sub.tli_robust_median)}}</td><td class="num">${{fmt(sub.rmsea_robust_median)}}</td><td class="num">${{fmt(sub.srmr_median)}}</td><td class="num">—</td></tr>
      </tbody>
    </table>`;
}}

function renderCFA() {{
  const cfaSc = DATA.cfa.scenarios[state.scenario];
  const ad = cfaSc.adequacy;
  const msas = Object.values(ad.kmo_per_item).map(Number);
  document.getElementById("adequacyBanner").innerHTML = `
    <strong>Adequação fatorial (matriz policórica):</strong> KMO global = <strong>${{fmt(ad.kmo_overall)}}</strong> (itens: ${{fmt(Math.min(...msas))}}–${{fmt(Math.max(...msas))}}) · Esfericidade de Bartlett: χ²(${{ad.bartlett_df}}) = ${{fmt(ad.bartlett_chisq,1)}}, p &lt; 0,001.`;

  const keys = state.showAllScenarios
    ? [["primary","Primária"],["adults_only","Adultos ≥ 18"],["with_duplicates","Com duplicatas"],["no_identical_20","Sem idênticos-20"],["without_tr1_filter","Sem filtro TR1"]]
    : [[state.scenario, state.scenario === "primary" ? "Primária" : "Adultos ≥ 18"]];
  const models = [["bifactor","Bifactor ortogonal"],["four_factor_correlated","4 fatores correlacionados"],["one_factor","1 fator (unidimensional)"]];

  let rowsHtml = "";
  for (const [sk, slabel] of keys) {{
    const scObj = DATA.cfa.scenarios[sk];
    for (const [mk, mlabel] of models) {{
      const m = scObj[mk];
      const fm = m.fit_measures || {{}};
      const statusBadge = m.proper_solution
        ? '<span class="badge b-ok">Sim</span>'
        : (m.heywood ? '<span class="badge b-bad">Não (Heywood)</span>' : '<span class="badge b-warn">Não</span>');
      rowsHtml += `<tr>
        <td><strong>${{slabel}}</strong> — ${{mlabel}}</td>
        <td class="num">${{scObj.n}}</td>
        <td>${{statusBadge}}</td>
        <td class="num">${{fm.df ?? "—"}}</td>
        <td class="num">${{fmt(fm.chisq_df,2)}} / ${{fmt(fm.chisq_df_scaled,2)}}</td>
        <td class="num">${{fmt(fm["cfi.scaled"])}}</td>
        <td class="num">${{fmt(fm["rmsea.scaled"])}}</td>
        <td class="num">${{fmt(fm["cfi.robust"])}}</td>
        <td class="num">${{fmt(fm["tli.robust"])}}</td>
        <td class="num">${{fmt(fm["rmsea.robust"])}}</td>
        <td class="num">${{fmt(fm.srmr)}}</td>
      </tr>`;
    }}
  }}
  document.getElementById("cfaModelsTable").innerHTML = `
    <table>
      <thead><tr><th>Cenário / Modelo</th><th class="num">N</th><th>Solução própria</th><th class="num">df</th><th class="num">χ²/df (bruto/sc.)</th><th class="num">CFI sc.</th><th class="num">RMSEA sc.</th><th class="num">CFI rob.</th><th class="num">TLI rob.</th><th class="num">RMSEA rob.</th><th class="num">SRMR</th></tr></thead>
      <tbody>${{rowsHtml}}</tbody>
    </table>`;

  const bi = cfaSc.bifactor_indices;
  document.getElementById("bifactorMetricsBox").innerHTML = `
    <strong>Índices de força do fator geral (${{state.scenario === "primary" ? "N = 423" : "N = 359"}}):</strong>
    ECV = <strong>${{fmt(bi.ecv)}}</strong> · PUC = <strong>${{fmt(bi.puc)}}</strong> · ω<sub>h</sub> = <strong>${{fmt(bi.omega_h)}}</strong> · ω<sub>t</sub> = <strong>${{fmt(bi.omega_t)}}</strong>.
    Cerca de ${{(bi.ecv*100).toFixed(1).replace(".",",")}}% da variância comum dos itens concentra-se no fator geral <em>g</em>, sustentando o escore total da CHYPS-V BR enquanto Brilho e Padrão preservam fatores específicos sólidos.`;
}}

function renderItemsAndReliability() {{
  const det = DATA.details[state.scenario];
  const biMap = Object.fromEntries(det.bifactor_loadings.map(r => [r.item, r]));
  const f4Map = Object.fromEntries(det.f4_loadings.map(r => [r.rhs, r]));
  const diagMap = Object.fromEntries(det.item_diagnostics.map(r => [r.item, r]));
  const q = state.itemQuery.trim().toLowerCase();

  let html = "";
  for (let i = 1; i <= 20; i++) {{
    const item = "Q" + i;
    const b = biMap[item], f4 = f4Map[item], d = diagMap[item];
    if (state.subscaleFilter !== "all" && b.subscale !== state.subscaleFilter) continue;
    if (q && !item.toLowerCase().includes(q) && !SUB_PT[b.subscale].toLowerCase().includes(q)) continue;
    const lg = Number(b["est.std_g"]), ls = Number(b["est.std_spec"]), psp = Number(b.pvalue_spec);
    html += `<tr>
      <td><strong>${{item}}</strong></td>
      <td><span class="badge b-sub" style="background:${{SUB_COL[b.subscale]}}">${{SUB_PT[b.subscale]}}</span></td>
      <td class="num">${{fmt(d.mean,2)}} (${{fmt(d.sd,2)}})</td>
      <td class="num">${{fmt(d.pct_floor,1)}}%</td>
      <td class="num">${{fmt(d.item_rest_r,2)}}</td>
      <td><div class="bar-cell"><div class="bar-track"><div class="bar-fill-g" style="width:${{Math.min(100,Math.max(0,lg*100))}}%"></div></div><span>${{fmt(lg)}}</span></div></td>
      <td><div class="bar-cell"><div class="bar-track"><div class="bar-fill-s" style="width:${{Math.min(100,Math.max(0,ls*100))}}%"></div></div><span>${{fmt(ls)}} (${{fmtP(psp)}})</span></div></td>
      <td class="num">${{fmt(f4["est.std"])}}</td>
      <td class="num">${{fmt(b.s9_g,2)}} / ${{fmt(b.s9_spec,2)}}</td>
    </tr>`;
  }}
  document.getElementById("itemsTable").innerHTML = `
    <table>
      <thead><tr><th>Item</th><th>Subescala</th><th class="num">Média (DP)</th><th class="num">% Chão</th><th class="num">r item-resto</th><th>Bifactor λ_g</th><th>Bifactor λ_esp (p)</th><th class="num">4-Fat. λ</th><th class="num">Price S9 (g/esp)</th></tr></thead>
      <tbody>${{html}}</tbody>
    </table>`;

  const rel = DATA.cfa.scenarios[state.scenario].reliability_and_scales;
  const priceRef = {{ Total: "0,94 / 0,94", Brightness: "0,89 / 0,84*", Pattern: "0,84 / 0,90*", Strobing: "0,88 / 0,88", IVE: "0,85 / 0,86" }};
  document.getElementById("reliabilityTable").innerHTML = `
    <table>
      <thead><tr><th>Escala</th><th class="num">Média (DP)</th><th class="num">Mediana [Q1–Q3]</th><th class="num">% Zero</th><th class="num">Média/item</th><th>α [IC 95%]</th><th class="num">α ordinal</th><th class="num">ω (AFC)</th><th class="num">Price α / ω</th></tr></thead>
      <tbody>${{["Total","Brightness","Pattern","Strobing","IVE"].map(k => {{
        const r = rel[k];
        return `<tr>
          <td><strong>${{SUB_PT[k]}}</strong></td>
          <td class="num">${{fmt(r.mean,2)}} (${{fmt(r.sd,2)}})</td>
          <td class="num">${{fmt(r.median,1)}} [${{fmt(r.q25,1)}}–${{fmt(r.q75,1)}}]</td>
          <td class="num">${{fmt(r.floor_pct,1)}}%</td>
          <td class="num">${{fmt(r.mean_per_item,2)}}</td>
          <td>${{fmt(r.cronbach_alpha)}} [${{fmt(r.alpha_ci95_low)}}–${{fmt(r.alpha_ci95_high)}}]</td>
          <td class="num">${{fmt(r.ordinal_alpha)}}</td>
          <td class="num">${{fmt(r.mcdonald_omega_cfa)}}</td>
          <td class="num">${{priceRef[k]}}</td>
        </tr>`;
      }}).join("")}}</tbody>
    </table>`;

  document.getElementById("f4CorrBox").innerHTML = `
    <strong>Correlações entre fatores (modelo de 4 fatores correlacionados):</strong>
    ${{det.f4_correlations.map(r => `${{SUB_PT[r.lhs]}}–${{SUB_PT[r.rhs]}} = <strong>${{fmt(r["est.std"])}}</strong>`).join(" · ")}}`;
}}

function renderPolarSVG(vals) {{
  const maxR = Math.max(2.2, ...Object.values(vals)) + 0.35;
  const cx = 85, cy = 85, R = 68;
  const sectors = [
    ["Brightness", -90, 0, "#f5e6a3"],
    ["IVE", 0, 90, "#b9cbe3"],
    ["Pattern", 90, 180, "#b6d7a8"],
    ["Strobing", 180, 270, "#f3ced6"]
  ];
  const arc = (a1, a2, r) => {{
    if (r <= 0.02) return "";
    const rad = d => d * Math.PI / 180;
    const x1 = cx + r * Math.cos(rad(a1)), y1 = cy + r * Math.sin(rad(a1));
    const x2 = cx + r * Math.cos(rad(a2)), y2 = cy + r * Math.sin(rad(a2));
    return `M ${{cx}} ${{cy}} L ${{x1.toFixed(1)}} ${{y1.toFixed(1)}} A ${{r.toFixed(1)}} ${{r.toFixed(1)}} 0 0 1 ${{x2.toFixed(1)}} ${{y2.toFixed(1)}} Z`;
  }};
  let paths = "";
  for (const ring of [1, 2]) {{
    const rr = (ring / maxR) * R;
    if (rr <= R) paths += `<circle cx="${{cx}}" cy="${{cy}}" r="${{rr.toFixed(1)}}" fill="none" stroke="#dbe4ea" stroke-width="1"/>`;
  }}
  for (const [k, a1, a2, col] of sectors) {{
    const z = Math.max(0, vals[k] || 0);
    const r = (z / maxR) * R;
    paths += `<path d="${{arc(a1+3, a2-3, r)}}" fill="${{col}}" stroke="#2b3d4a" stroke-width="1"/>`;
    const mid = ((a1 + a2) / 2) * Math.PI / 180;
    const tr = Math.max(16, r * 0.62);
    paths += `<text x="${{(cx + tr*Math.cos(mid)).toFixed(1)}}" y="${{(cy + tr*Math.sin(mid)+3).toFixed(1)}}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#111">${{z.toFixed(1).replace(".",",")}}</text>`;
  }}
  return `<svg viewBox="0 0 170 170" width="155" height="155" style="margin:auto;">${{paths}}</svg>`;
}}

function renderTransdiagnostic() {{
  const det = DATA.details[state.scenario];
  const byGrp = {{}};
  for (const r of det.zscores) {{
    byGrp[r.group] ??= {{}};
    byGrp[r.group][r.subscale] = r;
  }}
  const order = ["Distress","ADHD","Fear","Migraine","Autism","Eating_Pathology","Dyslexia","Fibromyalgia","Synaesthesia","PPPD"];
  let cards = "", rows = "";
  for (const g of order) {{
    const gd = byGrp[g];
    if (!gd) continue;
    const isPow = gd.Brightness.powered_n23 === "TRUE";
    if (!state.showExploratory && !isPow) continue;
    const nG = Number(gd.Brightness.n);
    const vals = {{
      Brightness: Number(gd.Brightness.z_mean),
      Pattern: Number(gd.Pattern.z_mean),
      Strobing: Number(gd.Strobing.z_mean),
      IVE: Number(gd.IVE.z_mean)
    }};
    if (g !== "PPPD") {{
      cards += `<div class="radar-card">
        <h4>${{GRP_PT[g]}}</h4>
        <div class="meta">n = ${{nG}} · ${{isPow ? "Com poder (n ≥ 23)" : "Exploratório (n < 23)"}}</div>
        ${{renderPolarSVG(vals)}}
      </div>`;
    }}
    const cells = ["Brightness","Pattern","Strobing","IVE"].map(sc => {{
      const r = gd[sc];
      return nG > 1 ? `<td class="num"><strong>${{fmt(r.z_mean,2)}}</strong> [${{fmt(r.z_ci95_low,2)}}, ${{fmt(r.z_ci95_high,2)}}]</td>` : `<td class="num">${{fmt(r.z_mean,2)}}</td>`;
    }}).join("");
    const tot = gd.CHYPS_Total;
    const pTxt = isPow ? fmtP(Math.max(...["Brightness","Pattern","Strobing","IVE"].map(sc => Number(gd[sc].welch_p_holm_powered)))) : "Exploratório";
    rows += `<tr><td><strong>${{GRP_PT[g]}}</strong></td><td class="num">${{nG}}</td>${{cells}}<td class="num">${{nG>1 ? `${{fmt(tot.z_mean,2)}} (d=${{fmt(tot.cohens_d_vs_ctrl,2)}})` : fmt(tot.z_mean,2)}}</td><td class="num">${{pTxt}}</td></tr>`;
  }}
  document.getElementById("interactiveRadars").innerHTML = cards;
  document.getElementById("zscoresTable").innerHTML = `
    <table>
      <thead><tr><th>Grupo</th><th class="num">n</th><th class="num">Brilho z [IC 95%]</th><th class="num">Padrão z [IC 95%]</th><th class="num">Estrobo z [IC 95%]</th><th class="num">IVE z [IC 95%]</th><th class="num">Total z (d)</th><th class="num">p máx. (Holm)</th></tr></thead>
      <tbody>${{rows}}</tbody>
    </table>`;

  const phi = det[state.phiMode];
  const lbls = phi.labels.map(l => GRP_PT[l] ? GRP_PT[l].replace("*","") : l.replace("_"," "));
  let pHtml = `<table class="phi-table"><thead><tr><th></th>${{lbls.map(l => `<th>${{l}}</th>`).join("")}}</tr></thead><tbody>`;
  phi.matrix.forEach((row, i) => {{
    pHtml += `<tr><th style="text-align:left;">${{lbls[i]}}</th>` + row.map((v, j) => {{
      if (i === j) return '<td style="background:#edf2f5;">—</td>';
      const intensity = Math.max(0, Math.min(1, (v || 0) / 0.45));
      const bg = `rgba(31, 90, 138, ${{(intensity * 0.72).toFixed(2)}})`;
      const fg = intensity > 0.52 ? "#fff" : "#111";
      return `<td style="background:${{bg}};color:${{fg}};" title="${{lbls[i]}} × ${{lbls[j]}}: φ = ${{fmt(v,2)}}">${{fmt(v,2)}}</td>`;
    }}).join("") + "</tr>";
  }});
  document.getElementById("phiMatrixTable").innerHTML = pHtml + "</tbody></table>";
}}

function renderRegressions() {{
  const det = DATA.details[state.scenario];
  const trSc = DATA.trans[state.scenario];
  const statKey = state.regModel === "reg_powered" ? "regression_powered_stats" : (state.regModel === "reg_all_obs" ? "regression_all_obs_stats" : "regression_with_sex_stats");
  const stats = trSc[statKey];
  document.getElementById("regFitTable").innerHTML = `
    <table>
      <thead><tr><th>Subescala</th><th class="num">N</th><th class="num">F</th><th class="num">R²</th><th class="num">R² ajust.</th><th class="num">p global</th><th class="num">Máx. VIF</th></tr></thead>
      <tbody>${{["Brightness","Pattern","Strobing","IVE"].map(sc => {{
        const s = stats[sc];
        return `<tr><td><strong>${{SUB_PT[sc]}}</strong></td><td class="num">${{s.n}}</td><td class="num">${{fmt(s.f_stat,2)}} (${{s.df1}}, ${{s.df2}})</td><td class="num">${{fmt(s.r2,3)}}</td><td class="num">${{fmt(s.adj_r2,3)}}</td><td class="num">${{fmtP(s.p_value)}}</td><td class="num">${{s.max_vif ? fmt(s.max_vif,3) : "—"}}</td></tr>`;
      }}).join("")}}</tbody>
    </table>`;

  const rows = det[state.regModel];
  const terms = [...new Set(rows.map(r => r.term))].filter(t => t !== "(Intercept)");
  const map = Object.fromEntries(rows.map(r => [`${{r.subscale}}|${{r.term}}`, r]));
  const useHc3 = state.seMode === "hc3";
  document.getElementById("regCoefTable").innerHTML = `
    <table>
      <thead><tr><th>Preditor</th>${{["Brightness","Pattern","Strobing","IVE"].map(sc => `<th class="num">${{SUB_PT[sc]}} B [EP] (p)</th>`).join("")}}</tr></thead>
      <tbody>${{terms.map(t => `<tr><td><strong>${{GRP_PT[t] || (t === "age_exact" ? "Idade (anos)" : (t === "sex_female" ? "Sexo feminino" : t))}}</strong></td>${{
        ["Brightness","Pattern","Strobing","IVE"].map(sc => {{
          const r = map[`${{sc}}|${{t}}`];
          const p = Number(useHc3 ? r.p_hc3 : r.p_value);
          const se = useHc3 ? r.se_hc3 : r.se;
          const badge = p < 0.05 ? `<span class="badge b-ok">${{fmt(r.estimate,2)}}*</span>` : fmt(r.estimate,2);
          return `<td class="num">${{badge}} [${{fmt(se,2)}}] (${{fmtP(p)}})</td>`;
        }}).join("")
      }}</tr>`).join("")}}</tbody>
    </table>`;
}}

function renderAll() {{
  renderKPIs();
  renderOverview();
  renderGlossary();
  renderValidation();
  renderCFA();
  renderItemsAndReliability();
  renderTransdiagnostic();
  renderRegressions();
}}

document.querySelectorAll("#scenarioSwitch button").forEach(btn => btn.addEventListener("click", () => {{
  document.querySelectorAll("#scenarioSwitch button").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  state.scenario = btn.dataset.sc;
  renderAll();
}}));
document.getElementById("glossarySearch").addEventListener("input", e => {{ state.glossaryQuery = e.target.value; renderGlossary(); }});
document.querySelectorAll("#glossaryTabs button").forEach(btn => btn.addEventListener("click", () => {{
  document.querySelectorAll("#glossaryTabs button").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  state.glossaryCat = btn.dataset.cat;
  renderGlossary();
}}));
document.getElementById("showAllScenarios").addEventListener("change", e => {{ state.showAllScenarios = e.target.checked; renderCFA(); }});
document.querySelectorAll("#subscaleFilter button").forEach(btn => btn.addEventListener("click", () => {{
  document.querySelectorAll("#subscaleFilter button").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  state.subscaleFilter = btn.dataset.sub;
  renderItemsAndReliability();
}}));
document.getElementById("itemSearch").addEventListener("input", e => {{ state.itemQuery = e.target.value; renderItemsAndReliability(); }});
document.getElementById("showExploratoryGroups").addEventListener("change", e => {{ state.showExploratory = e.target.checked; renderTransdiagnostic(); }});
document.querySelectorAll("#phiMode button").forEach(btn => btn.addEventListener("click", () => {{
  document.querySelectorAll("#phiMode button").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  state.phiMode = btn.dataset.phi;
  renderTransdiagnostic();
}}));
document.getElementById("regModelSelect").addEventListener("change", e => {{ state.regModel = e.target.value; renderRegressions(); }});
document.querySelectorAll("#seMode button").forEach(btn => btn.addEventListener("click", () => {{
  document.querySelectorAll("#seMode button").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  state.seMode = btn.dataset.se;
  renderRegressions();
}}));
document.querySelectorAll("img.zoomable").forEach(img => img.addEventListener("click", () => {{
  document.getElementById("lightboxImg").src = img.src;
  document.getElementById("lightbox").classList.add("open");
}}));
document.getElementById("lightbox").addEventListener("click", () => document.getElementById("lightbox").classList.remove("open"));

renderAll();
</script>
</body>
</html>
"""
