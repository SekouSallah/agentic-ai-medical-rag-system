# Guide d'Utilisation - Medical RAG Agentic System

## 🚀 Installation Rapide

### 1. Cloner le repository
```bash
cd TP6
```

### 2. Installation automatique
```bash
chmod +x install.sh
./install.sh
```

### 3. Configuration
```bash
# Éditer .env avec votre clé OpenAI
# OPENAI_API_KEY=sk-...
nano .env
```

### 4. Vérification du système
```bash
python verify_system.py
```

## 💻 Utilisation

### Mode Interactif

Lancer le système en mode interactif:
```bash
python main.py
```

Exemples de commandes:
```
>> What is pneumonia?
>> I have fever and cough, what could it be?
>> Tell me about diabetes
>> eval        (run evaluation)
>> quit        (exit)
```

### Mode Notebook

Exécuter le notebook Jupyter de démonstration:
```bash
jupyter notebook demo.ipynb
```

Ou dans IPython:
```python
from src.utils import initialize_system
from tests.evaluation import EvaluationFramework

agent = initialize_system()
result = agent.process_query("What is fever?")
print(result['response'])
```

## 📊 Évaluation

### Lancer l'évaluation complète

Dans le mode interactif:
```
>> eval
```

Cela va:
- Tester 10 requêtes simples
- Tester 10 requêtes complexes
- Générer un rapport JSON

### Résultats

Les résultats sont sauvegardés dans `data/evaluation_results.json`

```python
import json
with open('data/evaluation_results.json') as f:
    results = json.load(f)
    print(results['combined_statistics'])
```

## 🔧 Configuration Avancée

### Modifier le modèle LLM

Éditer `.env`:
```env
OPENAI_MODEL=gpt-4-turbo-preview  # ou gpt-3.5-turbo pour plus rapide
TEMPERATURE=0.7
MAX_TOKENS=2048
```

### Modifier le modèle d'embedding

```env
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2  # pour meilleure qualité
```

### Augmenter la base de données

```bash
python scripts/load_data.py
```

## 📁 Structure des Fichiers

```
TP6/
├── main.py                 # Point d'entrée principal
├── verify_system.py        # Script de vérification
├── demo.ipynb             # Notebook de démonstration
├── install.sh             # Script d'installation
│
├── src/
│   ├── core/              # LLM, embeddings, state
│   ├── db/                # Database models
│   ├── tools/             # Medical tools
│   ├── graph/             # LangGraph agent
│   └── utils/             # Utilitaires
│
├── tests/
│   ├── evaluation.py      # Framework d'évaluation
│   └── test_medical_tools.py  # Unit tests
│
├── scripts/
│   └── load_data.py       # Chargement données
│
├── data/                  # Database & vector store
│   ├── medical_knowledge.db
│   └── vector_store/
│
├── docs/
│   └── RAPPORT.md         # Rapport d'évaluation
│
├── .env                   # Configuration
├── pyproject.toml         # Dépendances
└── README.md              # Documentation
```

## 🎯 Cas d'Usage Courants

### 1. Rechercher une maladie

```
>> What is hypertension?
```

Résultat:
- Description de la maladie
- Symptômes associés
- Traitements recommandés
- Médicaments courants

### 2. Analyser des symptômes

```
>> I have fever, cough, and chest pain
```

Résultat:
- Maladies possibles triées par probabilité
- Symptômes correspondants
- Recommandations médicales

### 3. Vérifier la sécurité d'un médicament

```
>> Is Amoxicillin safe for someone with liver disease?
```

Résultat:
- Informations sur le médicament
- Contre-indications
- Interactions

### 4. Comparaison de maladies

```
>> What's the difference between flu and pneumonia?
```

Résultat:
- Symptômes distinctifs
- Différences de sévérité
- Traitement différencié

## 📈 Métriques de Performance

Consultez les résultats d'évaluation:

```python
from src.utils import initialize_system
from tests.evaluation import EvaluationFramework
import json

agent = initialize_system()
evaluator = EvaluationFramework(agent)
results = evaluator.run_full_evaluation()

# Statistiques combinées
stats = results['combined_statistics']
print(f"Temps moyen: {stats['average_time_ms']:.1f}ms")
print(f"Confiance: {stats['average_confidence']:.2f}")
print(f"Pertinence: {stats['average_relevance_score']:.2f}")
```

## 🐛 Dépannage

### L'API OpenAI n'est pas reconnue

```bash
# Vérifier .env
cat .env | grep OPENAI_API_KEY

# Recharger l'environnement
source .venv/bin/activate
python main.py
```

### La base de données est corrompue

```bash
# Réinitialiser
rm -rf data/medical_knowledge.db data/vector_store/
python verify_system.py
```

### Performances lentes

```bash
# Vérifier la connectivité OpenAI
python -c "from src.core.config import llm_config; print(llm_config.llm_config.model_name)"

# Réduire la température pour réponses plus rapides
# Éditer .env: TEMPERATURE=0.3
```

### Vectorisation échoue

```bash
# Vérifier SentenceTransformer
pip install --upgrade sentence-transformers

# Télécharger modèle manuellement
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

## 📚 Ressources Supplémentaires

- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **OpenAI API**: https://platform.openai.com/docs
- **Medical Terminology**: https://en.wikipedia.org/wiki/Medical_terminology

## 💬 Support

Pour questions ou problèmes:
1. Vérifier les logs: `tail -f logs/*.log`
2. Lancer `verify_system.py`
3. Consulter le README.md

## 📝 Notes Importantes

- ⚠ **Avertissement Médical**: Ce système est pour démonstration éducative uniquement
- 🔒 **Sécurité**: Ne pas partager votre API key
- 📊 **Données**: Base de données de démo limitée
- ⚡ **Performance**: Premiers appels plus lents (téléchargement modèles)

---

**Version**: 0.1.0  
**Dernière mise à jour**: Juin 2026  
**Auteur**: Sekou Sallah
