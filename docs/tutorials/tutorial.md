# Tutoriel : consulter la météo avec meteocli

## 1. Installer
```bash
git clone https://github.com/Willibus/meteocli.git
cd meteocli
poetry install
```

## 2. Première requête
```bash
poetry run meteocli Lyon
```
La commande affiche la ville trouvée, la météo actuelle puis 3 jours de prévisions.

## 3. Choisir la durée
```bash
poetry run meteocli Brest --days 7
```
`--days` accepte une valeur de 1 à 7.

## 4. Comprendre un problème
```bash
poetry run meteocli Lyon -vv
```
Les logs montrent les URL appelées et les réponses reçues.
- `Ville introuvable` : vérifiez l'orthographe.
- `Erreur réseau` : vérifiez votre connexion.
