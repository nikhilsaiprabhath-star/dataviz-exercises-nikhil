"""World Happiness Dashboard (Lecture 9 exercise)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ── Page setup ────────────────────────────────────────────────────────────
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout="wide")
st.title("🌍 World Happiness Dashboard")
st.caption("Helps a policy analyst see which countries lead on happiness "
           "and which sit above or below the global average.")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# ── Data ingestion ────────────────────────────────────────────────────────
HERE = Path(__file__).parent
CANDIDATES = [HERE / "data" / "world_happiness_2023.csv",
              HERE.parent / "data" / "world_happiness_2023.csv"]
DATA = next((p for p in CANDIDATES if p.exists()), None)
if DATA is None:
    st.error("Could not find world_happiness_2023.csv in a `data/` folder.")
    st.stop()


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = ['Country', 'Region', 'Score', 'GDP', 'Social_Support',
                  'Life_Expectancy', 'Freedom', 'Generosity', 'Corruption']
    return df


df = load_data(DATA)
global_avg = df['Score'].mean()

# ── Sidebar filters ───────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)

filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# ── KPI row ───────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean() - global_avg:+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1, 'Score')['Country'].values[0])

st.divider()

# ── Chart 1: top-N bar chart ──────────────────────────────────────────────
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white',
             title=f'Happiest {top_n} Countries in 2023 - {selected_region}')
fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]), height=600)
st.plotly_chart(fig, width='stretch')

st.divider()

# ── Chart 2: diverging chart, gap vs global average ───────────────────────
st.subheader("Who is above or below the global average?")
st.caption(f"Midpoint = global average score ({global_avg:.2f}). "
           "Blue = happier than average, red = less happy.")

gap = filtered.assign(Gap=filtered['Score'] - global_avg).sort_values('Gap')
# keep the chart readable: show the N lowest and N highest gaps
if len(gap) > 2 * top_n:
    gap = pd.concat([gap.head(top_n), gap.tail(top_n)])

fig2 = px.bar(gap, x='Gap', y='Country', orientation='h',
              color='Gap', color_continuous_scale='RdBu',
              color_continuous_midpoint=0,
              labels={'Gap': 'Score minus global average', 'Country': ''},
              template='plotly_white',
              title=f'Gap to Global Average - {selected_region}')
fig2.add_vline(x=0, line_width=1.5, line_dash='dash', line_color='black',
               annotation_text=f"Global average = {global_avg:.2f}",
               annotation_position="top")
fig2.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                   height=max(400, 22 * len(gap) + 150))
st.plotly_chart(fig2, width='stretch')

st.divider()
st.caption("Built with Streamlit + Plotly")
