---
name: "Why Are Flights into O'Hare Late?"
tools: [Python, Altair, vega-lite]
image: assets/pngs/ord_heatmap.png
description: "What BTS delay records, O’Hare snowfall, and three other hubs reveal about late flights. By Trupti Reddy, Omkar Chougule and Darshan Dhene."
custom_js:
  - vega.min
  - vega-lite.min
  - vega-embed.min
  - justcharts
---

# Why Are Flights into O'Hare Late?

**By Trupti Reddy, Omkar Chougule and Darshan Dhene** · IS 445 Data Visualization, Final Project

A late flight into Chicago O’Hare can mean a missed connection or a long wait for someone at the airport. In the federal records we analyzed, about one in five reported O’Hare flights arrived at least 15 minutes late between January 2018 and September 2026. How much of that is weather, and how does O’Hare compare with other major hubs? Start with the dashboard to see how the answer changes by month and airline.

## When are O'Hare arrivals late, and whose flights?

Since 2018, about one in five flights landing at Chicago O'Hare has arrived at least 15 minutes behind schedule. That share rises and falls with the seasons, and it fell sharply during the 2020 pandemic, when there were far fewer flights. The chart below lets you look at any month or group of months.

**How to read it.** In the grid on the left, each square is one month. Rows are years and columns are months, and a darker blue means a higher share of flights arrived late. Click a square and the bars on the right change to show only that month. Hold Shift and click to add more squares, for example every December, or a whole summer. Double-click to go back to all months. Each bar on the right is one airline. Its length is the share of that airline's O'Hare arrivals that were late, and the colors show why: the airline itself (crew, maintenance, baggage), a plane that arrived late from its previous flight, the air traffic system (congestion and air traffic control), extreme weather, or security. Hover over any square or bar for the exact numbers.

<vegachart schema-url="{{ site.baseurl }}/assets/json/dashboard.json" style="width: 100%"></vegachart>

*Arriving flights at Chicago O'Hare (ORD), January 2018 through September 2026, by month and by the 8 airlines with the most O'Hare arrivals. Other carriers are grouped as "Other airlines". A flight counts as late when it arrives 15 or more minutes behind schedule. The grid uses a single blue scale because it shows a single measure, the share of flights arriving late. The five causes have no natural order, so each gets its own distinct color. The two delay-cause charts use the same five colors. Source: Bureau of Transportation Statistics, Airline On-Time Statistics and Delay Causes.*

Across the full period, BTS attributed **3.9%** of O’Hare’s late arrivals to its *Extreme Weather* category. The largest shares went to the National Aviation System (36.4%) and late-arriving aircraft (32.9%). BTS includes some less extreme weather in the National Aviation System category. A plane arriving late can also pass an earlier disruption on to its next flight. [How BTS classifies delays](https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations)

Airline rankings depend on whether you look at counts or rates. United had about 123,000 late arrivals, compared with about 111,000 for SkyWest, but United also had more flights. SkyWest’s delay rate was **21.9%**, compared with **18.7%** for United and **15.6%** for Republic. SkyWest also recorded about 16,200 cancellations over the period. The chart ranks airlines by delay rate, and cancellations are counted separately.

## Has each airline's story changed over time?

Pick an airline from the menu under the chart to see its late flights month by month since 2018, split by cause. "All airlines" shows O'Hare as a whole. Watch for the dip in 2020 and for the summer and December peaks. Compare how much of each bar is circumstances within the airline’s control (blue) and how much comes from the air traffic system (green).

<vegachart schema-url="{{ site.baseurl }}/assets/json/airline_causes.json" style="width: 100%"></vegachart>

*Share of each month's O'Hare arrivals that were 15+ minutes late, split by delay cause, for the airline chosen in the menu. We use stacked bars, one per month, so you can read both the total and each cause's part of it. Source: Bureau of Transportation Statistics.*

## Do snowier months have more delays?

