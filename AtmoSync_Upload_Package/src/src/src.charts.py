import plotly.express as px

NAVY = "#14243A"
TEAL = "#00A6A6"
GOLD = "#F2B84B"

def climate_chart(df):
    long = df.melt(id_vars="shipment_id",
                   value_vars=["average_temperature","target_temp_c"],
                   var_name="measure", value_name="temperature_c")
    long["measure"] = long["measure"].map({
        "average_temperature":"Observed average",
        "target_temp_c":"Configured target"
    })
    fig = px.bar(long, x="shipment_id", y="temperature_c", color="measure",
                 barmode="group", text_auto=".2f",
                 color_discrete_sequence=[TEAL,GOLD],
                 title="Container temperature vs configured target")
    fig.update_layout(template="plotly_white", title_x=.02, yaxis_title="Temperature (°C)")
    return fig

def route_chart(df):
    fig = px.bar(df, x="shipment_id", y="net_value", color="destination",
                 barmode="group", text_auto=".2s",
                 title="Estimated net value by available destination",
                 color_discrete_sequence=["#00A6A6","#4776A8","#F2B84B"])
    fig.update_layout(template="plotly_white", title_x=.02, yaxis_title="Estimated net value (₹)")
    return fig

def weather_chart(df):
    long = df.melt(id_vars="city",
                   value_vars=["mean_temperature_c","mean_relative_humidity_pct","mean_wind_speed_kmh"],
                   var_name="metric", value_name="value")
    fig = px.bar(long, x="city", y="value", color="metric", barmode="group",
                 title="Historical weather summary (October 2026)")
    fig.update_layout(template="plotly_white", title_x=.02)
    return fig
