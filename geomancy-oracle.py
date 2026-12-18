import json
import random
import re
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st

Figure = Tuple[int, int, int, int]
VALID_MARK_RE = re.compile(r"^[•.*|/\s12]+$")
INPUT_KEYS = [f"m{i}r{j}" for i in range(4) for j in range(4)]

ROW_LABELS = {
    "EN": ["R1 · Top / Head", "R2 · Upper-Mid", "R3 · Lower-Mid", "R4 · Base / Earth"],
    "FR": ["L1 · Haut / Tête", "L2 · Haut-Milieu", "L3 · Bas-Milieu", "L4 · Base / Terre"],
}

MOTHER_ROLES = {
    "EN": ["M1 · Anchor 1", "M2 · Anchor 2", "M3 · Anchor 3", "M4 · Anchor 4"],
    "FR": ["M1 · Ancrage 1", "M2 · Ancrage 2", "M3 · Ancrage 3", "M4 · Ancrage 4"],
}

SAMPLE_MOTHERS = [
    ["•", "••", "•", "••"],
    ["••", "•", "••", "•"],
    ["•", "•", "••", "••"],
    ["••", "••", "•", "•"],
]

MAROON = "#800000"
DARK_BLUE = "#003366"

# --- 1. DATA MAP: CANONICAL TUPLES, TRILINGUAL LABELS & RITUAL ACTIONS ---
CANONICAL_FIGURES: Dict[Figure, Dict[str, Any]] = {
    (1, 1, 1, 1): {
        "id": "via", "latin": "Via", "hausa": "Hanya", "zarma": "Fondi", "house_sector": "Road / Movement",
        "meaning": {"EN": "Change and journeys.", "FR": "Changement et voyages."},
        "rec_insight": {"EN": "The path is open; movement across thresholds is active.", "FR": "Le chemin est ouvert ; le mouvement entre les seuils est actif."},
        "recommendation": {
            "EN": "Ritual / Offering: Pour a libation of 'Fura' (millet and milk) at a three-way crossroads; log travel records.",
            "FR": "Rituel / Offrande : Versez une libation de 'Fura' (mil et lait) à un carrefour à trois voies ; consignez l'itinéraire.",
        },
    },
    (2, 2, 2, 2): {
        "id": "populus", "latin": "Populus", "hausa": "Jama'a", "zarma": "Boro-boize", "house_sector": "Crowd / Assembly",
        "meaning": {"EN": "Stability and public matters.", "FR": "Stabilité et affaires publiques."},
        "rec_insight": {"EN": "Collective alignment dominates; verify consensus before acting.", "FR": "La convergence collective domine ; vérifiez le consensus avant d'agir."},
        "recommendation": {
            "EN": "Sacrifice / Offering: Offer a white hen or communal grain Sadaka at a gathering shrine to seal social peace.",
            "FR": "Sacrifice / Offrande : Offrez une poule blanche ou une Sadaka de grains pour sceller la paix sociale.",
        },
    },
    (2, 1, 1, 2): {
        "id": "conjunctio", "latin": "Conjunctio", "hausa": "Gama", "zarma": "Marga", "house_sector": "Union / Binding",
        "meaning": {"EN": "Union and joining together.", "FR": "Union et rapprochement."},
        "rec_insight": {"EN": "Two streams converge; terms of cooperation need explicit framing.", "FR": "Deux flux convergent ; les termes de coopération exigent un cadre clair."},
        "recommendation": {
            "EN": "Binding Ritual: Tie white and blue cloth near a Baobab with shared kola offering; document joint terms.",
            "FR": "Rituel d'alliance : Nouez un tissu blanc et bleu près d'un baobab avec offrande de cola ; formalisez l'accord.",
        },
    },
    (1, 2, 2, 1): {
        "id": "carcer", "latin": "Carcer", "hausa": "Sarka", "zarma": "Kase", "house_sector": "Enclosure / Delay",
        "meaning": {"EN": "Restriction and delay.", "FR": "Restriction et retard."},
        "rec_insight": {"EN": "Containment or bottleneck detected; audit dependencies before forcing change.", "FR": "Confinement ou goulot détecté ; auditez les dépendances avant d'agir."},
        "recommendation": {
            "EN": "Release Ritual: Break old iron or a dry gourd at the threshold with a salt/grain offering; pause irreversible moves.",
            "FR": "Rituel de levée : Brisez du vieux fer ou une calebasse au seuil avec offrande de sel/grain ; suspendez l'irréversible.",
        },
    },
    (2, 2, 1, 1): {
        "id": "fortuna_major", "latin": "Fortuna Major", "hausa": "Nasarawa", "zarma": "Izedu Beeri", "house_sector": "Ascent / Base",
        "meaning": {"EN": "Great fortune and victory.", "FR": "Grande fortune et victoire."},
        "rec_insight": {"EN": "Structural momentum favors consolidation from the ground up.", "FR": "L'élan structurel favorise une consolidation durable."},
        "recommendation": {
            "EN": "Sacrifice / Sadaka: Offer a white ram or distribute kola nuts to elders/practitioners; lock verified baselines.",
            "FR": "Sacrifice / Sadaka : Offrez un bélier blanc ou distribuez des noix de cola ; verrouillez les bases vérifiées.",
        },
    },
    (1, 1, 2, 2): {
        "id": "fortuna_minor", "latin": "Fortuna Minor", "hausa": "Bakin Wata", "zarma": "Izedu Kaina", "house_sector": "Swift Turn",
        "meaning": {"EN": "Small success and swift luck.", "FR": "Petite fortune et chance rapide."},
        "rec_insight": {"EN": "Short-horizon gain is available, but requires disciplined follow-through.", "FR": "Un gain à court terme est possible, sous réserve d'un suivi rigoureux."},
        "recommendation": {
            "EN": "Offering: Share dates and honeyed water with children as Sadaka; capture immediate wins and review.",
            "FR": "Offrande : Partagez dattes et eau miellée aux enfants en Sadaka ; consolidez les acquis immédiats.",
        },
    },
    (2, 1, 2, 1): {
        "id": "acquisitio", "latin": "Acquisitio", "hausa": "Samu", "zarma": "Samu", "house_sector": "Gain / Inflow",
        "meaning": {"EN": "Profit and gain.", "FR": "Profit et gain."},
        "rec_insight": {"EN": "Net inflow is indicated; verify provenance and custody records.", "FR": "Un apport net est indiqué ; vérifiez la provenance et la garde."},
        "recommendation": {
            "EN": "Grounding Offering: Bury seven cowries or millet seeds in moist earth; log custody and reconcile ledgers.",
            "FR": "Offrande d'ancrage : Enfouissez sept cauris ou grains de mil en terre humide ; rapprochez les registres.",
        },
    },
    (1, 2, 1, 2): {
        "id": "amissio", "latin": "Amissio", "hausa": "Rashi", "zarma": "Wura", "house_sector": "Loss / Release",
        "meaning": {"EN": "Loss and letting go.", "FR": "Perte et lâcher-prise."},
        "rec_insight": {"EN": "Outflow or attrition is active; cut sunk-cost attachments early.", "FR": "Une déperdition est active ; réduisez les coûts irrécupérables."},
        "recommendation": {
            "EN": "Cleansing Ritual: Take a black-soap bath and release the sponge into running water; archive a clean post-mortem.",
            "FR": "Rituel de purification : Bain au savon noir et lâcher de l'éponge au fil de l'eau ; archivez un bilan clair.",
        },
    },
    (1, 2, 2, 2): {
        "id": "laetitia", "latin": "Laetitia", "hausa": "Fara'a", "zarma": "Kani-bine", "house_sector": "Clarity / Relief",
        "meaning": {"EN": "Joy and health.", "FR": "Joie et santé."},
        "rec_insight": {"EN": "Tension eases; favor transparent communication and recovery.", "FR": "La tension baisse ; privilégiez la clarté et la récupération."},
        "recommendation": {
            "EN": "Incense / Offering: Burn 'Turaren Wuta' resin, wear white, and offer light grain; publish status updates.",
            "FR": "Encens / Offrande : Brûlez du 'Turaren Wuta', portez du blanc et offrez du grain ; publiez l'avancement.",
        },
    },
    (2, 2, 2, 1): {
        "id": "tristitia", "latin": "Tristitia", "hausa": "Bakin Ciki", "zarma": "Bine-saray", "house_sector": "Weight / Depth",
        "meaning": {"EN": "Sorrow and depth.", "FR": "Tristesse et profondeur."},
        "rec_insight": {"EN": "Heavy underlying constraints demand sober root-cause analysis.", "FR": "Des contraintes lourdes exigent une analyse rigoureuse des causes."},
        "recommendation": {
            "EN": "Earth Offering: Place charcoal and a small libation at a termite mound to ground weight; audit open risks.",
            "FR": "Offrande terrestre : Déposez charbon et libation sur une termitière ; auditez les risques ouverts.",
        },
    },
    (1, 2, 1, 1): {
        "id": "puella", "latin": "Puella", "hausa": "Yarinya", "zarma": "Way-boro", "house_sector": "Balance / Form",
        "meaning": {"EN": "Harmony and grace.", "FR": "Harmonie et grâce."},
        "rec_insight": {"EN": "Adaptive coordination succeeds better than unilateral force.", "FR": "La coordination souple réussit mieux que la contrainte."},
        "recommendation": {
            "EN": "Water Offering: Apply henna (Lalle) and pour clean scented water as an offering; align stakeholders.",
            "FR": "Offrande d'eau : Appliquez du henné (Lalle) et versez de l'eau parfumée ; alignez les parties prenantes.",
        },
    },
    (1, 1, 2, 1): {
        "id": "puer", "latin": "Puer", "hausa": "Yaro", "zarma": "Izedu-boro", "house_sector": "Spark / Impulse",
        "meaning": {"EN": "Energy and force.", "FR": "Énergie et force."},
        "rec_insight": {"EN": "High kinetic impulse is present; guard against hasty execution.", "FR": "Une forte impulsion est présente ; évitez la précipitation."},
        "recommendation": {
            "EN": "Libation / Forge Work: Anoint iron tools with red palm oil as an offering; run a bounded pilot with rollback.",
            "FR": "Libation / Forge : Oignez les outils en fer d'huile de palme rouge ; lancez un pilote borné avec repli.",
        },
    },
    (2, 2, 1, 2): {
        "id": "albus", "latin": "Albus", "hausa": "Fari", "zarma": "Kwaaray", "house_sector": "Neutrality / Record",
        "meaning": {"EN": "Wisdom and peace.", "FR": "Sagesse et paix."},
        "rec_insight": {"EN": "Low-noise conditions support verification, audit, and mediation.", "FR": "Un contexte sobre favorise la vérification et la médiation."},
        "recommendation": {
            "EN": "White Offering: Present fresh milk and white kola nuts to elders; verify assumptions independently.",
            "FR": "Offrande blanche : Offrez lait frais et noix de cola blanches aux anciens ; vérifiez les hypothèses.",
        },
    },
    (2, 1, 2, 2): {
        "id": "rubeus", "latin": "Rubeus", "hausa": "Ja", "zarma": "Chirey", "house_sector": "Friction / Alert",
        "meaning": {"EN": "Danger and passion.", "FR": "Danger et passion."},
        "rec_insight": {"EN": "Elevated volatility or contention; enforce strict guardrails.", "FR": "Volatilité ou friction élevée ; imposez des garde-fous stricts."},
        "recommendation": {
            "EN": "Warding Offering: Scatter wood ash and a protective grain pinch at the gate; require dual review.",
            "FR": "Offrande de protection : Répandez cendre de bois et pincée de grain au seuil ; exigez une double revue.",
        },
    },
    (2, 1, 1, 1): {
        "id": "caput_draconis", "latin": "Caput Draconis", "hausa": "Kan Maciji", "zarma": "Dongo-me", "house_sector": "Entry / Head",
        "meaning": {"EN": "Beginnings and entry.", "FR": "Commencements et entrée."},
        "rec_insight": {"EN": "A new cycle opens; initial assumptions shape downstream drift.", "FR": "Un nouveau cycle s'ouvre ; les hypothèses initiales orientent la suite."},
        "recommendation": {
            "EN": "Threshold Ritual: Plant a protective sapling or offer water at entry; define explicit acceptance criteria.",
            "FR": "Rituel d'entrée : Plantez un jeune arbre protecteur ou offrez de l'eau ; fixez des critères d'acceptation.",
        },
    },
    (1, 1, 1, 2): {
        "id": "cauda_draconis", "latin": "Cauda Draconis", "hausa": "Wutsiyar Maciji", "zarma": "Dongo-wanda", "house_sector": "Exit / Closure",
        "meaning": {"EN": "Endings and exit.", "FR": "Fins et sortie."},
        "rec_insight": {"EN": "A cycle is closing; resolve carryover debt before starting anew.", "FR": "Un cycle se ferme ; soldez le passif avant de recommencer."},
        "recommendation": {
            "EN": "Closure Ritual: Sweep the threshold at sunset with a closing libation; settle debts and archive artifacts.",
            "FR": "Rituel de clôture : Balayez le seuil au coucher du soleil avec libation ; soldez les dettes et archivez.",
        },
    },
}

