import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Configuration ──────────────────────────────────────────────────────────────
from pathlib import Path
DB_PATH = Path(__file__).parent / "airbnb.duckdb"
st.set_page_config(
    page_title="Airbnb Analytics Platform",
    page_icon="🏠",
    layout="wide",
)

@st.cache_resource
def get_conn():
    return duckdb.connect(DB_PATH, read_only=True)

@st.cache_data(ttl=300)
def query(sql: str) -> pd.DataFrame:
    return get_conn().execute(sql).df()

# ── Sidebar filters ────────────────────────────────────────────────────────────
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/6/69/Airbnb_Logo_Bélo.svg", width=120)
st.sidebar.title("Filtres")

neighbourhoods_all = query("SELECT DISTINCT neighbourhood FROM main_gold.gold_neighbourhood_stats ORDER BY 1")["neighbourhood"].tolist()
selected_nh = st.sidebar.multiselect("Quartier(s)", neighbourhoods_all, default=neighbourhoods_all)

years_all = query("SELECT DISTINCT review_year FROM main_gold.gold_monthly_trends ORDER BY 1")["review_year"].astype(int).tolist()
selected_years = st.sidebar.multiselect("Année(s)", years_all, default=years_all)

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🏠 Airbnb Analytics Platform")
st.caption("Plateforme analytique Bronze → Silver → Gold · DuckDB + dbt + Streamlit")

# ── KPI row ───────────────────────────────────────────────────────────────────
kpis = query("""
    SELECT
        (SELECT COUNT(*) FROM main_silver.silver_listings)   AS listings,
        (SELECT COUNT(*) FROM main_silver.silver_hosts)      AS hosts,
        (SELECT COUNT(*) FROM main_silver.silver_reviews)    AS reviews,
        (SELECT ROUND(AVG(price_usd),2) FROM main_silver.silver_listings) AS avg_price,
        (SELECT ROUND(AVG(review_scores_rating),2) FROM main_silver.silver_listings) AS avg_rating,
        (SELECT COUNT(*) FROM main_silver.silver_hosts WHERE is_superhost) AS superhosts
""").iloc[0]

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Logements", f"{int(kpis.listings):,}")
c2.metric("Hôtes", f"{int(kpis.hosts):,}")
c3.metric("Avis", f"{int(kpis.reviews):,}")
c4.metric("Prix moyen / nuit", f"{kpis.avg_price} $")
c5.metric("Note moyenne", f"{kpis.avg_rating} ⭐")
c6.metric("Superhosts", f"{int(kpis.superhosts):,}")

st.divider()

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🏘️ Logements", "👤 Hôtes", "⭐ Avis", "🌕 Pleine Lune"])

# ══ TAB 1: Logements ══════════════════════════════════════════════════════════
with tab1:
    st.subheader("Analyse des logements par quartier")

    nh_filter = "'" + "','".join(selected_nh) + "'" if selected_nh else "''"
    df_nh = query(f"""
        SELECT * FROM main_gold.gold_neighbourhood_stats
        WHERE neighbourhood IN ({nh_filter})
        ORDER BY avg_rating DESC
    """)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(df_nh, x="neighbourhood", y="avg_price",
                     color="avg_rating", color_continuous_scale="RdYlGn",
                     title="Prix moyen par quartier",
                     labels={"avg_price": "Prix moyen ($/nuit)", "neighbourhood": "Quartier", "avg_rating": "Note moy."})
        fig.update_layout(coloraxis_colorbar_title="Note")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.scatter(df_nh, x="total_listings", y="avg_rating",
                          size="total_reviews", color="neighbourhood",
                          title="Logements vs Note moyenne (taille = nb avis)",
                          labels={"total_listings": "Nb logements", "avg_rating": "Note moy."})
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        df_rt = query("""
            SELECT room_type, COUNT(*) AS count, AVG(price_usd) AS avg_price
            FROM main_silver.silver_listings GROUP BY 1 ORDER BY 2 DESC
        """)
        fig3 = px.pie(df_rt, values="count", names="room_type",
                      title="Répartition par type de logement")
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        df_cat = query("""
            SELECT price_category, COUNT(*) AS count
            FROM main_silver.silver_listings GROUP BY 1
            ORDER BY CASE price_category WHEN 'Budget' THEN 1 WHEN 'Mid-range' THEN 2 WHEN 'Premium' THEN 3 ELSE 4 END
        """)
        fig4 = px.bar(df_cat, x="price_category", y="count",
                      title="Distribution par catégorie de prix",
                      color="price_category",
                      color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig4, use_container_width=True)

