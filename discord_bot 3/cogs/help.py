"""
Aide
----
!help                  → Menu principal avec toutes les categories
!help <categorie>      → Commandes d'une categorie
!help <commande>       → Detail d'une commande precise
"""

import discord
from discord.ext import commands
import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Donnees de toutes les commandes
# ═══════════════════════════════════════════════════════════════════════════

CATEGORIES = {
    "Moderation": {
        "color":   0xE74C3C,
        "desc":    "Outils pour gerer et moderer les membres du serveur.",
        "perms":   "Permissions de moderateur requises.",
        "cmds": [
            {
                "nom":    "ban",
                "usage":  "!ban <@membre> [raison]",
                "desc":   "Bannir definitivement un membre du serveur.",
                "perms":  "Bannir des membres",
                "exemple":"!ban @Pseudo comportement inapproprie",
            },
            {
                "nom":    "unban",
                "usage":  "!unban <Nom#0000 ou ID>",
                "desc":   "Lever le bannissement d'un utilisateur.",
                "perms":  "Bannir des membres",
                "exemple":"!unban Pseudo#1234",
            },
            {
                "nom":    "kick",
                "usage":  "!kick <@membre> [raison]",
                "desc":   "Expulser un membre (il peut revenir via invitation).",
                "perms":  "Expulser des membres",
                "exemple":"!kick @Pseudo non-respect des regles",
            },
            {
                "nom":    "mute",
                "usage":  "!mute <@membre> <duree> [raison]",
                "desc":   "Mettre un membre en timeout. Durees : 30s, 10m, 2h, 1d.",
                "perms":  "Mettre en sourdine",
                "exemple":"!mute @Pseudo 30m spam",
            },
            {
                "nom":    "unmute",
                "usage":  "!unmute <@membre>",
                "desc":   "Retirer le timeout d'un membre avant sa fin.",
                "perms":  "Mettre en sourdine",
                "exemple":"!unmute @Pseudo",
            },
            {
                "nom":    "warn",
                "usage":  "!warn <@membre> [raison]",
                "desc":   "Avertir un membre. Sanction auto : 3 warns = mute 1h, 5 warns = ban.",
                "perms":  "Gerer les messages",
                "exemple":"!warn @Pseudo premiere infraction",
            },
            {
                "nom":    "warnings",
                "usage":  "!warnings [@membre]",
                "desc":   "Consulter les avertissements d'un membre.",
                "perms":  "Aucune",
                "exemple":"!warnings @Pseudo",
            },
            {
                "nom":    "clearwarns",
                "usage":  "!clearwarns <@membre>",
                "desc":   "Effacer tous les avertissements d'un membre.",
                "perms":  "Gerer le serveur",
                "exemple":"!clearwarns @Pseudo",
            },
            {
                "nom":    "clear",
                "usage":  "!clear <nombre> [@membre]",
                "desc":   "Supprimer des messages en masse. Si @membre est precise, supprime uniquement les siens. Limite : 1 a 500.",
                "perms":  "Gerer les messages",
                "exemple":"!clear 50  |  !clear 20 @Pseudo",
            },
            {
                "nom":    "renew",
                "usage":  "!renew [#salon]",
                "desc":   "Reinitialiser un salon : le supprime et le recrée identique mais vide. Par defaut : salon actuel.",
                "perms":  "Gerer les salons",
                "exemple":"!renew  |  !renew #general",
            },
            {
                "nom":    "lock",
                "usage":  "!lock [#salon]",
                "desc":   "Interdire l'envoi de messages dans un salon (tout le monde sauf les modérateurs).",
                "perms":  "Gerer les salons",
                "exemple":"!lock  |  !lock #annonces",
            },
            {
                "nom":    "unlock",
                "usage":  "!unlock [#salon]",
                "desc":   "Reouvrir un salon verrouille.",
                "perms":  "Gerer les salons",
                "exemple":"!unlock  |  !unlock #general",
            },
            {
                "nom":    "slowmode",
                "usage":  "!slowmode <secondes>",
                "desc":   "Definir un delai entre les messages (0 pour desactiver).",
                "perms":  "Gerer les salons",
                "exemple":"!slowmode 5  |  !slowmode 0",
            },
            {
                "nom":    "nick",
                "usage":  "!nick <@membre> [surnom]",
                "desc":   "Modifier le surnom d'un membre. Laissez vide pour retirer le surnom.",
                "perms":  "Gerer les pseudos",
                "exemple":"!nick @Pseudo NouveauNom",
            },
            {
                "nom":    "role",
                "usage":  "!role <@membre> <@role>",
                "desc":   "Ajouter ou retirer un role a un membre (bascule automatiquement).",
                "perms":  "Gerer les roles",
                "exemple":"!role @Pseudo @Membre",
            },
            {
                "nom":    "voicekick",
                "usage":  "!voicekick <@membre>",
                "desc":   "Expulser un membre d'un salon vocal sans le bannir.",
                "perms":  "Deplacer les membres",
                "exemple":"!voicekick @Pseudo",
            },
            {
                "nom":    "snipe",
                "usage":  "!snipe",
                "desc":   "Afficher le dernier message supprime dans le salon actuel.",
                "perms":  "Gerer les messages",
                "exemple":"!snipe",
            },
        ]
    },
    "Utilitaires": {
        "color":   0x3498DB,
        "desc":    "Outils d'information et commandes pratiques.",
        "perms":   "La plupart sont accessibles a tous.",
        "cmds": [
            {
                "nom":    "ping",
                "usage":  "!ping",
                "desc":   "Afficher la latence du bot et la qualite de la connexion.",
                "perms":  "Aucune",
                "exemple":"!ping",
            },
            {
                "nom":    "uptime",
                "usage":  "!uptime",
                "desc":   "Afficher depuis combien de temps le bot est en ligne.",
                "perms":  "Aucune",
                "exemple":"!uptime",
            },
            {
                "nom":    "userinfo",
                "usage":  "!userinfo [@membre]",
                "desc":   "Afficher le profil complet d'un membre (ID, roles, date d'arrivee...).",
                "perms":  "Aucune",
                "exemple":"!userinfo  |  !userinfo @Pseudo",
            },
            {
                "nom":    "serverinfo",
                "usage":  "!serverinfo",
                "desc":   "Afficher les statistiques detaillees du serveur.",
                "perms":  "Aucune",
                "exemple":"!serverinfo",
            },
            {
                "nom":    "avatar",
                "usage":  "!avatar [@membre]",
                "desc":   "Afficher l'avatar d'un membre en haute resolution avec liens de telechargement.",
                "perms":  "Aucune",
                "exemple":"!avatar  |  !avatar @Pseudo",
            },
            {
                "nom":    "botinfo",
                "usage":  "!botinfo",
                "desc":   "Afficher les informations techniques du bot (version, serveurs, ping...).",
                "perms":  "Aucune",
                "exemple":"!botinfo",
            },
            {
                "nom":    "remind",
                "usage":  "!remind <duree> <message>",
                "desc":   "Creer un rappel personnalise recu en message prive. Durees : 30s, 10m, 2h, 3d.",
                "perms":  "Aucune",
                "exemple":"!remind 2h Appeler le medecin",
            },
            {
                "nom":    "poll",
                "usage":  "!poll \"Question\" \"Option 1\" \"Option 2\"",
                "desc":   "Creer un sondage avec reactions (max 10 options). Chaque element entre guillemets.",
                "perms":  "Aucune",
                "exemple":"!poll \"Votre couleur preferee ?\" \"Rouge\" \"Bleu\" \"Vert\"",
            },
            {
                "nom":    "embed",
                "usage":  "!embed <#salon> \"Titre\" <contenu>",
                "desc":   "Envoyer un message formate (embed) dans le salon specifie.",
                "perms":  "Gerer les messages",
                "exemple":"!embed #annonces \"Bienvenue\" Texte de l'annonce ici",
            },
            {
                "nom":    "say",
                "usage":  "!say <message>",
                "desc":   "Faire envoyer un message par le bot (votre message original est supprime).",
                "perms":  "Gerer les messages",
                "exemple":"!say Bonjour tout le monde !",
            },
            {
                "nom":    "calc",
                "usage":  "!calc <expression>",
                "desc":   "Effectuer un calcul. Operateurs : + - * / % ^ ( )",
                "perms":  "Aucune",
                "exemple":"!calc (15 + 3) * 2 / 4",
            },
            {
                "nom":    "invite",
                "usage":  "!invite",
                "desc":   "Obtenir le lien d'invitation pour ajouter le bot a un autre serveur.",
                "perms":  "Aucune",
                "exemple":"!invite",
            },
            {
                "nom":    "membercount",
                "usage":  "!membercount",
                "desc":   "Afficher le nombre total de membres, humains, bots et membres en ligne.",
                "perms":  "Aucune",
                "exemple":"!membercount",
            },
            {
                "nom":    "roleinfo",
                "usage":  "!roleinfo <@role>",
                "desc":   "Afficher les details d'un role (couleur, membres, permissions).",
                "perms":  "Aucune",
                "exemple":"!roleinfo @Moderateur",
            },
            {
                "nom":    "channelinfo",
                "usage":  "!channelinfo [#salon]",
                "desc":   "Afficher les informations d'un salon (creation, slowmode, sujet...).",
                "perms":  "Aucune",
                "exemple":"!channelinfo  |  !channelinfo #general",
            },
            {
                "nom":    "color",
                "usage":  "!color <code hex>",
                "desc":   "Visualiser une couleur a partir de son code hexadecimal.",
                "perms":  "Aucune",
                "exemple":"!color FF5733  |  !color #3498DB",
            },
        ]
    },
    "Economie": {
        "color":   0xF1C40F,
        "desc":    "Systeme de coins : gagnez, depensez et montez dans le classement.",
        "perms":   "Toutes les commandes sont accessibles a tous.",
        "cmds": [
            {
                "nom":    "balance",
                "usage":  "!balance [@membre]",
                "desc":   "Afficher votre solde (portefeuille + banque) ou celui d'un autre membre.",
                "perms":  "Aucune",
                "exemple":"!balance  |  !balance @Pseudo",
            },
            {
                "nom":    "daily",
                "usage":  "!daily",
                "desc":   "Reclamer votre recompense quotidienne. Bonus augmente avec votre serie consecutive.",
                "perms":  "Aucune",
                "exemple":"!daily",
            },
            {
                "nom":    "work",
                "usage":  "!work",
                "desc":   "Travailler pour gagner des coins (metier aleatoire). Cooldown : 1 heure.",
                "perms":  "Aucune",
                "exemple":"!work",
            },
            {
                "nom":    "deposit",
                "usage":  "!deposit <montant|all>",
                "desc":   "Deposer des coins dans la banque pour les proteger des vols.",
                "perms":  "Aucune",
                "exemple":"!deposit 1000  |  !deposit all",
            },
            {
                "nom":    "withdraw",
                "usage":  "!withdraw <montant|all>",
                "desc":   "Retirer des coins de la banque vers votre portefeuille.",
                "perms":  "Aucune",
                "exemple":"!withdraw 500  |  !withdraw all",
            },
            {
                "nom":    "transfer",
                "usage":  "!transfer <@membre> <montant>",
                "desc":   "Envoyer des coins a un autre membre depuis votre portefeuille.",
                "perms":  "Aucune",
                "exemple":"!transfer @Pseudo 250",
            },
            {
                "nom":    "rob",
                "usage":  "!rob <@membre>",
                "desc":   "Tenter de voler des coins (45% succes). Echec = amende. La 'Protection' bloque les vols.",
                "perms":  "Aucune",
                "exemple":"!rob @Pseudo",
            },
            {
                "nom":    "slots",
                "usage":  "!slots [mise]",
                "desc":   "Jouer a la machine a sous. Mise minimum : 10. Jackpot x50 possible.",
                "perms":  "Aucune",
                "exemple":"!slots  |  !slots 500",
            },
            {
                "nom":    "bet",
                "usage":  "!bet <mise>",
                "desc":   "Parier sur un resultat aleatoire 50/50. Gain : x1.9 la mise.",
                "perms":  "Aucune",
                "exemple":"!bet 200",
            },
            {
                "nom":    "shop",
                "usage":  "!shop",
                "desc":   "Afficher la boutique avec les articles disponibles a l'achat.",
                "perms":  "Aucune",
                "exemple":"!shop",
            },
            {
                "nom":    "buy",
                "usage":  "!buy <article>",
                "desc":   "Acheter un article de la boutique. Utilisez !shop pour la liste.",
                "perms":  "Aucune",
                "exemple":"!buy Protection  |  !buy Caisse Mystere",
            },
            {
                "nom":    "inventory",
                "usage":  "!inventory [@membre]",
                "desc":   "Afficher votre inventaire ou celui d'un autre membre.",
                "perms":  "Aucune",
                "exemple":"!inventory  |  !inventory @Pseudo",
            },
            {
                "nom":    "leaderboard",
                "usage":  "!leaderboard",
                "desc":   "Afficher le top 10 des membres les plus riches du serveur.",
                "perms":  "Aucune",
                "exemple":"!leaderboard",
            },
        ]
    },
    "Niveaux": {
        "color":   0x9B59B6,
        "desc":    "Gagnez de l'XP en chatant et montez de niveau automatiquement.",
        "perms":   "Commandes admin requierent les droits Administrateur.",
        "cmds": [
            {
                "nom":    "rank",
                "usage":  "!rank [@membre]",
                "desc":   "Afficher votre niveau, XP, progression et rang global.",
                "perms":  "Aucune",
                "exemple":"!rank  |  !rank @Pseudo",
            },
            {
                "nom":    "levelboard",
                "usage":  "!levelboard",
                "desc":   "Afficher le top 10 des membres avec le plus d'experience.",
                "perms":  "Aucune",
                "exemple":"!levelboard",
            },
            {
                "nom":    "setlevel",
                "usage":  "!setlevel <@membre> <niveau>",
                "desc":   "(Admin) Definir manuellement le niveau d'un membre.",
                "perms":  "Administrateur",
                "exemple":"!setlevel @Pseudo 10",
            },
            {
                "nom":    "givexp",
                "usage":  "!givexp <@membre> <quantite>",
                "desc":   "(Admin) Accorder de l'XP a un membre instantanement.",
                "perms":  "Administrateur",
                "exemple":"!givexp @Pseudo 500",
            },
            {
                "nom":    "resetxp",
                "usage":  "!resetxp <@membre>",
                "desc":   "(Admin) Reinitialiser le niveau et l'XP d'un membre a zero.",
                "perms":  "Administrateur",
                "exemple":"!resetxp @Pseudo",
            },
        ]
    },
    "Administration": {
        "color":   0x95A5A6,
        "desc":    "Configuration du serveur, giveaways, tickets et moderation automatique.",
        "perms":   "Necessite des permissions de gestion.",
        "cmds": [
            {
                "nom":    "prefix",
                "usage":  "!prefix <nouveau prefixe>",
                "desc":   "Changer le prefixe du bot pour ce serveur (max 5 caracteres).",
                "perms":  "Gerer le serveur",
                "exemple":"!prefix ?  |  !prefix >>",
            },
            {
                "nom":    "setlog",
                "usage":  "!setlog <#salon>",
                "desc":   "Definir le salon ou les logs de moderation (ban, kick, warn...) seront envoyes.",
                "perms":  "Gerer le serveur",
                "exemple":"!setlog #logs",
            },
            {
                "nom":    "setwelcome",
                "usage":  "!setwelcome <#salon> [message]",
                "desc":   "Message de bienvenue automatique. Variables : {member} {server} {count}.",
                "perms":  "Gerer le serveur",
                "exemple":"!setwelcome #bienvenue Bienvenue {member} sur {server} !",
            },
            {
                "nom":    "setleave",
                "usage":  "!setleave <#salon> [message]",
                "desc":   "Message affiche quand un membre quitte le serveur. Variables : {member} {server}.",
                "perms":  "Gerer le serveur",
                "exemple":"!setleave #general Au revoir {member}.",
            },
            {
                "nom":    "autorole",
                "usage":  "!autorole [@role]",
                "desc":   "Attribuer automatiquement un role aux nouveaux membres. Vide pour desactiver.",
                "perms":  "Gerer les roles + serveur",
                "exemple":"!autorole @Membre  |  !autorole",
            },
            {
                "nom":    "addcmd",
                "usage":  "!addcmd <nom> <reponse>",
                "desc":   "Creer une commande personnalisee qui repond un texte fixe.",
                "perms":  "Gerer le serveur",
                "exemple":"!addcmd regles Voici nos regles : ...",
            },
            {
                "nom":    "delcmd",
                "usage":  "!delcmd <nom>",
                "desc":   "Supprimer une commande personnalisee existante.",
                "perms":  "Gerer le serveur",
                "exemple":"!delcmd regles",
            },
            {
                "nom":    "listcmds",
                "usage":  "!listcmds",
                "desc":   "Lister toutes les commandes personnalisees creees sur ce serveur.",
                "perms":  "Aucune",
                "exemple":"!listcmds",
            },
            {
                "nom":    "config",
                "usage":  "!config",
                "desc":   "Afficher toute la configuration actuelle du serveur en un coup d'oeil.",
                "perms":  "Gerer le serveur",
                "exemple":"!config",
            },
            {
                "nom":    "gcreate",
                "usage":  "!gcreate <duree> <nb gagnants> <prix>",
                "desc":   "Lancer un giveaway. Les participants reagissent avec 🎉. Tirage automatique a la fin.",
                "perms":  "Gerer le serveur",
                "exemple":"!gcreate 1h 2 Nitro Discord",
            },
            {
                "nom":    "gend",
                "usage":  "!gend <ID du message>",
                "desc":   "Terminer un giveaway en cours avant sa fin prevue.",
                "perms":  "Gerer le serveur",
                "exemple":"!gend 1234567890",
            },
            {
                "nom":    "greroll",
                "usage":  "!greroll <ID du message>",
                "desc":   "Retirer aleatoirement un nouveau gagnant pour un giveaway termine.",
                "perms":  "Gerer le serveur",
                "exemple":"!greroll 1234567890",
            },
            {
                "nom":    "glist",
                "usage":  "!glist",
                "desc":   "Afficher tous les giveaways actifs sur ce serveur.",
                "perms":  "Aucune",
                "exemple":"!glist",
            },
            {
                "nom":    "setuptickets",
                "usage":  "!setuptickets [#salon]",
                "desc":   "Installer le panneau de tickets dans un salon (bouton pour ouvrir un ticket prive).",
                "perms":  "Administrateur",
                "exemple":"!setuptickets  |  !setuptickets #support",
            },
            {
                "nom":    "close",
                "usage":  "!close",
                "desc":   "Fermer et supprimer le ticket actuel (uniquement dans un salon ticket-).",
                "perms":  "Gerer les salons",
                "exemple":"!close",
            },
            {
                "nom":    "adduser",
                "usage":  "!adduser <@membre>",
                "desc":   "Ajouter un membre a un ticket en cours.",
                "perms":  "Gerer les salons",
                "exemple":"!adduser @Pseudo",
            },
            {
                "nom":    "removeuser",
                "usage":  "!removeuser <@membre>",
                "desc":   "Retirer un membre d'un ticket en cours.",
                "perms":  "Gerer les salons",
                "exemple":"!removeuser @Pseudo",
            },
            {
                "nom":    "automod",
                "usage":  "!automod  |  !automod on <protection>  |  !automod off <protection>",
                "desc":   "Voir ou modifier les protections automatiques (anti_spam, anti_invites, anti_caps, anti_badwords).",
                "perms":  "Gerer le serveur",
                "exemple":"!automod  |  !automod on anti_spam  |  !automod off anti_caps",
            },
            {
                "nom":    "addbadword",
                "usage":  "!addbadword <mot>",
                "desc":   "Ajouter un mot a la liste des mots interdits (necessite anti_badwords actif).",
                "perms":  "Administrateur",
                "exemple":"!addbadword insulte",
            },
            {
                "nom":    "removebadword",
                "usage":  "!removebadword <mot>",
                "desc":   "Retirer un mot de la liste des mots interdits.",
                "perms":  "Administrateur",
                "exemple":"!removebadword insulte",
            },
        ]
    },
}