FALLBACK_ENTRY: Dict[str, Any] = {
    "id": "unknown", "latin": "Unmapped", "hausa": "Ba a sani ba", "zarma": "Mana bayandi", "house_sector": "Unmapped",
    "meaning": {"EN": "Unmapped figure.", "FR": "Figure non mappée."},
    "rec_insight": {"EN": "No canonical metadata.", "FR": "Aucune métadonnée."},
    "recommendation": {
        "EN": "Ritual / Check: Defer offerings until input parity and schema mapping are verified.",
        "FR": "Rituel / Vérification : Reportez les offrandes jusqu'à validation de la parité et du schéma.",
    },
}

HOUSE_SECTORS_12 = [
    (1, "Kai", "Bo", "M1"), (2, "Arziki", "Arziky", "M2"), (3, "Yan'uwa", "Nya-ize", "M3"),
    (4, "Gida", "Nangu", "M4"), (5, "Ya", "Ize", "D1"), (6, "Ciwo", "Doray", "D2"),
    (7, "Mata", "Wande", "D3"), (8, "Mutuwa", "Buuya", "D4"), (9, "Tafiya", "Diray", "N1"),
    (10, "Sarauta", "Koytaray", "N2"), (11, "Bagu", "Murna", "N3"), (12, "Makiya", "Kasay", "N4"),
]

