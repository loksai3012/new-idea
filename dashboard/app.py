import os

import httpx
import streamlit as st

from dashboard.api_client import DispatchLabClient

st.set_page_config(page_title="DispatchLab", page_icon="DL", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background: #0b1020; color: #e6edf7; }
    [data-testid="stMetric"] {
        background: #131a2e;
        border: 1px solid #26324d;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

client = DispatchLabClient(
    base_url=os.getenv("DISPATCHLAB_API_URL", "http://api:8000"),
)

st.title("DispatchLab")
st.caption("Reliable events. Observable deliveries. Controlled recovery.")

page = st.sidebar.radio(
    "Operations",
    ["Overview", "Endpoints", "Events", "Deliveries", "Failure Lab", "Analytics"],
)

try:
    health = client.request("GET", "/health/ready")
    health.raise_for_status()
except Exception as exc:
    st.error(f"DispatchLab API unavailable: {exc}")
    st.stop()

if page == "Overview":
    metrics = client.get_json("/api/v1/metrics/overview")
    columns = st.columns(4)
    values = [
        ("Events", metrics["events"]),
        ("Successful", metrics["successful_deliveries"]),
        ("Pending", metrics["pending_deliveries"]),
        ("Dead Letter", metrics["dead_letter_deliveries"]),
    ]
    for column, (label, value) in zip(columns, values, strict=False):
        column.metric(label, value)
    st.subheader("Queue health")
    st.json(
        {
            "queue_depth": metrics["queue_depth"],
            "processing": metrics["processing_deliveries"],
            "retrying": metrics["retrying_deliveries"],
            "active_endpoints": metrics["active_endpoints"],
        }
    )

elif page == "Endpoints":
    st.subheader("Webhook endpoints")
    endpoints = client.get_json("/api/v1/endpoints")
    st.dataframe(endpoints, use_container_width=True)
    with st.expander("Create endpoint"):
        name = st.text_input("Name")
        url = st.text_input("Destination URL")
        event_types = st.text_input("Event types", "order.created")
        if st.button("Create"):
            try:
                result = client.post_json(
                    "/api/v1/endpoints",
                    {
                        "name": name,
                        "url": url,
                        "event_types": [
                            item.strip() for item in event_types.split(",") if item.strip()
                        ],
                    },
                )
                st.success("Endpoint created")
                if "signing_secret" in result:
                    st.code(result["signing_secret"])
            except Exception as exc:
                st.error(str(exc))

elif page == "Events":
    st.subheader("Event explorer")
    events = client.get_json("/api/v1/events")
    st.dataframe(events, use_container_width=True)
    event_id = st.text_input("Event ID")
    if event_id:
        try:
            st.json(client.get_json(f"/api/v1/events/{event_id}"))
        except Exception as exc:
            st.error(str(exc))

elif page == "Deliveries":
    st.subheader("Delivery inspector")
    deliveries = client.get_json("/api/v1/deliveries")
    st.dataframe(deliveries, use_container_width=True)
    delivery_id = st.text_input("Delivery ID")
    if delivery_id:
        try:
            st.json(client.get_json(f"/api/v1/deliveries/{delivery_id}"))
            st.subheader("Attempts")
            st.dataframe(client.get_json(f"/api/v1/deliveries/{delivery_id}/attempts"))
            if st.button("Retry delivery"):
                st.json(client.post_json(f"/api/v1/deliveries/{delivery_id}/retry"))
        except Exception as exc:
            st.error(str(exc))

elif page == "Failure Lab":
    st.subheader("Failure simulation laboratory")
    simulator_url = os.getenv("DISPATCHLAB_SIMULATOR_URL", "http://simulator:8001")
    scenario = st.selectbox(
        "Scenario",
        [
            "always_success",
            "fail_first_n",
            "always_fail",
            "rate_limit",
            "timeout",
            "invalid_request",
            "unavailable",
        ],
    )
    fail_count = st.slider("Fail first N", 0, 10, 2)
    delay = st.slider("Response delay (seconds)", 0.0, 20.0, 0.0, 0.5)
    if st.button("Apply scenario"):
        with httpx.Client(trust_env=False) as http:
            http.post(
                simulator_url + "/control",
                json={"scenario": scenario, "fail_count": fail_count, "delay_seconds": delay},
            ).raise_for_status()
        st.success("Simulator scenario updated")
    if st.button("Reset counters"):
        with httpx.Client(trust_env=False) as http:
            http.post(simulator_url + "/reset").raise_for_status()
        st.success("Counter reset")
    with httpx.Client(trust_env=False) as http:
        response = http.get(simulator_url + "/status")
        if response.status_code == 200:
            st.json(response.json())

elif page == "Analytics":
    st.subheader("Reliability analytics")
    st.json(client.get_json("/api/v1/metrics/deliveries"))
    st.subheader("Endpoint health")
    st.dataframe(client.get_json("/api/v1/metrics/endpoints"))