# ══ TAB 2: Hôtes ══════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Performance des hôtes")

    df_hosts = query("""
        SELECT * FROM main_gold.gold_host_performance ORDER BY total_reviews DESC LIMIT 50
    """)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.scatter(df_hosts, x="years_as_host", y="avg_rating",
                         size="total_reviews", color="is_superhost",
                         hover_data=["host_name","neighbourhood"],
                         title="Ancienneté vs Note (taille = avis, couleur = superhost)",
                         labels={"years_as_host": "Années en tant qu'hôte", "avg_rating": "Note moy."})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        df_sh = query("""
            SELECT is_superhost,
                   ROUND(AVG(avg_rating),2) AS avg_rating,
                   ROUND(AVG(avg_price),2) AS avg_price,
                   SUM(total_reviews) AS total_reviews
            FROM main_gold.gold_host_performance GROUP BY 1
        """)
        df_sh["label"] = df_sh["is_superhost"].map({True: "Superhost ✅", False: "Standard"})
        fig2 = go.Figure(data=[
            go.Bar(name="Note moy.", x=df_sh["label"], y=df_sh["avg_rating"], marker_color=["#FF5A5F","#767676"]),
        ])
        fig2.update_layout(title="Note moyenne : Superhosts vs Standard", yaxis_range=[0,5])
        st.plotly_chart(fig2, use_container_width=True)

    st.dataframe(
        df_hosts[["host_name","neighbourhood","is_superhost","total_listings","avg_rating","avg_price","total_reviews"]]
        .rename(columns={"host_name":"Nom","neighbourhood":"Quartier","is_superhost":"Superhost",
                         "total_listings":"Logements","avg_rating":"Note","avg_price":"Prix moy.","total_reviews":"Avis"}),
        use_container_width=True, hide_index=True
    )

# ══ TAB 3: Avis ═══════════════════════════════════════════════════════════════
with tab3:
    st.subheader("Analyse des avis clients")

    yr_filter = ",".join(str(y) for y in selected_years) if selected_years else "0"
    df_trends = query(f"""
        SELECT * FROM main_gold.gold_monthly_trends
        WHERE review_year IN ({yr_filter})
        ORDER BY review_year, review_month
    """)
    df_trends["period"] = df_trends["review_year"].astype(str) + "-" + df_trends["review_month"].astype(str).str.zfill(2)

    fig = px.line(df_trends, x="period", y="total_reviews",
                  title="Évolution mensuelle des avis",
                  labels={"period":"Période","total_reviews":"Nb avis"})
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        df_sent = query("""
            SELECT sentiment, COUNT(*) AS count FROM main_silver.silver_reviews GROUP BY 1
        """)
        colors = {"positive":"#00A699","neutral":"#767676","negative":"#FF5A5F"}
        fig2 = px.pie(df_sent, values="count", names="sentiment",
                      color="sentiment", color_discrete_map=colors,
                      title="Répartition globale des sentiments")
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        df_sent_yr = query(f"""
            SELECT review_year, sentiment, COUNT(*) AS count
            FROM main_silver.silver_reviews WHERE review_year IN ({yr_filter})
            GROUP BY 1,2 ORDER BY 1
        """)
        fig3 = px.bar(df_sent_yr, x="review_year", y="count", color="sentiment",
                      barmode="group", title="Sentiments par année",
                      color_discrete_map={"positive":"#00A699","neutral":"#767676","negative":"#FF5A5F"})
        st.plotly_chart(fig3, use_container_width=True)

# ══ TAB 4: Pleine Lune ════════════════════════════════════════════════════════
with tab4:
    st.subheader("🌕 Impact des nuits de pleine lune sur les avis")
    st.info("Un avis est considéré 'pleine lune' s'il est posté dans les ±1 jour autour d'une pleine lune.")

    yr_filter = ",".join(str(y) for y in selected_years) if selected_years else "0"
    df_fm = query(f"""
        SELECT * FROM main_gold.gold_full_moon_impact
        WHERE review_year IN ({yr_filter})
    """)

    df_fm["Période"] = df_fm["is_full_moon_review"].map({True: "🌕 Pleine lune", False: "🌑 Hors pleine lune"})

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(df_fm, x="Période", y="pct_of_period", color="sentiment",
                     barmode="group", facet_col="review_year",
                     color_discrete_map={"positive":"#00A699","neutral":"#767676","negative":"#FF5A5F"},
                     title="Distribution des sentiments : pleine lune vs reste du temps",
                     labels={"pct_of_period": "% d'avis", "sentiment": "Sentiment"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        df_fm_agg = df_fm.groupby(["Période","sentiment"])["review_count"].sum().reset_index()
        fig2 = px.pie(df_fm_agg, values="review_count", names="sentiment",
                      facet_col="Période", color="sentiment",
                      color_discrete_map={"positive":"#00A699","neutral":"#767676","negative":"#FF5A5F"},
                      title="Répartition globale (toutes années)")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Tableau détaillé")
    st.dataframe(
        df_fm.rename(columns={"is_full_moon_review":"Pleine lune","sentiment":"Sentiment",
                               "review_year":"Année","review_count":"Nb avis","pct_of_period":"% période"}),
        use_container_width=True, hide_index=True
    )

# ── Footer ─────────────────────────────────────────────────────────────────────
st.divider()
st.caption("Architecture : Bronze (CSV brut) → Silver (nettoyage + typage) → Gold (KPIs) · Moteur : DuckDB · Transformations : dbt")