GUIDE_CONTENT = {
    "EN": {
        "expander": "User Guide: Random-Dot Casting, Position, Formula & Spirit Framing",
        "tabs": ["1. Casting & Parity", "2. Position & Space", "3. Opening Formula", "4. Spirit / Deity Framing"],
        "cast_md": (
            "Random dot-casting is the baseline across geomantic traditions. Cast **4 rows** per Mother (**M1–M4**), "
            "counting marks strictly by parity: **Odd (`1` = `●`)** or **Even (`2` = `● ●`)**. "
            "Use **Randomize Dots** to simulate a fresh cast or type `•`, `.`, `*`, `|`, `/`, `1`, or `2`."
        ),
        "pos_md": (
            "- **Surface:** Clean sand, dedicated cloth, or quiet board free of clutter.\n"
            "- **Orientation:** Face East or align your threshold reference consistently before casting.\n"
            "- **Order:** Row 1 is Top/Head; Row 4 is Base/Earth; Daughters transpose `M[col][row]`."
        ),
        "formula_label": "Opening Intent Formula (spoken before casting)",
        "formula_text": "State your inquiry clearly, ask for truth without distortion, and commit to acting responsibly on the outcome.",
        "deity_md": (
            "In this app's current data map, spirit/deity cues are **syncretic/tradition-specific** rather than verified "
            "single-lineage field records: earth/threshold cues (**Doguwa**, soil/mounds), river/inflow cues (**Harakoy**), "
            "and **Bori / Holey / Zima** references appear in the notes. Confirm exact elder/lineage protocols locally."
        ),
    },
    "FR": {
        "expander": "Guide utilisateur : Tirage aléatoire, Position, Formule & Esprits",
        "tabs": ["1. Tirage & Parité", "2. Position & Espace", "3. Formule d'ouverture", "4. Cadre des Esprits"],
        "cast_md": (
            "Le tirage aléatoire de points est la base des traditions géomantiques. Tracez **4 lignes** par Mère (**M1–M4**), "
            "selon la parité : **Impair (`1` = `●`)** ou **Pair (`2` = `● ●`)**. "
            "Utilisez **Points Aléatoires** ou saisissez `•`, `.`, `*`, `|`, `/`, `1` ou `2`."
        ),
        "pos_md": (
            "- **Support :** Sable propre, tissu dédié ou surface calme sans encombrement.\n"
            "- **Orientation :** Orientez-vous vers l'Est ou gardez un repère de seuil constant avant le tirage.\n"
            "- **Ordre :** Ligne 1 = Haut/Tête ; Ligne 4 = Base/Terre ; les Filles transposent `M[col][ligne]`."
        ),
        "formula_label": "Formule d'intention (à prononcer avant le tirage)",
        "formula_text": "Énoncez clairement votre question, demandez la clarté sans biais et engagez-vous à agir avec rigueur.",
        "deity_md": (
            "Dans la table actuelle, les mentions d'esprits sont **syncrétiques / liées aux notes existantes** (terre/seuils "
            "comme **Doguwa**, fleuve comme **Harakoy**, repères **Bori / Holey / Zima**) et non un relevé de terrain "
            "garanti d'une lignée unique. Validez les protocoles locaux auprès des anciens."
        ),
    },
}

