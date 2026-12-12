"""Build the Vega-Lite specs for the Part 3 article (Omkar's charts).

Run:  python make_charts.py   (needs altair 5.x for the template's vega-lite 5, and vl-convert-python)
Writes assets/json/dashboard.json, assets/json/airline_causes.json and assets/pngs/ord_heatmap.png.
The specs load the data by URL from our GitHub repo, so the JSON files stay
tiny and the page always uses the hosted ord_delays.csv.
"""
from pathlib import Path

import altair as alt

DATA_URL = ("https://raw.githubusercontent.com/truptireddy23/"
            "ord-flight-delays/main/data/ord_delays.csv")
OUT = Path(__file__).parent / "assets" / "json"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Same cause names, order and colors as the Part 2 dashboard (team decision).
CAUSES = {
    "carrier_ct": "Airline",
    "late_aircraft_ct": "Late-arriving aircraft",
    "nas_ct": "Air traffic system (NAS)",
    "weather_ct": "Extreme weather",
    "security_ct": "Security",
}
CAUSE_ORDER = list(CAUSES.values())
CAUSE_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
HEAT_RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

# Vega expression that turns a raw column name into its readable cause label
CAUSE_EXPR = "{" + ",".join(f"'{k}':'{v}'" for k, v in CAUSES.items()) + "}[datum.cause_col]"
CAUSE_RANK_EXPR = f"indexof({CAUSE_ORDER}, datum.cause)"

# Airlines by total ORD arrivals, "Other airlines" last
AIRLINES = ["United", "SkyWest", "American", "Envoy Air", "Air Wisconsin",
            "Republic", "GoJet", "Delta", "Other airlines"]

data = alt.UrlData(DATA_URL, format=alt.CsvDataFormat(type="csv"))


def style(chart):
    return chart.configure_view(stroke=None).configure_axis(
        labelFontSize=12, titleFontSize=13, grid=False,
        domainColor="#9c9c9c", tickColor="#9c9c9c", labelColor="#333", titleColor="#333",
    ).configure_axisY(grid=False).configure_legend(
        labelFontSize=12, titleFontSize=12, labelColor="#333", titleColor="#333",
    ).configure_title(
        fontSize=16, subtitleFontSize=12, subtitleColor="#555", anchor="start", color="#222",
    )


# ---------------------------------------------------------------------------
# 1. Central chart: public version of the Part 2 dashboard
# ---------------------------------------------------------------------------
def dashboard():
    pick = alt.selection_point(fields=["year", "month"], on="click",
                               clear="dblclick", toggle=True)
    base = alt.Chart(data)

    heatmap = base.transform_aggregate(
        flights="sum(arr_flights)", delayed="sum(arr_del15)",
        groupby=["year", "month", "month_name"],
    ).transform_calculate(
        pct_delayed="datum.delayed / datum.flights * 100",
    ).mark_rect(stroke="white", strokeWidth=2, cornerRadius=2).encode(
        x=alt.X("month_name:O", sort=MONTHS, title=None,
                axis=alt.Axis(labelAngle=0, orient="top", ticks=False, domain=False)),
        y=alt.Y("year:O", title=None, sort="descending",
                axis=alt.Axis(ticks=False, domain=False)),
        color=alt.Color("pct_delayed:Q", title="Share of arrivals 15+ min late (%)",
                        scale=alt.Scale(range=HEAT_RAMP),
                        legend=alt.Legend(orient="bottom", gradientLength=300,
                                          format=".0f", titleLimit=320)),
        opacity=alt.condition(pick, alt.value(1), alt.value(0.25)),
        tooltip=[
            alt.Tooltip("month_name:N", title="Month"),
            alt.Tooltip("year:O", title="Year"),
            alt.Tooltip("pct_delayed:Q", title="Arrivals 15+ min late (%)", format=".1f"),
            alt.Tooltip("delayed:Q", title="Late arrivals", format=",.0f"),
            alt.Tooltip("flights:Q", title="All arrivals", format=",.0f"),
        ],
    ).add_params(pick).properties(
        width=350, height=330,
        title=alt.Title("1. Pick a month",
                        subtitle=["Darker squares = a higher share of flights late. Click a",
                                  "square to filter the chart on the right. Shift-click",
                                  "adds more, double-click resets."]),
    )

    bars = base.transform_filter(pick).transform_joinaggregate(
        airline_flights="sum(arr_flights)", groupby=["airline"],
    ).transform_fold(
        list(CAUSES.keys()), as_=["cause_col", "delayed_count"],
    ).transform_aggregate(
        delayed_count="sum(delayed_count)", airline_flights="max(airline_flights)",
        groupby=["airline", "cause_col"],
    ).transform_calculate(
        cause=CAUSE_EXPR,
        pct="datum.delayed_count / datum.airline_flights * 100",
        cause_rank=CAUSE_RANK_EXPR,
    ).transform_joinaggregate(
        airline_total="sum(pct)", groupby=["airline"],
    ).mark_bar(stroke="white", strokeWidth=1.5, height={"band": 0.7}).encode(
        y=alt.Y("airline:N", title=None,
                sort=alt.EncodingSortField(field="airline_total", op="max", order="descending"),
                axis=alt.Axis(ticks=False, domain=False, labelLimit=140)),
        x=alt.X("pct:Q", stack="zero", title="Share of the airline's O'Hare arrivals 15+ min late (%)",
                axis=alt.Axis(grid=True, gridColor="#eeeeee", tickCount=6)),
        color=alt.Color("cause:N", title="Why the flight was late",
                        scale=alt.Scale(domain=CAUSE_ORDER, range=CAUSE_COLORS),
                        legend=alt.Legend(orient="bottom", columns=2, titleLimit=300,
                                          labelLimit=220, symbolType="square")),
        order=alt.Order("cause_rank:Q"),
        tooltip=[
            alt.Tooltip("airline:N", title="Airline"),
            alt.Tooltip("cause:N", title="Cause"),
            alt.Tooltip("pct:Q", title="Arrivals late from this cause (%)", format=".1f"),
            alt.Tooltip("airline_total:Q", title="Arrivals late, all causes (%)", format=".1f"),
            alt.Tooltip("airline_flights:Q", title="Arrivals in selected months", format=",.0f"),
        ],
    ).properties(
        width=350, height=330,
        title=alt.Title("2. See who was late, and why",
                        subtitle=["Each bar is one airline, longest (worst) on top.",
                                  "Colors split the late flights by cause.",
                                  "Shows all months until you click a square."]),
    )

    return heatmap, style(alt.hconcat(heatmap, bars, spacing=40).resolve_scale(color="independent"))