On December 22–23, 2022, an Arctic front brought snow, strong winds, and bitter cold to Chicago just before Christmas. O’Hare recorded **5,350 late arrivals and 970 cancellations** for December as a whole. About **22.2%** of that month’s reported flights arrived at least 15 minutes late. Monthly totals show how disruptive December was, while daily flight records would be needed to tell how much of the disruption occurred during the storm. [National Weather Service storm summary](https://www.weather.gov/lot/2022dec2223)

<vegachart schema-url="{{ site.baseurl }}/assets/json/ord_weather_monthly.json" style="display: block; width: 100%"></vegachart>

*Each dot is one month from January 2018 through September 2026. The larger blue dot marks December 2022, when NOAA recorded four days with measurable snowfall at O’Hare. Hover to see the month, snow days, delay rate, and cancellations. Snow days count daily snowfall above zero at the airport. The delay rate divides late arrivals by BTS’s reported flight count. High delay rates also occur in months with zero measurable snow. [Chart data]({{ '/data/ord_weather_monthly.csv' | relative_url }})*

So, do snowier months have more delays? In winter, they tend to. From November through March, **22.3%** of flights arrived late in months with at least seven snow days, compared with **17.6%** in months with fewer. But snow is only part of the picture. June, July and August had no measurable snow at all, and **24.3%** of their flights arrived late. This comparison shows a pattern, not proof that snow caused the extra delays.

## Is O’Hare worse than other major hubs?

O’Hare’s ranking changes over time. In 2024, **20.4%** of reported ORD flights arrived late, compared with **23.7%** in Dallas/Fort Worth. In 2025, O’Hare had the highest rate of the four hubs at **24.9%**, followed by Dallas/Fort Worth (23.9%), Denver (23.3%), and Atlanta (18.5%). All four hubs had lower delay rates in 2020 than in 2019, so the pandemic-era dip was visible beyond Chicago.

<vegachart schema-url="{{ site.baseurl }}/assets/json/hub_delays_annual.json" style="display: block; width: 100%"></vegachart>

*Annual airport delay rates, 2018–2025. Each point divides the annual total of flights arriving at least 15 minutes late by the annual reported flight count. The chart uses complete calendar years for all four airports. Hover over a point for the flight counts and late-arrival rate. [Chart data]({{ '/data/hub_delays_annual.csv' | relative_url }})*

## So why are flights into O'Hare late?

There is no single culprit. Most late arrivals trace back to three causes of similar size: a crowded air traffic system, planes already running late from an earlier trip, and problems within the airline's control. Extreme weather accounts for only about 4 in 100 late flights on its own, although everyday bad weather is also counted within the air traffic system's share. Delays also depend on when you fly and with whom: summer months and snowy winter months tend to be worse, and some airlines are late more often than others. O'Hare is not always the worst of the big hubs, but in 2025 it had the highest delay rate of the four we compared.

## Sources

- **Main data:** Bureau of Transportation Statistics, U.S. Department of Transportation. [Airline On-Time Statistics and Delay Causes](https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp). Our cleaned O'Hare file is [ord_delays.csv](https://raw.githubusercontent.com/truptireddy23/ord-flight-delays/main/data/ord_delays.csv).
- **Charts:** we made all four charts on this page ourselves. The dashboard and airline dropdown chart use Python and Altair. Code: [part2_ord_flight_delays.ipynb](https://github.com/truptireddy23/ord-flight-delays/blob/main/python_notebooks/part2_ord_flight_delays.ipynb) (data cleaning) and [make_charts.py](https://github.com/truptireddy23/ord-flight-delays/blob/main/make_charts.py) (article charts).
- **Context data and methods:** The snow chart joins NOAA’s [O’Hare daily station CSV (USW00094846)](https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USW00094846.csv) to the group’s monthly ORD flight totals. The airport comparison uses the BTS raw download for all major airports. Our code for both charts is in [make_context_charts.py](https://github.com/truptireddy23/ord-flight-delays/blob/main/make_context_charts.py).

<div class="left">
{% include elements/button.html link="https://raw.githubusercontent.com/truptireddy23/ord-flight-delays/main/data/ord_delays.csv" text="The Data" %}
</div>

<div class="right">
{% include elements/button.html link="https://github.com/truptireddy23/ord-flight-delays/blob/main/python_notebooks/part2_ord_flight_delays.ipynb" text="The Analysis" %}
</div>
