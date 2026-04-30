import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# ÉTAPE 1 : Création des données simulées
# ============================================================

np.random.seed(42)  # Pour avoir toujours les mêmes résultats

# Période simulée : 1 an de trading
n_jours = 252  # ~252 jours ouvrés dans une année
dates = pd.bdate_range(start="2024-01-01", periods=n_jours)  
# bdate_range = business dates (exclut weekends)

# --- Simulation des traders ---
traders = {
    "Alice Martin":  {"desk": "Equity",    "limite_position": 10_000_000, "limite_var": 150_000},
    "Bob Dupont":    {"desk": "FX",        "limite_position":  8_000_000, "limite_var": 100_000},
    "Claire Leroy":  {"desk": "Rates",     "limite_position": 15_000_000, "limite_var": 200_000},
    "David Moreau":  {"desk": "Commodity", "limite_position":  6_000_000, "limite_var":  80_000},
}

print("👥 Traders simulés :")
for nom, info in traders.items():
    print(f"   {nom} | {info['desk']} | Limite position : {info['limite_position']:,} €")


# ============================================================
# ÉTAPE 2 : Génération des positions jour par jour
# ============================================================

toutes_les_lignes = []

for trader, infos in traders.items():

    limite_pos = infos["limite_position"]
    limite_var = infos["limite_var"]

    # Simulation d'une position qui évolue chaque jour
    # (marche aléatoire = simulation réaliste d'un portefeuille)
    position = limite_pos * 0.7  # On commence à 70% de la limite
    positions_liste = []

    for i in range(n_jours):
        # Variation journalière aléatoire entre -15% et +15%
        variation = np.random.uniform(-0.15, 0.15)
        position = position * (1 + variation)
        
        # On borne entre -120% et +120% de la limite
        # (le - permet les positions SHORT)
        position = np.clip(position, -limite_pos * 1.2, limite_pos * 1.2)
        positions_liste.append(position)

    positions = np.array(positions_liste)

    # Simulation de la VaR (proportionnelle à la position + bruit)
    var_values = np.abs(positions) * 0.015 + np.random.normal(0, 5000, n_jours)
    var_values = np.abs(var_values)

    # Construction du DataFrame pour ce trader
    df_trader = pd.DataFrame({
        "date":      dates,
        "trader":    trader,
        "desk":      infos["desk"],
        "position":  positions,
        "var":       var_values,
        "limite_position": limite_pos,
        "limite_var":      limite_var,
    })

    toutes_les_lignes.append(df_trader)

# On regroupe tous les traders dans un seul DataFrame
df = pd.concat(toutes_les_lignes, ignore_index=True)

print(f"✅ Dataset créé : {len(df)} lignes")
print(df.head(8))

# ============================================================
# ÉTAPE 3 : Détection des Limit Breaches
# ============================================================

# --- Breach sur la position ---
df["breach_position"] = np.abs(df["position"]) > df["limite_position"]
# True si la valeur absolue de la position dépasse la limite

# --- Breach sur la VaR ---
df["breach_var"] = df["var"] > df["limite_var"]
# True si la VaR dépasse la limite

# --- Utilisation des limites (en %) ---
df["utilisation_position_pct"] = (np.abs(df["position"]) / df["limite_position"]) * 100
df["utilisation_var_pct"]      = (df["var"] / df["limite_var"]) * 100

# --- Niveau d'alerte ---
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

print("\n📊 Distribution des alertes :")
print(df["alerte"].value_counts())

# ============================================================
# ÉTAPE 4 : Rapport de synthèse par trader
# ============================================================

print("\n" + "="*65)
print("       📋 RAPPORT MONITORING LIMITES DE TRADING")
print("="*65)

rapport_traders = df.groupby("trader").agg(
    desk             = ("desk", "first"),
    nb_jours         = ("date", "count"),
    nb_breach_pos    = ("breach_position", "sum"),
    nb_breach_var    = ("breach_var", "sum"),
    util_pos_moy     = ("utilisation_position_pct", "mean"),
    util_var_moy     = ("utilisation_var_pct", "mean"),
    util_pos_max     = ("utilisation_position_pct", "max"),
).round(1)

for trader, row in rapport_traders.iterrows():
    total_breaches = int(row["nb_breach_pos"] + row["nb_breach_var"])
    emoji = "🔴" if total_breaches > 10 else "🟠" if total_breaches > 5 else "🟢"
    
    print(f"\n{emoji} {trader} ({row['desk']})")
    print(f"   Breach Position  : {int(row['nb_breach_pos'])} jours")
    print(f"   Breach VaR       : {int(row['nb_breach_var'])} jours")
    print(f"   Utilisation moy  : {row['util_pos_moy']:.1f}% de la limite")
    print(f"   Utilisation max  : {row['util_pos_max']:.1f}% de la limite")

print("\n" + "="*65)

# ============================================================
# ÉTAPE 5 : Graphiques
# ============================================================

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle("📊 Monitoring des Limites de Trading — 2024", 
             fontsize=16, fontweight="bold")

couleurs = {"Alice Martin": "royalblue", "Bob Dupont": "darkorange",
            "Claire Leroy": "green",     "David Moreau": "purple"}

for idx, (trader, infos) in enumerate(traders.items()):
    ax = axes[idx // 2][idx % 2]
    
    # Données du trader
    data = df[df["trader"] == trader].copy()
    
    # Courbe de position
    ax.plot(data["date"], 
            np.abs(data["position"]) / 1_000_000,  # En millions
            color=couleurs[trader], 
            linewidth=1.2, 
            label="Position (M€)")
    
    # Ligne de limite
    ax.axhline(y=infos["limite_position"] / 1_000_000,
               color="red", linestyle="--", linewidth=2,
               label=f"Limite ({infos['limite_position']/1e6:.0f}M€)")
    
    # Zone de warning (85% de la limite)
    ax.axhline(y=infos["limite_position"] * 0.85 / 1_000_000,
               color="orange", linestyle=":", linewidth=1.5,
               label="Warning (85%)")
    
    # Points de breach en rouge
    breaches = data[data["breach_position"]]
    ax.scatter(breaches["date"], 
               np.abs(breaches["position"]) / 1_000_000,
               color="red", zorder=5, s=20, label=f"Breach ({len(breaches)}j)")
    
    # Mise en forme
    ax.set_title(f"{trader} — {infos['desk']}", fontweight="bold")
    ax.set_ylabel("Position (M€)")
    ax.legend(fontsize=8)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.tick_params(axis='x', rotation=30)
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("limit_breaches.png", dpi=150, bbox_inches="tight")
plt.show()
print("✅ Graphique sauvegardé : limit_breaches.png")
