"API REST avec FastAPI"
Le fichier main.py est le point d’entrée principal de l’application : toutes les routes y sont incluses.
Le dossier models contient la définition des tables de la base de données : users, documents et transactions.
Les différentes routes sont organisées dans le dossier routers :
- authentification et inscription
- documents
- transactions
Enfin, les schemas (classes Pydantic) utilisés pour la validation des données sont également définis dans les fichiers correspondants du dossier routers
