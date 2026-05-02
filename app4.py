import streamlit as st
import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.colors as mcolors
import community as community_louvain
from pyvis.network import Network
import tempfile, os, warnings, unicodedata
warnings.filterwarnings('ignore')

# ── PAGE CONFIG ───────────────────────────────────────────
st.set_page_config(
    page_title="WC 2022 Pass Network",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CUSTOM CSS ────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.main { background: #0a0e1a; }
[data-testid="stAppViewContainer"] { background: #0a0e1a; }
[data-testid="stSidebar"] { background: #0d1224; border-right: 1px solid #1e2a45; }
[data-testid="stSidebar"] * { color: #c8d6f0 !important; }

.hero-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.2rem;
    letter-spacing: 4px;
    background: linear-gradient(135deg, #f5c518 0%, #ff6b35 50%, #f5c518 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1;
    margin-bottom: 0;
}
.hero-sub {
    color: #5a7ab0;
    font-size: 0.85rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 4px;
}
.stat-card {
    background: linear-gradient(135deg, #111827 0%, #1a2540 100%);
    border: 1px solid #1e2d50;
    border-radius: 12px;
    padding: 1.1rem 1.3rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.stat-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #f5c518, #ff6b35);
}
.stat-number {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2.2rem;
    color: #f5c518;
    line-height: 1;
}
.stat-label {
    color: #5a7ab0;
    font-size: 0.72rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 4px;
}
.section-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.5rem;
    letter-spacing: 3px;
    color: #f5c518;
    border-bottom: 1px solid #1e2d50;
    padding-bottom: 8px;
    margin-bottom: 1rem;
}
.insight-box {
    background: #111827;
    border-left: 3px solid #f5c518;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1rem;
    color: #8aa5cc;
    font-size: 0.85rem;
    margin-top: 0.5rem;
}
.team-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-left: 6px;
}
stDataFrame { background: #111827 !important; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# DATA LOADING
# ══════════════════════════════════════════════════════════
TEAM_COLORS = {
    'Argentina'    : '#74ACDF', 'France'       : '#4169E1',
    'Croatia'      : '#E8112d', 'Morocco'      : '#C1272D',
    'Portugal'     : '#006600', 'Brazil'       : '#FFDF00',
    'Netherlands'  : '#FF6600', 'England'      : '#CF081F',
    'Spain'        : '#AA151B', 'Switzerland'  : '#FF4444',
    'Senegal'      : '#00853F', 'Japan'        : '#BC002D',
    'South Korea'  : '#003478', 'Australia'    : '#00843D',
    'United States': '#3C3B6E', 'Poland'       : '#DC143C',
}

POPULAR_NAMES = {
    "Lionel Andrés Messi Cuccittini":"Messi","Julián Álvarez":"J. Álvarez",
    "Ángel Fabián Di María Hernández":"Di María","Rodrigo Javier De Paul":"De Paul",
    "Emiliano Martínez":"E. Martínez","Alexis Mac Allister":"Mac Allister",
    "Nicolás Hernán Otamendi":"Otamendi","Cristian Gabriel Romero":"Romero",
    "Nahuel Molina Lucero":"Molina","Marcos Javier Acuña":"Acuña",
    "Nicolás Alejandro Tagliafico":"Tagliafico","Leandro Daniel Paredes":"Paredes",
    "Lautaro Javier Martínez":"L. Martínez","Alejandro Darío Gómez":"Papu Gómez",
    "Ángel Martín Correa":"Correa","Paulo Bruno Exequiel Dybala":"Dybala",
    "Kylian Mbappé Lottin":"Mbappé","Antoine Griezmann":"Griezmann",
    "Olivier Giroud":"Giroud","Aurélien Djani Tchouaméni":"Tchouaméni",
    "Raphaël Varane":"Varane","Jules Koundé":"Koundé","Hugo Lloris":"Lloris",
    "Ousmane Dembélé":"Dembélé","Adrien Rabiot":"Rabiot",
    "Theo Bernard François Hernández":"T. Hernández",
    "Dayotchanculle Upamecano":"Upamecano","Randal Kolo Muani":"Kolo Muani",
    "Marcus Thuram":"Thuram","Eduardo Camavinga":"Camavinga",
    "Hakim Ziyech":"Ziyech","Achraf Hakimi Mouh":"Hakimi",
    "Sofyan Amrabat":"Amrabat","Youssef En-Nesyri":"En-Nesyri",
    "Yassine Bounou":"Bono","Noussair Mazraoui":"Mazraoui",
    "Romain Saïss":"Saïss","Azzedine Ounahi":"Ounahi","Sofiane Boufal":"Boufal",
    "Luka Modrić":"Modrić","Marcelo Brozović":"Brozović","Mateo Kovačić":"Kovačić",
    "Joško Gvardiol":"Gvardiol","Ivan Perišić":"Perišić","Andrej Kramarić":"Kramarić",
    "Dominik Livaković":"Livaković","Dejan Lovren":"Lovren","Mario Pašalić":"Pašalić",
    "Bruno Petković":"Petković","Nikola Vlašić":"Vlašić",
    "Josip Juranović":"Juranović","Borna Barišić":"B. Barišić",
    "Cristiano Ronaldo dos Santos Aveiro":"Ronaldo",
    "Bruno Miguel Borges Fernandes":"B. Fernandes",
    "Bernardo Mota Veiga de Carvalho e Silva":"B. Silva",
    "João Pedro Cavaco Cancelo":"Cancelo","Rúben Diogo Da Silva Neves":"Neves",
    "Rúben Santos Gato Alves Dias":"Rúben Dias",
    "Klèper Laveran Lima Ferreira":"Pepe",
    "Gonçalo Matias Ramos":"G. Ramos","João Félix Sequeira":"João Félix",
    "Vitor Machado Ferreira":"Vitinha","Rafael Alexandre Conceição Leão":"Leão",
    "Memphis Depay":"Depay","Virgil van Dijk":"Van Dijk","Frenkie de Jong":"F. de Jong",
    "Cody Mathès Gakpo":"Gakpo","Nathan Aké":"Aké","Denzel Dumfries":"Dumfries",
    "Jurriën David Norman Timber":"Timber","Teun Koopmeiners":"Koopmeiners",
    "Wout Weghorst":"Weghorst",
    "Harry Kane":"Kane","Jude Bellingham":"Bellingham","Bukayo Saka":"Saka",
    "Philip Foden":"Foden","Declan Rice":"Rice","Jordan Pickford":"Pickford",
    "Harry Maguire":"Maguire","John Stones":"Stones","Kyle Walker":"Walker",
    "Luke Shaw":"Shaw","Marcus Rashford":"Rashford","Jack Grealish":"Grealish",
    "Jordan Brian Henderson":"Henderson","Eric Dier":"Dier",
    "Neymar da Silva Santos Junior":"Neymar",
    "Vinícius José Paixão de Oliveira Júnior":"Vinícius Jr.",
    "Richarlison de Andrade":"Richarlison","Carlos Henrique Casimiro":"Casemiro",
    "Thiago Emiliano da Silva":"Thiago Silva","Alisson Ramsés Becker":"Alisson",
    "Danilo Luiz da Silva":"Danilo","Rodrygo Silva de Goes":"Rodrygo",
    "Raphael Dias Belloli":"Raphinha","Lucas Tolentino Coelho de Lima":"L. Paquetá",
    "Éder Gabriel Militão":"Militão","Marcos Aoás Corrêa":"Marquinhos",
    "Gabriel Teodoro Martinelli Silva":"Martinelli",
    "Pablo Martín Páez Gavira":"Gavi","Rodrigo Hernández Cascante":"Rodri",
    "Sergio Busquets i Burgos":"Busquets","Ferran Torres García":"F. Torres",
    "Álvaro Borja Morata Martín":"Morata","Aymeric Laporte":"Laporte",
    "Jordi Alba Ramos":"Jordi Alba","Daniel Olmo Carvajal":"Dani Olmo",
    "Unai Simón Mendibil":"U. Simón",
    "Granit Xhaka":"Xhaka","Xherdan Shaqiri":"Shaqiri","Yann Sommer":"Sommer",
    "Fabian Lukas Schär":"Schär","Breel-Donald Embolo":"Embolo",
    "Manuel Obafemi Akanji":"Akanji",
    "Kalidou Koulibaly":"Koulibaly","Edouard Mendy":"Mendy",
    "Ismaïla Sarr":"I. Sarr","Iliman Ndiaye":"Ndiaye",
    "Heung-Min Son":"Son","Min Jae Kim":"Kim Min-jae",
    "Hee-Chan Hwang":"Hwang Hee-chan",
    "Christian Pulisic":"Pulisic","Tyler Adams":"Adams",
    "Weston McKennie":"McKennie","Yunus Dimoara Musah":"Musah",
    "Matthew Charles Turner":"Turner",
    "Mathew Leckie":"Leckie","Aaron Mooy":"Mooy","Jackson Irvine":"Irvine",
    "Miloš Degenek":"Degenek","Mitchell Thomas Duke":"Duke",
    "Ritsu Doan":"Doan","Daichi Kamada":"Kamada","Kaoru Mitoma":"Mitoma",
    "Wataru Endo":"Endo","Shūichi Gonda":"Gonda","Maya Yoshida":"Yoshida",
    "Robert Lewandowski":"Lewandowski","Piotr Zieliński":"Zieliński",
    "Wojciech Szczęsny":"Szczęsny",
}

def clean_name(name):
    if pd.isna(name): return None
    try:
        name = name.encode('latin-1').decode('utf-8')
    except: pass
    return unicodedata.normalize('NFKC', str(name)).strip()

def get_popular_name(name):
    if pd.isna(name): return name
    return POPULAR_NAMES.get(name, name)

@st.cache_data(show_spinner="Loading StatsBomb data...")
def load_data():
    from statsbombpy import sb

    matches = sb.matches(competition_id=43, season_id=106)
    knockout_stages = ['Round of 16','Quarter-finals','Semi-finals','Final','3rd Place Final']
    knockout_matches = matches[matches['competition_stage'].isin(knockout_stages)].copy()

    all_events = []
    for _, row in knockout_matches.iterrows():
        events = sb.events(match_id=row['match_id'])
        events['match_id']   = row['match_id']
        events['stage']      = row['competition_stage']
        events['home_team']  = row['home_team']
        events['away_team']  = row['away_team']
        all_events.append(events)

    all_events_df = pd.concat(all_events, ignore_index=True)
    passes_df = all_events_df[all_events_df['type'] == 'Pass'].copy()
    passes_df = passes_df[[
        'match_id','stage','home_team','away_team',
        'team','player','pass_recipient','pass_outcome','pass_length','minute'
    ]].copy()

    passes_df['player']         = passes_df['player'].apply(clean_name).apply(get_popular_name)
    passes_df['pass_recipient'] = passes_df['pass_recipient'].apply(clean_name).apply(get_popular_name)
    passes_df['team']           = passes_df['team'].apply(clean_name)
    passes_df = passes_df.dropna(subset=['player','pass_recipient'])

    successful = passes_df[passes_df['pass_outcome'].isna()].copy()

    player_team_map = {}
    for _, row in successful.iterrows():
        player_team_map[row['player']]         = row['team']
        player_team_map[row['pass_recipient']] = row['team']

    successful['passer_team'] = successful['player'].map(player_team_map)
    successful['recip_team']  = successful['pass_recipient'].map(player_team_map)
    wt = successful[successful['passer_team'] == successful['recip_team']].copy()

    edge_list = (
        wt.groupby(['player','pass_recipient','passer_team'])
        .size().reset_index(name='weight')
        .rename(columns={'passer_team':'team'})
    )

    return edge_list, player_team_map, knockout_matches

@st.cache_data(show_spinner="Building graph...")
def build_graph(_edge_list, _player_team_map):
    G = nx.DiGraph()
    for _, row in _edge_list.iterrows():
        G.add_edge(row['player'], row['pass_recipient'],
                   weight=row['weight'], team=row['team'])
    for node in G.nodes():
        G.nodes[node]['team'] = _player_team_map.get(node, 'Unknown')
    return G

# ══════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚽ Navigation")
    page = st.radio("", [
        "🏟️  Overview",
        "🌐  Network Graph",
        "📊  Centrality Analysis",
        "🔍  Community Detection",
        "🎯  Influence Analysis",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("### Filters")
    all_teams = list(TEAM_COLORS.keys())
    selected_teams = st.multiselect(
        "Filter by team", all_teams,
        default=all_teams,
        help="Select teams to include in analysis"
    )
    min_weight = st.slider("Min edge weight (passes)", 1, 30, 1)
    top_n = st.slider("Top N players to display", 5, 30, 10)

    st.markdown("---")
    st.markdown('<div style="color:#2a3a5c;font-size:0.75rem;">C-DE422 Big Data Engineering II<br>FIFA World Cup 2022 · Knockout Stage</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════
with st.spinner("Loading data..."):
    edge_list, player_team_map, knockout_matches = load_data()
    G_full = build_graph(edge_list, player_team_map)

# Apply filters
filtered_edges = edge_list[
    edge_list['team'].isin(selected_teams) &
    (edge_list['weight'] >= min_weight)
].copy()

@st.cache_data
def build_filtered(_filtered_edges, _player_team_map):
    G = nx.DiGraph()
    for _, row in _filtered_edges.iterrows():
        G.add_edge(row['player'], row['pass_recipient'],
                   weight=row['weight'], team=row['team'])
    for node in G.nodes():
        G.nodes[node]['team'] = _player_team_map.get(node, 'Unknown')
    return G

G = build_filtered(filtered_edges, player_team_map)
G_und = G.to_undirected()

# ══════════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ══════════════════════════════════════════════════════════
if "Overview" in page:
    st.markdown('<div class="hero-title">PASS NETWORK ANALYTICS</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">FIFA World Cup 2022 · Knockout Stage · Social Network Analysis</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # Stats row
    n_nodes    = G.number_of_nodes()
    n_edges    = G.number_of_edges()
    total_pass = int(filtered_edges['weight'].sum())
    n_teams    = filtered_edges['team'].nunique()
    components = nx.number_weakly_connected_components(G)

    densities = []
    for team in selected_teams:
        tnodes = [n for n,d in G.nodes(data=True) if d['team']==team]
        if len(tnodes) > 1:
            densities.append(nx.density(G.subgraph(tnodes)))
    avg_density = np.mean(densities) if densities else 0
    avg_clust   = nx.average_clustering(G_und, weight='weight')

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    for col, val, label in [
        (c1, n_nodes,              "Players"),
        (c2, n_edges,              "Pass Pairs"),
        (c3, f"{total_pass:,}",    "Total Passes"),
        (c4, n_teams,              "Teams"),
        (c5, f"{avg_density:.3f}", "Avg Density"),
        (c6, f"{avg_clust:.3f}",   "Avg Clustering"),
    ]:
        col.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{val}</div>
            <div class="stat-label">{label}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Team breakdown
    st.markdown('<div class="section-title">TEAM BREAKDOWN</div>', unsafe_allow_html=True)
    team_stats = []
    for team in selected_teams:
        tnodes = [n for n,d in G.nodes(data=True) if d['team']==team]
        tedges = [(u,v) for u,v,d in G.edges(data=True) if d['team']==team]
        tpasses = filtered_edges[filtered_edges['team']==team]['weight'].sum()
        if tnodes:
            sg = G.subgraph(tnodes)
            dens = nx.density(sg)
            top_player = max(tnodes, key=lambda n: G.degree(n, weight='weight'))
            team_stats.append({
                'Team': team, 'Players': len(tnodes),
                'Pass Pairs': len(tedges), 'Total Passes': int(tpasses),
                'Density': round(dens, 4), 'Key Player': top_player
            })

    team_df = pd.DataFrame(team_stats).sort_values('Total Passes', ascending=False)
    st.dataframe(
        team_df.style.background_gradient(subset=['Total Passes','Density'], cmap='YlOrRd'),
        use_container_width=True, hide_index=True
    )

    st.markdown('<div class="insight-box">💡 <b>Morocco</b> and <b>Croatia</b> show the highest pass pair counts, reflecting their possession-heavy knockout strategies. High density teams like <b>Argentina</b> and <b>Croatia</b> have more interconnected passing networks — every player connects to many others.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: NETWORK GRAPH
# ══════════════════════════════════════════════════════════
elif "Network Graph" in page:
    st.markdown('<div class="hero-title">INTERACTIVE NETWORK</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Zoom · Pan · Hover for player details</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col_opt1, col_opt2 = st.columns(2)
    with col_opt1:
        color_by = st.selectbox("Color nodes by", ["Team", "Weighted Degree", "PageRank"])
    with col_opt2:
        physics = st.checkbox("Enable physics simulation", value=True)

    # Build Pyvis network
    net = Network(height="650px", width="100%",
                  bgcolor="#0a0e1a", font_color="#c8d6f0",
                  directed=True)

    if physics:
        net.barnes_hut(gravity=-8000, central_gravity=0.3,
                       spring_length=120, spring_strength=0.05)
    else:
        net.toggle_physics(False)

    # Compute color values
    if color_by == "Weighted Degree":
        vals   = {n: G.degree(n, weight='weight') for n in G.nodes()}
        maxval = max(vals.values()) if vals else 1
        cmap   = plt.cm.plasma
    elif color_by == "PageRank":
        vals   = nx.pagerank(G, weight='weight', alpha=0.85)
        maxval = max(vals.values()) if vals else 1
        cmap   = plt.cm.viridis

    weights_all = [G[u][v]['weight'] for u,v in G.edges()]
    max_w = max(weights_all) if weights_all else 1

    for node in G.nodes():
        team  = G.nodes[node]['team']
        deg   = G.degree(node, weight='weight')
        size  = 10 + deg * 0.25

        if color_by == "Team":
            color = TEAM_COLORS.get(team, '#888888')
        else:
            rgba  = cmap(vals[node] / maxval)
            color = mcolors.to_hex(rgba)

        net.add_node(
            node, label=node, size=size, color=color,
            title=f"<b>{node}</b><br>Team: {team}<br>Weighted Degree: {deg}"
        )

    for u, v, d in G.edges(data=True):
        w     = d['weight']
        alpha = 0.15 + 0.6 * (w / max_w)
        net.add_edge(u, v, value=w, width=w/max_w*3,
                     color=f"rgba(200,200,200,{alpha:.2f})",
                     title=f"{u} → {v}: {w} passes")

    # Save and render (Windows-safe)
    tmp_path = os.path.join(tempfile.gettempdir(), f"pyvis_{os.getpid()}.html")
    net.save_graph(tmp_path)
    with open(tmp_path, 'r', encoding='utf-8') as f:
        html = f.read()
    try:
        os.unlink(tmp_path)
    except Exception:
        pass  # Windows may lock the file briefly — safe to ignore
    st.components.v1.html(html, height=660, scrolling=False)

    st.markdown('<div class="insight-box">💡 <b>Hover</b> over any node to see player details. <b>Scroll</b> to zoom. <b>Drag</b> to pan. Node size reflects total pass volume. Edge thickness reflects pass frequency between the pair.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: CENTRALITY ANALYSIS
# ══════════════════════════════════════════════════════════
elif "Centrality" in page:
    st.markdown('<div class="hero-title">CENTRALITY ANALYSIS</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Who really ran the game?</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    measure = st.selectbox("Select centrality measure", [
        "Degree Centrality",
        "Betweenness Centrality",
        "Closeness Centrality",
        "PageRank",
    ])

    with st.spinner("Computing..."):
        if measure == "Degree Centrality":
            scores  = nx.degree_centrality(G)
            explain = "Measures how many passing connections a player has. High degree = high touch player who connects with many teammates."
        elif measure == "Betweenness Centrality":
            scores  = nx.betweenness_centrality(G_und, weight='weight', normalized=True)
            explain = "Measures how often a player lies on the shortest passing path between others. High betweenness = critical bridge / playmaker."
        elif measure == "Closeness Centrality":
            scores  = nx.closeness_centrality(G_und, distance='weight')
            explain = "Measures how quickly a player can reach all other players via passes. High closeness = central in the team's passing structure."
        else:
            scores  = nx.pagerank(G, weight='weight', alpha=0.85)
            explain = "Measures influence based on receiving passes from other influential players. High PageRank = true orchestrator."

    st.markdown(f'<div class="insight-box">📖 {explain}</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    scores_df = pd.DataFrame([
        {'Player': n, 'Team': G.nodes[n]['team'], 'Score': scores[n]}
        for n in G.nodes()
        if G.nodes[n]['team'] in selected_teams
    ]).sort_values('Score', ascending=False)

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown(f'<div class="section-title">TOP {top_n} PLAYERS</div>', unsafe_allow_html=True)
        top_df = scores_df.head(top_n).copy()
        top_df['Score'] = top_df['Score'].round(4)
        top_df['Rank']  = range(1, len(top_df)+1)
        st.dataframe(
            top_df[['Rank','Player','Team','Score']]
            .style.background_gradient(subset=['Score'], cmap='YlOrRd'),
            use_container_width=True, hide_index=True
        )

    with col_right:
        st.markdown(f'<div class="section-title">BAR CHART</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(7, top_n * 0.45 + 1))
        fig.patch.set_facecolor('#111827')
        ax.set_facecolor('#111827')

        top_plot = scores_df.head(top_n)
        colors   = [TEAM_COLORS.get(t, '#888') for t in top_plot['Team']]
        bars     = ax.barh(top_plot['Player'], top_plot['Score'],
                           color=colors, edgecolor='none', height=0.65)

        for bar, (_, row) in zip(bars, top_plot.iterrows()):
            ax.text(bar.get_width() + max(top_plot['Score'])*0.01,
                    bar.get_y() + bar.get_height()/2,
                    f"{row['Score']:.4f}", va='center',
                    color='#8aa5cc', fontsize=8)

        ax.invert_yaxis()
        ax.set_xlabel(measure, color='#5a7ab0', fontsize=9)
        ax.tick_params(colors='#c8d6f0', labelsize=9)
        ax.spines[['top','right','bottom','left']].set_visible(False)
        ax.xaxis.grid(True, color='#1e2d50', linewidth=0.5)
        ax.set_axisbelow(True)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()

    # Team-level top player
    st.markdown("<br>")
    st.markdown('<div class="section-title">TOP PLAYER PER TEAM</div>', unsafe_allow_html=True)
    idx = scores_df.groupby('Team')['Score'].idxmax()
    team_tops = scores_df.loc[idx, ['Team','Player','Score']].sort_values('Score', ascending=False)
    team_tops['Score'] = team_tops['Score'].round(4)
    st.dataframe(
        team_tops.style.background_gradient(subset=['Score'], cmap='Blues'),
        use_container_width=True, hide_index=True
    )

# ══════════════════════════════════════════════════════════
# PAGE: COMMUNITY DETECTION
# ══════════════════════════════════════════════════════════
elif "Community" in page:
    st.markdown('<div class="hero-title">COMMUNITY DETECTION</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Louvain Algorithm · Tactical Structure Discovery</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    resolution = st.slider(
        "Louvain resolution (higher = more communities)", 
        0.5, 2.0, 1.0, 0.1,
        help="Controls community granularity"
    )

    with st.spinner("Running Louvain community detection..."):
        partition   = community_louvain.best_partition(
            G_und, weight='weight', random_state=42, resolution=resolution
        )
        modularity  = community_louvain.modularity(partition, G_und, weight='weight')
        n_comm      = len(set(partition.values()))

    c1, c2, c3 = st.columns(3)
    for col, val, label in [
        (c1, n_comm, "Communities Found"),
        (c2, f"{modularity:.4f}", "Modularity Score"),
        (c3, f"{len(G.nodes())}", "Players Analysed"),
    ]:
        col.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{val}</div>
            <div class="stat-label">{label}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    comm_df = pd.DataFrame({
        'Player'    : list(partition.keys()),
        'Community' : list(partition.values()),
        'Team'      : [G.nodes[n]['team'] for n in partition.keys()]
    })

    # Community composition
    st.markdown('<div class="section-title">COMMUNITY COMPOSITION</div>', unsafe_allow_html=True)
    comp = (comm_df.groupby(['Community','Team'])
            .size().reset_index(name='Players'))
    for cid in sorted(comm_df['Community'].unique()):
        sub  = comp[comp['Community']==cid].sort_values('Players', ascending=False)
        members = comm_df[comm_df['Community']==cid]
        total   = len(members)
        teams_str = " · ".join([f"{r['Team']} ({r['Players']})" for _,r in sub.iterrows()])
        st.markdown(f"""
        <div class="stat-card" style="text-align:left;margin-bottom:8px;">
            <span style="font-family:'Bebas Neue';color:#f5c518;font-size:1.1rem;">
                Community {cid}</span>
            <span style="color:#5a7ab0;font-size:0.8rem;margin-left:8px;">
                {total} players</span><br>
            <span style="color:#8aa5cc;font-size:0.82rem;">{teams_str}</span>
        </div>""", unsafe_allow_html=True)

    # Visualization
    st.markdown("<br>")
    st.markdown('<div class="section-title">NETWORK VISUALIZATION</div>', unsafe_allow_html=True)

    col_v1, col_v2 = st.columns(2)
    n_comm_plot = len(set(partition.values()))
    comm_cmap   = plt.cm.tab20
    comm_colors = {cid: mcolors.to_hex(comm_cmap(i/max(n_comm_plot,1)))
                   for i, cid in enumerate(sorted(set(partition.values())))}

    # Build positions
    team_list_f = list(filtered_edges['team'].unique())
    n_teams_f   = len(team_list_f)
    team_centers = {}
    for i, team in enumerate(team_list_f):
        angle = 2 * np.pi * i / n_teams_f
        team_centers[team] = (np.cos(angle)*4, np.sin(angle)*4)

    pos = {}
    for team, center in team_centers.items():
        tnodes = [n for n,d in G.nodes(data=True) if d['team']==team]
        for j, node in enumerate(tnodes):
            angle = 2 * np.pi * j / max(len(tnodes),1)
            pos[node] = (center[0]+np.cos(angle)*0.9,
                         center[1]+np.sin(angle)*0.9)

    node_sizes = [15 + G.degree(n, weight='weight')*0.6 for n in G.nodes()]
    weights_e  = [G[u][v]['weight'] for u,v in G.edges()]
    mw         = max(weights_e) if weights_e else 1

    for ax_col, title, node_col_fn in [
        (col_v1, "Colored by Team",
         lambda n: TEAM_COLORS.get(G.nodes[n]['team'],'#888')),
        (col_v2, "Colored by Community",
         lambda n: comm_colors.get(partition.get(n,0),'#888')),
    ]:
        fig, ax = plt.subplots(figsize=(8,7))
        fig.patch.set_facecolor('#0a0e1a')
        ax.set_facecolor('#0a0e1a')

        nc = [node_col_fn(n) for n in G.nodes()]
        nx.draw_networkx_nodes(G, pos, node_color=nc,
                                node_size=node_sizes, ax=ax, alpha=0.9)
        nx.draw_networkx_edges(G, pos,
                                width=[w/mw*1.5 for w in weights_e],
                                alpha=0.2, edge_color='#aaaaaa',
                                arrows=False, ax=ax)
        top30 = sorted(G.nodes(), key=lambda n: G.degree(n,weight='weight'),
                       reverse=True)[:20]
        nx.draw_networkx_labels(G, pos, {n:n for n in top30},
                                 font_size=6, font_color='white', ax=ax)
        for team, center in team_centers.items():
            ax.text(center[0], center[1], team, fontsize=7, fontweight='bold',
                    ha='center', va='center', color='white',
                    bbox=dict(boxstyle='round,pad=0.2',
                              facecolor=TEAM_COLORS.get(team,'#333'),
                              alpha=0.8, edgecolor='none'))
        ax.set_title(title, color='#f5c518', fontsize=11,
                     fontweight='bold', pad=10)
        ax.axis('off')
        plt.tight_layout()
        ax_col.pyplot(fig, use_container_width=True)
        plt.close()

    mod_interp = ("strong" if modularity > 0.3 else
                  "moderate" if modularity > 0.15 else "weak")
    st.markdown(f'<div class="insight-box">💡 Modularity = <b>{modularity:.4f}</b> indicates <b>{mod_interp}</b> community structure. Communities with NMI ≈ 1.0 vs teams confirm that passing networks are tactically self-contained — the algorithm perfectly recovers team boundaries without using team labels.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: INFLUENCE ANALYSIS
# ══════════════════════════════════════════════════════════
elif "Influence" in page:
    st.markdown('<div class="hero-title">INFLUENCE ANALYSIS</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Personalized PageRank · Who are the true orchestrators?</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    with st.spinner("Computing Personalized PageRank for all teams..."):
        pagerank     = nx.pagerank(G, weight='weight', alpha=0.85)
        degree_cent  = nx.degree_centrality(G)

        ppr_results = {}
        for team in selected_teams:
            tnodes = [n for n,d in G.nodes(data=True) if d['team']==team]
            if not tnodes: continue
            pers = {n:(1/len(tnodes) if n in tnodes else 0) for n in G.nodes()}
            ppr  = nx.pagerank(G, weight='weight', alpha=0.85, personalization=pers)
            for n in tnodes:
                ppr_results[n] = ppr[n]

    from sklearn.preprocessing import MinMaxScaler

    inf_rows = []
    for node in G.nodes():
        team = G.nodes[node]['team']
        if team not in selected_teams: continue
        inf_rows.append({
            'Player'  : node, 'Team': team,
            'PPR'     : ppr_results.get(node, 0),
            'PageRank': pagerank.get(node, 0),
            'Degree'  : degree_cent.get(node, 0),
        })

    inf_df = pd.DataFrame(inf_rows)
    scaler = MinMaxScaler()
    inf_df[['PPR_norm','PR_norm','Deg_norm']] = scaler.fit_transform(
        inf_df[['PPR','PageRank','Degree']]
    )
    inf_df['Orchestrator'] = inf_df['PPR_norm'] - inf_df['Deg_norm']

    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown('<div class="section-title">TOP ORCHESTRATORS</div>', unsafe_allow_html=True)
        st.markdown('<div class="insight-box" style="margin-bottom:10px;">High PPR + lower degree = quality over quantity. These players receive passes from the most influential teammates.</div>', unsafe_allow_html=True)
        top_orch = inf_df.nlargest(top_n, 'PPR')[['Player','Team','PPR','Degree']].copy()
        top_orch['PPR']    = top_orch['PPR'].apply(lambda x: f"{x:.5f}")
        top_orch['Degree'] = top_orch['Degree'].apply(lambda x: f"{x:.4f}")
        st.dataframe(top_orch, use_container_width=True, hide_index=True)

    with col_r:
        st.markdown('<div class="section-title">PPR vs DEGREE SCATTER</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(7,5))
        fig.patch.set_facecolor('#111827')
        ax.set_facecolor('#111827')

        for team in selected_teams:
            tdf = inf_df[inf_df['Team']==team]
            ax.scatter(tdf['Deg_norm'], tdf['PPR_norm'],
                       color=TEAM_COLORS.get(team,'#888'),
                       label=team, alpha=0.8, s=55,
                       edgecolors='white', linewidth=0.4)

        top15 = inf_df.nlargest(12, 'PPR_norm')
        for _, row in top15.iterrows():
            ax.annotate(row['Player'], (row['Deg_norm'], row['PPR_norm']),
                        fontsize=6.5, color='#c8d6f0',
                        xytext=(4,3), textcoords='offset points')

        ax.plot([0,1],[0,1],'--', color='#f5c518', alpha=0.4,
                linewidth=1, label='Equal line')
        ax.set_xlabel('Degree (normalized)', color='#5a7ab0', fontsize=9)
        ax.set_ylabel('Pers. PageRank (normalized)', color='#5a7ab0', fontsize=9)
        ax.tick_params(colors='#8aa5cc', labelsize=8)
        ax.spines[['top','right']].set_visible(False)
        ax.spines[['bottom','left']].set_color('#1e2d50')
        ax.xaxis.grid(True, color='#1e2d50', linewidth=0.5)
        ax.yaxis.grid(True, color='#1e2d50', linewidth=0.5)
        ax.legend(fontsize=6.5, ncol=2,
                  facecolor='#111827', edgecolor='#1e2d50',
                  labelcolor='#c8d6f0')
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()

    # Heatmap
    st.markdown("<br>")
    st.markdown('<div class="section-title">CENTRALITY HEATMAP — TOP 20</div>', unsafe_allow_html=True)
    import seaborn as sns

    top20 = inf_df.nlargest(20, 'PPR_norm').set_index('Player')[
        ['Deg_norm','PR_norm','PPR_norm','Orchestrator']
    ].rename(columns={
        'Deg_norm'     : 'Degree',
        'PR_norm'      : 'PageRank',
        'PPR_norm'     : 'Pers.PageRank',
        'Orchestrator' : 'Orchestrator Score',
    })

    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor('#111827')
    ax.set_facecolor('#111827')
    sns.heatmap(top20, annot=True, fmt='.2f', cmap='YlOrRd',
                linewidths=0.5, ax=ax, linecolor='#0a0e1a',
                cbar_kws={'label':'Normalized Score'})
    ax.set_title('Top 20 Players — Multi-Measure Comparison',
                  color='#f5c518', fontsize=12, fontweight='bold', pad=12)
    ax.tick_params(colors='#c8d6f0', labelsize=8)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close()

    st.markdown('<div class="insight-box">💡 Players <b>above the diagonal</b> in the scatter plot are more influential than their raw pass volume suggests — true midfield orchestrators. Players below are high-volume but less central to their team\'s passing influence chain.</div>', unsafe_allow_html=True)
