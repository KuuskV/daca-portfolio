import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from dashboard.data_loader import load_sales

st.set_page_config(page_title="Liisi operatsioonide vaade", layout="wide")

TEAL = "#009B8D"
NAVY = "#1A1A2E"
WHITE = "#FFFFFF"

sales = load_sales()
sales["myygikoht"] = sales["store_location"].fillna("Online")

revenue = (
    sales.groupby("myygikoht", as_index=False)["total_price"]
    .sum()
    .sort_values("total_price", ascending=False)
)
revenue["osakaal"] = revenue["total_price"] / revenue["total_price"].sum()

# Laoseisu koondandmed Supabase'i SQL-päringust.
categories = [
    "Meesteriided", "Lasteriided", "Jalanõud", "Naisteriided", "Aksessuaarid"
]
stock = [77701, 64805, 59452, 57179, 46396]

fig = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=(
        "Müügitulu müügikoha järgi",
        "Laoseis tootekategooriate lõikes",
    ),
    horizontal_spacing=0.13,
)

fig.add_trace(
    go.Bar(
        x=revenue["myygikoht"],
        y=revenue["total_price"],
        marker_color=TEAL,
        text=[f"{share:.1%}".replace(".", ",") for share in revenue["osakaal"]],
        textposition="outside",
        hovertemplate="%{x}: %{y:,.2f} €<extra></extra>",
    ),
    row=1, col=1,
)

fig.add_trace(
    go.Bar(
        x=categories,
        y=stock,
        marker_color=TEAL,
        hovertemplate="%{x}: %{y:,d} ühikut<extra></extra>",
    ),
    row=1, col=2,
)

fig.update_layout(
    height=380,
    margin=dict(l=65, r=30, t=55, b=55),
    showlegend=False,
    font=dict(color=NAVY, size=13),
    paper_bgcolor=WHITE,
    plot_bgcolor=WHITE,
)
fig.update_yaxes(gridcolor="#E5E7EB")
fig.update_yaxes(
    title_text="Müügitulu (€)",
    range=[0, revenue["total_price"].max() * 1.17],
    row=1, col=1,
)
fig.update_yaxes(title_text="Laokogus (ühikut)", row=1, col=2)

st.title("Liisi operatsioonide vaade")
st.plotly_chart(fig, theme=None, config={"displayModeBar": False})

st.caption(
    "Laoseis: arvestatud on 2025. aasta jaanuaris ja veebruaris uuendatud "
    "kirjeid. Negatiivsed laokogused on välja jäetud."
)
st.write(
    "Meesteriideid oli laos kõige rohkem (77 701 ühikut), "
    "kuid just selles kategoorias jäi laoseis kõige sagedamini "
    "alla tellimispiiri: 49 juhul 267-st (18,4%). "
    "Sama toodet arvestati igas asukohas eraldi."
)
