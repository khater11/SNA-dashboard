# ⚽ FIFA WC 2022 Pass Network Analytics Dashboard
### C-DE422 Big Data Engineering II — Individual Project

---

## Overview
An interactive Social Network Analysis dashboard for the **FIFA World Cup 2022 Knockout Stage** pass network. Built with Streamlit and NetworkX.

---

## Setup Instructions

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch the dashboard
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501` in your browser.

> **Note:** First load takes ~60 seconds as it downloads all match data from StatsBomb's open data API. Data is cached after first load.

---

## Dashboard Pages

| Page | Description |
|---|---|
| 🏟️ Overview | Key network statistics, team breakdown table |
| 🌐 Network Graph | Interactive Pyvis graph (zoom, pan, hover) |
| 📊 Centrality Analysis | Degree, Betweenness, Closeness, PageRank |
| 🔍 Community Detection | Louvain algorithm with resolution slider |
| 🎯 Influence Analysis | Personalized PageRank + orchestrator scoring |

---

## Sidebar Controls
- **Filter by team** — select one or more of the 16 knockout teams
- **Min edge weight** — filter out low-frequency pass pairs
- **Top N** — control how many players appear in rankings

---

## Requirements
```
streamlit
networkx
pandas
numpy
matplotlib
seaborn
pyvis
python-louvain
statsbombpy
scikit-learn
```

---

## Data Source
StatsBomb Open Data — FIFA World Cup 2022 (Competition ID: 43, Season ID: 106)  
Freely available via: https://github.com/statsbomb/open-data  
No API key required.

---

## Project Structure
```
├── app.py              ← Main Streamlit dashboard
├── requirements.txt    ← Python dependencies
├── README.md           ← This file
└── analysis.ipynb      ← Full Jupyter notebook (Parts A–E)
```
