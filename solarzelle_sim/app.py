"""
Solarzellen-I/U-Kennlinien-Simulator
Interaktive Streamlit-App zur Simulation von Solarzellen nach dem Ein-Dioden-Modell

Author: Piotr Stadnik
Universität: HS Anhalt
Studiengang: FET
Matrikelnummer: 5111455
Fach: Regenerative Energiesysteme
Professor: Torsten Büchner
"""
import streamlit as st
import numpy as np

from pathlib import Path
from solver import calc_kennlinie, calc_kennwerte
from plotting import plot_comparison_simple, plot_live_slider_with_power
import parameters as params

IMG_DIR = Path(__file__).parent.parent / "assets"




# Seitenkonfiguration
st.set_page_config(
    page_title="Solarzellen-Simulator",
    page_icon="☀️",
    layout="wide"
)
@st.cache_data
def precompute_curves(mode, param_values):
    """Pre-computes all I-U curves. Cached so it only runs once per parameter set."""
    U_arrays, I_arrays = [], []
    for v in param_values:
        if mode == "E":
            U, I = calc_kennlinie(params.c0, v, params.I_s, params.U_T_default,
                                  params.m, params.E_mode_R_s, params.E_mode_R_p, U_points=200)
        elif mode == "Rs":
            U, I = calc_kennlinie(params.c0, params.R_s_mode_E, params.I_s, params.U_T_default,
                                  params.m, v, params.R_s_mode_R_p, U_points=200)
        else:  # Rp
            U, I = calc_kennlinie(params.c0, params.R_p_mode_E, params.I_s, params.U_T_default,
                                  params.m, params.R_p_mode_R_s, v, U_points=200)
        U_arrays.append(U)
        I_arrays.append(I)
    return U_arrays, I_arrays

# Titel und Beschreibung
st.title("☀️ Solarzellen-Kennlinien-Simulator")


with st.expander("Diese App simuliert die I-U-Kennlinie einer Solarzelle nach dem **Ein-Dioden-Modell**:"):
    st.markdown("""
$$
I = c_0 \\cdot E - I_s \\cdot \\left( e^{\\frac{U + I \\cdot R_s}{U_T \\cdot m}} - 1 \\right) - \\frac{U + I \\cdot R_s}{R_p}
$$
""")
    _col_text, _col_img = st.columns([1, 2])
    with _col_text:
        st.markdown("""
**Legende:**
- $I$ = Zellstrom [A]
- $U$ = Zellspannung [V]
- $E$ = Bestrahlungsstärke [W/m²]
- $R_s$ = Serienwiderstand [Ω]
- $R_p$ = Parallelwiderstand [Ω]
- $c_0$ = Proportionalitätsfaktor
- $I_s$ = Sperrsättigungsstrom [A]
- $U_T$ = Temperaturspannung [V]
- $m$ = Diodenfaktor
""")
    with _col_img:
        st.image(str(IMG_DIR / "ein_dioden_model_dark.png"), use_container_width=False)

st.divider()

# Sidebar: Darstellungsmodus 
kurven_modus = st.sidebar.radio(
    "Darstellung:",
    [ "Variable I-U-Kennlinie","Kurvenschar"],
    horizontal=True,
)
show_multiple = kurven_modus == "Kurvenschar"

st.sidebar.divider()

# Sidebar: Modusauswahl
st.sidebar.header("Modus-Auswahl")
mode = st.sidebar.radio(
    "Wähle den Variationsparameter:",
    ["Bestrahlungsstärke E", "Serienwiderstand R_s", "Parallelwiderstand R_p"]
)

# Sidebar: Konstanten anzeigen
st.sidebar.divider()
st.sidebar.subheader("Physikalische Konstanten")
st.sidebar.text(f"Temperatur T = {params.T_default} K")
st.sidebar.text(f"U_T = {params.U_T_default:.4f} V")
st.sidebar.text(f"c₀ = {params.c0} A·m²/W")
st.sidebar.text(f"m = {params.m}")
st.sidebar.text(f"I_s = {params.I_s} A")