# ═══════════════════════════════════════════════════════════════════════════
# Menu principal
# ═══════════════════════════════════════════════════════════════════════════

def menu_principal(prefix: str) -> discord.Embed:
    e = discord.Embed(
        title="Centre d'aide",
        description=(
            "Bienvenue dans le menu d'aide.\n"
            "Utilisez le menu deroulant pour explorer les commandes par categorie.\n\n"
            f"Vous pouvez aussi taper `{prefix}help <commande>` pour les details d'une commande specifique."
        ),
        color=0x5865F2,
        timestamp=datetime.datetime.utcnow()
    )
    total = sum(len(d["cmds"]) for d in CATEGORIES.values())
    for nom, data in CATEGORIES.items():
        nb = len(data["cmds"])
        e.add_field(
            name=nom,
            value=f"{data['desc']}\n`{nb} commande{'s' if nb > 1 else ''}`",
            inline=True
        )
    e.set_footer(text=f"{total} commandes au total  |  Prefixe : {prefix}  |  <> obligatoire  |  [] optionnel")
    return e


# ═══════════════════════════════════════════════════════════════════════════
# Vue avec select
# ═══════════════════════════════════════════════════════════════════════════

class SelectCategorie(discord.ui.Select):
    def __init__(self, prefix: str):
        self.prefix = prefix
        options = [
            discord.SelectOption(label=cat, description=data["desc"][:50], value=cat)
            for cat, data in CATEGORIES.items()
        ]
        super().__init__(
            placeholder="Choisissez une categorie...",
            options=options,
            min_values=1,
            max_values=1,
        )

    async def callback(self, interaction: discord.Interaction):
        cat  = self.values[0]
        data = CATEGORIES[cat]
        e = embed_categorie(cat, data, self.prefix)
        await interaction.response.edit_message(embed=e, view=self.view)


