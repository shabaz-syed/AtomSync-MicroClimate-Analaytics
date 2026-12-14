import streamlit as st
import pandas as pd
from src.analytics import load_data, build_climate_summary, build_route_profitability, build_best_routes
from src.charts import climate_chart, route_chart, weather_chart

st.set_page_config(page_title="AtmoSync | Microclimate Analytics", page_icon="🌿", layout="wide")
st.markdown("""
<style>
.stApp {background: #F5F7FA;}
.block-container {padding-top: 1.7rem; padding-bottom: 2rem; max-width: 1450px;}
.hero {background: linear-gradient(110deg,#12263A 0%,#1B5260 100%); padding: 28px 32px; border-radius: 18px; color: white; margin-bottom: 18px;}
.hero h1 {color:white; font-size:2.15rem; margin:0;}
.hero p {color:#D9E8EC; margin:7px 0 0 0; font-size:1rem;}
div[data-testid="stMetric"] {background:white; border:1px solid #E5EAF0; padding:16px 18px; border-radius:14px; box-shadow:0 2px 8px rgba(20,36,58,.04);}
.note {background:#FFF7E6; border-left:4px solid #E2A93B; padding:12px 15px; border-radius:8px; color:#624A18;}
</style>
<div class="hero">
<h1>🌿 AtmoSync</h1>
<p>Micro-Climate & Avocado Supply-Chain Analytics · Decision-support prototype</p>
</div>
""", unsafe_allow_html=True)

try:
    data = load_data()
except Exception as exc:
    st.error(f"Could not load project data: {exc}")
    st.stop()

climate = build_climate_summary(data)
routes = build_route_profitability(data)
best = build_best_routes(routes)

st.sidebar.title("AtmoSync")
st.sidebar.caption("Analytics workspace")
page = st.sidebar.radio("Navigate", ["Executive overview","Climate monitoring","Route profitability","Historical weather"])
st.sidebar.divider()
st.sidebar.caption("Prototype data · December 2026 shipment scenario")

if page == "Executive overview":
    st.subheader("Executive overview")
    st.caption("A consolidated view of the illustrative shipment scenario.")
    total_qty = int(data["shipments"]["quantity_kg"].sum())
    high_dev = int((climate["climate_status"] == "Climate deviation").sum())
    total_best = float(best["net_value"].sum())
    improvement = float(best["potential_improvement"].clip(lower=0).sum())
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Shipments", f"{len(data['shipments']):,}")
    c2.metric("Quantity in transit", f"{total_qty:,} kg")
    c3.metric("Shipments with climate deviation", f"{high_dev}")
    c4.metric("Best-route net value", f"₹{total_best:,.0f}")
    st.info(f"Illustrative potential improvement across shipments: ₹{improvement:,.0f}. This is a route-scenario comparison before any spoilage-loss adjustment.")
    left,right = st.columns([1.1,1])
    with left:
        st.plotly_chart(route_chart(routes), use_container_width=True)
    with right:
        st.plotly_chart(climate_chart(climate), use_container_width=True)
    st.markdown("#### Best available route by shipment")
    view = best[["shipment_id","current_destination","destination","estimated_hours","net_value","potential_improvement","recommendation"]].copy()
    view.columns = ["Shipment","Current destination","Best available destination","Estimated hours","Best net value (₹)","Potential improvement (₹)","Recommendation"]
    st.dataframe(view, use_container_width=True, hide_index=True)

elif page == "Climate monitoring":
    st.subheader("Container climate monitoring")
    st.caption("Summary of the available three readings per container.")
    a,b = st.columns(2)
    with a: st.plotly_chart(climate_chart(climate), use_container_width=True)
    with b:
        fig = __import__("plotly.express", fromlist=["express"]).bar(
            climate, x="shipment_id", y="humidity_shortfall", color="shipment_id",
            title="Average humidity shortfall vs configured target",
            labels={"humidity_shortfall":"Shortfall (percentage points)"})
        fig.update_layout(template="plotly_white", showlegend=False, title_x=.02)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(climate[["shipment_id","current_destination","average_temperature","maximum_temperature","target_temp_c","average_humidity","target_humidity_pct","temperature_deviation","humidity_shortfall","climate_status"]],
                 use_container_width=True, hide_index=True)
    st.markdown('<div class="note"><b>Interpretation:</b> The 7°C / 90% targets are illustrative configuration values. A deviation is an alert for review, not proof of product spoilage. Only three readings are available per container.</div>', unsafe_allow_html=True)

elif page == "Route profitability":
    st.subheader("Route profitability scenarios")
    st.caption("Estimated revenue less purchase, transport and handling costs.")
    st.plotly_chart(route_chart(routes), use_container_width=True)
    st.dataframe(routes[["shipment_id","destination","route_type","distance_km","estimated_hours","expected_revenue","purchase_cost","total_route_cost","net_value"]],
                 use_container_width=True, hide_index=True)
    st.markdown("#### Best available route")
    st.dataframe(best[["shipment_id","current_destination","destination","net_value","current_net_value","potential_improvement","recommendation"]],
                 use_container_width=True, hide_index=True)
    st.markdown('<div class="note"><b>Important:</b> All shipment quantities, prices and route costs are synthetic illustrative inputs. Net values are scenario estimates, not realised profits. Alternative-route climate readings are not available.</div>', unsafe_allow_html=True)

else:
    st.subheader("Historical city weather comparison")
    st.caption("Bengaluru and Chennai summary from the October 2026 weather dataset.")
    st.plotly_chart(weather_chart(data["weather"]), use_container_width=True)
    st.dataframe(data["weather"], use_container_width=True, hide_index=True)
    st.markdown('<div class="note"><b>Data boundary:</b> This October 2026 historical weather summary is separate from the synthetic December 2026 shipment scenario. It is not joined to the shipment records as contemporaneous sensor data.</div>', unsafe_allow_html=True)

with st.expander("Data dictionary & limitations"):
    st.markdown("""
    - **Shipments / containers / readings / route options / market prices:** synthetic demonstration data.
    - **Historical weather summary:** aggregated Bengaluru–Chennai observations from October 2026.
    - **Climate status:** rule-based comparison against illustrative configured targets.
    - **Route net value:** expected selling value less purchase and route costs; excludes taxes, commissions, storage, actual spoilage and other unprovided costs.
    - **No predictive ML model:** the current three-shipment sample is too small and has no labelled spoilage outcomes.
    """)
st.caption("AtmoSync · Portfolio prototype · Built with Python, Pandas, Plotly and Streamlit")
