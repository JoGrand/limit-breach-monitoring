# 📊 Limit Breach Monitoring Dashboard

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red?style=for-the-badge&logo=streamlit)
![Pandas](https://img.shields.io/badge/Pandas-2.2-150458?style=for-the-badge&logo=pandas)
![NumPy](https://img.shields.io/badge/NumPy-1.26-013243?style=for-the-badge&logo=numpy)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8-11557c?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

### 🏦 Système de surveillance des limites de trading en temps réel
*Simulation d'un outil Risk Management — style Front Office*

[🚀 Demo Live](#) · [📖 Documentation](#installation) · [🐛 Bug Report](issues)

</div>

---

## 📸 Aperçu

<div align="center">

| KPIs Temps Réel | Graphique Positions | Table des Breaches |
|:---:|:---:|:---:|
| ![kpi](https://placehold.co/300x150/1e3a5f/white?text=📊+KPIs) | ![chart](https://placehold.co/300x150/1e3a5f/white?text=📈+Graphique) | ![table](https://placehold.co/300x150/1e3a5f/white?text=🚨+Breaches) |

![Graphique des positions](assets/screenshot_chart.png)

</div>

---

## 🎯 Contexte Métier

> Dans une salle des marchés, chaque trader est soumis à des **limites de risque** strictes :
> positions maximales, VaR journalière, drawdown... Ce dashboard simule le système de
> **surveillance en temps réel** qu'utilise une équipe Risk Management.

```
Trader → Prend des positions → Système calcule VaR → Alerte si limite dépassée
```

---

## ✨ Fonctionnalités

```
📊 Dashboard interactif
├── 🟢 KPIs temps réel        → Jours en breach, % utilisation limite, VaR max
├── 📈 Graphique évolution     → Position vs Limite sur 252 jours
├── 🔴 Détection automatique   → Warning 85%, Breach 100%, Critical 110%
├── 🔽 Filtres dynamiques      → Par trader, par desk, par type d'alerte
└── 📋 Table des événements    → Export possible, détail jour par jour
```

---

## 🏗️ Architecture

```
limit-breach-monitoring/
│
├── 📄 dashboard.py        ← Application Streamlit principale
├── 📄 requirements.txt    ← Dépendances Python
└── 📄 README.md           ← Documentation
```

---

## ⚙️ Installation

### Prérequis
- Python 3.9+
- pip

### Lancer en local

```bash
# 1. Cloner le repo
git clone https://github.com/TON_USERNAME/limit-breach-monitoring.git
cd limit-breach-monitoring

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer le dashboard
streamlit run dashboard.py
```

> 🌐 Le dashboard s'ouvre automatiquement sur `http://localhost:8501`

---

## 📊 Données simulées

| Trader | Desk | Limite Position | Limite VaR |
|--------|------|:-:|:-:|
| 👩 Alice Martin | Equity | 10 000 000 € | 150 000 € |
| 👨 Bob Dupont | FX | 8 000 000 € | 100 000 € |
| 👩 Claire Leroy | Rates | 15 000 000 € | 200 000 € |
| 👨 David Moreau | Commodity | 6 000 000 € | 80 000 € |

### Système d'alertes

| Niveau | Condition | Couleur |
|--------|-----------|:-------:|
| ✅ Normal | < 85% de la limite | 🟢 Vert |
| ⚠️ Warning | entre 85% et 100% | 🟡 Orange |
| 🚨 Breach | entre 100% et 110% | 🔴 Rouge |
| 💥 Critical | > 110% de la limite | ⚫ Noir |

---

## 🛠️ Stack Technique

| Technologie | Usage |
|-------------|-------|
| 🐍 Python | Langage principal |
| 🎈 Streamlit | Interface web interactive |
| 🐼 Pandas | Manipulation des données |
| 🔢 NumPy | Calculs numériques / simulation |
| 📉 Matplotlib | Visualisation graphique |

---

## 🚀 Déploiement

### Streamlit Community Cloud (gratuit)

1. Fork ce repo
2. Va sur [share.streamlit.io](https://share.streamlit.io)
3. Connecte ton GitHub
4. Sélectionne ce repo → `dashboard.py`
5. **Deploy** 🎉

---

## 💼 Compétences démontrées

```
✅ Python orienté Data
✅ Simulation de données financières réalistes
✅ Calcul de VaR (Value at Risk)
✅ Développement d'interfaces web avec Streamlit
✅ Visualisation de données financières
✅ Logique métier Risk Management
✅ Clean code & structure projet
```

---


<div align="center">

*⭐ Si ce projet vous a été utile, n'hésitez pas à laisser une étoile !*

</div>
