<<<<<<< HEAD
# Clinic App

Rapport d'etat d'avancement du projet "Systeme multi-agents medical avec LangGraph".

## 1. Objet du projet

Ce projet a pour objectif de realiser une application academique de simulation d'un workflow medical multi-agents base sur `LangGraph`.

Le systeme permet de :

- saisir un cas patient initial
- poser 5 questions successives au patient
- produire une synthese clinique preliminaire
- generer une recommandation intermediaire prudente
- integrer une validation humaine via un medecin traitant
- produire un rapport final structure
- exposer le workflow via une API `FastAPI`
- fournir une interface utilisateur `Streamlit`
- visualiser et tester le graphe dans `LangGraph Studio`

Important :

- ce projet est un exercice academique
- ce systeme ne remplace pas une consultation medicale
- il ne fournit pas de diagnostic definitif

## 2. Technologies utilisees

- `Python`
- `LangGraph`
- `langchain-core`
- `FastAPI`
- `Streamlit`
- `MCP`
- `pytest`

## 3. Structure du projet

```text
clinic-app/
├── backend/
│   └── app/
│       ├── api.py
│       ├── graph.py
│       ├── schemas.py
│       ├── state.py
│       └── tools/
│           ├── care_tool.py
│           ├── mcp_client.py
│           └── patient_tool.py
├── frontend/
│   └── streamlit_app.py
├── mcp_server/
│   └── server.py
├── tests/
│   ├── test_api_workflow.py
│   └── test_smoke.py
├── docs/
│   └── RESUME_CAHIER_DES_CHARGES.md
├── langgraph.json
├── requirements.txt
└── VERIFICATION_CAHIER_DES_CHARGES.md
```

## 4. Architecture fonctionnelle

Le workflow implemente suit la logique suivante :

```text
START
  -> Supervisor
  -> Diagnostic Agent
      -> Tool ask_patient_question (boucle de 5 questions)
      -> Synthese clinique preliminaire
      -> Recommandation intermediaire via MCP
  -> Supervisor
  -> Physician Review (Human-in-the-Loop)
  -> Supervisor
  -> Report Agent
  -> END
```

### Agents implementes

- `Supervisor`
  Role : orchestrer le workflow et choisir l'etape suivante.

- `Diagnostic Agent`
  Role : poser 5 questions, collecter les reponses, construire une synthese clinique preliminaire.

- `Physician Review`
  Role : introduire une validation humaine et une conduite a tenir.

- `Report Agent`
  Role : generer le rapport final structure.

## 5. Etat d'avancement

### Fonctionnalites deja implementees

- workflow LangGraph complet
- etat partage entre les etapes
- 5 questions patient gerees via un tool
- interruption patient
- interruption medecin
- synthese clinique preliminaire
- recommandation intermediaire prudente
- integration MCP avec serveur dedie
- API `FastAPI`
- frontend `Streamlit`
- configuration `LangGraph Studio`
- tests automatiques

### Endpoints disponibles

- `POST /sessions/start`
- `POST /consultation/start`
- `POST /consultation/resume`
- `GET /consultation/{thread_id}`
- `GET /consultation/{thread_id}/report`

### Ecrans frontend couverts

- `Ecran 1` : saisie du cas initial
- `Ecran 2` : questions / reponses patient
- `Ecran 3` : revue medecin
- `Ecran 4` : rapport final

## 6. Validation deja realisee

### Validation backend et API

Les tests automatiques couvrent :

- le demarrage d'une session
- le demarrage d'une consultation
- la boucle des 5 questions
- le passage a la revue medecin
- la generation du rapport final
- la presence de l'avertissement obligatoire
- un cas benin et un cas avec vigilance plus elevee

Commande de test :

```powershell
.venv\Scripts\python -m pytest
```

### Validation LangGraph Studio

Le graphe `medical_consultation` est chargeable dans `LangGraph Studio` via :

```powershell
.venv\Scripts\langgraph dev
```

La visualisation Studio permet de verifier :

- les noeuds du graphe
- les transitions
- l'interruption patient
- l'interruption medecin
- les etapes intermediaires du workflow

### Validation frontend

Le workflow complet a ete verifie manuellement dans le frontend :

- creation de session
- demarrage de consultation
- reponses aux 5 questions
- validation medecin
- affichage du rapport final
- statut final `completed`

## 7. Lancer le projet

### Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Lancer le serveur MCP

```powershell
python mcp_server/server.py
```

### Lancer l'API

```powershell
uvicorn backend.app.api:app --reload
```

API disponible sur :

```text
http://127.0.0.1:8000
```

### Lancer le frontend

```powershell
streamlit run frontend/streamlit_app.py
```

### Lancer LangGraph Studio

```powershell
.venv\Scripts\langgraph dev
```

## 8. Fichiers de suivi

Deux fichiers documentent deja l'analyse du projet :

- [VERIFICATION_CAHIER_DES_CHARGES.md](VERIFICATION_CAHIER_DES_CHARGES.md)
- [docs/RESUME_CAHIER_DES_CHARGES.md](docs/RESUME_CAHIER_DES_CHARGES.md)

Le premier sert de checklist de verification.

Le second explique le lien entre le cahier des charges et le code, exigence par exigence.

## 9. Limites actuelles

Le projet est fonctionnel sur le coeur du cahier des charges, mais certaines limites restent presentes :

- la logique est majoritairement deterministe
- aucun vrai fournisseur LLM n'est encore branche
- l'outil MCP dispose d'un fallback local si l'appel echoue
- la persistance est locale et en memoire pour l'API

## 10. Evolutions possibles

Pistes d'amelioration futures :

- ajout d'une integration `OpenAI` ou `Azure OpenAI`
- generation LLM de la synthese clinique
- generation LLM du rapport final
- persistance base de donnees
- export PDF du rapport
- historique des consultations
- conteneurisation `Docker`

## 11. Conclusion

Le projet est a un stade d'avancement solide et couvre le noyau fonctionnel demande :

- workflow multi-agents
- API FastAPI
- frontend Streamlit
- outil MCP
- Human-in-the-Loop
- test dans LangGraph Studio

En l'etat, le projet constitue une base complete, executable et demonstrable pour la remise de l'etat d'avancement.
=======
# hospital-app
>>>>>>> 944d8fff2507791d13f293b37a94e0e3961e3ca0
