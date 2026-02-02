import streamlit as st
import networkx as nx
import folium
from streamlit_folium import st_folium
import pandas as pd

# Page config
st.set_page_config(page_title="Network Resilience Analyzer", page_icon="🏗️", layout="wide")

st.title("🏗️ Network Resilience Analyzer (The 'Suez Canal' Effect)")
st.markdown("""
This tool simulates **Single Points of Failure (SPOF)** in a supply chain network.
It uses **Betweenness Centrality** to identify critical nodes and calculates **Global Efficiency** to measure the impact of their failure.
""")

# --- 1. DATA: Define Network with Coordinates ---
@st.cache_data
def load_data():
    # Defining cities in Maharashtra with Lat/Lon
    cities = {
        "Mumbai": (19.0760, 72.8777),
        "Pune": (18.5204, 73.8567),
        "Nashik": (19.9975, 73.7898),
        "Aurangabad": (19.8762, 75.3433),
        "Nagpur": (21.1458, 79.0882),
        "Solapur": (17.6599, 75.9064),
        "Kolhapur": (16.7050, 74.2433),
        "Amravati": (20.9320, 77.7523),
        "Thane": (19.2183, 72.9781),
        "Satara": (17.6805, 74.0183)
    }

    # Major simplified highway connections - FRAGILE TOPOLOGY
    # We removed redundancy to simulate a "Suez Canal" effect.
    # Pune is now the Critical Bridge.
    connections = [
        # Cluster A: MMR (Mumbai Metro Region)
        ("Mumbai", "Thane"), 
        ("Mumbai", "Nashik"),
        ("Thane", "Nashik"),
        
        # The "Suez Canal" Link (The only way out of MMR)
        ("Thane", "Pune"), 
        
        # Cluster B: Western Maharashtra (Dependent on Pune)
        ("Pune", "Satara"),
        ("Pune", "Solapur"),
        ("Pune", "Aurangabad"),
        
        # Cluster C: Deep South (Dependent on Satara)
        ("Satara", "Kolhapur"),
        ("Kolhapur", "Solapur"),

        # Cluster D: Vidarbha (Dependent on Aurangabad)
        ("Aurangabad", "Nagpur"),
        ("Aurangabad", "Amravati"),
        ("Amravati", "Nagpur")
    ]
    return cities, connections

cities, connections = load_data()

# --- 2. SIDEBAR CONTROLS ---
st.sidebar.header("💥 Stress Test Simulation")
selected_node = st.sidebar.selectbox("Select City to 'Disconnect' (Simulate Failure)", ["None"] + list(cities.keys()))

# --- 3. GRAPH CALCULATION ---
def build_graph(cities, connections, removed_node=None):
    G = nx.Graph()
    for city, coords in cities.items():
        if city != removed_node:
            G.add_node(city, pos=coords)
    
    for u, v in connections:
        if u != removed_node and v != removed_node:
            G.add_edge(u, v)
    return G

# Baseline Graph (Full Network)
G_baseline = build_graph(cities, connections)
baseline_eff = nx.global_efficiency(G_baseline)

# Current Graph (With potential removal)
if selected_node != "None":
    G_current = build_graph(cities, connections, selected_node)
    current_eff = nx.global_efficiency(G_current)
    eff_drop = ((baseline_eff - current_eff) / baseline_eff) * 100
else:
    G_current = G_baseline
    current_eff = baseline_eff
    eff_drop = 0.0

# Calculate Centrality (on Baseline to show importance)
centrality = nx.betweenness_centrality(G_baseline)
sorted_centrality = sorted(centrality.items(), key=lambda x: x[1], reverse=True)

# --- 4. DISPLAY METRICS ---
col1, col2, col3 = st.columns(3)
col1.metric("Network Efficiency", f"{current_eff:.4f}", delta=f"-{eff_drop:.2f}%" if eff_drop > 0 else "0%", delta_color="normal")
col2.metric("Active Cities", len(G_current.nodes))
col3.metric("Status", "CRITICAL FAILURE" if eff_drop > 20 else ("WARNING" if eff_drop > 5 else "STABLE"))

# --- 5. INTERACTIVE MAP ---
# Create Folium Map centered on Maharashtra
m = folium.Map(location=[19.7515, 75.7139], zoom_start=7, tiles="CartoDB positron")

# Draw Edges (Highways)
for u, v in G_current.edges():
    start_pos = cities[u]
    end_pos = cities[v]
    folium.PolyLine(
        locations=[start_pos, end_pos],
        color="#888",
        weight=3,
        opacity=0.7
    ).add_to(m)

# Draw Nodes (Cities)
for city in cities:
    coords = cities[city]
    
    # Determine style
    if city == selected_node:
        # Ghost node for removed city
        color = "gray"
        radius = 5
        opacity = 0.3
        popup = f"{city} (DISCONNECTED)"
    elif city in G_current.nodes:
        # Active node
        # Color based on centrality
        score = centrality[city]
        if score > 0.2:
            color = "red"  # High Risk
        elif score > 0.1:
            color = "orange" # Medium Risk
        else:
            color = "green" # Low Risk
            
        folium.CircleMarker(
            location=coords,
            radius=8 + (score * 20), # Size based on importance
            color=color,
            fill=True,
            fill_opacity=0.8,
            popup=f"<b>{city}</b><br>Centrality: {score:.3f}",
            tooltip=city
        ).add_to(m)

st_folium(m, width="100%", height=600)

# --- 6. LEADERBOARD ---
st.subheader("📊 Vulnerability Leaderboard")
st.caption("Which cities are the weakest links? (Higher Centrality = More Critical)")

df_centrality = pd.DataFrame(sorted_centrality, columns=["City", "Centrality Score"])
# Highlight the selected node
df_centrality['Status'] = df_centrality['City'].apply(lambda x: "❌ REMOVED" if x == selected_node else "✅ ACTIVE")

st.dataframe(
    df_centrality,
    column_config={
        "Centrality Score": st.column_config.ProgressColumn(
            "Centrality Score",
            help="The volume of interaction passing through this node",
            format="%.4f",
            min_value=0,
            max_value=max(centrality.values()),
        ),
    },
    use_container_width=True
)

if selected_node == "None":
    st.info("👈 Try removing **Pune** or **Aurangabad** in the sidebar to see the network collapse!")
else:
    if eff_drop > 20:
        st.error(f"🚨 ALERT: Removing **{selected_node}** caused a massive {eff_drop:.1f}% efficiency drop! This is a Single Point of Failure.")
    else:
        st.success(f"Removing **{selected_node}** had minimal impact ({eff_drop:.1f}% drop). The network is resilient to this failure.")
