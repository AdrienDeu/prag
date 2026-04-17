# Agent PME — Projet de fin de TP

Agent LangChain pour une PME (clients, produits, finance, calculs, recherche web,
portefeuille boursier, Streamlit, API REST).

## 1. Installation

```bash
cd prag
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 2. Configuration

Copier le fichier d'exemple et ajouter la cle OpenAI :

```bash
cp .env.example .env
```

Editer `.env` :

```
OPENAI_API_KEY=sk-...         # obligatoire
TAVILY_API_KEY=tvly-...       # optionnel (A3 recherche web)
DATABASE_URL=postgresql+psycopg://localhost/pme_portefeuille   # optionnel (D1)
```

## 3. Initialiser la base SQLite (obligatoire)

```bash
python init_db.py
```

## 4. Lancer le projet

Au choix :

### CLI (menu de 8 scenarios)

```bash
python main.py
```

### Interface Streamlit

```bash
streamlit run app.py
```
Ouvrir http://localhost:8501

### API REST FastAPI

Creer la base PostgreSQL (necessaire pour l'historique) :

```bash
createdb pme_portefeuille
psql pme_portefeuille -f init_postgres.sql
```

Puis :

```bash
uvicorn api:app --reload
```

Exemple :

```bash
curl -X POST http://127.0.0.1:8000/api/agent/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Quel est le solde de Sophie Bernard ?"}'
```

Docs interactives : http://127.0.0.1:8000/docs

## Tester un outil isolement

```bash
python tools/database.py
python tools/finance.py
python tools/portefeuille.py
```
