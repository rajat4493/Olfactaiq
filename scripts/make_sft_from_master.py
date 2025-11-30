import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER_PATH = ROOT / "data" / "master_dataset.json"
OUT_PATH = ROOT / "data" / "olfactaiq_sft.jsonl"

def main():
    data = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    profile = data.get("profile", {})
    perfumes = data.get("perfumes", [])

    if not perfumes:
        print("No perfumes in master_dataset.json")
        return

    # take top 5 by score (or first 5 if score missing)
    perfumes = sorted(perfumes, key=lambda x: x.get("score", 0), reverse=True)[:5]

    # ---------- USER TEXT ----------
    lines = []
    lines.append("You are OlfactaIQ, an AI perfume sommelier.\n")
    lines.append("User profile:")
    lines.append(f"- Skin type: {profile.get('skin_type', 'unknown')}")
    lines.append(f"- Climate: {profile.get('climate', 'unknown')}")
    anos = ", ".join(profile.get("anosmias", [])) or "none"
    lines.append(f"- Anosmias: {anos}")
    diets = ", ".join(profile.get("diet_flags", [])) or "none"
    lines.append(f"- Diet factors: {diets}\n")
    lines.append("Candidate perfumes (pre-scored):")

    for i, p in enumerate(perfumes, start=1):
        notes = p.get("notes") or p.get("Main Accords") or []
        if isinstance(notes, list):
            notes_str = ", ".join(str(n) for n in notes)
        else:
            notes_str = str(notes)
        lines.append(
            f"{i}. {p.get('name', 'Unknown')} by {p.get('brand', 'Unknown')} "
            f"— main accords: {notes_str}"
        )

    lines.append(
        "\nTask: Pick the best 3–5 perfumes from this list for this user, "
        "briefly explain why, suggest one simple layering idea, and sketch "
        "a custom 8–12 note accord that would suit this profile."
    )

    user_text = "\n".join(lines)

    # ---------- ASSISTANT TEXT (simple template) ----------
    assistant_text = (
        "Recommended perfumes:\n"
        "1. [Perfume A] – fits the user's skin type and climate.\n"
        "2. [Perfume B] – complements the first choice and works in hot weather.\n"
        "3. [Perfume C] – adds depth without relying on notes they may not smell.\n\n"
        "Layering idea:\n"
        "- Use [Perfume A] as a fresh base and add a light spray of [Perfume C] "
        "on pulse points for more warmth in the evening.\n\n"
        "Custom accord sketch (8–12 notes):\n"
        "- Top: bergamot, grapefruit, green tea\n"
        "- Heart: jasmine, orange blossom, cardamom\n"
        "- Base: cedarwood, sandalwood, vanilla, amber, tonka bean\n"
    )

    text = (
        "<|user|>\n" + user_text + "\n<|end|>\n"
        "<|assistant|>\n" + assistant_text + "\n<|end|>"
    )

    OUT_PATH.write_text(
        json.dumps({"text": text}, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    print(f"Wrote 1 SFT example to {OUT_PATH}")

if __name__ == "__main__":
    main()
