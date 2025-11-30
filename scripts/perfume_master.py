from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Dict, Iterable, List

import pandas as pd

BANNED_TERMS = ("xai", "chatgpt", "claude")
NOTE_COLUMNS = ["notes"]
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
NOTE_MAPPING_FILES = ["note_mapping_base.csv", "note_mapping_manual.csv"]


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {
        "Perfume": "name",
        "Name": "name",
        "Brand": "brand",
        "Notes": "notes",
        "Image URL": "image_url",
        "Description": "description",
    }
    df = df.rename(columns=rename_map)
    if "Main Accords" in df.columns:
        df["notes"] = df["Main Accords"].fillna("").apply(
            lambda x: [a.strip().lower() for a in str(x).split(",") if a.strip()]
        )
    return df


def _clean_banned_terms(df: pd.DataFrame, banned_terms: Iterable[str]) -> pd.DataFrame:
    pattern = re.compile(rf"(?i)\b({'|'.join(map(re.escape, banned_terms))})\b")

    def scrub(value: object) -> object:
        if isinstance(value, str):
            cleaned = pattern.sub("", value)
            cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
            return cleaned
        return value

    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].apply(scrub)
    return df


def _normalize_note_columns(df: pd.DataFrame) -> pd.DataFrame:
    for col in NOTE_COLUMNS:
        if col in df.columns:
            df[col] = df[col].fillna("").apply(_split_notes)
    return df


def _split_notes(raw_notes: object) -> List[str]:
    if isinstance(raw_notes, list):
        return [str(note).strip() for note in raw_notes if str(note).strip()]
    if not isinstance(raw_notes, str):
        return []
    value = raw_notes.strip()
    if value.startswith("[") and value.endswith("]"):
        try:
            parsed = ast.literal_eval(value)
            return [str(note).strip() for note in parsed if str(note).strip()]
        except (ValueError, SyntaxError):
            pass
    return [note.strip() for note in value.split(",") if note.strip()]


def _load_note_mapping() -> Dict[str, str]:
    frames = []
    for filename in NOTE_MAPPING_FILES:
        path = DATA_DIR / filename
        if not path.exists():
            continue
        try:
            df = pd.read_csv(path)
        except Exception as exc:
            print(f"Warning: unable to read {filename}: {exc}")
            continue
        if not {"raw_note", "mapped_family"}.issubset(df.columns):
            print(f"Warning: {filename} missing required columns; skipping")
            continue
        frames.append(df[["raw_note", "mapped_family"]].dropna())

    if not frames:
        return {}

    mapping_df = pd.concat(frames, ignore_index=True)
    mapping_df["raw_note"] = (
        mapping_df["raw_note"].astype(str).str.strip().str.lower()
    )
    mapping_df["mapped_family"] = (
        mapping_df["mapped_family"].astype(str).str.strip().str.lower()
    )
    mapping_df = mapping_df[mapping_df["raw_note"] != ""]
    mapping_df = mapping_df.drop_duplicates(subset=["raw_note"], keep="last")
    return dict(zip(mapping_df["raw_note"], mapping_df["mapped_family"]))


def _map_notes_to_families(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    if not mapping or "notes" not in df.columns:
        return df

    def map_list(notes: List[str]) -> List[str]:
        mapped = []
        for note in notes:
            key = str(note).strip().lower()
            if not key:
                continue
            family = mapping.get(key)
            if family:
                mapped.append(family)
        seen = set()
        ordered = []
        for fam in mapped:
            if fam not in seen:
                seen.add(fam)
                ordered.append(fam)
        return ordered

    df["raw_notes"] = df["notes"].apply(lambda vals: list(vals) if isinstance(vals, list) else [])
    df["notes"] = df["notes"].apply(map_list)
    return df


def load_and_merge_perfume_csvs():
    csv_files = [
        "final_perfume_data.csv",
        "fra_perfumes.csv",
        "fra_cleaned.csv",
        "rashkilperfume.csv",
    ]

    dfs = []
    for csv_name in csv_files:
        csv_path = DATA_DIR / csv_name
        try:
            try:
                df = pd.read_csv(csv_path, sep=None, engine="python", encoding="utf-8")
            except UnicodeDecodeError:
                df = pd.read_csv(csv_path, sep=None, engine="python", encoding="latin-1")
            print(f"Loaded {csv_name} with {len(df)} rows")
            dfs.append(df)
        except Exception as exc:
            print(f"Error loading {csv_name}: {exc}")

    if not dfs:
        raise RuntimeError("No perfume CSV files could be loaded.")

    merged = pd.concat(dfs, ignore_index=True)
    merged = _normalize_columns(merged)
    merged = _clean_banned_terms(merged, BANNED_TERMS)
    merged = _normalize_note_columns(merged)
    note_mapping = _load_note_mapping()
    if note_mapping:
        merged = _map_notes_to_families(merged, note_mapping)
    else:
        print("Warning: no note mapping files found; notes will remain raw values")
    if merged.columns.duplicated().any():
        duped = merged.columns[merged.columns.duplicated()]
        print(f"Warning: duplicate columns detected and removed: {set(duped)}")
        merged = merged.loc[:, ~merged.columns.duplicated()]
    dedupe_subset = [col for col in ("name", "brand") if col in merged.columns]
    if dedupe_subset:
        merged = merged.drop_duplicates(subset=dedupe_subset, keep="first")
    else:
        print("Warning: could not find 'name' or 'brand' columns for deduplication")

    output_path = DATA_DIR / "perfume_master.json"
    merged.to_json(output_path, orient="records", indent=2)
    print(f"Saved unified perfume_master.json with {len(merged)} perfumes")
    return merged
