import networkx as nx
import matplotlib.pyplot as plt
import random

def build_maharashtra_network():
    """
    Builds a simplified representation of major cities in Maharashtra and their highway connections.
    """
    G = nx.Graph()
    
    # Define cities (Nodes)
    cities = [
        "Mumbai", "Pune", "Nashik", "Aurangabad", 
        "Nagpur", "Solapur", "Kolhapur", "Amravati", 
        "Thane", "Satara"
    ]
    G.add_nodes_from(cities)
    
    # Define major highway connections (Edges)
    # These are stylized representations of NH connections
    edges = [
        ("Mumbai", "Thane"), ("Mumbai", "Pune"), ("Mumbai", "Nashik"),
        ("Thane", "Nashik"), ("Thane", "Pune"),
        ("Pune", "Satara"), ("Pune", "Solapur"), ("Pune", "Aurangabad"), ("Pune", "Nashik"),
        ("Satara", "Kolhapur"), 
        ("Kolhapur", "Solapur"),
        ("Nashik", "Aurangabad"),
        ("Aurangabad", "Solapur"), ("Aurangabad", "Nagpur"), ("Aurangabad", "Amravati"),
        ("Amravati", "Nagpur"), ("Amravati", "Solapur") # Stylized link
    ]
    G.add_edges_from(edges)
    return G

def calculate_network_efficiency(G):
    """
    Calculates Global Efficiency (Inverse Shortest Path Length).
    Higher is better (more efficient).
    """
    if not nx.is_connected(G):
        # If graph breaks into components, efficiency drops drastically.
        # We can sum efficiencies of subgraphs or use the standard formula which handles disconnects (d=inf, 1/d=0)
        pass 
    return nx.global_efficiency(G)

def visualize_network(G, title, highlighted_node=None, filename="network_plot.png"):
    plt.figure(figsize=(10, 8))
    pos = nx.spring_layout(G, seed=42)  # Consistent layout
    
    # Default node colors
    node_colors = ['lightblue'] * len(G.nodes())
    
    if highlighted_node and highlighted_node in G.nodes():
        node_indices = list(G.nodes()).index(highlighted_node)
        node_colors[node_indices] = 'red' # Highlight the removed/critical node location logic (conceptually)
    
    nx.draw(G, pos, with_labels=True, node_color='lightblue', 
            edge_color='gray', node_size=2000, font_size=10, font_weight='bold')
    
    if highlighted_node:
        # If we are highlighting (or showing before deletion), we could mark it. 
        # But usually this function plots the CURRENT graph. 
        # If a node is deleted, it's gone from G.
        pass

    plt.title(title)
    plt.savefig(filename)
    plt.close()

def main():
    print("Initialize Network Resilience Analyzer (The 'Suez Canal' Effect)...")
    
    # 1. DATA: Build graph
    G = build_maharashtra_network()
    print(f"Network built with {len(G.nodes())} cities and {len(G.edges())} highway connections.")
    
    # Baseline Visualization
    visualize_network(G, "Maharashtra Highway Network (Baseline)", filename="maharashtra_network_baseline.png")

    # 2. MODELING: Calculate Betweenness Centrality
    print("Calculating Betweenness Centrality...")
    centrality = nx.betweenness_centrality(G)
    
    # Sort nodes by centrality
    sorted_centrality = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
    
    print("\nTop 5 Critical Nodes (Bottlenecks):")
    for city, score in sorted_centrality[:5]:
        print(f"  {city}: {score:.4f}")
        
    critical_node = sorted_centrality[0][0]
    print(f"\nidentified '{critical_node}' as the Weakest Link (Single Point of Failure).")

    # 3. SIMULATION: The Stress Test
    # Step A: Baseline Efficiency
    baseline_eff = calculate_network_efficiency(G)
    print(f"\nBaseline Network Efficiency: {baseline_eff:.4f}")

    # Step B: Delete highest centrality node
    print(f"Simulating catastrophe at '{critical_node}' (Removing node)...")
    G_stressed = G.copy()
    G_stressed.remove_node(critical_node)
    
    # Step C: Recalculate Efficiency
    stressed_eff = calculate_network_efficiency(G_stressed)
    print(f"Stressed Network Efficiency: {stressed_eff:.4f}")
    
    # Result Analysis
    drop_pct = ((baseline_eff - stressed_eff) / baseline_eff) * 100
    print(f"\nRESULT: Removing '{critical_node}' causes a {drop_pct:.2f}% drop in network efficiency.")
    
    # Compare with a low-centrality node removal
    low_risk_node = sorted_centrality[-1][0]
    print(f"Comparison: Removing low-risk node '{low_risk_node}'...")
    G_control = G.copy()
    G_control.remove_node(low_risk_node)
    control_eff = calculate_network_efficiency(G_control)
    control_drop_pct = ((baseline_eff - control_eff) / baseline_eff) * 100
    print(f"Removing '{low_risk_node}' only causes a {control_drop_pct:.2f}% drop.")

    # Visualize Aftermath
    visualize_network(G_stressed, f"Network After Losing {critical_node}", filename="maharashtra_network_broken.png")
    print("\nVisualizations saved as 'maharashtra_network_baseline.png' and 'maharashtra_network_broken.png'.")

if __name__ == "__main__":
    main()
