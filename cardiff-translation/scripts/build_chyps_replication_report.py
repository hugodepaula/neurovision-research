"""Build figures, report, and checksums for CHYPS-V BR CFA and Price (2025) replication."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chyps_html_template import render_interactive_html


SUBSCALE_ORDER = ["Brightness", "Pattern", "Strobing", "IVE"]
SUBSCALE_PT = {
    "Brightness": "Brilho",
    "Pattern": "Padrão",
    "Strobing": "Estroboscópico",
    "IVE": "IVE",
}
SECTOR_COLORS = {
    "Brightness": "#F5E6A3",  # soft yellow (Price Fig. 1)
    "Strobing": "#F3CED6",    # soft pink (Price Fig. 1)
    "Pattern": "#B6D7A8",     # soft green (Price Fig. 1)
    "IVE": "#B9CBE3",         # soft blue (Price Fig. 1)
}

PRICE_TABLE1 = {
    "ADHD": {"Brightness": (0.53, False), "Pattern": (0.37, False), "Strobing": (0.49, False), "IVE": (0.65, True)},
    "Autism": {"Brightness": (1.17, True), "Pattern": (1.21, True), "Strobing": (1.28, True), "IVE": (1.36, True)},
    "Distress": {"Brightness": (0.78, True), "Pattern": (0.76, True), "Strobing": (0.92, True), "IVE": (0.44, True)},
    "Fear": {"Brightness": (0.66, True), "Pattern": (0.25, False), "Strobing": (0.34, False), "IVE": (0.36, True)},
    "Migraine": {"Brightness": (2.13, True), "Pattern": (1.94, True), "Strobing": (2.32, True), "IVE": (0.92, True)},
}

PRICE_FIG1_Z = {
    "ADHD": {"Brightness": 1.0, "Pattern": 1.1, "Strobing": 0.8, "IVE": 1.6},
    "Autism": {"Brightness": 1.1, "Pattern": 1.3, "Strobing": 1.0, "IVE": 1.8},
    "Distress": {"Brightness": 0.8, "Pattern": 0.9, "Strobing": 0.6, "IVE": 1.0},
    "Fear": {"Brightness": 0.9, "Pattern": 0.9, "Strobing": 0.8, "IVE": 1.1},
    "Migraine": {"Brightness": 1.1, "Pattern": 1.2, "Strobing": 1.1, "IVE": 1.1},
}


def read_csv_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_fig(fig: plt.Figure, fig_dir: Path, name: str) -> None:
    fig.savefig(fig_dir / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(fig_dir / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def plot_cfa_loadings(out_dir: Path, fig_dir: Path) -> None:
    rows = read_csv_rows(out_dir / "cfa_bifactor_loadings_primary.csv")
    order_map = {s: i for i, s in enumerate(SUBSCALE_ORDER)}
    rows.sort(key=lambda r: (order_map[r["subscale"]], int(r["item_num"])))

    items = [f"{r['item']} ({SUBSCALE_PT[r['subscale']][:3]})" for r in rows]
    y = np.arange(len(items))
    br_g = [float(r["est.std_g"]) for r in rows]
    s9_g = [float(r["s9_g"]) for r in rows]
    br_s = [float(r["est.std_spec"]) for r in rows]
    s9_s = [float(r["s9_spec"]) for r in rows]

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 7.5), sharey=True)
    h = 0.36

    axes[0].barh(y - h / 2, br_g, height=h, color="#1f5a8a", label="CHYPS-V BR (N = 423)")
    axes[0].barh(y + h / 2, s9_g, height=h, color="#9ab8d3", label="Price et al. 2025a Tab. S9 (n = 909)")
    axes[0].axvline(0.45, color="#666666", linestyle="--", linewidth=0.9, label="Limiar 0,45 (Price)")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(items, fontsize=9)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0, 1.0)
    axes[0].set_xlabel("Carga padronizada — Fator Geral (g)")
    axes[0].set_title("Fator Geral (g)")
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=1, fontsize=8.5, frameon=True)

    axes[1].barh(y - h / 2, br_s, height=h, color="#2e7d5b", label="CHYPS-V BR (N = 423)")
    axes[1].barh(y + h / 2, s9_s, height=h, color="#a7d3bf", label="Price et al. 2025a Tab. S9 (n = 909)")
    axes[1].axvline(0.30, color="#666666", linestyle="--", linewidth=0.9, label="Limiar 0,30 (Price)")
    axes[1].axvline(0.0, color="#222222", linewidth=0.7)
    axes[1].set_xlim(-0.15, 0.8)
    axes[1].set_xlabel("Carga padronizada — Fator Específico")
    axes[1].set_title("Fatores Específicos (Brilho, Padrão, Estrobo, IVE)")
    axes[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=1, fontsize=8.5, frameon=True)

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="x", linestyle=":", alpha=0.5)

    for boundary in [4.5, 9.5, 14.5]:
        for ax in axes:
            ax.axhline(boundary, color="#bbbbbb", linewidth=0.8)

    fig.suptitle("AFC Bifactor Ortogonal: Cargas Padronizadas (CHYPS-V BR vs. Price et al., 2025a)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    save_fig(fig, fig_dir, "fig01_cfa_loadings_comparison")


def plot_zscores_radar(out_dir: Path, fig_dir: Path) -> None:
    rows = read_csv_rows(out_dir / "zscores_primary.csv")
    powered_groups = ["Distress", "ADHD", "Fear", "Migraine", "Autism"]
    exploratory_groups = ["Eating_Pathology", "Dyslexia", "Fibromyalgia", "Synaesthesia"]
    display_groups = powered_groups + exploratory_groups

    data_by_grp: dict[str, dict[str, float]] = {}
    n_by_grp: dict[str, int] = {}
    for r in rows:
        if r["subscale"] in SUBSCALE_ORDER:
            data_by_grp.setdefault(r["group"], {})[r["subscale"]] = float(r["z_mean"])
            n_by_grp[r["group"]] = int(r["n"])

    # Sector angles matching Price Fig. 1:
    # Brightness (top-right: 0..pi/2), Strobing (top-left: pi/2..pi),
    # Pattern (bottom-left: pi..3pi/2), IVE (bottom-right: 3pi/2..2pi)
    sector_centers = {
        "Brightness": math.radians(45),
        "Strobing": math.radians(135),
        "Pattern": math.radians(225),
        "IVE": math.radians(315),
    }
    width = math.radians(82)

    fig, axes = plt.subplots(2, 5, figsize=(15.5, 6.8), subplot_kw={"projection": "polar"})
    axes_flat = axes.flatten()

    label_pretty = {
        "Distress": "Distress (HiTOP)",
        "ADHD": "TDAH (ADHD)",
        "Fear": "Fear (HiTOP)",
        "Migraine": "Migrânea",
        "Autism": "TEA (Autism)",
        "Eating_Pathology": "Pat. Alimentar*",
        "Dyslexia": "Dislexia*",
        "Fibromyalgia": "Fibromialgia*",
        "Synaesthesia": "Sinestesia*",
    }

    for idx, ax in enumerate(axes_flat):
        if idx >= len(display_groups):
            ax.set_axis_off()
            continue
        grp = display_groups[idx]
        vals = data_by_grp[grp]
        n_g = n_by_grp[grp]
        max_r = max(2.5, max(vals.values()) + 0.5)

        ax.set_ylim(0, max_r)
        ax.set_yticks([0, 1, 2])
        ax.set_yticklabels(["0", "1", "2"], fontsize=7, color="#555555")
        ax.set_xticks([])
        ax.spines["polar"].set_color("#cccccc")
        ax.grid(color="#dddddd", linewidth=0.7)

        for sc in SUBSCALE_ORDER:
            val = max(0.0, vals[sc])
            theta = sector_centers[sc]
            ax.bar(
                theta,
                val,
                width=width,
                bottom=0.0,
                color=SECTOR_COLORS[sc],
                edgecolor="#333333",
                linewidth=0.8,
                alpha=0.92,
            )
            txt_r = max(0.45, val * 0.62)
            ax.text(theta, txt_r, f"{vals[sc]:.1f}", ha="center", va="center", fontsize=8, fontweight="bold", color="#111111")

        tag = "" if grp in powered_groups else " [n<23]"
        ax.set_title(f"{label_pretty[grp]}\n(n = {n_g}){tag}", fontsize=9.5, pad=10, fontweight="bold")

    # Add legend in the 10th empty slot
    leg_ax = axes_flat[-1]
    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=SECTOR_COLORS[sc], edgecolor="#333333", label=f"{SUBSCALE_PT[sc]} ({sc})")
        for sc in ["Brightness", "Strobing", "Pattern", "IVE"]
    ]
    leg_ax.legend(handles=handles, loc="center", frameon=True, fontsize=9, title="Subescalas CHYPS-V\n(z-score vs. controles n=240)", title_fontsize=9)

    fig.suptitle(
        "Replicação da Fig. 1 de Price et al. (2025b): Escores z por Subescala em Relação aos Controles (N = 408; *exploratório n < 23)",
        fontsize=11.5,
        fontweight="bold",
    )
    fig.tight_layout()
    save_fig(fig, fig_dir, "fig02_zscores_radar")


def plot_comorbidity_phi(out_dir: Path, fig_dir: Path) -> None:
    with (out_dir / "comorbidity_phi_hitop_primary.csv").open(encoding="utf-8") as f:
        reader = list(csv.reader(f))
    labels = reader[0][1:]
    mat = np.array([[float(x) for x in row[1:]] for row in reader[1:]])

    pretty = {
        "ADHD": "TDAH",
        "Autism": "TEA",
        "Distress": "Distress",
        "Dyslexia": "Dislexia",
        "Eating_Pathology": "Pat. Alim.",
        "Fear": "Fear",
        "Fibromyalgia": "Fibromialgia",
        "Migraine": "Migrânea",
        "Synaesthesia": "Sinestesia",
    }
    lbls = [pretty.get(x, x) for x in labels]

    fig, ax = plt.subplots(figsize=(7.6, 6.4))
    im = ax.imshow(mat, cmap="YlGnBu", vmin=-0.1, vmax=0.45)
    ax.set_xticks(np.arange(len(lbls)))
    ax.set_yticks(np.arange(len(lbls)))
    ax.set_xticklabels(lbls, rotation=35, ha="right", fontsize=9)
    ax.set_yticklabels(lbls, fontsize=9)

    for i in range(len(lbls)):
        for j in range(len(lbls)):
            val = mat[i, j]
            color = "white" if val > 0.3 else "#111111"
            txt = "—" if i == j else f"{val:.2f}"
            ax.text(j, i, txt, ha="center", va="center", color=color, fontsize=8.5)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Coeficiente φ de comorbidade", fontsize=9)
    ax.set_title("Matriz de Comorbidade (φ) após Agrupamento HiTOP (N = 408)", fontsize=11, fontweight="bold")
    fig.tight_layout()
    save_fig(fig, fig_dir, "fig03_comorbidity_phi")


def plot_regressions(out_dir: Path, fig_dir: Path) -> None:
    rows = read_csv_rows(out_dir / "regression_powered_primary.csv")
    terms = ["Migraine", "Autism", "Fear", "ADHD", "Distress"]
    term_labels = {
        "Migraine": "Migrânea (n=35)",
        "Autism": "TEA (n=23)",
        "Fear": "Fear HiTOP (n=47)",
        "ADHD": "TDAH (n=48)",
        "Distress": "Distress HiTOP (n=107)",
    }

    fig, axes = plt.subplots(1, 4, figsize=(14.5, 4.8), sharey=True)
    y = np.arange(len(terms))

    for idx, sc in enumerate(SUBSCALE_ORDER):
        ax = axes[idx]
        sub_rows = {r["term"]: r for r in rows if r["subscale"] == sc}
        ests = np.array([float(sub_rows[t]["estimate"]) for t in terms])
        ses = np.array([float(sub_rows[t]["se"]) for t in terms])
        se_hc3 = np.array([float(sub_rows[t]["se_hc3"]) for t in terms])
        pvals = np.array([float(sub_rows[t]["p_value"]) for t in terms])

        ax.axvline(0, color="#666666", linestyle="--", linewidth=0.9)
        for i, t in enumerate(terms):
            sig = pvals[i] < 0.05
            col = "#1f5a8a" if sig else "#8d99ae"
            ax.errorbar(
                ests[i],
                y[i] - 0.1,
                xerr=1.96 * ses[i],
                fmt="o",
                color=col,
                capsize=3,
                markersize=6,
                label="OLS (IC 95%)" if (idx == 0 and i == 0) else None,
            )
            ax.errorbar(
                ests[i],
                y[i] + 0.1,
                xerr=1.96 * se_hc3[i],
                fmt="s",
                color="#d97706" if sig else "#adb5bd",
                capsize=3,
                markersize=4.5,
                alpha=0.85,
                label="HC3 robusto (IC 95%)" if (idx == 0 and i == 0) else None,
            )
            # Overlay Price Table 1 unstandardized B as diamond marker
            p_b, p_sig = PRICE_TABLE1[t][sc]
            ax.scatter(
                p_b,
                y[i],
                marker="D",
                s=34,
                facecolors="none",
                edgecolors="#b91c1c" if p_sig else "#999999",
                linewidths=1.4,
                zorder=5,
                label="Price et al. 2025b Tab. 1" if (idx == 0 and i == 0) else None,
            )

        ax.set_title(f"{SUBSCALE_PT[sc]} ({sc})", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("B não padronizado (± IC 95%)")
        ax.set_xlim(-0.8, 5.2)
        ax.grid(axis="x", linestyle=":", alpha=0.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axes[0].set_yticks(y)
    axes[0].set_yticklabels([term_labels[t] for t in terms], fontsize=9.5)
    axes[0].invert_yaxis()
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=8.5, frameon=True, bbox_to_anchor=(0.5, -0.02))

    fig.suptitle(
        "Replicação da Tabela 1 de Price et al. (2025b): Preditores Únicos por Subescala (N = 408; controle por comorbidade e idade)",
        fontsize=11.5,
        fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0.06, 1, 0.95])
    save_fig(fig, fig_dir, "fig04_regression_coefficients")


def fmt_p(p: float | None) -> str:
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "NA"
    if p < 0.001:
        return "< 0,001"
    return f"{p:.3f}".replace(".", ",")


def fmt_num(x: float | int | None, digits: int = 3) -> str:
    if x is None:
        return "NA"
    if isinstance(x, float) and math.isnan(x):
        return "NA"
    return f"{x:.{digits}f}".replace(".", ",")


def build_markdown_report(out_dir: Path) -> str:
    prep = json.loads((out_dir / "prep_summary.json").read_text(encoding="utf-8"))
    cfa = json.loads((out_dir / "cfa_summary.json").read_text(encoding="utf-8"))
    trans = json.loads((out_dir / "transdiagnostic_summary.json").read_text(encoding="utf-8"))

    f_prim = prep["funnel_primary"]
    sc_prim = prep["scenarios"]["primary"]
    sc_ad = prep["scenarios"]["adults_only"]
    c5 = cfa["price_cohort5_validation"]
    cfa_prim = cfa["scenarios"]["primary"]
    tr_prim = trans["primary"]

    bi_loadings = read_csv_rows(out_dir / "cfa_bifactor_loadings_primary.csv")
    f4_loadings = read_csv_rows(out_dir / "cfa_4factor_loadings_primary.csv")
    f4_corr = read_csv_rows(out_dir / "cfa_4factor_correlations_primary.csv")
    item_diag = read_csv_rows(out_dir / "item_diagnostics_primary.csv")
    z_rows = read_csv_rows(out_dir / "zscores_primary.csv")
    reg_pow = read_csv_rows(out_dir / "regression_powered_primary.csv")
    reg_sex = read_csv_rows(out_dir / "regression_with_sex_primary.csv")

    lines = [
        "# Análise Fatorial Confirmatória (CHYPS-V BR) e Replicação de Price et al. (2025)",
        "",
        "Este relatório documenta duas investigações complementares sobre a versão em português brasileiro da **Cardiff Hypersensitivity Scale – Visual (CHYPS-V BR)** com os dados coletados na plataforma NeuroVision:",
        "",
        "1. **Validação estrutural e psicométrica (AFC e fidedignidade):** verifica se a estrutura de **4 fatores + 1 fator geral (modelo bifactor)** proposta por Price, Sumner & Powell (2025a, *Vision Research* 233, 108610) se confirma nos dados brasileiros.",
        "2. **Replicação transdiagnóstica (comparação entre condições clínicas e neurodivergência):** verifica se os perfis de hipersensibilidade visual nos quatro subtipos diferem entre condições neurológicas, psiquiátricas e de neurodesenvolvimento, replicando Price, Sumner & Powell (2025b, *Vision Research* 234, 108640).",
        "",
        "> **Conformidade de privacidade (LGPD):** Os dados brutos de respondentes (`questionnaire_3_report.json`) e quaisquer CSVs com linhas individuais permanecem estritamente fora do repositório Git. Este relatório e os arquivos versionados contêm apenas código, metadados e estatísticas agregadas.",
        "",
        "---",
        "",
        "## Guia de Leitura: Siglas, Conceitos e Parâmetros",
        "",
        "Para tornar os resultados acessíveis a leitores de diferentes áreas (ciência da computação, neurociência e psicometria), os principais termos e métricas utilizados ao longo deste relatório são resumidos abaixo.",
        "",
        "### A. Instrumento, Filtragem e Grupos Clínicos",
        "",
        "| Sigla / Termo | Significado e papel na análise |",
        "|---|---|",
        "| **CHYPS-V BR** | *Cardiff Hypersensitivity Scale – Visual* (versão PT-BR, tradução *Deepseek-v3.2-deepthink*). Questionário de 20 itens (`Q1`–`Q20`), pontuados de 0 (*Quase nunca*) a 3 (*Quase sempre*), total de 0 a 60 pontos. Mede desconforto físico visual (dor, cansaço ou tensão ocular/cefaleia). |",
        "| **Subescalas (4 fatores)** | **Brilho** (*Brightness*: Q3, Q7, Q9, Q14, Q19), **Padrão** (*Pattern*: Q1, Q5, Q12, Q15, Q20), **Estroboscópico** (*Strobing*: Q2, Q6, Q10, Q16, Q18) e **IVE** (*Intense Visual Environments* — ambientes visualmente intensos, ex.: supermercados, multidões: Q4, Q8, Q11, Q13, Q17). Cada subescala vai de 0 a 15 pontos. |",
        "| **TR1** | Pergunta inicial de checagem de compreensão (*\"o que queremos dizer com 'desconfortável'\"*). Exclui quem escolhe distratores emocionais (perturbador, assustador, repugnante) em vez da definição física correta. |",
        "| **QS10** | Pergunta de autorrelato de diagnósticos prévios ou identificação com condições clínicas/neurodivergência (múltipla escolha, incluindo *Nenhum* e *Prefiro não responder*). |",
        "| **HiTOP** | *Hierarchical Taxonomy of Psychopathology* (Kotov et al., 2017): modelo dimensional que agrupa condições psiquiátricas altamente correlacionadas em espectros para reduzir colinearidade na regressão. Seguindo Price et al. (2025b): **Distress** (Depressão, TAG, TEPT), **Fear** (Ansiedade Social, Pânico, TOC, Agorafobia) e **Patologia Alimentar** (*Eating Pathology*: Anorexia, Bulimia, TCAP). |",
        "",
        "### B. Análise Fatorial Confirmatória (AFC) e Fidedignidade",
        "",
        "| Sigla / Parâmetro | O que mede e como interpretar |",
        "|---|---|",
        "| **AFC** | *Análise Fatorial Confirmatória*: testa se uma estrutura teórica predefinida (quais itens pertencem a quais fatores) se ajusta às correlações observadas nos dados. |",
        "| **KMO e Bartlett** | Testes prévios de adequação: **KMO** (*Kaiser-Meyer-Olkin*, 0 a 1; ≥ 0,80 é bom, ≥ 0,90 excelente) mede quanta variância é compartilhada entre itens; **Bartlett** testa se a matriz de correlações difere de uma matriz identidade ($p < 0,05$ desejado). |",
        "| **Policórica / WLSMV** | Como os itens têm apenas 4 categorias ordinais (0–3), usam-se **correlações policóricas** (que estimam correlações entre variáveis latentes contínuas) com o estimador **WLSMV** (*Weighted Least Squares Mean and Variance adjusted*, equivalente ao DWLS com correções robustas no `lavaan`). |",
        "| **Bifactor ortogonal** | Modelo de Price (2025a): cada item carrega simultaneamente em **1 fator geral ($g$)** (sensibilidade visual global) e em **1 fator específico** (Brilho, Padrão, Estroboscópico ou IVE), com fatores não correlacionados entre si. Resulta em $190 - 40 = \\mathbf{150}$ graus de liberdade (`df`). |",
        "| **4 fatores correlacionados** | Modelo alternativo sem fator geral: cada item carrega apenas em sua subescala (20 cargas) e as 4 subescalas correlacionam-se entre si (6 correlações), resultando em $190 - 26 = \\mathbf{164}$ `df`. |",
        "| **Solução própria vs. Heywood** | Uma solução é **própria** quando o otimizador converge sem avisos de gradiente e sem **casos de Heywood** (variâncias residuais negativas ou cargas padronizadas $> 1$, sinal de que o modelo pede mais informação do que a amostra suporta). |",
        "| **Scaled vs. Robust** | No `lavaan` com `WLSMV`, **scaled** usa a correção tradicional de Satorra-Bentler/WLSMV nos índices; **robust** aplica uma correção mais conservadora (Brosseau-Liard & Savalei) que corrige melhor o erro amostral e é a métrica reportada por Price (2025a). Nunca se devem comparar índices *scaled* de um estudo com índices *robust* de outro. |",
        "| **χ²/df** | Razão qui-quadrado sobre graus de liberdade. Como $\\chi^2$ infla com $N$, valores de $\\chi^2/df < 5$ (ideal $< 2\\text{–}3$) indicam bom ajuste. |",
        "| **CFI e TLI** | *Comparative Fit Index* e *Tucker-Lewis Index* (0 a 1): comparam o modelo proposto com um modelo nulo de independência. Referência (Hu & Bentler, 1999): **$> 0,95$** ótimo (0,90–0,95 aceitável/limítrofe). |",
        "| **RMSEA** | *Root Mean Square Error of Approximation*: erro de aproximação por grau de liberdade (penaliza complexidade). Referência: **$< 0,06$** bom, $< 0,08$ aceitável; Price (2025a) obteve $0,09$ (limítrofe). |",
        "| **SRMR e SRMR/R̄²** | *Standardized Root Mean Square Residual*: resíduo médio padronizado das correlações (**$< 0,08$** bom). **SRMR/R̄²** divide o SRMR pela média das comunalidades ($R^2$) dos itens; valores **$< 0,05$** indicam baixo erro relativo (Shi et al., 2018). |",
        "| **λ, h², ECV, PUC, ω_h** | **$\\lambda$** = carga fatorial padronizada (força da relação item–fator); **$h^2$** = comunalidade (proporção da variância do item explicada pelos fatores); **ECV** = proporção da variância comum explicada por $g$ (ECV $> 0,70$ indica forte unidimensionalidade essencial); **PUC** = proporção de correlações não contaminadas por fatores de grupo; **$\\omega_h$** = fidedignidade atribuível exclusivamente ao fator geral $g$. |",
        "| **α, α ordinal, ω** | **$\\alpha$ de Cronbach** (consistência interna clássica com base em covariâncias de Pearson; $\\ge 0,70$ razoável, $\\ge 0,80$ boa, $\\ge 0,90$ excelente); **$\\alpha$ ordinal** (calculado na matriz policórica); **$\\omega$ de McDonald** (baseado nas cargas da AFC, menos enviesado que $\\alpha$ quando as cargas diferem). |",
        "",
        "### C. Análises Transdiagnósticas e Regressões",
        "",
        "| Sigla / Parâmetro | O que mede e como interpretar |",
        "|---|---|",
        "| **Escore $z$** | Diferença entre a média do grupo clínico e a média do grupo controle (`Nenhum` exclusivo), dividida pelo desvio-padrão do controle: $z = (\\bar{x}_{\\text{grupo}} - \\bar{x}_{\\text{controle}}) / \\text{DP}_{\\text{controle}}$. Ex.: $z = +1,0$ significa que o grupo está 1 desvio-padrão acima dos controles. |",
        "| **d de Cohen e Welch-Holm** | **$d$ de Cohen** mede o tamanho de efeito padronizado entre dois grupos (0,2 pequeno; 0,5 médio; 0,8 grande). **Teste $t$ de Welch** compara médias sem assumir variâncias iguais, com correção de **Holm** para controlar falsos positivos em testes múltiplos. |",
        "| **Coeficiente φ (*phi*)** | Correlação de Pearson entre duas variáveis binárias (0/1), medindo o grau de **comorbidade** (coocorrência) entre pares de diagnósticos. |",
        "| **Regressão Múltipla ($B$, EP, HC3, VIF, $R^2$)** | Modela o escore bruto de cada subescala (0–15) em função de todos os diagnósticos e da idade simultaneamente (*forced entry*). **$B$** é o incremento médio na subescala atribuível **exclusivamente** àquela condição (controlando comorbidades e idade). **HC3** são erros-padrão robustos à heterocedasticidade (recomendados quando os resíduos violam normalidade no teste de **Shapiro-Wilk** ou homocedasticidade no teste de **Breusch-Pagan**). **VIF** (*Variance Inflation Factor*, ideal $< 5$) verifica ausência de multicolinearidade. **$R^2$** indica a proporção da variância explicada pelo modelo. |",
        "",
        "---",
        "",
        "## 1. Funil da Amostra e Perfil Sociodemográfico",
        "",
        "A preparação dos dados seguiu rigorosamente critérios determinísticos para garantir qualidade sem introduzir viés pós-hoc: exigiu-se compreensão correta do conceito físico de desconforto (`TR1`), preenchimento completo dos 20 itens (`Q1`–`Q20`), data de nascimento válida na data da submissão e eliminação de envios duplicados (mantendo apenas a resposta mais recente).",
        "",
        "| Etapa do funil (amostra primária) | Removidos | N restante |",
        "|---|---:|---:|",
        f"| Submissões brutas no export | 0 | {f_prim['raw_submissions']} |",
        f"| Exclusão por erro na checagem de compreensão (`TR1`) | {f_prim['removed_tr1']} | {f_prim['after_tr1']} |",
        f"| Respostas completas nos 20 itens (`Q1`–`Q20`) | {f_prim['removed_q_incomplete']} | {f_prim['after_q_complete']} |",
        f"| Data de nascimento válida na data de envio | {f_prim['removed_invalid_dob']} | {f_prim['after_valid_dob']} |",
        f"| Remoção de duplicatas (mantida a submissão mais recente) | {f_prim['removed_duplicates']} | **{f_prim['after_dedup_keep_latest']}** |",
        "",
        f"- **Amostra primária (`N = {sc_prim['n']}`):** a razão respondente/item atingiu **{sc_prim['n']/20:.2f}:1**, mais do que dobrando a meta mínima de 10:1 ($N = 200$) adotada por Price et al. (2025a) e superando a faixa empírica de $N \\ge 350\\text{{–}}400$ necessária para estabilidade dos índices robustos no estimador WLSMV. A idade média foi de **{fmt_num(sc_prim['age_mean'], 2)}** anos (DP = {fmt_num(sc_prim['age_sd'], 2)}, mediana = {fmt_num(sc_prim['age_median'], 2)}, intervalo observado de {fmt_num(sc_prim['age_min'], 1)} a {fmt_num(sc_prim['age_max'], 1)} anos), composta por **{sc_prim['adults_n']}** adultos ($\\ge 18$ anos) e **{sc_prim['minors_n']}** menores ($< 18$ anos).",
        f"- **Sexo biológico ao nascer (`QS4`):** Feminino = {sc_prim['sex'].get('Feminino', 0)} ({100*sc_prim['sex'].get('Feminino', 0)/sc_prim['n']:.1f}%), Masculino = {sc_prim['sex'].get('Masculino', 0)} ({100*sc_prim['sex'].get('Masculino', 0)/sc_prim['n']:.1f}%), Prefiro não responder = {sc_prim['sex'].get('Prefiro não responder', 0)}.",
        f"- **Status diagnóstico (`QS10`, amostra primária):** Controles sem diagnóstico (`Nenhum` exclusivo) = **{tr_prim['n_controls_nenhum_only']}**; declararam ao menos uma condição clínica/neurodivergência do escopo de Price = **{sc_prim['any_price_condition']}**; recusaram responder (`Prefiro não responder`) = **{tr_prim['n_declined_diag']}** (resultando em **$N = {tr_prim['n_diag_complete']}$** com status diagnóstico completo para comparações clínicas e regressões).",
        f"- **Cenário de sensibilidade apenas adultos (`N = {sc_ad['n']}`):** idade média = {fmt_num(sc_ad['age_mean'], 2)} anos (DP = {fmt_num(sc_ad['age_sd'], 2)}), com {sc_ad['controls_nenhum_only']} controles e {sc_ad['any_price_condition']} participantes com condição declarada. Este recorte permite verificar se a inclusão de menores de 18 anos (não presentes na coorte adulta de Price) altera a estrutura fatorial ou as regressões.",
        "",
        "---",
        "",
        "## 2. Validação do Pipeline de AFC na Coorte 5 de Price (2025a)",
        "",
        "Antes de aplicar o modelo estatístico aos dados brasileiros, é essencial comprovar que a implementação computacional no R reproduz exatamente o modelo do artigo original. Para isso, rodamos a mesma sintaxe no `lavaan` " + f"{cfa['lavaan_version']} (`ordered = TRUE`, `estimator = \"WLSMV\"`, `orthogonal = TRUE`, `std.lv = TRUE`) sobre o banco público da Coorte 5 de Price (`Price CHYPS Cohort 5.sav`, $n = {c5['n']}$):",
        "",
        "| Referência / Amostra | n | Soluções próprias | df | CFI robust | TLI robust | RMSEA robust | SRMR | χ²/df (bruto / scaled) | SRMR/R̄² |",
        "|---|---:|---|---:|---:|---:|---:|---:|---|---:|",
        "| Price et al. (2025a) — metade confirmatória | 909 | — | 150 | 0,95 | 0,93 | 0,09 | 0,03 | 1,21 / — | 0,04 |",
        f"| Nossa validação — Coorte 5 inteira | {c5['n']} | 1/1 | {c5['bifactor']['fit_measures']['df']} | {fmt_num(c5['bifactor']['fit_measures']['cfi.robust'])} | {fmt_num(c5['bifactor']['fit_measures']['tli.robust'])} | {fmt_num(c5['bifactor']['fit_measures']['rmsea.robust'])} | {fmt_num(c5['bifactor']['fit_measures']['srmr'])} | {fmt_num(c5['bifactor']['fit_measures']['chisq_df'], 2)} / {fmt_num(c5['bifactor']['fit_measures']['chisq_df_scaled'], 2)} | {fmt_num(c5['bifactor']['fit_measures']['srmr_over_r2'])} |",
        f"| Benchmark Price Coorte 5 em $n = 423$ (30 sorteios, mediana) | 423 | {c5['subsamples_n423_30reps']['proper_count']}/30 | 150 | {fmt_num(c5['subsamples_n423_30reps']['cfi_robust_median'])} [{fmt_num(c5['subsamples_n423_30reps']['cfi_robust_min'], 2)}–{fmt_num(c5['subsamples_n423_30reps']['cfi_robust_max'], 2)}] | {fmt_num(c5['subsamples_n423_30reps']['tli_robust_median'])} | {fmt_num(c5['subsamples_n423_30reps']['rmsea_robust_median'])} | {fmt_num(c5['subsamples_n423_30reps']['srmr_median'])} | — | — |",
        "",
        "**Leitura da validação:**",
        f"- **Especificação confirmada (`df = 150`):** O grau de liberdade exato ($150$) e a correlação altíssima entre as cargas estimadas e a Tabela S9 publicada por Price et al. (2025a) (**$r = {fmt_num(c5['corr_g_vs_s9'], 3)}$** para o fator geral $g$ e **$r = {fmt_num(c5['corr_spec_vs_s9'], 3)}$** para os fatores específicos) comprovam que o pipeline replica fielmente a modelagem original.",
        "- **Benchmark realista para $n = 423$:** Ao sortear 30 subamostras de exatos $n = 423$ participantes da própria Coorte 5 de Price, apenas **23/30 (76,7%)** produziram solução própria, com `CFI robust` mediano de **0,939** (variando de **0,817 a 0,979**) e `RMSEA robust` mediano de **0,097**. Isso mostra que, mesmo nos dados originais em inglês com $n = 423$, o estimador `WLSMV` produz `RMSEA robust` próximo a 0,10 e variação considerável no `CFI robust`.",
        "",
        "---",
        "",
        "## 3. Análise Fatorial Confirmatória (CHYPS-V BR)",
        "",
        "### 3.1 Adequação da amostra e comparação de modelos",
        "",
        "Testamos três hipóteses concorrentes para a estrutura latente dos 20 itens da CHYPS-V BR, além de cinco cenários de sensibilidade para avaliar o impacto das decisões de limpeza dos dados (inclusão de menores, remoção de duplicatas, remoção de respondentes com os 20 itens idênticos e não aplicação do filtro `TR1`):",
        "",
        "- **Bifactor ortogonal (`df = 150`):** modelo principal de Price (2025a), onde um fator geral $g$ explica a variância compartilhada por todos os itens e quatro fatores específicos ortogonais explicam a variância residual de cada subescala.",
        "- **4 fatores correlacionados (`df = 164`):** modelo clássico de subescalas sem fator geral explícito, onde os quatro fatores se correlacionam livremente.",
        "- **1 fator unidimensional (`df = 170`):** modelo nulo substantivo, que assume que todos os 20 itens medem apenas um único construto indiferenciado.",
        "",
        "```mermaid",
        "flowchart TB",
        "    G((\"Fator Geral g\\nHipersensibilidade Visual\"))",
        "    B[\"Brilho\\nQ3, Q7, Q9, Q14, Q19\"]",
        "    P[\"Padrão\\nQ1, Q5, Q12, Q15, Q20\"]",
        "    E[\"Estroboscópico\\nQ2, Q6, Q10, Q16, Q18\"]",
        "    I[\"IVE\\nQ4, Q8, Q11, Q13, Q17\"]",
        "    G -->|\"20 cargas livres\"| B",
        "    G --> P",
        "    G --> E",
        "    G --> I",
        "    FB((\"Específico Brilho\")) -->|\"5 cargas\"| B",
        "    FP((\"Específico Padrão\")) -->|\"5 cargas\"| P",
        "    FE((\"Específico Estrobo.\")) -->|\"5 cargas\"| E",
        "    FI((\"Específico IVE\")) -->|\"5 cargas\"| I",
        "    NOTE[\"Fatores ortogonais: 190 correlações − 40 cargas livres = 150 df\"]",
        "    classDef g fill:#eeeeee,stroke:#555555,color:#111111;",
        "    classDef b fill:#fff3b0,stroke:#b8a000,color:#111111;",
        "    classDef p fill:#c8e6c9,stroke:#2e7d32,color:#111111;",
        "    classDef e fill:#f8bbd0,stroke:#ad1457,color:#111111;",
        "    classDef i fill:#bbdefb,stroke:#1565c0,color:#111111;",
        "    classDef n fill:#ffffff,stroke:#999999,stroke-dasharray:4 4,color:#333333;",
        "    class G g;",
        "    class B,FB b;",
        "    class P,FP p;",
        "    class E,FE e;",
        "    class I,FI i;",
        "    class NOTE n;",
        "```",
        "",
        f"- **Adequação fatorial prévia (matriz policórica, $N = {cfa_prim['n']}$):** KMO global = **{fmt_num(cfa_prim['adequacy']['kmo_overall'], 3)}** (MSA individual entre {fmt_num(min(cfa_prim['adequacy']['kmo_per_item'].values()), 3)} e {fmt_num(max(cfa_prim['adequacy']['kmo_per_item'].values()), 3)} — todos acima de 0,86); teste de esfericidade de Bartlett $\\chi^2({cfa_prim['adequacy']['bartlett_df']}) = {fmt_num(cfa_prim['adequacy']['bartlett_chisq'], 1)}$, $p < 0,001$. Os dados são altamente adequados à modelagem fatorial.",
        "",
        "| Cenário / Modelo | N | Solução própria | df | χ²/df (bruto / scaled) | CFI scaled | TLI scaled | RMSEA scaled | CFI robust | TLI robust | RMSEA robust [IC 90%] | SRMR | SRMR/R̄² |",
        "|---|---:|---|---:|---|---:|---:|---:|---:|---:|---|---:|---:|",
    ]

    scenario_labels = [
        ("primary", "Primária"),
        ("adults_only", "Adultos (≥ 18)"),
        ("with_duplicates", "Com duplicatas"),
        ("no_identical_20", "Sem idênticos-20"),
        ("without_tr1_filter", "Sem filtro TR1"),
    ]
    model_labels = [
        ("bifactor", "Bifactor ortogonal"),
        ("four_factor_correlated", "4 fatores correlacionados"),
        ("one_factor", "1 fator (unidimensional)"),
    ]
    for sc_key, sc_name in scenario_labels:
        sc_obj = cfa["scenarios"][sc_key]
        n_sc = sc_obj["n"]
        for m_key, m_name in model_labels:
            if sc_key not in ("primary", "adults_only") and m_key == "one_factor":
                continue
            m = sc_obj[m_key]
            fm = m.get("fit_measures", {})
            proper_txt = "Sim" if m.get("proper_solution") else ("Não (Heywood)" if m.get("heywood") else "Não")
            rmsea_r = fmt_num(fm.get("rmsea.robust"))
            if fm.get("rmsea.ci.lower.robust") is not None and fm.get("rmsea.ci.upper.robust") is not None:
                rmsea_r += f" [{fmt_num(fm.get('rmsea.ci.lower.robust'), 2)}–{fmt_num(fm.get('rmsea.ci.upper.robust'), 2)}]"
            lines.append(
                f"| {sc_name} — {m_name} | {n_sc} | {proper_txt} | {fm.get('df', '—')} | "
                f"{fmt_num(fm.get('chisq_df'), 2)} / {fmt_num(fm.get('chisq_df_scaled'), 2)} | "
                f"{fmt_num(fm.get('cfi.scaled'))} | {fmt_num(fm.get('tli.scaled'))} | {fmt_num(fm.get('rmsea.scaled'))} | "
                f"{fmt_num(fm.get('cfi.robust'))} | {fmt_num(fm.get('tli.robust'))} | {rmsea_r} | "
                f"{fmt_num(fm.get('srmr'))} | {fmt_num(fm.get('srmr_over_r2'))} |"
            )

    bi_idx = cfa_prim["bifactor_indices"]
    lines += [
        "",
        "**Como interpretar os resultados da tabela acima:**",
        f"1. **Convergência alcançada com o novo N (e importância do filtro `TR1`):** No piloto anterior com $N = 180$, o bifactor não produzia solução própria. Agora, com $N = 423$ (primária) e $N = 359$ (apenas adultos), o **bifactor ortogonal (`df = 150`) convergiu com solução própria (sem casos de Heywood e sem avisos)**. Por outro lado, manter os 106 participantes que erraram `TR1` ($N = 527$) gerou um caso de Heywood (`Q10` com variância residual negativa), e excluir os 18 participantes com resposta constante nos 20 itens ($N = 405$) gerou Heywood em `Q11`. Isso valida empiricamente tanto a necessidade do filtro de compreensão `TR1` quanto a decisão de não excluir respostas uniformes sem evidência de descuido.",
        f"2. **O modelo multidimensional supera claramente o modelo unidimensional ($N = 423$):** O modelo de 1 fator apresenta ajuste inadequado (`CFI robust = 0,809`, `RMSEA robust = 0,130`, `SRMR = 0,072`). Já o bifactor e os 4 fatores correlacionados melhoram drasticamente o ajuste, com vantagem do bifactor (`CFI robust = 0,904` vs. `0,890`; `SRMR = 0,051` vs. `0,053`). Nos índices *scaled*, ambos superam folgadamente os cortes de Hu & Bentler (`CFI = 0,977`, `TLI = 0,971`, `RMSEA = 0,054`). Nos índices *robust*, `RMSEA = 0,098` reproduz exatamente o benchmark da Coorte 5 em $n = 423$ (`0,097`), enquanto `CFI = 0,904` e `TLI = 0,878` ficam abaixo do ideal ($> 0,95$), refletindo em parte maior concentração de variância no fator geral na amostra brasileira.",
        f"3. **Significado dos índices bifactor (ECV, PUC e $\\omega_h$):** Na amostra primária ($N = 423$), obtivemos **ECV = {fmt_num(bi_idx['ecv'])}**, **PUC = {fmt_num(bi_idx['puc'])}**, **$\\omega_h = {fmt_num(bi_idx['omega_h'])}$** e **$\\omega_t = {fmt_num(bi_idx['omega_t'])}$**. Em termos psicométricos, isso indica que cerca de **80% da variância comum** dos itens deve-se ao fator geral de hipersensibilidade visual ($g$), e mais de 91% da variância do escore total reflete esse fator geral (Price encontrou $\\text{{ECV}} = 0,64\\text{{–}}0,71$). Na prática, isso justifica plenamente o uso do **escore total da CHYPS-V BR** como medida robusta de hipersensibilidade visual geral, ao mesmo tempo em que mostra que os fatores específicos de **Brilho** e **Padrão** acrescentam informação distinta acima de $g$.",
        "",
        "![Cargas padronizadas do Bifactor](figures/fig01_cfa_loadings_comparison.png)",
        "",
        "### 3.2 Cargas fatoriais e diagnósticos de itens (N = 423)",
        "",
        "A tabela abaixo detalha o comportamento individual de cada um dos 20 itens: média e desvio-padrão na escala de 0–3, percentual de respostas no piso zero (`% Chão`), correlação do item com os demais 4 itens de sua subescala (`r item-resto`, esperado $> 0,30$), consistência interna da subescala caso o item fosse removido (`α sem item`), e as cargas padronizadas obtidas na AFC bifactor ($\\lambda_g$ e $\\lambda_{\\text{esp}}$), na AFC de 4 fatores correlacionados ($\\lambda$) e na Tabela S9 de Price et al. (2025a).",
        "",
        "| Item | Subescala | Média (DP) | % Chão (0) | r item-resto | α sem item | Bifactor λ_g | Bifactor λ_esp (p) | 4-Fatores λ | Price S9 (g / esp) |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]

    bi_map = {r["item"]: r for r in bi_loadings}
    f4_map = {r["rhs"]: r for r in f4_loadings}
    diag_map = {r["item"]: r for r in item_diag}
    for i in range(1, 21):
        q = f"Q{i}"
        d = diag_map[q]
        b = bi_map[q]
        f4 = f4_map[q]
        p_sp = float(b["pvalue_spec"])
        lines.append(
            f"| {q} | {SUBSCALE_PT[b['subscale']]} | {fmt_num(float(d['mean']), 2)} ({fmt_num(float(d['sd']), 2)}) | "
            f"{fmt_num(float(d['pct_floor']), 1)}% | {fmt_num(float(d['item_rest_r']), 2)} | {fmt_num(float(d['alpha_if_dropped']), 3)} | "
            f"{fmt_num(float(b['est.std_g']), 3)} | {fmt_num(float(b['est.std_spec']), 3)} ({fmt_p(p_sp)}) | "
            f"{fmt_num(float(f4['est.std']), 3)} | {fmt_num(float(b['s9_g']), 2)} / {fmt_num(float(b['s9_spec']), 2)} |"
        )

    lines += [
        "",
        "**Correlações entre fatores no modelo de 4 fatores correlacionados ($N = 423$):** " +
        ", ".join(
            f"{SUBSCALE_PT[r['lhs']]}–{SUBSCALE_PT[r['rhs']]} = {fmt_num(float(r['est.std']), 3)}"
            for r in f4_corr
        ) + ".",
        "",
        "**Diagnóstico dos itens:**",
        "- **Fator geral ($g$):** Todos os 20 itens superaram o limiar de $0,45$ adotado por Price ($0,524$ a $0,805$, $p < 0,001$), confirmando excelente convergência sobre o construto global.",
        "- **Fatores específicos:** Todos os 5 itens de **Brilho** ($\\lambda_{\\text{esp}} = 0,232\\text{–}0,519$, $p < 0,001$) e todos os 5 itens de **Padrão** ($\\lambda_{\\text{esp}} = 0,263\\text{–}0,536$, $p < 0,001$) mantiveram cargas específicas estatisticamente significativas. Já em **Estroboscópico** e **IVE**, após extrair $g$, as cargas específicas apresentaram erros-padrão elevados e não atingiram significância — comportamento explicado diretamente pelas altíssimas correlações latentes entre Padrão–IVE ($0,908$) e Estroboscópico–IVE ($0,899$) no modelo de 4 fatores.",
        "- **Atenção especial ao item `Q11` (*lugares desorganizados*) e `Q8` (*cores brilhantes → dor de cabeça*):** O `Q11` teve a menor carga no modelo de 4 fatores ($0,542$) e menor correlação item–resto ($0,47$), ainda assim acima do mínimo aceitável ($> 0,30$). Já o `Q8` repetiu exatamente o padrão observado na Tabela S9 de Price: carga altíssima em $g$ ($0,805$; Price: $0,88$) e carga específica praticamente nula no IVE ($-0,055$; Price: $0,01$), mostrando que dor de cabeça com cores brilhantes reflete mais sensibilidade visual geral do que especificidade de ambientes complexos.",
        "",
        "### 3.3 Estatísticas descritivas e fidedignidade (N = 423)",
        "",
        "Abaixo comparamos a distribuição dos escores (0–60 no total; 0–15 por subescala) e os coeficientes de fidedignidade (consistência interna) no CHYPS-V BR frente aos valores publicados por Price et al. (2025a, $n = 2591$). A coluna `Média/item` divide a média da subescala por 5 (ou por 20 no total) para colocar todas as escalas na mesma régua de 0 a 3.",
        "",
        "| Escala | Itens | Média (DP) | Mediana [Q1–Q3] | % Escore 0 | Média/item | α [IC 95% bootstrap] | α ordinal | ω (AFC) | Price α / ω |",
        "|---|---:|---:|---|---:|---:|---|---:|---:|---|",
    ]
    price_rel = {
        "Total": "0,94 / 0,94",
        "Brightness": "0,89 / 0,84*",
        "Pattern": "0,84 / 0,90*",
        "Strobing": "0,88 / 0,88",
        "IVE": "0,85 / 0,86",
    }
    rel = cfa_prim["reliability_and_scales"]
    for sname in ["Total", "Brightness", "Pattern", "Strobing", "IVE"]:
        r = rel[sname]
        label = "Total" if sname == "Total" else SUBSCALE_PT[sname]
        lines.append(
            f"| {label} | {r['n_items']} | {fmt_num(r['mean'], 2)} ({fmt_num(r['sd'], 2)}) | "
            f"{fmt_num(r['median'], 1)} [{fmt_num(r['q25'], 1)}–{fmt_num(r['q75'], 1)}] | "
            f"{fmt_num(r['floor_pct'], 1)}% | {fmt_num(r['mean_per_item'], 2)} | "
            f"{fmt_num(r['cronbach_alpha'], 3)} [{fmt_num(r['alpha_ci95_low'], 3)}–{fmt_num(r['alpha_ci95_high'], 3)}] | "
            f"{fmt_num(r['ordinal_alpha'], 3)} | {fmt_num(r['mcdonald_omega_cfa'], 3)} | {price_rel[sname]} |"
        )

    lines += [
        "",
        "*Nota: Nos artigos originais de Price, a Tabela 4 de 2025a e a Seção 2.2.2 de 2025b invertem os valores de α entre Brilho e Padrão (0,84 e 0,89).* No CHYPS-V BR, observa-se a mesma hierarquia de endosso descrita por Price: **Brilho** é o fator mais endossado (`média/item = 1,27`), seguido por **Estroboscópico** (`0,86`), enquanto **IVE** (`0,54`) e **Padrão** (`0,48`) concentram mais respostas zero (efeito-chão de 27,7% e 32,4%). Em fidedignidade, o escore total atinge nível excelente ($\\alpha = 0,925$, $\\alpha_{\\text{ordinal}} = 0,954$, $\\omega = 0,966$) e todas as subescalas atingem $\\omega \\ge 0,845$ e $\\alpha_{\\text{ordinal}} \\ge 0,844$; apenas o $\\alpha$ clássico de IVE (`0,744`) fica em faixa razoável, reflexo da forte assimetria ordinal e da carga mais baixa de `Q11`.",
        "",
        "---",
        "",
        "## 4. Replicação de Price et al. (2025b) — Subtipos Transdiagnósticos",
        "",
        "Seguindo a metodologia de Price et al. (2025b, *Vision Research* 234, 108640), a investigação transdiagnóstica ocorre em **dois estágios complementares**:",
        "1. **Estágio 1 (escores $z$ brutos):** mede a *experiência clínica real* de pessoas com cada diagnóstico em comparação a controles sem diagnósticos, mantendo as comorbidades naturais.",
        "2. **Estágio 2 (regressões múltiplas):** controla estatisticamente a coocorrência entre condições (e a idade) para isolar o quanto cada rótulo diagnóstico **contribui de forma única** para cada subtipo de hipersensibilidade visual.",
        "",
        "### 4.1 Grupos clínicos/neurodivergência e escores z contra controles (Price Fig. 1)",
        "",
        f"Os escores brutos de cada grupo foram padronizados em escores $z$ contra o grupo de referência sem diagnósticos (`Nenhum` exclusivo, $n = {tr_prim['n_controls_nenhum_only']}$; média total = {fmt_num(tr_prim['control_stats']['CHYPS_Total']['mean'], 2)}, DP = {fmt_num(tr_prim['control_stats']['CHYPS_Total']['sd'], 2)}). Um valor de $z = 0$ equivale exatamente à média dos controles; valores positivos indicam quantos desvios-padrão o grupo se situa acima dos controles.",
        "",
        "Adotando o limiar de poder estatístico de Price ($n > 23$ para $\\alpha = 0,01$, poder = $0,80$ e tamanho de efeito pequeno):",
        f"- **Grupos com poder amostral ($n \\ge 23$):** Distress ($n = 107$), TDAH ($n = 48$), Fear ($n = 47$), Migrânea ($n = 35$) e TEA ($n = 23$).",
        "- **Grupos exploratórios ($n < 23$, descritivos apenas):** Patologia Alimentar ($n = 6$), Dislexia ($n = 5$), Fibromialgia ($n = 5$), Sinestesia ($n = 3$), PPPD ($n = 1$) e Dispraxia ($n = 0$).",
        "",
        "| Grupo | n | Brilho z [IC 95%] | Padrão z [IC 95%] | Estrobo z [IC 95%] | IVE z [IC 95%] | Total z (d de Cohen) | p máximo (Welch Holm, 4 subescalas) |",
        "|---|---:|---|---|---|---|---|---|",
    ]

    z_by_grp: dict[str, dict[str, dict]] = {}
    for r in z_rows:
        z_by_grp.setdefault(r["group"], {})[r["subscale"]] = r

    ordered_groups = ["Distress", "ADHD", "Fear", "Migraine", "Autism", "Eating_Pathology", "Dyslexia", "Fibromyalgia", "Synaesthesia", "PPPD"]
    grp_pt = {
        "Distress": "Distress (HiTOP)",
        "ADHD": "TDAH (ADHD)",
        "Fear": "Fear (HiTOP)",
        "Migraine": "Migrânea",
        "Autism": "TEA (Autism)",
        "Eating_Pathology": "Patologia Alimentar (HiTOP)*",
        "Dyslexia": "Dislexia*",
        "Fibromyalgia": "Fibromialgia*",
        "Synaesthesia": "Sinestesia*",
        "PPPD": "PPPD*",
    }
    for g in ordered_groups:
        if g not in z_by_grp:
            continue
        gd = z_by_grp[g]
        n_g = int(gd["Brightness"]["n"])
        cells = []
        for sc in SUBSCALE_ORDER:
            r = gd[sc]
            if n_g > 1:
                cells.append(f"{fmt_num(float(r['z_mean']), 2)} [{fmt_num(float(r['z_ci95_low']), 2)}, {fmt_num(float(r['z_ci95_high']), 2)}]")
            else:
                cells.append(f"{fmt_num(float(r['z_mean']), 2)}")
        tot = gd["CHYPS_Total"]
        tot_txt = f"{fmt_num(float(tot['z_mean']), 2)} ({fmt_num(float(tot['cohens_d_vs_ctrl']), 2)})" if n_g > 1 else fmt_num(float(tot["z_mean"]), 2)
        if gd["Brightness"]["powered_n23"] == "TRUE":
            max_p = max(float(gd[sc]["welch_p_holm_powered"]) for sc in SUBSCALE_ORDER)
            p_txt = fmt_p(max_p)
        else:
            p_txt = "Exploratório (n < 23)"
        lines.append(f"| {grp_pt[g]} | {n_g} | {' | '.join(cells)} | {tot_txt} | {p_txt} |")

    lines += [
        "",
        "**Leitura dos perfis transdiagnósticos (Fig. 2 e Fig. 3):**",
        "- **Elevação universal nos quatro fatores:** Todos os 5 grupos com poder estatístico apresentaram escores significativamente superiores aos controles nas **quatro subescalas** simultaneamente ($p_{\\text{Holm}} \\le 0,002$, tamanhos de efeito de médios a muito grandes: $d = 0,75$ a $1,66$ no escore total). Esse resultado replica diretamente a tese central de Price et al. (2025b): a hipersensibilidade visual em todas as suas dimensões é um fenômeno **transdiagnóstico**, presente tanto em neurodivergências (TEA, TDAH) quanto em neurologia (migrânea) e saúde mental (Distress, Fear).",
        "- **Padrões relativos por subescala:** Assim como em Price Fig. 1, o **TDAH** exibe predomínio relativo em **IVE** ($z = +0,98$) e **Brilho** ($+0,90$), enquanto **Distress** e **Fear** apresentam perfis mais isométricos (equilibrados entre os quatro fatores, com discreta elevação em IVE). No **TEA**, os quatro fatores são os mais elevados entre os grupos com poder ($z = +1,26$ a $+1,72$), com destaque para Padrão e Brilho (em Price, IVE era ligeiramente maior). Na **Migrânea**, Brilho ($+1,26$) e Padrão ($+1,16$) sobressaem discretamente.",
        "- **Comorbidade (matriz $\\phi$):** Como esperado na literatura e nos dados de Price (Fig. 2), há coocorrência moderada entre os grupos — especialmente **Distress–Fear** ($\\phi = 0,33$), **TEA–Distress** ($\\phi = 0,22$), **Distress–Migrânea** ($\\phi = 0,20$) e **TEA–Fear** ($\\phi = 0,18$) —, o que motiva as regressões do Estágio 2 para separar efeitos próprios de efeitos compartilhados.",
        "",
        "![Escores z por grupo clínico](figures/fig02_zscores_radar.png)",
        "",
        "![Matriz de comorbidade phi](figures/fig03_comorbidity_phi.png)",
        "",
        "### 4.2 Regressões múltiplas controlando por comorbidade e idade (Price Tabela 1)",
        "",
        f"Foram ajustadas 4 regressões lineares múltiplas (*forced entry*, $N = {tr_prim['n_diag_complete']}$) prevendo o escore bruto (0–15) de cada subescala a partir dos 5 grupos com $n \\ge 23$ e da idade exata. Cada coeficiente **$B$** representa o ganho esperado em pontos daquela subescala quando o participante relata aquela condição, mantendo todas as outras condições e a idade constantes.",
        "",
        f"Verificação de pressupostos: a multicolinearidade foi baixa em todos os modelos (máximo VIF = **1,187**, muito abaixo do limiar de 5). Como os resíduos apresentaram desvio de normalidade (Shapiro-Wilk $p < 0,001$) e heterocedasticidade (Breusch-Pagan $p \\le 0,008$) devido ao efeito-chão das escalas, reportamos lado a lado os erros-padrão clássicos (**EP**) e os erros-padrão robustos (**EP HC3**).",
        "",
        "| Subescala | F(6, 401) | R² | R² ajust. | p global |",
        "|---|---:|---:|---:|---|",
    ]
    for sc in SUBSCALE_ORDER:
        st = tr_prim["regression_powered_stats"][sc]
        lines.append(f"| {SUBSCALE_PT[sc]} ({sc}) | {fmt_num(st['f_stat'], 2)} | {fmt_num(st['r2'], 3)} | {fmt_num(st['adj_r2'], 3)} | {fmt_p(st['p_value'])} |")

    lines += [
        "",
        "| Preditor | Brilho B [EP / EP HC3] (p / p HC3) | Padrão B [EP / EP HC3] (p / p HC3) | Estrobo B [EP / EP HC3] (p / p HC3) | IVE B [EP / EP HC3] (p / p HC3) |",
        "|---|---|---|---|---|",
    ]
    reg_map = {(r["subscale"], r["term"]): r for r in reg_pow}
    pred_names = [
        ("ADHD", "TDAH (n=48)"),
        ("Autism", "TEA (n=23)"),
        ("Distress", "Distress (n=107)"),
        ("Fear", "Fear (n=47)"),
        ("Migraine", "Migrânea (n=35)"),
        ("age_exact", "Idade (anos)"),
    ]
    for term_key, term_lbl in pred_names:
        row_cells = []
        for sc in SUBSCALE_ORDER:
            r = reg_map[(sc, term_key)]
            est = float(r["estimate"])
            se = float(r["se"])
            se3 = float(r["se_hc3"])
            p = float(r["p_value"])
            p3 = float(r["p_hc3"])
            star = "*" if p < 0.05 else ""
            star3 = "†" if p3 < 0.05 else ""
            row_cells.append(f"{fmt_num(est, 2)}{star}{star3} [{fmt_num(se, 2)} / {fmt_num(se3, 2)}] ({fmt_p(p)} / {fmt_p(p3)})")
        lines.append(f"| {term_lbl} | {' | '.join(row_cells)} |")

    lines += [
        "",
        "*Nota: `*` indica $p < 0,05$ (OLS padrão); `†` indica $p < 0,05$ (HC3 robusto). Os losangos na Figura 4 mostram os coeficientes publicados por Price et al. (2025b, Tabela 1) como referência visual.*",
        "",
        "**Como interpretar as regressões (e o dilema comorbidade vs. experiência clínica):**",
        "- **Explicação de variância equivalente à original:** Os quatro modelos foram altamente significativos ($p < 10^{-10}$) e explicaram de **14,3% a 19,0%** da variância ($R^2$), praticamente idêntico aos **15% a 19%** relatados por Price et al. (2025b).",
        "- **Preditores únicos mais consistentes:** **Migrânea** ($B = 1,21\\text{–}3,23$), **Fear** ($B = 1,84\\text{–}2,02$) e **TEA** ($B = 1,38\\text{–}2,91$; $p = 0,023$ / HC3 $0,057$ em IVE) mantiveram contribuições únicas robustas em praticamente todos os fatores, em consonância com a literatura que aponta TEA e migrânea entre os preditores mais fortes da Tabela 1 de Price.",
        "- **O caso de TDAH e Distress:** No Estágio 1 (escores $z$), tanto TDAH quanto Distress tinham elevação clara nos 4 fatores; após controlar pelas demais condições na regressão, **TDAH** manteve predição única significativa apenas em **IVE** ($B = +1,34, p = 0,002$) e **Brilho** ($B = +1,89, p = 0,001$), e **Distress** manteve predição única significativa apenas em **IVE** ($B = +0,88, p = 0,009$). Como discutem Price et al. (2025b, §4.2 e §5), isso **não significa** que pessoas com TDAH ou depressão/TAG não sintam desconforto com padrões ou luzes piscantes — significa que, estatisticamente, parte dessa variância é compartilhada com comorbidades frequentes como Fear e TEA. Por isso, escores $z$ e regressões devem ser sempre lidos em conjunto.",
        "",
        "![Coeficientes de regressão vs. Price Table 1](figures/fig04_regression_coefficients.png)",
        "",
        "### 4.3 Análises de sensibilidade (apenas adultos, todos os grupos observados e controle por sexo)",
        "",
        "Para verificar se os achados da regressão dependem de escolhas analíticas ou variáveis de confusão, rodamos três especificações adicionais:",
        "",
        "1. **Apenas adultos ($N = 347$ com status diagnóstico, 193 controles):** O padrão transdiagnóstico mantém-se idêntico: todos os 5 grupos principais permanecem significativamente elevados em todas as 4 subescalas, e os modelos de regressão explicam $R^2 = 0,153$–$0,197$ ($p < 10^{-9}$).",
        "2. **Inclusão de grupos exploratórios ($n \\ge 3$, 10 preditores, $N = 408$):** $R^2 = 0,149$–$0,196$, mantendo os coeficientes dos 5 grupos principais estáveis (VIF máximo = 1,220).",
        "3. **Controle adicional por sexo biológico ($N = 405$):** O sexo feminino associou-se fortemente a maiores escores nas 4 subescalas (Brilho $B = +1,98$, Padrão $+1,60$, Estroboscópico $+2,66$, IVE $+1,75$, todos $p < 10^{-6}$), elevando o $R^2$ para **0,227–0,255**. Sob controle por sexo, **TDAH** (Brilho $B = 2,07$, IVE $B = 1,49$, $p \\le 0,0003$), **TEA** ($B = 1,51$–$3,06$, $p < 0,01$) e **Fear** ($B = 1,61$–$1,75$, $p < 0,004$) mantiveram predição única significativa; já em **Migrânea** (condição mais prevalente em mulheres), o coeficiente para IVE atenuou-se ($B = 1,21 \\to 0,64, p = 0,186$).",
        "",
        "---",
        "",
        "## 5. Síntese Comparativa: O que Replicou e Onde Há Divergências",
        "",
        "| Aspecto | Price et al. (2025a / 2025b) | Nossa replicação (CHYPS-V BR, N = 423) | Concordância |",
        "|---|---|---|---|",
        "| Convergência da AFC bifactor (`df = 150`) | Solução própria ($n = 909$ / $1817$) | Solução própria em $N = 423$ e $N = 359$ | **Sim** |",
        "| Ajuste da AFC bifactor | CFI robust 0,95; TLI 0,93; RMSEA 0,09; SRMR 0,03 | Scaled CFI 0,977, RMSEA 0,054; Robust CFI 0,904, RMSEA 0,098, SRMR 0,051 | **Parcial** (RMSEA/SRMR próximos; CFI robust menor) |",
        "| Força do fator geral vs. específicos | ECV 0,64–0,71; todos os 4 específicos > 0,30 (exceto Q8) | ECV 0,80, $\\omega_h = 0,92$; Brilho e Padrão sólidos; Estrobo/IVE colapsam em $g$ | **Parcial** (g mais dominante no BR) |",
        "| Consistência interna (α / ω) | Total 0,94; subescalas 0,84–0,90 | Total 0,925 / 0,966; subescalas ω = 0,845–0,914 (IVE α = 0,744) | **Sim** (IVE α menor por Q11) |",
        "| Elevação transdiagnóstica (escores z) | Todos os 4 fatores elevados em todos os grupos | Todos os 4 fatores elevados em todos os 5 grupos ($p_{\\text{Holm}} \\le 0,002$) | **Sim (replicado)** |",
        "| Padrão por condição (Fig. 1) | IVE dominante em TDAH, TEA, Dislexia; isométrico em Distress/Fear | IVE dominante em TDAH; isométrico c/ leve IVE em Distress/Fear; Padrão/Brilho altos em TEA/Migrânea | **Parcial** |",
        "| Regressões múltiplas (Tabela 1) | $R^2 = 0,15$–$0,19$; TEA e Migrânea em todos os fatores; TDAH só IVE | $R^2 = 0,14$–$0,19$; Fear, Migrânea e TEA fortes; TDAH em IVE e Brilho; Distress em IVE | **Substancial** |",
        "| Grupos ausentes / subamostrados | 11 grupos com $n \\ge 24$ (incl. PPPD $n=93$, Fibromialgia $n=96$) | 5 grupos com $n \\ge 23$; Dislexia (5), Fibromialgia (5), Sinestesia (3), PPPD (1), Dispraxia (0) | **Limitação de amostra** |",
        "",
        "---",
        "",
        "## 6. Limitações e Reprodutibilidade",
        "",
        "1. **Composição e tamanho dos grupos clínicos:** Cinco dos onze grupos de Price et al. (2025b) ainda têm $n < 23$ nesta coleta (Dislexia, Fibromialgia, Patologia Alimentar, Sinestesia, PPPD, Dispraxia), impossibilitando testar sua contribuição única na regressão sem risco de baixo poder estatístico.",
        "2. **Perfil etário e inclusão de menores:** Nossa amostra é substancialmente mais jovem (mediana 24,4 anos vs. média 58,1 anos em Price) e inclui 64 participantes $< 18$ anos; contudo, a análise de sensibilidade apenas em adultos ($N = 359$) reproduziu integralmente tanto a AFC quanto os resultados transdiagnósticos.",
        "3. **Pergunta de compreensão (`TR1`) e ausência de item de atenção:** Nossa plataforma oferece 1 tentativa em `TR1` (vs. 2 tentativas em Price) e não possui item de atenção separado (*\"marque Strongly Agree\"*).",
        "4. **Assimetria e heteroscedasticidade nas regressões:** Os escores das subescalas têm efeito-chão (especialmente Padrão e IVE); os resultados críticos permanecem consistentes sob erros-padrão robustos HC3 (exceto `Autism` em IVE, $p = 0,023 \\to 0,057$, e `Migraine` em IVE quando controlado por sexo).",
        "5. **Diagnósticos autorrelatados:** Assim como em Price et al. (2025b), as condições em `QS10` baseiam-se em autorrelato/autoidentificação, sem confirmação clínica em prontuário.",
        "",
        "### Reprodução local com `uv` (entrada privada fora do Git)",
        "",
        "O projeto gerencia dependências Python via [`uv`](https://docs.astral.sh/uv/) (`cardiff-translation/pyproject.toml` e `uv.lock`). A partir da pasta `cardiff-translation/` (com R e `lavaan` disponíveis):",
        "",
        "```bash",
        "cd cardiff-translation",
        "uv sync",
        "",
        "uv run python scripts/prepare_chyps_replication.py \\",
        "  --input /caminho/privado/fora-do-git/questionnaire_3_report.json \\",
        "  --workdir /caminho/privado/fora-do-git/chyps_work \\",
        "  --summary-out results/chyps-cfa-replication/prep_summary.json",
        "",
        "Rscript scripts/run_chyps_cfa.R \\",
        "  /caminho/privado/fora-do-git/chyps_work \\",
        "  \"docs/osfstorage-archive/Price CHYPS Cohort 5.sav\" \\",
        "  results/chyps-cfa-replication",
        "",
        "Rscript scripts/run_price_transdiagnostic.R \\",
        "  /caminho/privado/fora-do-git/chyps_work \\",
        "  results/chyps-cfa-replication",
        "",
        "uv run python scripts/build_chyps_replication_report.py \\",
        "  --out-dir results/chyps-cfa-replication",
        "```",
        "",
        "### Referências",
        "- Kotov, R., et al. (2017). The Hierarchical Taxonomy of Psychopathology (HiTOP): A dimensional alternative to traditional nosologies. *Journal of Abnormal Psychology*, 126(4), 454–477. https://doi.org/10.1037/abn0000258",
        "- Price, A., Sumner, P., & Powell, G. (2025a). Understanding the subtypes of visual hypersensitivity: Four coherent factors and their measurement with the Cardiff Hypersensitivity Scale (CHYPS). *Vision Research*, 233, 108610. https://doi.org/10.1016/j.visres.2025.108610",
        "- Price, A., Sumner, P., & Powell, G. (2025b). The subtypes of visual hypersensitivity are transdiagnostic across neurodivergence, neurology and mental health. *Vision Research*, 234, 108640. https://doi.org/10.1016/j.visres.2025.108640",
        "- Shi, D., Maydeu-Olivares, A., & DiStefano, C. (2018). The relationship between the standardized root mean square residual and model misspecification in factor analysis models. *Multivariate Behavioral Research*, 53(5), 676–694. https://doi.org/10.1080/00273171.2018.1476221",
        "",
    ]
    return "\n".join(lines)


def write_checksums(out_dir: Path) -> None:
    checksums = {}
    for p in sorted(out_dir.rglob("*")):
        if p.is_file() and p.name != "checksums.json":
            rel = p.relative_to(out_dir).as_posix()
            checksums[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    (out_dir / "checksums.json").write_text(json.dumps(checksums, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()

    out_dir = args.out_dir
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    plot_cfa_loadings(out_dir, fig_dir)
    plot_zscores_radar(out_dir, fig_dir)
    plot_comorbidity_phi(out_dir, fig_dir)
    plot_regressions(out_dir, fig_dir)

    report_md = build_markdown_report(out_dir)
    (out_dir / "report.md").write_text(report_md, encoding="utf-8")
    report_html = render_interactive_html(out_dir)
    (out_dir / "report.html").write_text(report_html, encoding="utf-8")
    write_checksums(out_dir)
    print(f"Generated figures, report.md, report.html, and checksums.json in {out_dir}")


if __name__ == "__main__":
    main()
