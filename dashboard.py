# dashboard.py
# Pour lancer : streamlit run dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="Limit Breach Monitor", page_icon="📊", layout="wide")

st.title("📊 Monitoring des Limites de Trading")
st.markdown("*Simulation d'un système de surveillance des limites — Risk Systems*")
st.divider()

# Test 1 : est-ce que le code arrive jusqu'ici ?
st.write("✅ Étape 1 : imports OK")

# ============================================================
# GÉNÉRATION DES DONNÉES
# ============================================================
try:
    np.random.seed(42)
    n_jours = 252
    dates = pd.bdate_range(start="2024-01-01", periods=n_jours)
    st.write("✅ Étape 2 : dates générées")

    traders = {
        "Alice Martin":  {"desk": "Equity",    "limite_position": 10_000_000, "limite_var": 150_000},
        "Bob Dupont":    {"desk": "FX",        "limite_position":  8_000_000, "limite_var": 100_000},
        "Claire Leroy":  {"desk": "Rates",     "limite_position": 15_000_000, "limite_var": 200_000},
        "David Moreau":  {"desk": "Commodity", "limite_position":  6_000_000, "limite_var":  80_000},
    }
    st.write("✅ Étape 3 : traders définis")

    toutes_les_lignes = []

    for trader, infos in traders.items():
        limite_pos = infos["limite_position"]
        limite_var = infos["limite_var"]

        position = limite_pos * 0.7
        positions_liste = []

        for i in range(n_jours):
            variation = np.random.uniform(-0.15, 0.15)
            position = position * (1 + variation)
            position = np.clip(position, -limite_pos * 1.2, limite_pos * 1.2)
            positions_liste.append(position)

        positions  = np.array(positions_liste)
        var_values = np.abs(positions) * 0.015 + np.random.normal(0, 5000, n_jours)
        var_values = np.abs(var_values)

        df_trader = pd.DataFrame({
            "date":            dates,
            "trader":          trader,
            "desk":            infos["desk"],
            "position":        positions,
            "var":             var_values,
            "limite_position": limite_pos,
            "limite_var":      limite_var,
        })
        toutes_les_lignes.append(df_trader)

    st.write("✅ Étape 4 : boucle traders OK")

    df = pd.concat(toutes_les_lignes, ignore_index=True)
    st.write(f"✅ Étape 5 : DataFrame créé — {len(df)} lignes")

    # Détection des breaches
    df["breach_position"] = np.abs(df["position"]) > df["limite_position"]
    df["breach_var"]      = df["var"] > df["limite_var"]
    df["utilisation_position_pct"] = (np.abs(df["position"]) / df["limite_position"]) * 100
    df["utilisation_var_pct"]      = (df["var"] / df["limite_var"]) * 100

    def niveau_alerte(row):
        max_util = max(row["utilisation_position_pct"], row["utilisation_var_pct"])
        if max_util > 100:
            return "🔴 BREACH"
        elif max_util > 85:
            return "🟠 WARNING"
        elif max_util > 70:
            return "🟡 WATCH"
        else:
            return "🟢 OK"

    df["alerte"] = df.apply(niveau_alerte, axis=1)
    st.write("✅ Étape 6 : alertes calculées")

    # Aperçu des données
    st.write("📋 Aperçu des données :")
    st.dataframe(df.head(10))

except Exception as e:
    st.error(f"❌ Erreur détectée : {e}")
    st.stop()

# ============================================================
# SIDEBAR
# ============================================================
st.sidebar.header("🎛️ Filtres")

trader_selec = st.sidebar.selectbox(
    "Sélectionner un trader",
    options=df["trader"].unique()
)

alerte_filtre = st.sidebar.multiselect(
    "Niveau d'alerte",
    options=["🔴 BREACH", "🟠 WARNING", "🟡 WATCH", "🟢 OK"],
    default=["🔴 BREACH", "🟠 WARNING"]
)

st.write(f"✅ Étape 7 : sidebar OK — trader sélectionné : {trader_selec}")

# ============================================================
# KPIs
# ============================================================
data_trader = df[df["trader"] == trader_selec]

nb_breaches = int(data_trader["breach_position"].sum() + data_trader["breach_var"].sum())
util_moy    = data_trader["utilisation_position_pct"].mean()
util_max    = data_trader["utilisation_position_pct"].max()
desk        = data_trader["desk"].iloc[0]

col1, col2, col3, col4 = st.columns(4)
col1.metric("🚨 Total Breaches",      f"{nb_breaches} jours")
col2.metric("📊 Utilisation moyenne", f"{util_moy:.1f}%")
col3.metric("📈 Utilisation max",     f"{util_max:.1f}%")
col4.metric("🏦 Desk",               desk)

st.write("✅ Étape 8 : KPIs OK")

st.divider()

# ============================================================
# GRAPHIQUE
# ============================================================
st.subheader(f"📈 Évolution de la position — {trader_selec}")

fig, ax = plt.subplots(figsize=(12, 4))
infos = traders[trader_selec]

ax.plot(data_trader["date"],
        np.abs(data_trader["position"]) / 1e6,
        color="royalblue", linewidth=1.2, label="Position")

ax.axhline(y=infos["limite_position"] / 1e6,
           color="red", linestyle="--", linewidth=2, label="Limite")

ax.axhline(y=infos["limite_position"] * 0.85 / 1e6,
           color="orange", linestyle=":", linewidth=1.5, label="Warning 85%")

breaches = data_trader[data_trader["breach_position"]]
ax.scatter(breaches["date"],
           np.abs(breaches["position"]) / 1e6,
           color="red", zorder=5, s=30, label=f"Breach ({len(breaches)}j)")

ax.legend()
ax.set_ylabel("Position (M€)")
ax.grid(True, alpha=0.3)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
ax.tick_params(axis='x', rotation=30)

st.pyplot(fig)
st.write("✅ Étape 9 : graphique OK")

st.divider()

# ============================================================
# TABLE
# ============================================================
st.subheader("🚨 Détail des événements")

if alerte_filtre:
    breach_table = df[
        (df["trader"] == trader_selec) &
        (df["alerte"].isin(alerte_filtre))
    ][["date", "trader", "desk", "position",
       "utilisation_position_pct", "utilisation_var_pct", "alerte"]].copy()

    breach_table["position"] = breach_table["position"].apply(lambda x: f"{x/1e6:.2f} M€")
    breach_table["utilisation_position_pct"] = breach_table["utilisation_position_pct"].apply(lambda x: f"{x:.1f}%")
    breach_table["utilisation_var_pct"] = breach_table["utilisation_var_pct"].apply(lambda x: f"{x:.1f}%")
    breach_table.columns = ["Date", "Trader", "Desk", "Position", "Util. Position", "Util. VaR", "Alerte"]

    st.dataframe(breach_table, use_container_width=True)
    st.caption(f"📋 {len(breach_table)} événements trouvés")

else:
    st.info("👆 Sélectionne au moins un niveau d'alerte dans le filtre")

st.write("✅ Étape 10 : tableau OK — Dashboard complet !")