# Hauptbereich: Je nach Modus
if mode == "Bestrahlungsstärke E":
    st.header("Variation der Bestrahlungsstärke E")

    col1, col2 = st.columns([1, 3])

    with col1:
        st.subheader("Parameter")

        if show_multiple:
            st.write("**Vordefinierte Werte:**")
            E_values = params.E_values
            st.write(f"E = {E_values} W/m²")
        else:
            st.write(f"**Bereich:** {params.E_step} – {params.E_max} W/m²")
            st.caption("Slider befindet sich im Diagramm →")

        st.divider()
        st.write("**Angenommene Parameter:**")
        st.write("Idealfall: $R_s \\to 0$, $R_p \\to \\infty$")
        st.text(f"R_s = {params.E_mode_R_s} Ω")
        st.text("R_p = ∞ Ω")

    with col2:
        st.subheader("Kennlinien")
        if show_multiple:
            U_arrays, I_arrays, labels = [], [], []
            for E_val in E_values:
                U, I = calc_kennlinie(
                    params.c0, E_val, params.I_s, params.U_T_default,
                    params.m, params.E_mode_R_s, params.E_mode_R_p
                )
                U_arrays.append(U)
                I_arrays.append(I)
                labels.append(f"E = {E_val} W/m²")
            fig = plot_comparison_simple(
                U_arrays, I_arrays, labels,
                "I-U-Kennlinie in Abhängigkeit der Bestrahlungsstärke E"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            E_live = list(range(params.E_step, params.E_max + 1, params.E_step))
            all_U, all_I = precompute_curves("E", tuple(E_live))
            fig = plot_live_slider_with_power(
                E_live, all_U, all_I,
                lambda v: f"{v} W/m²",
                "I-U-Kennlinie – Bestrahlungsstärke E",
                P_max_fixed=params.P_max_E,
            )
            st.plotly_chart(fig, use_container_width=True)

    if show_multiple:
        st.divider()
        st.subheader("Kennwerte")
        cols = st.columns(len(E_values))
        for col, E_val, U, I in zip(cols, E_values, U_arrays, I_arrays):
            kw = calc_kennwerte(U, I)
            with col:
                st.metric(f"E = {E_val} W/m²", "")
                st.write(f"**I_sc** = {kw['I_sc']:.3f} A")
                st.write(f"**U_oc** = {kw['U_oc']:.3f} V")
                st.write(f"**P_max** = {kw['P_max']:.3f} W")
                st.write(f"**FF** = {kw['FF']:.3f}")


elif mode == "Serienwiderstand R_s":
    st.header("Variation des Serienwiderstands R_s")

    col1, col2 = st.columns([1, 3])

    with col1:
        st.subheader("Parameter")

        if show_multiple:
            st.write("**Vordefinierte Werte:**")
            R_s_values = params.R_s_values
            st.write(f"R_s = {R_s_values} Ω")
        else:
            st.write(f"**Bereich:** {params.R_s_min*1000:.0f} – {params.R_s_max*1000:.0f} mΩ")
            st.caption("Slider befindet sich im Diagramm →")

        st.divider()
        st.write("**Angenommene Parameter:**")
        st.text(f"E = {params.R_s_mode_E} W/m²")
        st.text(f"R_p = {params.R_s_mode_R_p} Ω")

    with col2:
        st.subheader("Kennlinien")
        if show_multiple:
            U_arrays, I_arrays, labels = [], [], []
            for R_s_val in R_s_values:
                U, I = calc_kennlinie(
                    params.c0, params.R_s_mode_E, params.I_s, params.U_T_default,
                    params.m, R_s_val, params.R_s_mode_R_p
                )
                U_arrays.append(U)
                I_arrays.append(I)
                labels.append(f"Rs = {R_s_val*1000:.0f} mΩ" if R_s_val < 1 else f"Rs = {R_s_val:.2f} Ω")
            fig = plot_comparison_simple(
                U_arrays, I_arrays, labels,
                "I-U-Kennlinie in Abhängigkeit des Serienwiderstands R_s"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            R_s_live = [round(v, 4) for v in np.linspace(params.R_s_min, params.R_s_max, 50)]
            all_U, all_I = precompute_curves("Rs", tuple(R_s_live))
            fig = plot_live_slider_with_power(
                R_s_live, all_U, all_I,
                lambda v: f"{v*1000:.0f} mΩ" if v < 1 else f"{v:.2f} Ω",
                "I-U-Kennlinie – Serienwiderstand R_s",
                P_max_fixed=params.P_max_Rs,
            )
            st.plotly_chart(fig, use_container_width=True)

    if show_multiple:
        st.divider()
        st.subheader("Kennwerte")
        cols = st.columns(len(R_s_values))
        for col, R_s_val, U, I in zip(cols, R_s_values, U_arrays, I_arrays):
            kw = calc_kennwerte(U, I)
            label = f"{R_s_val*1000:.0f} mΩ" if R_s_val < 1 else f"{R_s_val:.2f} Ω"
            with col:
                st.metric(f"R_s = {label}", "")
                st.write(f"**I_sc** = {kw['I_sc']:.3f} A")
                st.write(f"**U_oc** = {kw['U_oc']:.3f} V")
                st.write(f"**P_max** = {kw['P_max']:.3f} W")
                st.write(f"**FF** = {kw['FF']:.3f}")


else:  # Parallelwiderstand R_p
    st.header("Variation des Parallelwiderstands R_p")

    col1, col2 = st.columns([1, 3])

    with col1:
        st.subheader("Parameter")

        if show_multiple:
            st.write("**Vordefinierte Werte:**")
            R_p_values = params.R_p_values
            st.write(f"R_p = {R_p_values} Ω")
        else:
            st.write(f"**Bereich:** {params.R_p_min:.2f} – {params.R_p_max:.1f} Ω")
            st.caption("Slider befindet sich im Diagramm →")

        st.divider()
        st.write("**Angenommene Parameter:**")
        st.text(f"E = {params.R_p_mode_E} W/m²")
        st.text(f"R_s = {params.R_p_mode_R_s} Ω")


    with col2:
        st.subheader("Kennlinien")
        if show_multiple:
            U_arrays, I_arrays, labels = [], [], []
            for R_p_val in R_p_values:
                U, I = calc_kennlinie(
                    params.c0, params.R_p_mode_E, params.I_s, params.U_T_default,
                    params.m, params.R_p_mode_R_s, R_p_val
                )
                U_arrays.append(U)
                I_arrays.append(I)
                labels.append(f"Rp = {R_p_val} Ω")
            fig = plot_comparison_simple(
                U_arrays, I_arrays, labels,
                "I-U-Kennlinie in Abhängigkeit des Parallelwiderstands R_p"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            R_p_live = [round(v, 3) for v in np.linspace(params.R_p_min, params.R_p_max, 50)]
            all_U, all_I = precompute_curves("Rp", tuple(R_p_live))
            fig = plot_live_slider_with_power(
                R_p_live, all_U, all_I,
                lambda v: f"{v:.2f} Ω",
                "I-U-Kennlinie – Parallelwiderstand R_p",
                P_max_fixed=params.P_max_Rp,
            )
            st.plotly_chart(fig, use_container_width=True)

    if show_multiple:
        st.divider()
        st.subheader("Kennwerte")
        cols = st.columns(len(R_p_values))
        for col, R_p_val, U, I in zip(cols, R_p_values, U_arrays, I_arrays):
            kw = calc_kennwerte(U, I)
            with col:
                st.metric(f"R_p = {R_p_val} Ω", "")
                st.write(f"**I_sc** = {kw['I_sc']:.3f} A")
                st.write(f"**U_oc** = {kw['U_oc']:.3f} V")
                st.write(f"**P_max** = {kw['P_max']:.3f} W")
                st.write(f"**FF** = {kw['FF']:.3f}")


# Footer
st.divider()
st.caption("""
Solarzellen-I/U-Kennlinien-Simulator | Ein-Dioden-Modell | Regenerative Energietechnik

**Autor:** Piotr Stadnik  
**Matrikelnummer:** 5111455  
**Universität:** HS Anhalt | **Studiengang:** FET  
**Fach:** Regenerative Energiesysteme | **Professor:** Torsten Büchner
""")