# ---------------------------------------------------------------------------
# 2. Extra chart: airline dropdown -> delay causes over time
# ---------------------------------------------------------------------------
def airline_causes():
    airline_pick = alt.param(
        name="airline_pick", value="All airlines",
        bind=alt.binding_select(options=["All airlines"] + AIRLINES, name="Airline: "),
    )

    chart = alt.Chart(data).add_params(airline_pick).transform_filter(
        "airline_pick == 'All airlines' || datum.airline == airline_pick"
    ).transform_aggregate(
        arr_flights="sum(arr_flights)", arr_del15="sum(arr_del15)",
        **{k: f"sum({k})" for k in CAUSES},
        groupby=["year", "month"],
    ).transform_calculate(
        date="datetime(datum.year, datum.month - 1, 1)",
        total_pct="datum.arr_del15 / datum.arr_flights * 100",
    ).transform_fold(
        list(CAUSES.keys()), as_=["cause_col", "delayed_count"],
    ).transform_calculate(
        cause=CAUSE_EXPR,
        pct="datum.delayed_count / datum.arr_flights * 100",
        cause_rank=CAUSE_RANK_EXPR,
    ).mark_bar(width={"band": 0.85}).encode(
        x=alt.X("yearmonth(date):T", title=None,
                axis=alt.Axis(format="%Y", tickCount="year", labelAngle=0, ticks=False)),
        y=alt.Y("pct:Q", stack="zero", title="Share of arrivals 15+ min late (%)",
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(grid=True, gridColor="#eeeeee", tickCount=6)),
        color=alt.Color("cause:N", title="Why the flight was late",
                        scale=alt.Scale(domain=CAUSE_ORDER, range=CAUSE_COLORS),
                        legend=alt.Legend(orient="top", direction="horizontal",
                                          titleOrient="left", labelLimit=220,
                                          symbolType="square")),
        order=alt.Order("cause_rank:Q"),
        tooltip=[
            alt.Tooltip("yearmonth(date):T", title="Month", format="%b %Y"),
            alt.Tooltip("cause:N", title="Cause"),
            alt.Tooltip("pct:Q", title="Arrivals late from this cause (%)", format=".1f"),
            alt.Tooltip("total_pct:Q", title="Arrivals late, all causes (%)", format=".1f"),
            alt.Tooltip("arr_flights:Q", title="Arrivals that month", format=",.0f"),
        ],
    ).properties(
        width=780, height=320,
        title=alt.Title("Delay causes month by month",
                        subtitle="Pick an airline from the menu below the chart. Hover a bar segment for exact numbers."),
    )
    return style(chart)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    heatmap, dash = dashboard()
    dash.save(OUT / "dashboard.json")
    # Static image of the heatmap for the project card / landing page (needs vl-convert-python)
    PNG = Path(__file__).parent / "assets" / "pngs"
    PNG.mkdir(parents=True, exist_ok=True)
    style(heatmap.properties(title="Late arrivals at O'Hare by month")).save(PNG / "ord_heatmap.png", scale_factor=2)
    airline_causes().save(OUT / "airline_causes.json")
    print("Wrote", *sorted(p.name for p in OUT.glob("*.json")))
