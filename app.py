import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="GTA V Sales Analytics", page_icon="🎮",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background-color: #f5f7fa; color: #1a1a2e; }
    [data-testid="stSidebar"] { background-color: #eef1f8; border-right: 1px solid #dde2ef; }
    [data-testid="stSidebar"] * { color: #2c3060 !important; }
    .kpi-card {
        background: #ffffff; border: 1px solid #dde2ef;
        border-top: 4px solid #5b6af0; border-radius: 12px;
        padding: 16px 18px; text-align: center;
        box-shadow: 0 2px 10px rgba(91,106,240,0.08);
    }
    .kpi-value { font-size: 1.65rem; font-weight: 800; color: #5b6af0; margin: 0; }
    .kpi-label { font-size: 0.70rem; color: #6b7280; margin-top: 4px;
                 letter-spacing: 0.5px; text-transform: uppercase; }
    .section-header {
        font-size: 1.2rem; font-weight: 700; color: #2c3060;
        border-left: 4px solid #5b6af0; padding-left: 10px;
        margin: 22px 0 14px 0;
    }
    .stTabs [data-baseweb="tab"] { color: #6b7280; font-weight: 500; }
    .stTabs [data-baseweb="tab"][aria-selected="true"] { color: #5b6af0; font-weight: 700; }
    h1, h2, h3 { color: #2c3060; }
</style>
""", unsafe_allow_html=True)

COLORS = ['#5b6af0','#f0834a','#2ecc71','#e74c3c','#9b59b6','#1abc9c','#f39c12']
REGION_PALETTE = {
    'Europe':'#5b6af0','Asia':'#f0834a','North America':'#2ecc71',
    'South America':'#e74c3c','Africa':'#9b59b6','Oceania':'#1abc9c'
}
CHANNEL_PALETTE = {'Digital':'#5b6af0','Physical':'#f0834a'}
PT = 'plotly_white'

@st.cache_data
def load_data():
    df = pd.read_csv('gta_v_worldwide_sales_player_analytics_2013_2026.csv')
    df['major_sale_event'].fillna('No Sale', inplace=True)
    df['special_event'].fillna('No Event', inplace=True)
    df['total_revenue_usd']    = df['gross_revenue_usd'] + df['dlc_revenue_usd'] + df['shark_card_revenue_usd']
    df['shark_card_share_pct'] = (df['shark_card_revenue_usd'] / df['total_revenue_usd'] * 100).round(2)
    df['online_ratio']         = (df['online_players'] / df['estimated_active_players'] * 100).round(2)
    df['new_customer_ratio']   = (df['new_customers'] / (df['new_customers'] + df['returning_customers']) * 100).round(2)
    return df

df = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎮 GTA V Analytics")
    st.markdown("**Worldwide Sales 2013–2026**")
    st.markdown("---")
    st.markdown("### 🔎 Filters")
    year_filter     = st.multiselect("Year", sorted(df['year'].unique()), default=sorted(df['year'].unique()))
    platform_filter = st.multiselect("Platform", sorted(df['platform'].unique()), default=sorted(df['platform'].unique()))
    region_filter   = st.multiselect("Region", sorted(df['region'].unique()), default=sorted(df['region'].unique()))
    channel_filter  = st.multiselect("Sales Channel", df['sales_channel'].unique().tolist(), default=df['sales_channel'].unique().tolist())
    st.markdown("---")
    st.markdown("**📊 Dataset:** GTA V Worldwide")
    st.markdown("**🗃️ Records:** 14,780 | **Years:** 2013–2026")
    st.markdown("**🎮 Platforms:** 7 | **🌍 Regions:** 6")

fdf = df[
    df['year'].isin(year_filter) &
    df['platform'].isin(platform_filter) &
    df['region'].isin(region_filter) &
    df['sales_channel'].isin(channel_filter)
]
if fdf.empty:
    st.warning("⚠️ No data for selected filters.")
    st.stop()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("<h1 style='color:#5b6af0;'>🎮 GTA V Worldwide Sales & Player Analytics</h1>", unsafe_allow_html=True)
st.markdown("<p style='color:#6b7280;'>14 years of GTA V sales data (2013–2026) — revenue trends, platform wars, Shark Card monetization, regional dominance & player behavior.</p>", unsafe_allow_html=True)
st.markdown("---")

# ── KPIs ──────────────────────────────────────────────────────────────────────
k1,k2,k3,k4,k5,k6 = st.columns(6)
kpis = [
    (f"${fdf['gross_revenue_usd'].sum()/1e6:.1f}M", "Gross Revenue"),
    (f"${fdf['shark_card_revenue_usd'].sum()/1e6:.1f}M", "Shark Card Revenue"),
    (f"${fdf['dlc_revenue_usd'].sum()/1e6:.1f}M", "DLC Revenue"),
    (f"{fdf['units_sold'].sum():,}", "Units Sold"),
    (f"{fdf['average_playtime_hours'].mean():.1f} hrs", "Avg Playtime"),
    (f"{fdf['customer_rating'].mean():.2f}/5", "Avg Rating"),
]
for col,(val,label) in zip([k1,k2,k3,k4,k5,k6],kpis):
    with col:
        st.markdown(f"""<div class='kpi-card'>
            <p class='kpi-value'>{val}</p>
            <p class='kpi-label'>{label}</p>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab1,tab2,tab3,tab4,tab5 = st.tabs([
    "💰 Revenue Trends",
    "🎮 Platform Analysis",
    "🌍 Regional Analysis",
    "🦈 Shark Cards",
    "🔗 Correlations"
])

# ── Tab 1: Revenue ────────────────────────────────────────────────────────────
with tab1:
    st.markdown("<div class='section-header'>Revenue Breakdown by Year</div>", unsafe_allow_html=True)
    rev_year = fdf.groupby('year').agg(
        gross=('gross_revenue_usd','sum'),
        shark=('shark_card_revenue_usd','sum'),
        dlc=('dlc_revenue_usd','sum')
    ).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=rev_year['year'], y=(rev_year['gross']/1e6).round(2),
                         name='Gross Revenue', marker_color='#5b6af0'))
    fig.add_trace(go.Bar(x=rev_year['year'], y=(rev_year['shark']/1e6).round(2),
                         name='Shark Card', marker_color='#f0834a'))
    fig.add_trace(go.Bar(x=rev_year['year'], y=(rev_year['dlc']/1e6).round(2),
                         name='DLC Revenue', marker_color='#2ecc71'))
    fig.update_layout(barmode='group', title='Revenue Breakdown by Year (USD Millions)',
                      template=PT, height=440, xaxis_title='Year', yaxis_title='Revenue (USD M)',
                      paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Digital vs Physical Sales Trend</div>", unsafe_allow_html=True)
    ch_year = fdf.groupby(['year','sales_channel'])['gross_revenue_usd'].sum().reset_index()
    ch_pct  = ch_year.pivot(index='year', columns='sales_channel', values='gross_revenue_usd').fillna(0)
    ch_pct  = ch_pct.div(ch_pct.sum(axis=1), axis=0).mul(100).round(1).reset_index()
    ch_melt = ch_pct.melt(id_vars='year', var_name='Channel', value_name='Pct')
    fig = px.bar(ch_melt, x='year', y='Pct', color='Channel',
                 color_discrete_map=CHANNEL_PALETTE, barmode='stack',
                 title='Digital vs Physical Revenue % by Year', template=PT)
    fig.update_layout(height=400, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Units Sold & Avg Selling Price Trend</div>", unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        units_year = fdf.groupby('year')['units_sold'].sum().reset_index()
        fig = px.bar(units_year, x='year', y='units_sold', color='units_sold',
                     color_continuous_scale='Blues', text='units_sold',
                     title='Total Units Sold by Year', template=PT)
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        asp_year = fdf.groupby('year')['average_selling_price_usd'].mean().reset_index()
        fig = px.line(asp_year, x='year', y='average_selling_price_usd',
                      markers=True, title='Avg Selling Price Trend (USD)', template=PT,
                      color_discrete_sequence=['#f0834a'])
        fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

# ── Tab 2: Platform ───────────────────────────────────────────────────────────
with tab2:
    st.markdown("<div class='section-header'>Revenue by Platform</div>", unsafe_allow_html=True)
    plat_rev = fdf.groupby('platform')['gross_revenue_usd'].sum().sort_values(ascending=False).reset_index()
    plat_rev['Revenue_M'] = (plat_rev['gross_revenue_usd']/1e6).round(2)
    col1,col2 = st.columns(2)
    with col1:
        fig = px.bar(plat_rev, x='Revenue_M', y='platform', orientation='h',
                     color='Revenue_M', color_continuous_scale='Blues',
                     text='Revenue_M', title='Total Revenue by Platform', template=PT)
        fig.update_traces(texttemplate='$%{text:.1f}M', textposition='outside')
        fig.update_layout(height=400, showlegend=False,
                          yaxis={'categoryorder':'total ascending'},
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        plat_units = fdf.groupby('platform')['units_sold'].sum().sort_values(ascending=False).reset_index()
        fig = px.bar(plat_units, x='units_sold', y='platform', orientation='h',
                     color='units_sold', color_continuous_scale='Oranges',
                     text='units_sold', title='Total Units Sold by Platform', template=PT)
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(height=400, showlegend=False,
                          yaxis={'categoryorder':'total ascending'},
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Platform Revenue Trend (2013–2026)</div>", unsafe_allow_html=True)
    plat_trend = fdf.groupby(['year','platform'])['gross_revenue_usd'].sum().reset_index()
    fig = px.line(plat_trend, x='year', y='gross_revenue_usd', color='platform',
                  color_discrete_sequence=COLORS, markers=True,
                  title='Platform Revenue Trend', template=PT,
                  labels={'gross_revenue_usd':'Revenue (USD)','year':'Year'})
    fig.update_layout(height=420, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Platform Generation Analysis</div>", unsafe_allow_html=True)
    gen_rev = fdf.groupby('platform_generation')['gross_revenue_usd'].sum().reset_index()
    gen_rev['Revenue_M'] = (gen_rev['gross_revenue_usd']/1e6).round(2)
    fig = px.bar(gen_rev, x='platform_generation', y='Revenue_M', color='platform_generation',
                 color_discrete_sequence=COLORS, text='Revenue_M',
                 title='Revenue by Platform Generation', template=PT)
    fig.update_traces(texttemplate='$%{text:.1f}M', textposition='outside')
    fig.update_layout(height=380, showlegend=False,
                      paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 3: Regional ───────────────────────────────────────────────────────────
with tab3:
    st.markdown("<div class='section-header'>Revenue by Region</div>", unsafe_allow_html=True)
    reg_rev = fdf.groupby('region')['gross_revenue_usd'].sum().sort_values(ascending=False).reset_index()
    reg_rev['Revenue_M'] = (reg_rev['gross_revenue_usd']/1e6).round(2)
    col1,col2 = st.columns(2)
    with col1:
        fig = go.Figure(go.Pie(
            labels=reg_rev['region'], values=reg_rev['Revenue_M'],
            marker_colors=[REGION_PALETTE[r] for r in reg_rev['region']],
            hole=0.42, textinfo='label+percent'
        ))
        fig.update_layout(title='Regional Revenue Share', template=PT,
                          height=380, paper_bgcolor='#ffffff')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(reg_rev, x='Revenue_M', y='region', orientation='h',
                     color='region', color_discrete_map=REGION_PALETTE,
                     text='Revenue_M', title='Revenue by Region (USD Millions)', template=PT)
        fig.update_traces(texttemplate='$%{text:.1f}M', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          yaxis={'categoryorder':'total ascending'},
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Regional Revenue Trend (2013–2026)</div>", unsafe_allow_html=True)
    reg_trend = fdf.groupby(['year','region'])['gross_revenue_usd'].sum().reset_index()
    fig = px.line(reg_trend, x='year', y='gross_revenue_usd', color='region',
                  color_discrete_map=REGION_PALETTE, markers=True,
                  title='Regional Revenue Trend', template=PT,
                  labels={'gross_revenue_usd':'Revenue (USD)','year':'Year'})
    fig.update_layout(height=420, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Top Countries by Revenue</div>", unsafe_allow_html=True)
    top_n_c = st.slider("Top N Countries", 5, 20, 10)
    top_countries = fdf.groupby('country')['gross_revenue_usd'].sum().nlargest(top_n_c).reset_index()
    top_countries['Revenue_M'] = (top_countries['gross_revenue_usd']/1e6).round(2)
    fig = px.bar(top_countries, x='Revenue_M', y='country', orientation='h',
                 color='Revenue_M', color_continuous_scale='Blues',
                 text='Revenue_M', title=f'Top {top_n_c} Countries by Revenue', template=PT)
    fig.update_traces(texttemplate='$%{text:.1f}M', textposition='outside')
    fig.update_layout(height=max(380,top_n_c*42), showlegend=False,
                      yaxis={'categoryorder':'total ascending'},
                      paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 4: Shark Cards ────────────────────────────────────────────────────────
with tab4:
    st.markdown("<div class='section-header'>🦈 Shark Card Revenue Trend</div>", unsafe_allow_html=True)
    shark_year = fdf.groupby('year').agg(
        shark=('shark_card_revenue_usd','sum'),
        gross=('gross_revenue_usd','sum')
    ).reset_index()
    shark_year['shark_ratio'] = (shark_year['shark']/(shark_year['shark']+shark_year['gross'])*100).round(1)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=shark_year['year'], y=(shark_year['shark']/1e6).round(2),
        mode='lines+markers+text', name='Shark Card Revenue',
        line=dict(color='#f0834a', width=3), marker=dict(size=10),
        text=[f"${v:.1f}M" for v in shark_year['shark']/1e6],
        textposition='top center',
        fill='tozeroy', fillcolor='rgba(240,131,74,0.1)'
    ))
    fig.update_layout(title='Shark Card Revenue Growth (USD Millions)', template=PT,
                      height=420, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    col1,col2 = st.columns(2)
    with col1:
        fig = px.bar(shark_year, x='year', y='shark_ratio', color='shark_ratio',
                     color_continuous_scale='Oranges', text='shark_ratio',
                     title='Shark Card % of Total Revenue', template=PT)
        fig.update_traces(texttemplate='%{text}%', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        shark_plat = fdf.groupby('platform')['shark_card_revenue_usd'].sum().sort_values(ascending=False).reset_index()
        shark_plat['M'] = (shark_plat['shark_card_revenue_usd']/1e6).round(2)
        fig = px.bar(shark_plat, x='M', y='platform', orientation='h',
                     color='M', color_continuous_scale='Oranges',
                     text='M', title='Shark Card Revenue by Platform', template=PT)
        fig.update_traces(texttemplate='$%{text:.1f}M', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          yaxis={'categoryorder':'total ascending'},
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Player Mode Split: Story vs GTA Online</div>", unsafe_allow_html=True)
    mode_year = fdf.groupby('year').agg(
        story=('story_mode_players','sum'),
        online=('gta_online_players','sum')
    ).reset_index()
    fig = px.line(mode_year.melt(id_vars='year', var_name='Mode', value_name='Players'),
                  x='year', y='Players', color='Mode',
                  color_discrete_map={'story':'#5b6af0','online':'#f0834a'},
                  markers=True, title='Story Mode vs GTA Online Players (2013–2026)',
                  template=PT)
    fig.update_layout(height=400, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 5: Correlations ───────────────────────────────────────────────────────
with tab5:
    st.markdown("<div class='section-header'>Feature Correlation Heatmap</div>", unsafe_allow_html=True)
    num_cols = ['units_sold','gross_revenue_usd','shark_card_revenue_usd','dlc_revenue_usd',
                'estimated_active_players','average_playtime_hours','customer_rating',
                'discount_percentage','refund_rate_percentage','online_ratio']
    corr = fdf[num_cols].corr().round(2)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu_r',
                    zmin=-1, zmax=1, title='Correlation Heatmap', template=PT)
    fig.update_layout(height=520, paper_bgcolor='#ffffff')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Key Relationships</div>", unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        sample = fdf.sample(min(3000,len(fdf)), random_state=42)
        fig = px.scatter(sample, x='average_playtime_hours', y='shark_card_revenue_usd',
                         color='platform', color_discrete_sequence=COLORS,
                         opacity=0.5, title='Playtime vs Shark Card Revenue', template=PT)
        fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.scatter(sample, x='discount_percentage', y='units_sold',
                         color='sales_channel', color_discrete_map=CHANNEL_PALETTE,
                         opacity=0.5, title='Discount % vs Units Sold', template=PT)
        fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("<p style='text-align:center; color:#9ca3af; font-size:0.8rem;'>"
            "Built with ❤️ using Streamlit & Plotly | GTA V Worldwide Sales EDA | Portfolio Project"
            "</p>", unsafe_allow_html=True)