UI_TEXT = {
    "EN": {
        "title": "Maroon Oracle", "subtitle": "15-Figure Shield & 12-House Reference",
        "guide_title": "How to Enter the 4 Mothers (M1–M4)",
        "guide_body": "Each column (**M1–M4**) is one Mother figure of **4 rows**. **Odd = 1 (`●`)**, **Even = 2 (`● ●`)**.",
        "sample_btn": "Fill Sample Shield", "random_btn": "Randomize Dots",
        "btn": "Generate Full Shield", "reset": "Reset All",
        "foundations": "1. Foundations (Mothers & Daughters)", "nephews": "2. The Nephews",
        "court": "3. The Court (Witnesses & Judge)", "reconciler": "4. The Reconciler",
        "rec_title": "Recommended Ritual & Action",
        "error": "Fix invalid or empty rows before generating the shield.",
        "bad_token": "Invalid mark in {field} ({label}). Use •, ., *, |, /, or 1/2.",
        "mode": "Display Mode", "modes": ["syncretic", "indigenous_labels"],
        "badge_empty": "Empty", "badge_bad": "Invalid", "badge_odd": "1 · Odd ●", "badge_even": "2 · Even ●●",
    },
    "FR": {
        "title": "L'Oracle Marron", "subtitle": "Blason à 15 Figures & Référentiel 12 Maisons",
        "guide_title": "Comment saisir les 4 Mères (M1–M4)",
        "guide_body": "Chaque colonne (**M1–M4**) est une Mère de **4 lignes**. **Impair = 1 (`●`)**, **Pair = 2 (`● ●`)**.",
        "sample_btn": "Exemple de Blason", "random_btn": "Points Aléatoires",
        "btn": "Générer le Blason", "reset": "Réinitialiser",
        "foundations": "1. Fondations (Mères & Filles)", "nephews": "2. Les Neveux",
        "court": "3. La Cour (Témoins & Juge)", "reconciler": "4. Le Réconciliateur",
        "rec_title": "Rituel & Action Recommandés",
        "error": "Corrigez les lignes vides ou invalides avant de générer le blason.",
        "bad_token": "Marque invalide dans {field} ({label}). Utilisez •, ., *, |, /, ou 1/2.",
        "mode": "Mode d'affichage", "modes": ["syncretic", "indigenous_labels"],
        "badge_empty": "Vide", "badge_bad": "Invalide", "badge_odd": "1 · Impair ●", "badge_even": "2 · Pair ●●",
    },
}

