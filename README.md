# The "Suez Canal" Effect (Network Resilience Analyzer)

## 🚧 Validating the Need
Supply chains are efficient but fragile. A single disruption (like a flood in a key district to a strike at a port or the blocking of the Suez Canal) can paralyze an entire national network. This is known as a **Single Point of Failure (SPOF)**.

## 🎯 Research Goal
Identify which specific road/rail junction in a network is the "Weakest Link"—the one that, if broken, causes the maximum increase in travel time and efficiency loss for everyone else.

## ⚙️ How It Works ("The Real Implementation")
1.  **Data**: Builds a graph of major cities in Maharashtra connected by National Highways (modeled as a network graph).
2.  **Modeling (Betweenness Centrality)**: Calculates Betweenness Centrality—a measure of how many "shortest paths" pass through a specific node. A high score indicates a bottleneck.
3.  **Simulation (The Stress Test)**:
    *   **Step A**: Calculates total "Network Efficiency" (global ease of transport).
    *   **Step B**: Deletes the highest centrality node (Simulating a "Flood" or blockage).
    *   **Step C**: Recalculates Network Efficiency to quantify the impact.

## 🛠️ Usage

### Prerequisites
- Python 3.8+
- Install dependencies:
  ```bash
  pip install -r requirements.txt
  ```

### Running the Analysis
```bash
python main.py
```
This will:
1.  Build the city network.
2.  Identify the critical bottleneck (e.g., Pune or Aurangabad).
3.  Simulate its removal and report the % drop in network efficiency.
4.  Generate "Before" and "After" network visualizations.

## 📉 Example Output
```text
Baseline Network Efficiency: 0.6500
Identified 'Pune' as the Weakest Link.
RESULT: Removing 'Pune' causes a 35.20% drop in network efficiency.
Comparison: Removing low-risk node 'Satara' only causes a 4.10% drop.
```

## 🧠 Why This Matters
This project moves beyond simple connectivity to analyze **Resilience**. It provides mathematical proof of where infrastructure reinforcement is most urgently needed to prevent systemic collapse.
