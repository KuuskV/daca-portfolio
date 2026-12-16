from math import ceil

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.data_loader import load_products, load_sales


st.set_page_config(page_title="Tartu müügiülevaade", layout="wide")

TEAL = "#009B8D"
NAVY = "#1A1A2E"
WHITE = "#FFFFFF"
LIGHT_GRAY = "#F8F9FA"
GRID = "#E0E0E0"


def format_number(value):
    return f"{value:,.0f}".replace(",", " ")


def euro(value):
    return f"{format_number(value)} €"


def signed_euro(value):
    sign = "+" if value > 0 else "−" if value < 0 else ""
    return f"{sign}{euro(abs(value))}"


def set_euro_axis(figure, maximum, step):
    ticks = list(range(0, ceil(maximum / step) * step + 1, step))
    figure.update_yaxes(
        rangemode="tozero",
        tickmode="array",
        tickvals=ticks,
        ticktext=[f"<b>{format_number(tick)}</b>" for tick in ticks],
        gridcolor=GRID,
    )


# Laadi müügiandmed ja vali kaks võrreldavat täisaastat.
df = pd.DataFrame(load_sales())
df["sale_date"] = pd.to_datetime(df["sale_date"])

period = df.loc[
    (df["sale_date"] >= "2023-01-01")
    & (df["sale_date"] < "2025-01-01")
].copy()


def monthly_revenue(location):
    sales = period.loc[period["store_location"].eq(location)]
    monthly = (
        sales.groupby(sales["sale_date"].dt.to_period("M"))["total_price"]
        .sum()
        .reset_index(name="muugitulu")
    )
    monthly["kuu"] = monthly["sale_date"].dt.to_timestamp()
    return monthly


# Arvuta Tartu müügitulu ja Tallinna võrdlusnäitaja.
monthly = monthly_revenue("Tartu")
tallinn_monthly = monthly_revenue("Tallinn")

monthly["aasta"] = monthly["kuu"].dt.year
monthly["kuu_nr"] = monthly["kuu"].dt.month
monthly["summa_sildil"] = monthly["muugitulu"].map(euro)

annual = monthly.groupby("aasta")["muugitulu"].sum()
growth_pct = (annual.loc[2024] / annual.loc[2023] - 1) * 100
growth_label = f"{growth_pct:+.1f}%".replace(".", ",")

comparison = monthly.pivot(
    index="kuu_nr",
    columns="aasta",
    values="muugitulu",
)
months_up = int((comparison[2024] > comparison[2023]).sum())

peak = monthly.loc[monthly["muugitulu"].idxmax()]
peak_month = peak["kuu"]


# Juhtide kokkuvõte.
st.subheader("Juhtide kokkuvõte")
st.markdown(
    f"- Tartu müügitulu kasvas 2024. aastal **{growth_label}**: "
    f"**{euro(annual.loc[2023])}** → **{euro(annual.loc[2024])}**.\n"
    f"- Müügitulu oli 2024. aastal **{months_up} kuul 12-st** "
    "suurem kui 2023. aasta samal kuul.\n"
    f"- Suurim kuutulu oli {peak_month:%m.%Y}: "
    f"**{euro(peak['muugitulu'])}**."
)


# Esimene graafik: Tartu müügitulu kuude kaupa.
fig = px.line(
    monthly,
    x="kuu",
    y="muugitulu",
    markers=True,
    custom_data=["summa_sildil"],
    title="Tartu müügitulu kuude kaupa",
    labels={"kuu": "Kuu", "muugitulu": "Müügitulu (€)"},
)
fig.update_traces(
    line_color=TEAL,
    marker_color=TEAL,
    hovertemplate="%{x|%m.%Y}<br><b>%{customdata[0]}</b><extra></extra>",
)
fig.update_layout(
    font_color=NAVY,
    paper_bgcolor=WHITE,
    plot_bgcolor=LIGHT_GRAY,
    height=360,
)
fig.add_annotation(
    x=peak_month,
    y=peak["muugitulu"],
    text=f"Tipp {peak_month:%m.%Y}: <b>{euro(peak['muugitulu'])}</b>",
    showarrow=True,
    arrowhead=2,
    ax=-95,
    ay=-30,
    font=dict(color=NAVY),
    arrowcolor=NAVY,
    bgcolor=WHITE,
)