def add_figs(f1: List[int], f2: List[int]) -> List[int]:
    return [2 if (r1 + r2) % 2 == 0 else 1 for r1, r2 in zip(f1, f2)]

def parse_row_input(raw: str) -> Tuple[Optional[int], Optional[str]]:
    text = (raw or "").strip()
    if not text: return None, "empty"
    if not VALID_MARK_RE.match(text): return None, "invalid_chars"
    compact = re.sub(r"\s+", "", text)
    if compact == "1": return 1, None
    if compact == "2": return 2, None
    if any(ch in "12" for ch in compact): return None, "mixed_digits"
    return (1 if len(compact) % 2 != 0 else 2), None

def derive_daughters(mothers: List[List[int]]) -> List[List[int]]:
    daughters = [[mothers[j][i] for j in range(4)] for i in range(4)]
    for i in range(4):
        for j in range(4):
            if daughters[i][j] != mothers[j][i]:
                raise AssertionError(f"Transpose mismatch at ({i},{j})")
    return daughters

def compute_shield(mothers: List[List[int]]) -> Dict[str, List[List[int]]]:
    daughters = derive_daughters(mothers)
    nephews = [
        add_figs(mothers[0], mothers[1]), add_figs(mothers[2], mothers[3]),
        add_figs(daughters[0], daughters[1]), add_figs(daughters[2], daughters[3]),
    ]
    rw = add_figs(nephews[0], nephews[1])
    lw = add_figs(nephews[2], nephews[3])
    judge = add_figs(rw, lw)
    reconciler = add_figs(judge, mothers[0])
    return {
        "mothers": mothers, "daughters": daughters, "nephews": nephews,
        "right_witness": [rw], "left_witness": [lw], "judge": [judge], "reconciler": [reconciler],
    }