class SelectCommande(discord.ui.Select):
    def __init__(self, cat: str, prefix: str):
        self.cat    = cat
        self.prefix = prefix
        data    = CATEGORIES[cat]
        options = [
            discord.SelectOption(label=cmd["nom"], description=cmd["desc"][:50], value=cmd["nom"])
            for cmd in data["cmds"][:25]  # Discord max = 25
        ]
        super().__init__(
            placeholder="Voir le detail d'une commande...",
            options=options,
            min_values=1,
            max_values=1,
        )

    async def callback(self, interaction: discord.Interaction):
        nom  = self.values[0]
        cat  = CATEGORIES[self.cat]
        cmd  = next(c for c in cat["cmds"] if c["nom"] == nom)
        e    = embed_commande(cmd, self.prefix)
        view = VueCmdDetail(self.cat, self.prefix)
        await interaction.response.edit_message(embed=e, view=view)


class VueMenuPrincipal(discord.ui.View):
    def __init__(self, prefix: str):
        super().__init__(timeout=180)
        self.prefix = prefix
        self.add_item(SelectCategorie(prefix))

    @discord.ui.button(label="Accueil", style=discord.ButtonStyle.secondary, row=1)
    async def accueil(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(embed=menu_principal(self.prefix), view=self)


class VueCategorieDetail(discord.ui.View):
    def __init__(self, cat: str, prefix: str):
        super().__init__(timeout=180)
        self.cat    = cat
        self.prefix = prefix
        self.add_item(SelectCategorie(prefix))
        if len(CATEGORIES[cat]["cmds"]) > 0:
            self.add_item(SelectCommande(cat, prefix))

    @discord.ui.button(label="Accueil", style=discord.ButtonStyle.secondary, row=2)
    async def accueil(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(embed=menu_principal(self.prefix), view=VueMenuPrincipal(self.prefix))


class VueCmdDetail(discord.ui.View):
    def __init__(self, cat: str, prefix: str):
        super().__init__(timeout=180)
        self.cat    = cat
        self.prefix = prefix

    @discord.ui.button(label="Retour a la categorie", style=discord.ButtonStyle.primary)
    async def retour_cat(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = CATEGORIES[self.cat]
        e    = embed_categorie(self.cat, data, self.prefix)
        view = VueCategorieDetail(self.cat, self.prefix)
        await interaction.response.edit_message(embed=e, view=view)

    @discord.ui.button(label="Accueil", style=discord.ButtonStyle.secondary)
    async def accueil(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(embed=menu_principal(self.prefix), view=VueMenuPrincipal(self.prefix))


# ═══════════════════════════════════════════════════════════════════════════
# Fonctions de creation d'embeds
# ═══════════════════════════════════════════════════════════════════════════

def embed_categorie(nom_cat: str, data: dict, prefix: str) -> discord.Embed:
    e = discord.Embed(
        title=nom_cat,
        description=f"{data['desc']}\n\n**Permissions requises :** {data['perms']}",
        color=data["color"],
        timestamp=datetime.datetime.utcnow()
    )
    for cmd in data["cmds"]:
        e.add_field(
            name=f"`{cmd['nom']}`",
            value=cmd["desc"],
            inline=False
        )
    nb = len(data["cmds"])
    e.set_footer(text=f"{nb} commande{'s' if nb > 1 else ''}  |  Prefixe : {prefix}")
    return e


def embed_commande(cmd: dict, prefix: str) -> discord.Embed:
    e = discord.Embed(
        title=f"Commande : {cmd['nom']}",
        description=cmd["desc"],
        color=0x5865F2,
        timestamp=datetime.datetime.utcnow()
    )
    e.add_field(name="Utilisation",            value=f"`{cmd['usage']}`",   inline=False)
    e.add_field(name="Permission requise",     value=cmd["perms"],           inline=True)
    e.add_field(name="Exemple",                value=f"`{cmd['exemple']}`",  inline=False)
    e.set_footer(text=f"Prefixe : {prefix}  |  <> obligatoire  |  [] optionnel")
    return e


# ═══════════════════════════════════════════════════════════════════════════
# Cog
# ═══════════════════════════════════════════════════════════════════════════

class Help(commands.Cog, name="Aide"):
    """Menu d'aide interactif listant toutes les commandes disponibles."""

    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help", aliases=["aide", "h", "commands"], help="Ouvrir le menu d'aide interactif.")
    async def help_cmd(self, ctx, *, query: str = None):
        prefix = await self.bot._prefix(self.bot, ctx.message)

        # ── Pas d'argument : menu principal ─────────────────────────────────
        if not query:
            view = VueMenuPrincipal(prefix)
            return await ctx.send(embed=menu_principal(prefix), view=view)

        # ── Recherche dans les categories ───────────────────────────────────
        for nom_cat, data in CATEGORIES.items():
            if query.lower() in nom_cat.lower():
                e    = embed_categorie(nom_cat, data, prefix)
                view = VueCategorieDetail(nom_cat, prefix)
                return await ctx.send(embed=e, view=view)

        # ── Recherche dans les commandes ────────────────────────────────────
        for nom_cat, data in CATEGORIES.items():
            for cmd in data["cmds"]:
                if query.lower() == cmd["nom"].lower():
                    e    = embed_commande(cmd, prefix)
                    view = VueCmdDetail(nom_cat, prefix)
                    return await ctx.send(embed=e, view=view)

        # ── Recherche partielle dans les commandes ──────────────────────────
        resultats = []
        for nom_cat, data in CATEGORIES.items():
            for cmd in data["cmds"]:
                if query.lower() in cmd["nom"].lower() or query.lower() in cmd["desc"].lower():
                    resultats.append((nom_cat, cmd))

        if resultats:
            e = discord.Embed(
                title=f"Resultats pour \"{query}\"",
                color=0x5865F2,
                timestamp=datetime.datetime.utcnow()
            )
            for nom_cat, cmd in resultats[:10]:
                e.add_field(
                    name=f"`{prefix}{cmd['usage'].split()[0]}` — {nom_cat}",
                    value=cmd["desc"],
                    inline=False
                )
            return await ctx.send(embed=e)

        # ── Rien trouve ─────────────────────────────────────────────────────
        e = discord.Embed(
            title="Aucun resultat",
            description=(
                f"La commande ou categorie `{query}` est introuvable.\n\n"
                f"Tapez `{prefix}help` pour voir toutes les commandes disponibles."
            ),
            color=0xE74C3C
        )
        await ctx.send(embed=e, delete_after=8)


async def setup(bot):
    await bot.add_cog(Help(bot))
