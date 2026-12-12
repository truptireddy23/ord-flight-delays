"""Build the article's contextual charts from official NOAA and BTS downloads.

Run with the NOAA station CSV and the BTS "All Major Airports" raw ZIP:
    python make_context_charts.py USW00094846.csv Airline_Delay_Cause.zip

NOAA: https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USW00094846.csv
BTS: https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp
Select all carriers, all major airports, January 2018 through September 2026.
"""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parent
AIRPORTS = ["ORD", "ATL", "DFW", "DEN"]
HUB_NAMES = ["Chicago O’Hare", "Atlanta", "Dallas/Fort Worth", "Denver"]
MONTHS = pd.period_range("2018-01", "2026-09", freq="M")
YEARS = list(range(2018, 2026))


def weather_data(station_csv):
    weather = pd.read_csv(station_csv, usecols=["STATION", "DATE", "SNOW", "SNOW_ATTRIBUTES"])
    dates = pd.to_datetime(weather["DATE"])
    weather = weather.loc[weather["STATION"].eq("USW00094846")].assign(date=dates)
    weather = weather.loc[weather["date"].dt.to_period("M").isin(MONTHS)].set_index("date")
    expected_days = pd.date_range(MONTHS[0].start_time, MONTHS[-1].start_time + pd.offsets.MonthEnd())
    quality_flags = weather["SNOW_ATTRIBUTES"].str.split(",").str[1]
    if (
        not weather.index.sort_values().equals(expected_days)
        or not weather["SNOW"].ge(0).all()
        or not quality_flags.eq("").all()
    ):
        raise ValueError("Expected one usable O’Hare snowfall measurement per day.")

    snow_days = weather["SNOW"].gt(0).groupby(weather.index.to_period("M")).sum()
    ord_flights = pd.read_csv(ROOT / "data/ord_delays.csv")
    periods = pd.to_datetime(ord_flights[["year", "month"]].assign(day=1)).dt.to_period("M")
    monthly = ord_flights.groupby(periods)[["arr_flights", "arr_del15", "arr_cancelled"]].sum()
    if not MONTHS.isin(monthly.index).all():
        raise ValueError("The O’Hare flight data must cover every month in the chart.")
    monthly = monthly.loc[MONTHS].assign(snow_days=snow_days)
    monthly["month"] = monthly.index.strftime("%b %Y")
    return monthly.reset_index(drop=True)


def hub_data(bts_zip):
    with ZipFile(bts_zip) as archive, archive.open("Airline_Delay_Cause.csv") as source:
        flights = pd.read_csv(source)
    flights = flights.loc[flights["airport"].isin(AIRPORTS) & flights["year"].isin(YEARS)]
    months = flights.groupby(["airport", "year"])["month"].nunique()
    expected = pd.MultiIndex.from_product([AIRPORTS, YEARS])
    if not months.reindex(expected).eq(12).all():
        raise ValueError("Expected 12 months of BTS data for all four hubs in every chart year.")
    return flights.groupby(["airport", "year"], as_index=False)[["arr_flights", "arr_del15"]].sum()


def delay_rate_axis():
    return {
        "field": "late_rate", "type": "quantitative", "title": "Flights 15+ min late (%)",
        "axis": {"format": ".0%"},
    }


def write_chart(name, data, **chart):
    data = data.assign(late_rate=(data["arr_del15"] / data["arr_flights"]).round(8))
    data.to_csv(ROOT / "data" / f"{name}.csv", index=False)
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"values": json.loads(data.to_json(orient="records"))},
        "width": "container",
        "height": 300,
        "config": {
            "view": {"stroke": None},
            "axis": {"labelFontSize": 12, "titleFontSize": 13},
            "legend": {"labelFontSize": 12, "titleFontSize": 12},
            "title": {
                "anchor": "start", "fontSize": 16, "color": "#222",
                "subtitleFontSize": 12, "subtitleColor": "#555",
            },
        },
        **chart,
    }
    (ROOT / "assets/json" / f"{name}.json").write_text(json.dumps(spec, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("station_csv", type=Path)
    parser.add_argument("bts_zip", type=Path)
    args = parser.parse_args()

    december = {"test": "datum.month === 'Dec 2022'", "value": "#0e3d7e"}
    write_chart(
        "ord_weather_monthly", weather_data(args.station_csv),
        description="Monthly O’Hare delay rates against measurable snowfall days. December 2022 is highlighted.",
        title={
            "text": "Snow days and late flights at O’Hare, by month",
            "subtitle": "Each dot is one month. The large dark blue dot is December 2022.",
        },
        mark={"type": "circle", "stroke": "white", "strokeWidth": 0.6},
        encoding={
            "x": {
                "field": "snow_days", "type": "quantitative", "title": "Days with measurable snow",
                "axis": {"tickMinStep": 1},
            },
            "y": delay_rate_axis(),
            "color": {"condition": december, "value": "#6f7d8b"},
            "opacity": {"condition": {"test": december["test"], "value": 1}, "value": 0.64},
            "size": {"condition": {"test": december["test"], "value": 155}, "value": 62},
            "tooltip": [
                {"field": "month", "title": "Month"},
                {"field": "snow_days", "type": "quantitative", "title": "Measurable snow days"},
                {"field": "late_rate", "type": "quantitative", "title": "Flights 15+ min late", "format": ".1%"},
                {"field": "arr_cancelled", "type": "quantitative", "title": "Cancellations", "format": ",.0f"},
            ],
        },
    )
    write_chart(
        "hub_delays_annual", hub_data(args.bts_zip),
        description="Annual BTS delay rates at Chicago O’Hare, Atlanta, Dallas/Fort Worth, and Denver.",
        title={
            "text": "Late flights at four major hubs, by year",
            "subtitle": "Share of each airport's flights arriving 15 or more minutes late.",
        },
        transform=[{
            "calculate": f"{json.dumps(dict(zip(AIRPORTS, HUB_NAMES)), ensure_ascii=False)}[datum.airport]",
            "as": "hub",
        }],
        mark={"type": "line", "point": {"filled": True, "size": 54}},
        encoding={
            "x": {"field": "year", "type": "ordinal", "title": "Year", "axis": {"labelAngle": 0}},
            "y": delay_rate_axis(),
            "color": {
                "field": "hub", "type": "nominal", "title": "Airport",
                "scale": {"domain": HUB_NAMES, "range": ["#0e3d7e", "#626262", "#8c3e29", "#35775c"]},
                "legend": {"orient": "top"},
            },
            "strokeDash": {
                "field": "hub", "type": "nominal", "title": "Airport",
                "scale": {"domain": HUB_NAMES, "range": [[1, 0], [6, 3], [2, 2], [8, 3, 2, 3]]},
                "legend": {"orient": "top"},
            },
            "tooltip": [
                {"field": "hub", "title": "Airport"},
                {"field": "year", "title": "Year"},
                {"field": "late_rate", "type": "quantitative", "title": "Flights 15+ min late", "format": ".1%"},
                {"field": "arr_del15", "type": "quantitative", "title": "Late arrivals", "format": ",.0f"},
                {"field": "arr_flights", "type": "quantitative", "title": "Reported flights", "format": ",.0f"},
            ],
        },
    )


if __name__ == "__main__":
    main()