def lookup_figure(fig: List[int], mode: str = "syncretic") -> Dict[str, Any]:
    entry = CANONICAL_FIGURES.get(tuple(fig), FALLBACK_ENTRY)
    data = dict(entry)
    if mode == "indigenous_labels":
        data["display_title"] = f"{entry['hausa']} / {entry['zarma']}"
        data["display_subtitle"] = entry["house_sector"]
    else:
        data["display_title"] = entry["latin"]
        data["display_subtitle"] = f"{entry['hausa']} / {entry['zarma']}"
    return data

def reset_inputs() -> None:
    for key in INPUT_KEYS: st.session_state.pop(key, None)
    st.rerun()

def apply_sample_inputs() -> None:
    for i in range(4):
        for j in range(4): st.session_state[f"m{i}r{j}"] = SAMPLE_MOTHERS[i][j]
    st.rerun()

def randomize_inputs() -> None:
    for i in range(4):
        for j in range(4): st.session_state[f"m{i}r{j}"] = "•" * random.randint(1, 6)
    st.rerun()

def render_card(fig: List[int], label: str, title: str, subtitle: str, color: str = MAROON, highlight: bool = False) -> str:
    border = f"4px solid {color}" if highlight else "1px solid #edf0f2"
    shadow = f"0 15px 40px {color}33" if highlight else "0 6px 18px rgba(0,0,0,0.06)"
    rows = "".join(f"<div style='font-size:30px;color:{color};line-height:0.9;margin:2px 0;'>{'●' if r == 1 else '●&nbsp;&nbsp;●'}</div>" for r in fig)
    compact = "".join(f"<div style='font-size:16px;color:black;line-height:0.8;font-weight:bold;'>{'&bull;' if r == 1 else '&mdash;'}</div>" for r in fig)
    return (
        f"<div style='background:white;border:{border};border-radius:18px;padding:15px;text-align:center;box-shadow:{shadow};margin-bottom:10px;'>"
        f"<div style='font-size:0.65rem;color:#a0a0a0;font-weight:800;letter-spacing:1px;'>{label}</div>"
        f"<div style='display:flex;justify-content:center;align-items:center;gap:15px;margin:10px 0;'>"
        f"<div>{rows}</div>"
        f"<div style='border-left:1px solid #eee;padding-left:12px;height:60px;display:flex;flex-direction:column;justify-content:center;'>{compact}</div></div>"
        f"<div style='font-size:1.0rem;font-weight:900;color:#111;'>{title}</div>"
        f"<div style='font-size:0.85rem;color:{color};font-weight:700;'>{subtitle}</div></div>"
    )

def action_note_html(label: str, recommendation: str) -> str:
    return (
        f"<div style='background:#f1f5f9;border-left:4px solid {DARK_BLUE};border-radius:10px;"
        f"padding:10px 12px;font-size:0.82rem;color:{DARK_BLUE};line-height:1.3;margin-bottom:12px;'>"
        f"<b>{label}:</b> {recommendation}</div>"
    )

def export_shield_json(shield: Dict[str, List[List[int]]], lang: str, mode: str) -> str:
    return json.dumps({
        "model": "15-figure-shield-mapped-to-12-house-reference",
        "language": lang, "display_mode": mode,
        "sections": {sec: [{"figure": fig, "meta": lookup_figure(fig, mode=mode)} for fig in figs] for sec, figs in shield.items()},
    }, indent=2, ensure_ascii=False)

