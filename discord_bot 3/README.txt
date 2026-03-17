# Ultimate Discord Bot

Bot Discord complet, sans emoji, facile a utiliser.
75+ commandes dans 5 modules.

─────────────────────────────────────────────────────
STRUCTURE DES FICHIERS
─────────────────────────────────────────────────────

discord_bot/
├── bot.py                  ← Fichier principal a lancer
├── requirements.txt
└── cogs/                   ← Dossier obligatoire
    ├── __init__.py
    ├── moderation.py
    ├── utility.py
    ├── economy.py
    ├── levels.py
    ├── admin.py
    └── help.py

─────────────────────────────────────────────────────
INSTALLATION
─────────────────────────────────────────────────────

1. Installer les dependances
   pip install -r requirements.txt

2. Ouvrir bot.py et remplir les 3 lignes en haut du fichier :

   TOKEN    = "VOTRE_TOKEN_ICI"    ← Votre token Discord
   PREFIX   = "!"                  ← Le prefixe voulu
   OWNER_ID = 123456789            ← Votre ID Discord

3. Activer les intents sur discord.com/developers
   - Ouvrez votre application > onglet Bot
   - Activez : SERVER MEMBERS INTENT
   - Activez : MESSAGE CONTENT INTENT

4. Lancer le bot depuis le dossier discord_bot/
   python bot.py

─────────────────────────────────────────────────────
MODULES
─────────────────────────────────────────────────────

Moderation     16 commandes   ban, kick, mute, warn, purge...
Utilitaires    16 commandes   ping, userinfo, poll, remind, calc...
Economie       13 commandes   daily, work, slots, rob, shop...
Niveaux         5 commandes   rank, levelboard + XP automatique
Administration 20 commandes   prefix, welcome, tickets, giveaways...

─────────────────────────────────────────────────────
COMMANDES HELP
─────────────────────────────────────────────────────

!help                    Menu principal interactif
!help Moderation         Toutes les commandes d'une categorie
!help ban                Detail complet d'une commande

─────────────────────────────────────────────────────
CONFIGURATION RAPIDE
─────────────────────────────────────────────────────

!setlog #logs                  Logs de moderation
!setwelcome #bienvenue         Message d'accueil automatique
!setleave #general             Message de depart
!autorole @Membre              Role automatique aux nouveaux
!setuptickets #support         Systeme de tickets
!prefix ?                      Changer le prefixe

─────────────────────────────────────────────────────
AUTOMOD (actif par defaut)
─────────────────────────────────────────────────────

Anti-Spam         6 messages en 5s = avert., 3 avert. = mute 5min
Anti-Invitations  Liens discord.gg supprimes automatiquement
Anti-Majuscules   Messages >70% majuscules supprimes
Anti-Gros mots    A activer : !automod on anti_badwords

─────────────────────────────────────────────────────
SANCTIONS AUTOMATIQUES
─────────────────────────────────────────────────────

3 avertissements  Mute automatique 1 heure
5 avertissements  Ban automatique permanent
