# Rapport d'Évaluation — Medical RAG Agentic System

**Auteur :** Sekou Sow — **Date :** Juin 2026 — **Courriel :** Master 1 Agentic AI, ENSET Mohammedia

## 1. Démarche suivie

**Objectif** — Concevoir un système de Question-Réponse médical fondé sur une architecture RAG (*Retrieval-Augmented Generation*) couplée à un graphe d'agents (*Agentic Workflow*). Le système doit comprendre des questions médicales, retrouver les connaissances pertinentes dans une base vectorielle, analyser les symptômes, suggérer des diagnostics et produire des réponses contextualisées.

**Méthodologie** — Le développement a suivi six étapes : (1) conception d'une base de connaissances médicales relationnelle (SQLAlchemy + SQLite) avec maladies, symptômes, traitements et médicaments ; (2) génération d'embeddings sémantiques via `sentence-transformers/all-MiniLM-L6-v2` et stockage dans ChromaDB ; (3) développement de six outils médicaux (recherche de maladies, analyse de symptômes, vérification de médicaments, etc.) ; (4) construction d'un pipeline agentique LangGraph en cinq nœuds ; (5) intégration LLM via `langchain-groq` (ChatGroq, modèle `llama-3.3-70b-versatile`) ; (6) évaluation quantitative sur 20 requêtes.

**Architecture** — Le système suit un flux linéaire implémenté avec `StateGraph` : **Retrieve** (recherche vectorielle, top-5 documents) → **Reason** (analyse LLM de la requête et du contexte) → **Select Tools** (sélection rule-based d'outils selon les mots-clés) → **Generate** (génération de la réponse enrichie par le contexte médical) → **Validate** (contrôle qualité et score de confiance).

## 2. Fonctionnement du système

**Pipeline** — L'utilisateur soumet une question médicale. Celle-ci est transformée en embedding et comparée par similarité cosinus aux documents de la base vectorielle (maladies, médicaments, traitements). Le LLM reçoit la question et le contexte extrait, produit une analyse structurée, puis un module rule-based sélectionne les outils pertinents. Le LLM génère enfin une réponse complète qui est validée sur sa longueur et l'absence d'erreurs.

**Base de connaissances** — La base SQLite contient 3 maladies (Common Cold, Pneumonia, Type 2 Diabetes), 6 symptômes, 3 traitements, 3 médicaments et 1 complication, reliés par des associations many-to-many.

**Intégration LLM** — Le système utilise `ChatGroq` (`langchain-groq`) avec le modèle `llama-3.3-70b-versatile`. Un `DummyLLM` de repli est disponible hors ligne. Configuration via `.env` : `GROQ_API_KEY`, `GROQ_MODEL`, `TEMPERATURE=0.7`, `MAX_TOKENS=1024`.

## 3. Résultats de l'évaluation

**Protocole** — 20 requêtes réparties en 10 simples (questions factuelles : "What is diabetes?", "Define fever") et 10 complexes (analyses multi-étapes : "I have fever, cough and chest pain for 3 days..."). Chaque réponse est notée sur la clarté, la complétude et la pertinence (0,0–1,0). Le temps de traitement et le nombre de sources sont également mesurés.

**Résultats chiffrés :**

| Métrique | Simples | Complexes | Combiné |
|----------|:-------:|:---------:|:-------:|
| Temps moyen (ms) | 1 763 | 4 045 | 2 904 |
| Confiance moyenne | 1,00 | 1,00 | 1,00 |
| Pertinence moyenne | 0,90 | 0,84 | 0,87 |
| Temps total (s) | 17,6 | 40,4 | 58,1 |

**Analyse** — Les requêtes simples sont traitées rapidement (1,76 s) grâce à une recherche vectorielle efficace. Les requêtes complexes nécessitent 4,04 s en moyenne mais produisent des réponses détaillées et structurées. La clarté baisse légèrement pour les réponses multi-parties (0,7 pour 5 requêtes complexes), mais la complétude reste à 0,9. Chaque réponse exploite systématiquement 5 sources documentaires et inclut une recommandation de consulter un professionnel de santé. Le score de confiance atteint 1,00 pour toutes les requêtes.

## 4. Limites

**Fonctionnelles** — (1) Base de connaissances restreinte : 3 maladies et 3 médicaments sont insuffisants pour un usage clinique. (2) Sélection d'outils rule-based sans adaptation dynamique, limitée pour les requêtes ambiguës. (3) Absence de mémoire conversationnelle : chaque question est traitée indépendamment. (4) Les outils ne sont pas réellement exécutés — la sélection reste déclarative. (5) Validation superficielle limitée à la longueur et à l'absence du mot "error".

**Techniques** — (1) ChromaDB PersistentClient et SQLite ne passent pas à l'échelle. (2) Dépendance à l'API Groq (le DummyLLM de repli est insuffisant). (3) Système configuré pour l'anglais ; support partiel du français. (4) Latence de 4 secondes pour les requêtes complexes (2 appels LLM par requête).

## 5. Pistes d'amélioration

**Fonctionnelles** — (1) Enrichir la base via UMLS, ICD-11 et DrugBank. (2) Implémenter un `ToolExecutor` LangGraph pour exécuter réellement les outils. (3) Ajouter une mémoire conversationnelle avec `langgraph.checkpoint`. (4) Remplacer la sélection rule-based par un appel LLM dynamique. (5) Valider les réponses avec un modèle médical spécialisé (BioBERT).

**Techniques** — (1) Migrer vers une base vectorielle distribuée (Pinecone, Qdrant). (2) Mettre en place un cache sémantique. (3) Utiliser des embeddings multilingues (LaBSE) et des LLMs supportant le français. (4) Intégrer LangSmith pour le monitoring. (5) Fine-tuner le modèle sur un corpus de dialogues médicaux.

## 6. Conclusion

Ce projet démontre la faisabilité d'un système RAG médical agentique avec LangGraph. L'évaluation sur 20 requêtes montre une pertinence moyenne de 0,87 et un temps de réponse de 2,9 s, validant l'architecture. Les limites identifiées — couverture restreinte, sélection d'outils simplifiée, absence de mémoire — constituent des pistes d'amélioration claires pour une version de production. Le système constitue une base solide pour un assistant médical intelligent extensible.
