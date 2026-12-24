"""Prepare anonymized CHYPS-V BR analysis datasets outside Git for CFA and Price replication."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

CORRECT_TR1 = "Dor física, cansaço ou tensão dentro ou ao redor dos olhos ou da cabeça"

LIKERT_MAP = {
    "quase nunca": 0,
    "ocasionalmente": 1,
    "frequentemente": 2,
    "quase sempre": 3,
}

SUBSCALES = {
    "Brightness": ["Q3", "Q7", "Q9", "Q14", "Q19"],
    "Pattern": ["Q1", "Q5", "Q12", "Q15", "Q20"],
    "Strobing": ["Q2", "Q6", "Q10", "Q16", "Q18"],
    "IVE": ["Q4", "Q8", "Q11", "Q13", "Q17"],
}

# Exact mapping to Price et al. (2025, Vision Research 234, 108640) groups
PRICE_GROUPS = {
    "ADHD": {"Transtorno do Déficit de Atenção com Hiperatividade (TDAH)"},
    "Autism": {"Transtorno do Espectro Autista (TEA)"},
    "Dyslexia": {"Dislexia"},
    "Dyspraxia": {"Dispraxia"},
    "Fibromyalgia": {"Fibromialgia"},
    "Migraine": {"Enxaqueca ou Migrânea"},
    "PPPD": {"Tontura Subjetiva Crónica (PPPD)", "Tontura Subjetiva Crônica (PPPD)"},
    "Synaesthesia": {"Sinestesia"},
    "Distress": {
        "Depressão",
        "Transtorno de Ansiedade Generalizada (TAG)",
        "Transtorno de Estresse Pós-Traumático (TEPT)",
        "Transtorno de Personalidade Borderline",
    },
    "Fear": {
        "Transtorno Obsessivo-Compulsivo (TOC)",
        "Transtorno do Pânico",
        "Agorafobia",
        "Ansiedade Social",
    },
    "Eating_Pathology": {
        "Anorexia",
        "Transtorno da Compulsão Alimentar Periódica (TCAP)",
        "Bulimia",
    },
}

RAW_DIAGNOSES = {
    "TDAH": "Transtorno do Déficit de Atenção com Hiperatividade (TDAH)",
    "TEA": "Transtorno do Espectro Autista (TEA)",
    "Dislexia": "Dislexia",
    "Dispraxia": "Dispraxia",
    "Fibromialgia": "Fibromialgia",
    "Enxaqueca": "Enxaqueca ou Migrânea",
    "PPPD": "Tontura Subjetiva Crónica (PPPD)",
    "Sinestesia": "Sinestesia",
    "Depressao": "Depressão",
    "TAG": "Transtorno de Ansiedade Generalizada (TAG)",
    "TEPT": "Transtorno de Estresse Pós-Traumático (TEPT)",
    "TOC": "Transtorno Obsessivo-Compulsivo (TOC)",
    "Panico": "Transtorno do Pânico",
    "Agorafobia": "Agorafobia",
    "Ansiedade_Social": "Ansiedade Social",
    "Anorexia": "Anorexia",
    "TCAP": "Transtorno da Compulsão Alimentar Periódica (TCAP)",
    "Bulimia": "Bulimia",
    "Esquizofrenia": "Esquizofrenia",
}


def norm(text: str | None) -> str:
    return " ".join(unicodedata.normalize("NFC", str(text or "")).split()).casefold()


def private_path(path: Path) -> Path:
    resolved = path.resolve()
    probe = resolved if resolved.is_dir() else resolved.parent
    probe.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["git", "-C", str(probe), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        raise ValueError(
            f"Private inputs and individual-level outputs must stay outside every Git checkout: {resolved}"
        )
    return resolved


def parse_age_at_submission(birth_raw: str | None, submitted_at: str) -> tuple[float | None, int | None, str]:
    raw = str(birth_raw or "").strip()
    dob = None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            dob = datetime.strptime(raw, fmt).date()
            break
        except ValueError:
            continue
    if dob is None:
        return None, None, "birth_unparsed"
    try:
        sub_date = datetime.fromisoformat(str(submitted_at).replace("Z", "+00:00")).date()
    except ValueError:
        return None, None, "submission_unparsed"
    years_completed = sub_date.year - dob.year - ((sub_date.month, sub_date.day) < (dob.month, dob.day))
    age_exact = (sub_date - dob).days / 365.25
    if dob > sub_date or years_completed > 120:
        return None, None, "age_implausible"
    return round(age_exact, 4), years_completed, "valid"


def single_choice(ans_map: dict[str, dict], caption: str) -> str | None:
    entry = ans_map.get(caption)
    if not entry:
        return None
    opts = entry.get("selected_option_texts") or []
    return opts[0] if len(opts) == 1 and isinstance(opts[0], str) else None


def extract_record(sub: dict) -> dict:
    ans_map = {a.get("caption"): a for a in sub.get("answers", []) if a.get("caption")}
    tr1_raw = single_choice(ans_map, "TR1")
    tr1_ok = tr1_raw is not None and norm(tr1_raw) == norm(CORRECT_TR1)

    dob_raw = (ans_map.get("QS2") or {}).get("text_response")
    age_exact, age_years, age_status = parse_age_at_submission(dob_raw, sub.get("submitted_at", ""))

    name_norm = norm((ans_map.get("QS1") or {}).get("text_response"))
    dob_norm = norm(dob_raw)
    email_norm = norm((ans_map.get("QS3") or {}).get("text_response"))

    key_email_dob = (
        hashlib.sha256(f"{email_norm}|{dob_norm}".encode()).hexdigest()
        if email_norm and email_norm not in {"n/a", "na", "nenhum", "nao", "não"} and "@" in email_norm and dob_norm
        else None
    )
    key_name_dob = (
        hashlib.sha256(f"{name_norm}|{dob_norm}".encode()).hexdigest()
        if name_norm and dob_norm
        else None
    )

    q_scores: dict[str, int] = {}
    q_valid = True
    for i in range(1, 21):
        cap = f"Q{i}"
        opt = single_choice(ans_map, cap)
        if opt is None or norm(opt) not in LIKERT_MAP:
            q_valid = False
            break
        q_scores[cap] = LIKERT_MAP[norm(opt)]

    identical_20 = q_valid and len(set(q_scores.values())) == 1

    sex_raw = single_choice(ans_map, "QS4") or "Ausente"
    edu_raw = single_choice(ans_map, "QS8") or "Ausente"
    med_raw = single_choice(ans_map, "QS11") or "Ausente"
    f1_raw = single_choice(ans_map, "F1") or "Ausente"

    diag_opts = set((ans_map.get("QS10") or {}).get("selected_option_texts") or [])
    diag_norm_map = {norm(x): x for x in diag_opts}

    declined_diag = int(norm("Prefiro não responder") in diag_norm_map)
    has_specific_diag = any(norm(v) in diag_norm_map for v in RAW_DIAGNOSES.values())
    control_nenhum_only = int(
        (norm("Nenhum") in diag_norm_map) and not declined_diag and not has_specific_diag
    )

    group_flags = {}
    for grp, labels in PRICE_GROUPS.items():
        norm_labels = {norm(lbl) for lbl in labels}
        group_flags[grp] = int(bool(set(diag_norm_map.keys()) & norm_labels))

    raw_flags = {
        f"raw_{k}": int(norm(v) in diag_norm_map) for k, v in RAW_DIAGNOSES.items()
    }

    subscale_scores = {
        sub_name: sum(q_scores[q] for q in items) if q_valid else None
        for sub_name, items in SUBSCALES.items()
    }
    chyps_total = sum(q_scores.values()) if q_valid else None

    return {
        "submission_id": sub["submission_id"],
        "submitted_at": sub.get("submitted_at", ""),
        "tr1_ok": tr1_ok,
        "age_exact": age_exact,
        "age_years": age_years,
        "age_status": age_status,
        "key_email_dob": key_email_dob,
        "key_name_dob": key_name_dob,
        "q_valid": q_valid,
        "identical_20": int(identical_20),
        "sex": sex_raw,
        "education": edu_raw,
        "medication": med_raw,
        "f1": f1_raw,
        "declined_diag": declined_diag,
        "control_nenhum_only": control_nenhum_only,
        "any_price_condition": int(any(group_flags.values())),
        "q_scores": q_scores,
        "subscale_scores": subscale_scores,
        "chyps_total": chyps_total,
        "group_flags": group_flags,
        "raw_flags": raw_flags,
    }


def deduplicate_keep_latest(records: list[dict]) -> tuple[list[dict], int]:
    ordered = sorted(records, key=lambda r: (r["submitted_at"], r["submission_id"]))
    seen_ed: dict[str, int] = {}
    seen_nd: dict[str, int] = {}
    drop_ids: set[int] = set()
    for r in ordered:
        sid = r["submission_id"]
        if r["key_email_dob"]:
            if r["key_email_dob"] in seen_ed:
                drop_ids.add(seen_ed[r["key_email_dob"]])
            seen_ed[r["key_email_dob"]] = sid
        if r["key_name_dob"]:
            if r["key_name_dob"] in seen_nd:
                drop_ids.add(seen_nd[r["key_name_dob"]])
            seen_nd[r["key_name_dob"]] = sid
    kept = [r for r in ordered if r["submission_id"] not in drop_ids]
    return kept, len(drop_ids)


def write_anonymized_csv(records: list[dict], path: Path) -> None:
    q_cols = [f"Q{i}" for i in range(1, 21)]
    sub_cols = list(SUBSCALES.keys()) + ["CHYPS_Total"]
    grp_cols = list(PRICE_GROUPS.keys())
    raw_cols = [f"raw_{k}" for k in RAW_DIAGNOSES.keys()]
    header = [
        "row_idx",
        "age_exact",
        "age_years",
        "is_adult",
        "sex_female",
        "tr1_ok",
        "identical_20",
        "declined_diag",
        "control_nenhum_only",
        "any_price_condition",
        *q_cols,
        *sub_cols,
        *grp_cols,
        *raw_cols,
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for idx, r in enumerate(records, start=1):
            row = [
                idx,
                "" if r["age_exact"] is None else r["age_exact"],
                "" if r["age_years"] is None else r["age_years"],
                "" if r["age_years"] is None else int(r["age_years"] >= 18),
                1 if norm(r["sex"]) == "feminino" else (0 if norm(r["sex"]) == "masculino" else ""),
                int(r["tr1_ok"]),
                r["identical_20"],
                r["declined_diag"],
                r["control_nenhum_only"],
                r["any_price_condition"],
                *[r["q_scores"][q] for q in q_cols],
                *[r["subscale_scores"][s] for s in SUBSCALES.keys()],
                r["chyps_total"],
                *[r["group_flags"][g] for g in grp_cols],
                *[r["raw_flags"][rc] for rc in raw_cols],
            ]
            writer.writerow(row)


def summarize_records(records: list[dict]) -> dict:
    ages = [r["age_exact"] for r in records if r["age_exact"] is not None]
    ages_sorted = sorted(ages)
    n = len(records)
    sex_counts = Counter(r["sex"] for r in records)
    edu_counts = Counter(r["education"] for r in records)
    med_counts = Counter(r["medication"] for r in records)
    group_counts = {g: sum(r["group_flags"][g] for r in records) for g in PRICE_GROUPS}
    raw_counts = {k: sum(r["raw_flags"][f"raw_{k}"] for r in records) for k in RAW_DIAGNOSES}
    mean_age = sum(ages) / len(ages) if ages else None
    sd_age = (
        (sum((a - mean_age) ** 2 for a in ages) / (len(ages) - 1)) ** 0.5
        if len(ages) > 1 and mean_age is not None
        else None
    )
    median_age = ages_sorted[len(ages_sorted) // 2] if ages_sorted else None
    return {
        "n": n,
        "adults_n": sum(1 for r in records if r["age_years"] is not None and r["age_years"] >= 18),
        "minors_n": sum(1 for r in records if r["age_years"] is not None and r["age_years"] < 18),
        "identical_20_n": sum(r["identical_20"] for r in records),
        "age_valid_n": len(ages),
        "age_mean": round(mean_age, 2) if mean_age is not None else None,
        "age_sd": round(sd_age, 2) if sd_age is not None else None,
        "age_median": round(median_age, 2) if median_age is not None else None,
        "age_min": round(min(ages), 2) if ages else None,
        "age_max": round(max(ages), 2) if ages else None,
        "sex": dict(sex_counts),
        "education": dict(edu_counts),
        "medication": dict(med_counts),
        "controls_nenhum_only": sum(r["control_nenhum_only"] for r in records),
        "declined_diag": sum(r["declined_diag"] for r in records),
        "any_price_condition": sum(r["any_price_condition"] for r in records),
        "price_group_counts": group_counts,
        "raw_diagnosis_counts": raw_counts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Private JSON export outside Git")
    parser.add_argument("--workdir", required=True, type=Path, help="Private directory outside Git for row-level CSVs")
    parser.add_argument("--summary-out", required=True, type=Path, help="Aggregate JSON summary path (safe for Git)")
    args = parser.parse_args()

    inp = private_path(args.input)
    workdir = private_path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)

    payload = json.loads(inp.read_text(encoding="utf-8"))
    subs = payload["data"]["submissions"]
    ids = [s["submission_id"] for s in subs]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate submission_ids found in raw export.")

    parsed = [extract_record(s) for s in subs]

    # Funnel for primary sample
    step_raw = len(parsed)
    tr1_passed = [r for r in parsed if r["tr1_ok"]]
    step_tr1 = len(tr1_passed)
    q_complete = [r for r in tr1_passed if r["q_valid"]]
    step_q = len(q_complete)
    age_valid = [r for r in q_complete if r["age_status"] == "valid"]
    step_age = len(age_valid)
    primary, dropped_dups = deduplicate_keep_latest(age_valid)
    step_dedup = len(primary)

    # Sensitivity scenarios
    adults_only = [r for r in primary if r["age_years"] is not None and r["age_years"] >= 18]
    with_dups = list(age_valid)
    no_identical = [r for r in primary if not r["identical_20"]]

    all_q_valid = [r for r in parsed if r["q_valid"] and r["age_status"] == "valid"]
    without_tr1, dropped_dups_all = deduplicate_keep_latest(all_q_valid)

    scenarios = {
        "primary": primary,
        "adults_only": adults_only,
        "with_duplicates": with_dups,
        "no_identical_20": no_identical,
        "without_tr1_filter": without_tr1,
    }
    for name, rows in scenarios.items():
        write_anonymized_csv(rows, workdir / f"sample_{name}.csv")

    summary = {
        "input_sha256": hashlib.sha256(inp.read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "funnel_primary": {
            "raw_submissions": step_raw,
            "after_tr1": step_tr1,
            "removed_tr1": step_raw - step_tr1,
            "after_q_complete": step_q,
            "removed_q_incomplete": step_tr1 - step_q,
            "after_valid_dob": step_age,
            "removed_invalid_dob": step_q - step_age,
            "after_dedup_keep_latest": step_dedup,
            "removed_duplicates": dropped_dups,
        },
        "without_tr1_removed_duplicates": dropped_dups_all,
        "without_tr1_removed_invalid_dob": len([r for r in parsed if r["q_valid"]]) - len(all_q_valid),
        "scenarios": {name: summarize_records(rows) for name, rows in scenarios.items()},
    }

    args.summary_out.parent.mkdir(parents=True, exist_ok=True)
    args.summary_out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(primary)} primary eligible participants (from {step_raw} raw submissions).")


if __name__ == "__main__":
    main()
