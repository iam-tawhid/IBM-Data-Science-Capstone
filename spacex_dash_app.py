import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

DATA_URL = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv"

spacex_df = pd.read_csv(DATA_URL)

min_payload = spacex_df["Payload Mass (kg)"].min()
max_payload = spacex_df["Payload Mass (kg)"].max()

site_options = [{"label": "All Sites", "value": "ALL"}] + [
    {"label": site, "value": site}
    for site in sorted(spacex_df["Launch Site"].dropna().unique())
]

app = Dash(__name__)

app.layout = html.Div([
    html.H1(
        "SpaceX Launch Records Dashboard",
        style={"textAlign": "center", "color": "#503D36", "fontSize": 40},
    ),
    dcc.Dropdown(
        id="site-dropdown",
        options=site_options,
        value="ALL",
        placeholder="Select a Launch Site here",
        searchable=True,
    ),
    html.Br(),
    dcc.Graph(id="success-pie-chart"),
    html.Br(),
    html.P("Payload range (Kg):"),
    dcc.RangeSlider(
        id="payload-slider",
        min=0,
        max=10000,
        step=1000,
        marks={0: "0", 2500: "2500", 5000: "5000", 7500: "7500", 10000: "10000"},
        value=[min_payload, max_payload],
    ),
    html.Br(),
    dcc.Graph(id="success-payload-scatter-chart"),
])

@app.callback(
    Output("success-pie-chart", "figure"),
    Input("site-dropdown", "value"),
)
def get_pie_chart(entered_site):
    if entered_site == "ALL":
        success_df = (
            spacex_df[spacex_df["class"] == 1]
            .groupby("Launch Site", as_index=False)
            .size()
            .rename(columns={"size": "Success Count"})
        )
        return px.pie(
            success_df,
            values="Success Count",
            names="Launch Site",
            title="Total Success Launches By Site",
        )

    filtered_df = spacex_df[spacex_df["Launch Site"] == entered_site]
    outcome_df = (
        filtered_df.groupby("class", as_index=False)
        .size()
        .rename(columns={"size": "Count"})
    )
    outcome_df["Outcome"] = outcome_df["class"].map({0: "Failed", 1: "Successful"})

    return px.pie(
        outcome_df,
        values="Count",
        names="Outcome",
        title=f"Launch Outcomes for site {entered_site}",
    )

@app.callback(
    Output("success-payload-scatter-chart", "figure"),
    [
        Input("site-dropdown", "value"),
        Input("payload-slider", "value"),
    ],
)
def get_payload_scatter_chart(entered_site, payload_range):
    low, high = payload_range

    filtered_df = spacex_df[
        (spacex_df["Payload Mass (kg)"] >= low)
        & (spacex_df["Payload Mass (kg)"] <= high)
    ]

    if entered_site == "ALL":
        title = "Correlation between Payload and Success for all Sites"
    else:
        filtered_df = filtered_df[filtered_df["Launch Site"] == entered_site]
        title = f"Correlation between Payload and Success for site {entered_site}"

    fig = px.scatter(
        filtered_df,
        x="Payload Mass (kg)",
        y="class",
        color="Booster Version Category",
        hover_data=["Launch Site"],
        title=title,
    )
    fig.update_yaxes(
        tickmode="array",
        tickvals=[0, 1],
        ticktext=["Failed", "Successful"],
        title="Launch Outcome",
    )
    return fig

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)
