"""
Numerischer Solver für die implizite I-U-Kennlinie einer Solarzelle
nach dem Ein-Dioden-Modell
"""
import numpy as np
from scipy.optimize import fsolve, brentq

def f(I, U, c0, E, I_s, U_T, m, R_s, R_p):
    """
    Implizite Gleichung für Ein-Dioden-Modell als Nullstellenproblem:

    I = c₀·E − Iₛ·(e^((U + I·Rₛ)/(Uₜ·m)) − 1) − (U + I·Rₛ)/Rₚ

    Umformung zu f(I) = 0:
    f(I) = c₀·E − Iₛ·(e^((U + I·Rₛ)/(Uₜ·m)) − 1) − (U + I·Rₛ)/Rₚ − I

    Args:
        I: Strom [A]
        U: Spannung [V]
        c0: Proportionalitätsfaktor [A·m²/W]
        E: Bestrahlungsstärke [W/m²]
        I_s: Sperrsättigungsstrom [A]
        U_T: Temperaturspannung [V]
        m: Diodenfaktor
        R_s: Serienwiderstand [Ω]
        R_p: Parallelwiderstand [Ω]

    Returns:
        Wert der Funktion (sollte 0 sein wenn I korrekt)
    """
    # Overflow-Schutz: Exponent begrenzen
    exponent = (U + I * R_s) / (U_T * m)
    exponent = min(exponent, 500)  # Verhindert np.exp Overflow

    # Diodenstrom
    I_D = I_s * (np.exp(exponent) - 1)

    # Leckstrom durch Parallelwiderstand (0 wenn R_p → ∞)
    I_P = 0.0 if np.isinf(R_p) else (U + I * R_s) / R_p

    # Photostrom
    I_ph = c0 * E

    return I_ph - I_D - I_P - I


def solve_I(U, c0, E, I_s, U_T, m, R_s, R_p):
    """
    Berechnet den Strom I für eine gegebene Spannung U

    Args:
        U: Spannung [V]
        c0, E, I_s, U_T, m, R_s, R_p: Modellparameter

    Returns:
        I: Strom [A]
    """
    # Startwert für Solver: Photostrom (Kurzschlussstrom)
    I_start = c0 * E

    try:
        # Primärer Solver: fsolve
        I_solution = fsolve(f, I_start, args=(U, c0, E, I_s, U_T, m, R_s, R_p), full_output=False)
        I = I_solution[0]

        # Plausibilitätsprüfung
        if I < 0 or I > 2 * I_start:
            # Fallback auf brentq mit Intervall
            I = brentq(f, 0, max(I_start * 1.5, 0.1), args=(U, c0, E, I_s, U_T, m, R_s, R_p))

    except:
        # Fallback: brentq mit festem Intervall
        try:
            I_max = max(c0 * E * 1.5, 1.0)  # Sinnvolle obere Grenze
            I = brentq(f, 0, I_max, args=(U, c0, E, I_s, U_T, m, R_s, R_p))
        except:
            # Wenn alles fehlschlägt: 0 zurückgeben
            I = 0

    # Negative Werte auf 0 clippen (physikalisch: kein Rückstrom im Normalbetrieb)
    return max(I, 0)


def calc_kennlinie(c0, E, I_s, U_T, m, R_s, R_p, U_max=0.85, U_points=200):
    """
    Berechnet die vollständige I-U-Kennlinie

    Args:
        c0, E, I_s, U_T, m, R_s, R_p: Modellparameter
        U_max: Maximale Spannung [V]
        U_points: Anzahl Datenpunkte

    Returns:
        U_array: Spannungswerte [V]
        I_array: Zugehörige Stromwerte [A]
    """
    # Spannungsarray erzeugen
    U_array = np.linspace(0, U_max, U_points)

    # Grenzfall: Keine Bestrahlung
    if E == 0:
        return U_array, np.zeros_like(U_array)

    # Stromwerte für jeden Spannungswert berechnen
    I_array = np.array([solve_I(U, c0, E, I_s, U_T, m, R_s, R_p) for U in U_array])

    return U_array, I_array


def calc_kennwerte(U_array, I_array):
    """
    Berechnet charakteristische Kennwerte einer Kennlinie

    Args:
        U_array: Spannungswerte [V]
        I_array: Stromwerte [A]

    Returns:
        dict mit I_sc, U_oc, P_max, FF
    """
    # Kurzschlussstrom (bei U=0)
    I_sc = I_array[0] if len(I_array) > 0 else 0

    # Leerlaufspannung (U bei I≈0)
    # Finde Index wo I am nächsten zu 0 ist
    idx_oc = np.argmin(np.abs(I_array))
    U_oc = U_array[idx_oc] if len(U_array) > 0 else 0

    # Leistungskurve
    P_array = U_array * I_array

    # Maximale Leistung (Maximum Power Point)
    P_max = np.max(P_array)
    idx_mpp = np.argmax(P_array)
    U_mpp = U_array[idx_mpp]
    I_mpp = I_array[idx_mpp]

    # Füllfaktor
    FF = P_max / (I_sc * U_oc) if (I_sc * U_oc) > 0 else 0

    return {
        'I_sc': I_sc,
        'U_oc': U_oc,
        'P_max': P_max,
        'FF': FF,
        'U_mpp': U_mpp,
        'I_mpp': I_mpp
    }

