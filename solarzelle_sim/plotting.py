"""
Plot-Funktionen für Solarzellen-I/U-Kennlinien mit Plotly
"""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

### Konstanten ###

COLORS = ["#A600FF", "#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]
GRIDCOLOR = '#e0e0e0'
GRIDCOLOR_CURRENT = '#ADD8E6'
GRIDCOLOR_POWER = "#FDFDCC"
LINE_WIDTH = 3
I_RANGE = [0, 4]
HOVER_IU = 'U: %{x:.3f} V<br>I: %{y:.3f} A<extra></extra>'

_LAYOUT_BASE = dict(
    hovermode='closest',
    template='plotly_white',
    height=500,
)

_LAYOUT_VARIATION = dict(
    **_LAYOUT_BASE,
    plot_bgcolor="#000c63",
    paper_bgcolor="#3700ff",
    showlegend=True,
    legend=dict(yanchor="top", y=0.99, xanchor="right", x=0.99),
)

_XAXIS_FIXED = dict(range=[0, 0.75], gridcolor=GRIDCOLOR)
_YAXIS_I = dict(range=I_RANGE, gridcolor=GRIDCOLOR)


def _scatter_iu(U, I, label, color):
    return go.Scatter(
        x=U, y=I,
        mode='lines',
        name=label,
        line=dict(color=color, width=LINE_WIDTH),
        hovertemplate=HOVER_IU,
    )



def plot_comparison_simple(U_arrays, I_arrays, labels, title):
    """Kurvenschar: mehrere I-U-Kennlinien in einem Diagramm."""
    fig = go.Figure()
    for i, (U, I, label) in enumerate(zip(U_arrays, I_arrays, labels)):
        fig.add_trace(_scatter_iu(U, I, label, COLORS[i % len(COLORS)]))

    fig.update_layout(
        **_LAYOUT_VARIATION, # pyright: ignore[reportArgumentType]
        xaxis_title='Zellspannung in V',
        yaxis_title='Zellstrom in A',
        xaxis=_XAXIS_FIXED,
        yaxis=_YAXIS_I,
    )
    return fig


def plot_live_slider_with_power(param_values, U_arrays, I_arrays, param_label_fn, title, P_max_fixed=None):
    """
    I-U + P-U Kennlinie mit nativem Plotly-Slider.
    Alle Kurven sind vorberechnet und im Browser als JSON gespeichert –
    das Ziehen des Sliders löst keinen Python-Roundtrip aus.
    """
    P_arrays = [U * I for U, I in zip(U_arrays, I_arrays)]
    P_max = P_max_fixed if P_max_fixed is not None else max(np.max(P) for P in P_arrays)

    mid = len(param_values) // 2
    U0, I0, P0 = U_arrays[mid], I_arrays[mid], P_arrays[mid]
    idx0 = np.argmax(P0)

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Basis-Traces (Startzustand = Mitte des Bereichs)
    fig.add_trace(
        go.Scatter(x=U0, y=I0, mode='lines', name='Strom I',
                   line=dict(color=COLORS[2], width=LINE_WIDTH),
                   hovertemplate=HOVER_IU),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(x=U0, y=P0, mode='lines', name='Leistung P',
                   line=dict(color=COLORS[4], width=LINE_WIDTH, dash='dash'),
                   hovertemplate='U: %{x:.3f} V<br>P: %{y:.3f} W<extra></extra>'),
        secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=[U0[idx0]], y=[I0[idx0]], mode='markers', name='MPP',
            marker=dict(color='red', size=10),
            hovertemplate=f'U: {U0[idx0]:.3f} V<br>I: {I0[idx0]:.3f} A<br>P: {P0[idx0]:.3f} W<extra></extra>',
        ),
        secondary_y=False,
    )

    # Ein Frame pro Parameterwert
    frames = []
    for val, U, I, P in zip(param_values, U_arrays, I_arrays, P_arrays):
        idx_mpp = np.argmax(P)
        U_mpp, I_mpp, P_mpp = U[idx_mpp], I[idx_mpp], P[idx_mpp]
        frames.append(go.Frame(
            name=str(val),
            data=[
                go.Scatter(x=U, y=I),
                go.Scatter(x=U, y=P),
                go.Scatter(
                    x=[U_mpp], y=[I_mpp],
                    hovertemplate=f'U: {U_mpp:.3f} V<br>I: {I_mpp:.3f} A<br>P: {P_mpp:.3f} W<extra></extra>',
                ),
            ],
        ))
    fig.frames = frames

    slider_steps = [
        {
            "args": [
                [str(val)],
                {"frame": {"duration": 0, "redraw": True}, "mode": "immediate", "transition": {"duration": 0}},
            ],
            "label": param_label_fn(val),
            "method": "animate",
        }
        for val in param_values
    ]

    fig.update_layout(
        **_LAYOUT_VARIATION, # pyright: ignore[reportArgumentType]
        title=dict(text=title, font=dict(size=16, color='white')),
        xaxis_title='Zellspannung in V',
        sliders=[{
            "active": mid,
            "steps": slider_steps,
            "x": 0.0,
            "len": 1.0,
            "pad": {"b": 10, "t": 50},
            "currentvalue": {"visible": True, "xanchor": "center", "font": {"size": 14}},
            "transition": {"duration": 0},
        }],
    )
    fig.update_yaxes(title_text='Zellstrom in A', secondary_y=False, range=I_RANGE, gridcolor=GRIDCOLOR_CURRENT)
    fig.update_yaxes(title_text='Leistung in W', secondary_y=True, range=[0, P_max * 1.1], gridcolor=GRIDCOLOR_POWER)
    fig.update_xaxes(range=[0, 0.75], gridcolor=GRIDCOLOR)

    return fig
