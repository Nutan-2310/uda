import pandas as pd
from django.shortcuts import render
from django.http import JsonResponse
from plotly.offline import plot
import plotly.graph_objects as go


# ----------------------------------------------------
# Load CSV OR Dummy data (if file missing)
# ----------------------------------------------------
def load_csv_or_dummy(filename, dummy_data):
    try:
        df = pd.read_csv(filename)
        return df
    except:
        return pd.DataFrame(dummy_data)


# ----------------------------------------------------
# UDA Data (from HT_DATA_2.csv)
# ----------------------------------------------------
UDA = load_csv_or_dummy(
    "HT_DATA_2.csv",
    {
        "Timestamp": ["27-07-2025 14:47", "27-07-2025 14:48", "27-07-2025 14:49"],
        "Value": [100, 300, 600],
        "batch_id": ["25072401", "25072401", "25072401"],
        "furnace": ["UDA_A", "UDA_A", "UDA_A"],
        "Date": ["27-07-2025", "27-07-2025", "27-07-2025"],
        "Attribute": ["setpointch2h2", "setpointch2h2", "setpointch2h2"],
    }
)

# Clean timestamp
if "Timestamp" in UDA.columns:
    UDA["Timestamp"] = pd.to_datetime(UDA["Timestamp"], errors='coerce')
    UDA = UDA.sort_values("Timestamp")


# ----------------------------------------------------
# TEMPERING Data (Append1)
# ----------------------------------------------------
TEMP = load_csv_or_dummy(
    "Append1.csv",
    {
        "TimeStamp": ["27-07-2025 14:47", "27-07-2025 14:48", "27-07-2025 14:49"],
        "Value.1": [200, 205, 210],
    }
)

# Clean timestamp
if "TimeStamp" in TEMP.columns:
    TEMP["TimeStamp"] = pd.to_datetime(TEMP["TimeStamp"], errors='coerce')
    TEMP = TEMP.sort_values("TimeStamp")


# ----------------------------------------------------
# MAIN DASHBOARD VIEW WITH SLICERS
# ----------------------------------------------------
def dashboard(request):

    # GET SELECTED FILTERS
    selected_batch = request.GET.get("batch_id")
    selected_furnace = request.GET.get("furnace")
    selected_date = request.GET.get("date")
    selected_attribute = request.GET.get("attribute")

    # COPY DATA FOR FILTERING
    uda_df = UDA.copy()
    temp_df = TEMP.copy()

    # APPLY SLICERS
    if selected_batch:
        uda_df = uda_df[uda_df["batch_id"].astype(str) == selected_batch]

    if selected_furnace:
        uda_df = uda_df[uda_df["furnace"] == selected_furnace]

    if selected_date:
        uda_df = uda_df[uda_df["Date"] == selected_date]

    if selected_attribute:
        uda_df = uda_df[uda_df["Attribute"] == selected_attribute]

    # ----------------------------------------------------
    # PLOT PLOTLY GRAPH (UDA + Tempering)
    # ----------------------------------------------------
    fig = go.Figure()

    # UDA Line
    if len(uda_df) > 0:
        fig.add_trace(go.Scatter(
            x=uda_df["Timestamp"],
            y=uda_df["Value"],
            mode="lines",
            name="UDA Furnace",
            line=dict(color="blue", width=3)
        ))

    # Tempering Line
    if len(temp_df) > 0:
        fig.add_trace(go.Scatter(
            x=temp_df["TimeStamp"],
            y=temp_df["Value.1"],
            mode="lines",
            name="Tempering Furnace",
            line=dict(color="red", width=3)
        ))

    fig.update_layout(
        title="UDA vs Tempering Furnace Trends",
        xaxis_title="Timestamp",
        yaxis_title="Temperature",
        template="simple_white",
        plot_bgcolor="lightgrey",
        width=1000,
        height=450
    )

    # Convert graph to HTML
    plot_div = plot(fig, output_type="div")

    # SEND DATA TO TEMPLATE
    return render(request, "dashboard.html", {
        "plot_div": plot_div,

        # SLICER OPTIONS
        "batches": sorted(UDA["batch_id"].astype(str).unique()),
        "furnaces": sorted(UDA["furnace"].unique()),
        "dates": sorted(UDA["Date"].unique()),
        "attributes": sorted(UDA["Attribute"].unique()),

        # SELECTED VALUES
        "selected_batch": selected_batch,
        "selected_furnace": selected_furnace,
        "selected_date": selected_date,
        "selected_attribute": selected_attribute,
    })


# ----------------------------------------------------
# LIVE DATA API (for auto-refresh)
# ----------------------------------------------------
def get_live_data(request):
    return JsonResponse({
        "time": "2025-07-27 15:00",
        "ht_value": 800,
        "temp_value": 210
    })
