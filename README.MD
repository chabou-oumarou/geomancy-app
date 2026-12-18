# 🔮 Maroon Oracle (Geomancy Shield App)

A single-file **Python** and **Streamlit** application (`app.py`) that computes a 15-figure geomantic shield (Mothers, Daughters, Nephews, Witnesses, Judge, and Reconciler) with strict parity validation, explicit `session_state` reset, bilingual EN/FR UI, `syncretic` / `indigenous_labels` display modes, a 12-house reference mapping, and JSON/Markdown exports.

## Features
- **Strict Dot/Parity Validation**: Accepts `•`, `.`, `*`, `|`, `/`, or `1`/`2` tokens; surfaces per-field errors on invalid entries.
- **Real Reset**: Clears `m0r0`–`m3r3` keys from `st.session_state` before rerunning.
- **Full Shield & Transpose Check**: Verifies the 4×4 Mother-to-Daughter transpose invariant (`D[i][j] == M[j][i]`) and computes GF(2) shield derivations.
- **Dual Display Modes & Exports**: Toggle between classical/syncretic and Hausa/Zarma labels; export results as JSON or Markdown.

## Installation & Run
```bash
git clone [https://github.com/yourusername/geomancy-oracle.git](https://github.com/yourusername/geomancy-oracle.git)
cd geomancy-oracle
pip install -r requirements.txt
streamlit run app.py
