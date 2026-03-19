# Solarzellen-I/U-Kennlinien-Simulator

Eine interaktive Web-App zur Simulation der I-U-Kennlinie einer Solarzelle nach dem **Ein-Dioden-Modell**.

## Projektbeschreibung

Diese Anwendung simuliert das Verhalten von Solarzellen unter verschiedenen Bedingungen:

- **Variable Bestrahlungsstärke E**: Wie reagiert die Zelle auf unterschiedliche Sonneneinstrahlung?
- **Variabler Serienwiderstand R_s**: Einfluss von Materialqualität und Kontaktwiderständen
- **Variabler Parallelwiderstand R_p**: Auswirkungen von Fehlstellen und Defekten

### Ein-Dioden-Modell

Die App basiert auf folgender Gleichung:

```
I = c₀·E − Iₛ·(e^((U + I·Rₛ)/(Uₜ·m)) − 1) − (U + I·Rₛ)/Rₚ
```

**Parameter:**
- `I` = Zellstrom [A]
- `U` = Zellspannung [V]
- `E` = Bestrahlungsstärke [W/m²]
- `R_s` = Serienwiderstand [Ω]
- `R_p` = Parallelwiderstand [Ω]
- `c₀` = Proportionalitätsfaktor (0.003 A·m²/W)
- `I_s` = Sperrsättigungsstrom (1e-9 A)
- `U_T` = Temperaturspannung (k·T/e)
- `m` = Diodenfaktor (1.2)

## Installation

### Voraussetzungen
- Python 3.10 oder höher
- uv (empfohlen) oder pip

### Mit uv (empfohlen)

1. Ins Hauptverzeichnis wechseln:
```bash
cd /path/to/RET
```

2. Dependencies installieren:
```bash
uv sync
```

### Mit pip (alternativ)

```bash
pip install numpy scipy streamlit plotly
```

## Verwendung

### App starten

Mit uv:
```bash
cd solarzelle_sim
uv run streamlit run app.py
```

Ohne uv:
```bash
cd solarzelle_sim
streamlit run app.py
```

Die App öffnet sich automatisch im Browser (Standard: http://localhost:8501)


## Entwickelt für

Belegarbeit Regenerative Energietechnik

## Lizenz

Dieses Projekt wurde für Bildungszwecke erstellt.
