# BTC Prediction Platform

Chaîne de données complète autour du cours du Bitcoin : collecte des prix Binance à la minute, préparation avec PySpark, entraînement orchestré par Airflow et API FastAPI qui estime le prix dix minutes plus tard.

Projet d'apprentissage réalisé en binôme avec [Rachid Nait Said](https://github.com/RachidNaitSaid2002). Ce n'est pas un outil d'investissement.

## Vue d'ensemble

```mermaid
flowchart LR
  A[API Binance] --> B[Bronze<br/>Parquet]
  B --> C[Silver<br/>PySpark]
  C --> D[(PostgreSQL)]
  D --> E[Entraînement<br/>Random Forest]
  D --> G[API FastAPI]
  F[Modèle du notebook] --> G
```

| DAG Airflow, toutes les 15 minutes | Étapes |
|---|---|
| `ETL_TASKFLOW` | extraction, transformation, écriture dans PostgreSQL |
| `ml_pipeline` | attente de l'ETL, chargement, préparation, entraînement, évaluation |

Variables : `open`, `high`, `low`, `close`, `prev_close`, `return`, `MA_5` et `MA_10`. Cible : `close_t_plus_10`. Le découpage suit l'ordre du temps, et la normalisation est apprise sur la partie entraînement seulement.

## Résultats

Mesures du notebook, sur 198 minutes de test (790 minutes d'entraînement) :

| Modèle | RMSE | Erreur moyenne | R² |
|---|---|---|---|
| **Random Forest (utilisé par l'API)** | **68,46 $** | **55,82 $** | **0,49** |
| Gradient Boosted Trees | 75,47 $ | 61,07 $ | 0,38 |
| Régression linéaire | 79,17 $ | 64,63 $ | 0,32 |

La période couvre moins d'une journée. Ces scores n'ont pas été comparés à la règle la plus simple, « le prix ne bouge pas », qui est difficile à battre sur dix minutes. Ils ne prouvent donc pas que le modèle sait prévoir le cours.

## Démarrage

Prérequis : Docker et 4 Go de mémoire. Aucune clé Binance n'est nécessaire.

```bash
git clone https://github.com/manalfarouq/BTC_Prediction_Price.git
cd BTC_Prediction_Price
cp .env.example .env        # remplir les mots de passe et la clé JWT
docker compose up -d --build
```

Airflow répond sur `http://localhost:8080` et l'API sur `http://localhost:8000/docs`. Airflow s'ouvre avec l'utilisateur `admin` et `AIRFLOW_ADMIN_PASSWORD`. Tous les mots de passe viennent de `.env` ; Docker Compose refuse de démarrer s'il en manque un.

Les mots de passe PostgreSQL ne sont lus qu'à la création du volume. Pour les changer ensuite, utiliser `ALTER USER`, ou repartir d'une base vide avec `docker compose down -v` (efface les données). Un volume créé avant le 24 décembre 2026 contient aussi une ancienne version de la table `silver_data_test`, que le pipeline ne peut pas remplir : le recréer.

## API

| Route | Rôle |
|---|---|
| `POST /auth/register`, `POST /auth/login` | compte et jeton JWT |
| `POST /predict/` | prix estimé dix minutes plus tard, à partir des huit variables |
| `POST /Analys/` | prix de clôture moyen par heure |
| `GET /Analys/daily_volume` | volume échangé par jour |
| `GET /users/me` | compte connecté |

`/predict/`, `/Analys` et `/users/me` demandent l'en-tête `Authorization: Bearer <jeton>`.

## Limites

- Chaque passage de l'ETL ne lit que 15 minutes : pour les 10 dernières, le prix futur est inconnu et il est remplacé par une moyenne. Le réentraînement automatique apprend donc sur des cibles en partie artificielles.
- L'API utilise le modèle enregistré par le notebook, pas celui que le DAG réentraîne.
- Pas de tests automatisés.
