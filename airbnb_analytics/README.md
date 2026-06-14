# 🏠 Airbnb Analytics Platform

Plateforme analytique complète pour analyser les données Airbnb (logements, hôtes, avis, impact pleine lune).

## Stack technique
| Composant | Rôle |
|-----------|------|
| **DuckDB** | Moteur analytique embarqué |
| **dbt** | Transformations et orchestration (Bronze → Silver → Gold) |
| **Streamlit** | Dashboard interactif |
| **GitHub** | Versioning et collaboration |

## Architecture des données

```
CSV Sources
    │
    ▼
[BRONZE]  – Vues brutes sur les CSV (aucune transformation)
    │
    ▼
[SILVER]  – Tables nettoyées, typées, enrichies (full moon flag)
    │
    ▼
[GOLD]    – Agrégats métier (KPIs hôtes, quartiers, tendances, pleine lune)
    │
    ▼
Streamlit Dashboard
```

## Installation

```bash
# Cloner le dépôt
git clone <repo-url>
cd airbnb_analytics

# Installer les dépendances
pip install duckdb dbt-duckdb streamlit plotly pandas

# Lancer le pipeline dbt
cd dbt_project
dbt seed --profiles-dir .       # Charge les dates de pleine lune
dbt run --profiles-dir .        # Crée toutes les couches
dbt test --profiles-dir .       # Vérifie la qualité des données

# Lancer le dashboard
cd ..
streamlit run streamlit_app.py
```

## Modèles dbt

### Bronze (vues)
- `bronze_hosts` – Ingestion brute hosts.csv
- `bronze_listings` – Ingestion brute listings.csv
- `bronze_reviews` – Ingestion brute reviews.csv

### Silver (tables)
- `silver_hosts` – Hôtes nettoyés (typage, calcul ancienneté)
- `silver_listings` – Logements avec catégories prix / disponibilité
- `silver_reviews` – Avis enrichis avec flag pleine lune (±1 jour)

### Gold (tables)
- `gold_host_performance` – KPIs par hôte
- `gold_neighbourhood_stats` – Statistiques de marché par quartier
- `gold_full_moon_impact` – Impact pleine lune sur les sentiments
- `gold_monthly_trends` – Tendances mensuelles des avis

## Tests qualité (dbt)
- Unicité des clés primaires (host_id, listing_id, review_id, neighbourhood)
- Non-nullité des champs critiques
- Valeurs acceptées (room_type, sentiment)
- Prix non négatifs (test générique SQL)

## Dashboard Streamlit

4 onglets interactifs :
1. **Logements** – Prix par quartier, types de logements, catégories tarifaires
2. **Hôtes** – Performance, comparaison Superhost vs Standard
3. **Avis** – Tendances mensuelles, répartition des sentiments
4. **Pleine Lune** – Impact des nuits de pleine lune sur la tonalité des avis

## Répartition des tâches

| Tâche | Membre |
|-------|--------|
| Architecture & Bronze |etien nissi|
| Silver & Tests qualité | etien  nissi |
| Gold & KPIs | don  cédric |
| Dashboard Streamlit | don cédric |
| README & Documentation | Les deux |