monthly_max = monthly["muugitulu"].max()

if len(tallinn_monthly) == 24:
    tallinn_average = tallinn_monthly["muugitulu"].mean()
    monthly_max = max(monthly_max, tallinn_average)
    fig.add_hline(
        y=tallinn_average,
        line_dash="dash",
        line_color=NAVY,
        annotation_text="Tallinna keskmine kuutulu",
        annotation_position="bottom left",
        annotation_font_color=NAVY,
    )

set_euro_axis(fig, monthly_max, 10_000)
fig.update_yaxes(range=[0, monthly_max * 1.08])


# Teine graafik: Tartu kahe aasta võrdlus.
annual_chart = pd.DataFrame({
    "positsioon": [0, 1],
    "aasta": ["2023", "2024"],
    "muugitulu": [annual.loc[2023], annual.loc[2024]],
})
annual_chart["summa_sildil"] = annual_chart["muugitulu"].map(euro)

fig_annual = px.bar(
    annual_chart,
    x="positsioon",
    y="muugitulu",
    custom_data=["aasta", "summa_sildil"],
    title="Tartu müügitulu aastate kaupa",
    labels={"positsioon": "Aasta", "muugitulu": "Müügitulu (€)"},
    color_discrete_sequence=[TEAL],
)
fig_annual.update_traces(
    width=0.56,
    hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b><extra></extra>",
)
fig_annual.update_layout(
    font_color=NAVY,
    paper_bgcolor=WHITE,
    plot_bgcolor=LIGHT_GRAY,
    height=360,
)
fig_annual.update_xaxes(
    type="linear",
    range=[-0.55, 1.55],
    tickmode="array",
    tickvals=[0, 1],
    ticktext=["2023", "2024"],
    showgrid=False,
)

annual_max = annual.max() * 1.25
set_euro_axis(fig_annual, annual_max, 50_000)
fig_annual.update_yaxes(range=[0, annual_max])

fig_annual.add_annotation(
    x=0,
    y=annual.loc[2023],
    text=f"<b>{euro(annual.loc[2023])}</b>",
    showarrow=False,
    yanchor="bottom",
    yshift=6,
    font=dict(color=NAVY),
)
fig_annual.add_annotation(
    x=1,
    y=annual.loc[2024],
    text=f"<b>{euro(annual.loc[2024])}</b><br><b>{growth_label}</b> vs 2023",
    showarrow=False,
    yanchor="bottom",
    yshift=6,
    font=dict(color=NAVY),
)

# Kuva esimesed kaks graafikut kõrvuti fikseeritud mõõtudes.
with st.container(horizontal=True, wrap=False, gap=20):
    st.plotly_chart(fig, width=720, height=360, theme=None)
    st.plotly_chart(fig_annual, width=440, height=360, theme=None)


# Kolmas graafik: toodete panus Tartu müügitulu muutusse.
tartu_products = period.loc[
    period["store_location"].eq("Tartu")
    & period["product_id"].notna(),
    ["product_id", "sale_date", "total_price"],
].copy()
tartu_products["product_id"] = tartu_products["product_id"].astype("string")
tartu_products["aasta"] = tartu_products["sale_date"].dt.year

product_change = (
    tartu_products.groupby(["product_id", "aasta"])["total_price"]
    .sum()
    .unstack(fill_value=0)
    .reindex(columns=[2023, 2024], fill_value=0)
    .rename(columns={2023: "tulu_2023", 2024: "tulu_2024"})
    .reset_index()
)
product_change["muutus"] = (
    product_change["tulu_2024"] - product_change["tulu_2023"]
)