def export_shield_markdown(shield: Dict[str, List[List[int]]], lang: str, mode: str) -> str:
    rec_label = UI_TEXT[lang]["rec_title"]
    lines = ["# Maroon Oracle — Shield Export", f"- Mode: `{mode}` | Language: `{lang}`", ""]
    for key, title in [("mothers","Mothers"),("daughters","Daughters"),("nephews","Nephews"),("right_witness","Right Witness"),("left_witness","Left Witness"),("judge","Judge"),("reconciler","Reconciler")]:
        lines.append(f"## {title}")
        for idx, fig in enumerate(shield[key], start=1):
            meta = lookup_figure(fig, mode=mode)
            lines.append(f"- #{idx} `{fig}` — **{meta['display_title']}** ({meta['display_subtitle']}): {meta['meaning'][lang]} | {rec_label}: {meta['recommendation'][lang]}")
        lines.append("")
    return "\n".join(lines)

st.set_page_config(page_title="Maroon Oracle", layout="wide")
st.markdown(f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;800;900&display=swap');
    html, body, [data-testid="stAppViewContainer"] {{ background-color: #f8fafc; font-family: 'Outfit', sans-serif; }}
    h1 {{ font-weight: 900; color: #1e272e !important; text-align: center; font-size: 3rem !important; }}
    h2 {{ color: {MAROON} !important; border-bottom: 3px solid {MAROON}22; padding-bottom: 8px; margin-top: 35px; font-size: 1.8rem; font-weight: 800; }}
    .stButton>button {{ background: {MAROON} !important; color: white !important; border-radius: 15px !important; height: 52px !important; width: 100%; font-size: 1.05rem !important; font-weight: 800 !important; }}
    </style>""", unsafe_allow_html=True)

lang = "EN" if st.sidebar.selectbox("🌐 Language", ["English", "Français"]) == "English" else "FR"
T = UI_TEXT[lang]
G = GUIDE_CONTENT[lang]
mode = st.sidebar.selectbox(T["mode"], T["modes"])
if st.sidebar.button(T["reset"]): reset_inputs()

st.title(T["title"])
st.markdown(f"<p style='text-align:center;color:#666;margin-top:-12px;font-size:1.1rem;'>{T['subtitle']}</p>", unsafe_allow_html=True)

# UPFRONT USER GUIDE
with st.expander(G["expander"], expanded=True):
    t1, t2, t3, t4 = st.tabs(G["tabs"])
    with t1: st.markdown(G["cast_md"])
    with t2: st.markdown(G["pos_md"])
    with t3: st.code(f"{G['formula_label']}:\n{G['formula_text']}", language="text")
    with t4: st.info(G["deity_md"])

with st.expander(T["guide_title"], expanded=True):
    st.markdown(T["guide_body"])
    h_cols = st.columns([1, 1, 2])
    if h_cols[0].button(T["sample_btn"]): apply_sample_inputs()
    if h_cols[1].button(T["random_btn"]): randomize_inputs()

row_labels, mother_roles = ROW_LABELS[lang], MOTHER_ROLES[lang]

with st.form("mothers_form", clear_on_submit=False):
    m_cols = st.columns(4)
    mothers_raw: List[List[str]] = []
    for i in range(4):
        with m_cols[i]:
            st.markdown(f"<div style='text-align:center;font-weight:900;font-size:1.05rem;color:{MAROON};background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:6px;margin-bottom:8px;'>{mother_roles[i]}</div>", unsafe_allow_html=True)
            col_inputs: List[str] = []
            for j in range(4):
                st.caption(row_labels[j])
                val_raw = st.text_input(f"M{i+1} {row_labels[j]}", key=f"m{i}r{j}", label_visibility="collapsed", placeholder="e.g. • or •••• or 1/2")
                parity, err = parse_row_input(val_raw)
                badge = T["badge_empty"] if err == "empty" else (T["badge_bad"] if err else (T["badge_odd"] if parity == 1 else T["badge_even"]))
                b_color = "#94a3b8" if err == "empty" else ("#b91c1c" if err else (MAROON if parity == 1 else DARK_BLUE))
                st.markdown(f"<div style='font-size:0.75rem;color:{b_color};font-weight:700;margin-top:-8px;margin-bottom:6px;'>{badge}</div>", unsafe_allow_html=True)
                col_inputs.append(val_raw)
            mothers_raw.append(col_inputs)
    submitted = st.form_submit_button(T["btn"], type="primary", use_container_width=True)

if submitted:
    M_figs, errors = [], []
    for i, rows in enumerate(mothers_raw):
        col = []
        for j, raw in enumerate(rows):
            val, err = parse_row_input(raw)
            if err: errors.append(T["bad_token"].format(field=f"M{i+1}", label=row_labels[j]))
            col.append(val)
        M_figs.append(col)
    if errors:
        for e in errors: st.error(e)
        st.warning(T["error"]); st.stop()

    shield = compute_shield(M_figs)

    st.header(T["foundations"])
    f_cols = st.columns(8)
    for idx, (lbl, fig) in enumerate(zip(["M1","M2","M3","M4","D1","D2","D3","D4"], shield["mothers"] + shield["daughters"])):
        meta = lookup_figure(fig, mode=mode)
        f_cols[idx].markdown(render_card(fig, lbl, meta["display_title"], meta["display_subtitle"]), unsafe_allow_html=True)
        f_cols[idx].markdown(action_note_html(T["rec_title"], meta["recommendation"][lang]), unsafe_allow_html=True)

    st.header(T["nephews"])
    n_cols = st.columns(4)
    for idx, (lbl, fig) in enumerate(zip(["N1","N2","N3","N4"], shield["nephews"])):
        meta = lookup_figure(fig, mode=mode)
        n_cols[idx].markdown(render_card(fig, lbl, meta["display_title"], meta["display_subtitle"]), unsafe_allow_html=True)
        n_cols[idx].markdown(action_note_html(T["rec_title"], meta["recommendation"][lang]), unsafe_allow_html=True)

    st.header(T["court"])
    c_cols = st.columns([1, 1, 2])
    for col, lbl, key, hi in [(c_cols[0],"RW","right_witness",False),(c_cols[1],"LW","left_witness",False),(c_cols[2],"JUDGE","judge",True)]:
        fig = shield[key][0]
        meta = lookup_figure(fig, mode=mode)
        col.markdown(render_card(fig, lbl, meta["display_title"], meta["display_subtitle"], highlight=hi), unsafe_allow_html=True)
        if key != "judge":
            col.markdown(action_note_html(T["rec_title"], meta["recommendation"][lang]), unsafe_allow_html=True)
        else:
            col.markdown(f"<div style='background:#fff;border-left:8px solid {MAROON};padding:18px;border-radius:14px;box-shadow:0 4px 15px rgba(0,0,0,0.08);'><p style='margin:0;font-weight:900;color:{MAROON};font-size:1.15rem;'>{meta['meaning'][lang]}</p><p style='margin:8px 0 0 0;color:{DARK_BLUE};font-size:1.05rem;'><b>{T['rec_title']}:</b> {meta['recommendation'][lang]}</p></div>", unsafe_allow_html=True)

    st.header(T["reconciler"])
    rec_fig = shield["reconciler"][0]
    rec_meta = lookup_figure(rec_fig, mode=mode)
    r_cols = st.columns([1, 3])
    r_cols[0].markdown(render_card(rec_fig, "RECONCILER", rec_meta["display_title"], rec_meta["display_subtitle"], highlight=True), unsafe_allow_html=True)
    r_cols[1].markdown(f"<div style='background:white;border-left:12px solid {MAROON};padding:28px;border-radius:18px;box-shadow:0 12px 32px rgba(0,0,0,0.08);'><div style='font-size:1.5rem;font-weight:900;color:{MAROON};'>{rec_meta['display_title']}</div><p style='color:#1e293b;font-weight:700;font-size:1.15rem;margin:10px 0;'>{rec_meta['rec_insight'][lang]}</p><div style='background:#fdf2f2;padding:18px;border:2px dashed {MAROON};border-radius:12px;'><b style='color:{MAROON};'>{T['rec_title']}:</b> <span style='color:{DARK_BLUE};font-weight:700;'>{rec_meta['recommendation'][lang]}</span></div></div>", unsafe_allow_html=True)

    with st.expander("12-House Reference Mapping (Shield Anchors)"):
        st.table([{"House": h, "Hausa": ha, "Zarma": za, "Shield Anchor": anc} for h, ha, za, anc in HOUSE_SECTORS_12])

    st.download_button("Download JSON", export_shield_json(shield, lang=lang, mode=mode), "maroon_oracle_shield.json", "application/json")
    st.download_button("Download Markdown", export_shield_markdown(shield, lang=lang, mode=mode), "maroon_oracle_shield.md", "text/markdown")
