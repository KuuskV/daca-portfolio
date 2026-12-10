import plotly.express as px
import streamlit as st

from dashboard.data_loader import load_sales

TEAL = "#009B8D"
NAVY = "#1A1A2E"
WHITE = "#FFFFFF"


def show_chart(fig):
    fig.update_traces(marker_color=TEAL)
    fig.update_layout(
        font_color=NAVY,
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
    )
    fig.update_yaxes(gridcolor="#E5E7EB")
    st.plotly_chart(fig, theme=None)


st.title("Liisi operatsioonide vaade")

sales = load_sales()
sales["myygikoht"] = sales["store_location"].fillna("Online")

revenue = (
    sales.groupby("myygikoht", as_index=False)["total_price"]
    .sum()
    .sort_values("total_price", ascending=False)
)

show_chart(
    px.bar(
        revenue,
        x="myygikoht",
        y="total_price",
        title="Müügitulu müügikoha järgi",
        labels={
            "myygikoht": "Müügikoht",
            "total_price": "Müügitulu (€)",
        },
    )
)

# Laoseisu koondandmed Supabase'i SQL-päringust.
show_chart(
    px.bar(
        x=["Meesteriided", "Lasteriided", "Jalanõud", "Naisteriided", "Aksessuaarid"],
        y=[77701, 64805, 59452, 57179, 46396],
        title="Laoseis tootekategooriate lõikes",
        labels={"x": "Tootekategooria", "y": "Laokogus (ühikut)"},
    )
)

st.caption(
    "Arvestatud on 2025. aasta jaanuaris ja veebruaris uuendatud kirjeid. "
    "Negatiivsed laokogused on välja jäetud."
)

st.write(
    "Meesteriideid oli laos kõige rohkem (77 701 ühikut), "
    "kuid just selles kategoorias jäi laoseis kõige sagedamini "
    "alla tellimispiiri: 49 juhul 267-st (18,4%). "
    "Sama toodet arvestati igas asukohas eraldi."
)

