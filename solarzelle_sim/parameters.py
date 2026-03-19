"""
Physikalische Konstanten und Modellparameter für Solarzellen-Simulation
"""
import numpy as np
from solver import calc_kennlinie, calc_kennwerte

# ── Physikalische Konstanten ──────────────────────────────────────────────────
k = 1.380658e-23   # Boltzmann-Konstante [J/K]
e = 1.6021773e-19  # Elementarladung [As]

T_default   = 293               # K (ca. 20°C)
U_T_default = k * T_default / e

# Unveränderliche Modellparameter
c0  = 0.003  # Proportionalitätsfaktor [A·m²/W]
m   = 1.2    # Diodenfaktor (Idealitätsfaktor)
I_s = 1e-9   # Sperrsättigungsstrom [A]

# ── Modus: Bestrahlungsstärke E ───────────────────────────────────────────────
E_max    = 1200
E_step   = 50
E_values = [200, 400, 600, 800, 1000]  # W/m² (Kurvenschar)

E_mode_R_s = 0.0     # Ω  (Idealfall: R_s → 0)
E_mode_R_p = np.inf  # Ω  (Idealfall: R_p → ∞)

# ── Modus: Serienwiderstand R_s ───────────────────────────────────────────────
R_s_min    = 0.001
R_s_max    = 0.5
R_s_values = [0.01, 0.05, 0.12, 0.17, 0.2]  # Ω (Kurvenschar)

R_s_mode_E   = 1000  # W/m²
R_s_mode_R_p = 1000  # Ω

# ── Modus: Parallelwiderstand R_p ─────────────────────────────────────────────
R_p_min    = 0.05
R_p_max    = 5
R_p_values = [0.1, 0.2, 0.5, 1, 5]  # Ω (Kurvenschar)

R_p_mode_E   = 1000  # W/m²
R_p_mode_R_s = 0.01  # Ω

# ── Vorberechnete P_max-Werte für feste Leistungsachse ───────────────────────
def _p_max(E, R_s, R_p):
    U, I = calc_kennlinie(c0, E, I_s, U_T_default, m, R_s, R_p)
    return calc_kennwerte(U, I)['P_max']

P_max_E  = _p_max(E_max,      E_mode_R_s,    E_mode_R_p)
P_max_Rs = _p_max(R_s_mode_E, R_s_min,       R_s_mode_R_p)
P_max_Rp = _p_max(R_p_mode_E, R_p_mode_R_s,  R_p_max)

