from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "Data" / "raw"

def load_data():
    names = {
        "shipments": "shipments.csv",
        "containers": "containers.csv",
        "temperature": "temperature_readings.csv",
        "routes": "reroute_options.csv",
        "market": "market_prices.csv",
        "weather": "historical_weather_city_summary.csv",
    }
    return {key: pd.read_csv(DATA_DIR / filename) for key, filename in names.items()}

def build_climate_summary(data):
    t = data["temperature"].groupby("container_id").agg(
        average_temperature=("temperature_c", "mean"),
        maximum_temperature=("temperature_c", "max"),
        average_humidity=("relative_humidity_pct", "mean"),
        minimum_humidity=("relative_humidity_pct", "min"),
        readings=("reading_id", "count"),
    ).reset_index()
    base = data["shipments"].merge(data["containers"], on="shipment_id", how="left")
    out = base.merge(t, on="container_id", how="left")
    out["temperature_deviation"] = out["average_temperature"] - out["target_temp_c"]
    out["humidity_shortfall"] = out["target_humidity_pct"] - out["average_humidity"]
    out["climate_status"] = "Within configured targets"
    out.loc[(out["temperature_deviation"] > 0) | (out["humidity_shortfall"] > 5), "climate_status"] = "Climate deviation"
    return out

def build_route_profitability(data):
    x = data["routes"].merge(data["shipments"], on="shipment_id", how="left")
    x = x.merge(data["market"], on="destination", how="left")
    x["expected_revenue"] = x["quantity_kg"] * x["selling_price_per_kg"]
    x["purchase_cost"] = x["quantity_kg"] * x["purchase_cost_per_kg"]
    x["total_route_cost"] = x["transport_cost_inr"] + x["handling_cost_inr"]
    x["net_value"] = x["expected_revenue"] - x["purchase_cost"] - x["total_route_cost"]
    x["route_type"] = (x["destination"] == x["current_destination"]).map({True:"Current route", False:"Alternative route"})
    return x

def build_best_routes(route_df):
    idx = route_df.groupby("shipment_id")["net_value"].idxmax()
    best = route_df.loc[idx].copy().reset_index(drop=True)
    current = route_df[route_df["route_type"] == "Current route"][["shipment_id","net_value"]].rename(columns={"net_value":"current_net_value"})
    best = best.merge(current, on="shipment_id", how="left")
    best["potential_improvement"] = best["net_value"] - best["current_net_value"]
    best["recommendation"] = best["potential_improvement"].apply(
        lambda v: "Review alternative" if v > 0 else "Retain current route"
    )
    return best