products = pd.DataFrame(load_products())[["product_id", "product_name"]].copy()
products["product_id"] = products["product_id"].astype("string")

product_change = product_change.merge(
    products.drop_duplicates("product_id"),
    on="product_id",
    how="left",
)
product_change["toode"] = product_change["product_name"].fillna(
    "Toode " + product_change["product_id"]
)

gainers = product_change.loc[product_change["muutus"] > 0].nlargest(3, "muutus")
decliners = product_change.loc[product_change["muutus"] < 0].nsmallest(3, "muutus")
shown = pd.concat([gainers, decliners]).sort_values("muutus")

# Erista tooted ka siis, kui kahel tootel on sama nimi.
duplicate_names = shown["toode"].duplicated(keep=False)
shown.loc[duplicate_names, "toode"] = (
    shown.loc[duplicate_names, "toode"]
    + " ("
    + shown.loc[duplicate_names, "product_id"]
    + ")"
)

shown["suund"] = shown["muutus"].map(lambda value: "Kasv" if value > 0 else "Langus")
shown["muutuse_silt"] = shown["muutus"].map(signed_euro)
shown["2023_silt"] = shown["tulu_2023"].map(euro)
shown["2024_silt"] = shown["tulu_2024"].map(euro)

fig_products = px.bar(
    shown,
    x="muutus",
    y="toode",
    color="suund",
    orientation="h",
    text="muutuse_silt",
    custom_data=["2023_silt", "2024_silt", "muutuse_silt"],
    title="Millised tooted mõjutasid Tartu müügitulu kasvu enim?",
    labels={"muutus": "Müügitulu muutus võrreldes 2023. aastaga (€)", "toode": ""},
    color_discrete_map={"Kasv": TEAL, "Langus": NAVY},
)
fig_products.update_traces(
    texttemplate="<b>%{text}</b>",
    textposition="inside",
    insidetextfont=dict(color=WHITE),
    hovertemplate=(
        "%{y}<br>"
        "2023: <b>%{customdata[0]}</b><br>"
        "2024: <b>%{customdata[1]}</b><br>"
        "Muutus: <b>%{customdata[2]}</b><extra></extra>"
    ),
)
fig_products.update_layout(
    font_color=NAVY,
    paper_bgcolor=WHITE,
    plot_bgcolor=LIGHT_GRAY,
    showlegend=False,
    margin=dict(l=20, r=75, t=55, b=55),
)
fig_products.update_yaxes(
    automargin=True,
    categoryorder="array",
    categoryarray=shown["toode"].tolist(),
)
fig_products.update_xaxes(
    gridcolor=GRID,
    zeroline=True,
    zerolinecolor=NAVY,
    zerolinewidth=1,
)

st.plotly_chart(fig_products, width=1180, height=380, theme=None)


# Andmelugu kasutab samadest andmetest arvutatud tooteleide.
st.subheader("Andmelugu")

story = (
    f"Tartu müügitulu kasvas 2024. aastal **{growth_label}** ja oli "
    f"**{months_up} kuul 12-st** suurem kui 2023. aasta samal kuul. "
)

if not gainers.empty and not decliners.empty:
    top_gain = gainers.iloc[0]
    top_decline = decliners.iloc[0]
    story += (
        f"Suurim kasv oli tootel „{top_gain['toode']}” "
        f"(**{signed_euro(top_gain['muutus'])}**) ja suurim langus "
        f"tootel „{top_decline['toode']}” "
        f"(**{signed_euro(top_decline['muutus'])}**). "
        "Enne järgmise hooaja tellimusi tasub kontrollida, kas suurim langus "
        "tuli väiksemast müügikogusest või madalamast keskmisest müügihinnast."
    )

st.markdown(story)
