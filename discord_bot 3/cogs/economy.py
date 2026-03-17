"""
Economie
--------
balance, daily, work, deposit, withdraw, transfer,
rob, slots, bet, shop, buy, inventory, leaderboard
"""

import discord
from discord.ext import commands
import random
import datetime
from collections import Counter


def _base(title, description, color):
    return discord.Embed(title=title, description=description, color=color,
                         timestamp=datetime.datetime.utcnow())

def ok(desc):  return _base("Succes", desc, 0x2ECC71)
def err(desc): return _base("Erreur", desc, 0xE74C3C)


METIERS = [
    ("Developpeur",  200, 500), ("Medecin",    250, 600), ("Policier",   150, 350),
    ("Cuisinier",    100, 300), ("Youtubeur",   50, 900), ("Livreur",     80, 200),
    ("Trader",       100, 700), ("Enseignant", 100, 250), ("Ingenieur",  180, 480),
    ("Artiste",       30, 800), ("Plombier",   120, 300), ("Avocat",     200, 600),
    ("Scientifique", 160, 450), ("Architecte", 170, 480), ("Infirmier",  130, 320),
]

BOUTIQUE = {
    "Protection":     {"prix": 3000, "desc": "Bloque un vol (usage unique)"},
    "Bonus Travail":  {"prix": 2000, "desc": "Double le gain de votre prochain !work"},
    "Caisse Mystere": {"prix": 1500, "desc": "Contient entre 500 et 20 000 coins (aleatoire)"},
    "Assurance":      {"prix": 5000, "desc": "Recuperez 50% en cas de defaite au pari ou slots"},
}


class Economy(commands.Cog, name="Economie"):
    """Systeme economique avec coins, travail, casino et boutique."""

    def __init__(self, bot):
        self.bot = bot

    # ── Helpers ─────────────────────────────────────────────────────────────

    def compte(self, uid: int) -> dict:
        key = str(uid)
        if key not in self.bot.economy:
            self.bot.economy[key] = {
                "wallet":      500,
                "bank":        0,
                "inventory":   [],
                "last_daily":  None,
                "last_work":   None,
                "last_rob":    None,
                "streak":      0,
            }
        acc = self.bot.economy[key]
        # Assure la compatibilite avec le cog levels
        acc.setdefault("xp",    0)
        acc.setdefault("level", 1)
        return acc

    def cooldown_restant(self, uid: int, cle: str, secondes: int) -> int:
        acc  = self.compte(uid)
        last = acc.get(f"last_{cle}")
        if last is None:
            return 0
        elapsed = (datetime.datetime.utcnow() - datetime.datetime.fromisoformat(last)).total_seconds()
        return max(0, int(secondes - elapsed))

    def set_cooldown(self, uid: int, cle: str):
        self.compte(uid)[f"last_{cle}"] = datetime.datetime.utcnow().isoformat()

    # ── BALANCE ─────────────────────────────────────────────────────────────

    @commands.command(name="balance", aliases=["bal", "argent", "compte"], help="Afficher votre solde ou celui d'un membre.")
    async def balance(self, ctx, membre: discord.Member = None):
        membre = membre or ctx.author
        acc    = self.compte(membre.id)
        total  = acc["wallet"] + acc["bank"]
        e = discord.Embed(
            title=f"Compte de {membre.display_name}",
            color=0xF1C40F,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_thumbnail(url=membre.display_avatar)
        e.add_field(name="Portefeuille", value=f"**{acc['wallet']:,}** coins", inline=True)
        e.add_field(name="Banque",       value=f"**{acc['bank']:,}** coins",   inline=True)
        e.add_field(name="Total",        value=f"**{total:,}** coins",         inline=True)
        await ctx.send(embed=e)

    # ── DAILY ───────────────────────────────────────────────────────────────

    @commands.command(name="daily", aliases=["quotidien"], help="Reclamer votre recompense quotidienne (toutes les 24h).")
    async def daily(self, ctx):
        restant = self.cooldown_restant(ctx.author.id, "daily", 86400)
        if restant:
            h, r = divmod(restant, 3600)
            m, s = divmod(r, 60)
            return await ctx.send(embed=err(
                f"Vous avez deja reclame votre recompense aujourd'hui.\n"
                f"Revenez dans **{h}h {m}m {s}s**."
            ))
        acc    = self.compte(ctx.author.id)
        streak = acc.get("streak", 0) + 1
        acc["streak"] = streak
        bonus  = min(streak * 50, 1000)
        montant = 500 + bonus
        acc["wallet"] += montant
        self.set_cooldown(ctx.author.id, "daily")
        e = discord.Embed(
            title="Recompense quotidienne reclamee !",
            color=0x2ECC71,
            timestamp=datetime.datetime.utcnow()
        )
        e.add_field(name="Montant recu",  value=f"**{montant:,}** coins", inline=True)
        e.add_field(name="Serie actuelle",value=f"**{streak}** jour(s)",  inline=True)
        if bonus:
            e.add_field(name="Bonus de serie", value=f"+**{bonus}** coins", inline=True)
        e.set_footer(text=f"Nouveau solde : {acc['wallet']:,} coins")
        await ctx.send(embed=e)

    # ── WORK ────────────────────────────────────────────────────────────────

    @commands.command(name="work", aliases=["travailler", "boulot"], help="Travailler pour gagner des coins (cooldown 1h).")
    async def work(self, ctx):
        restant = self.cooldown_restant(ctx.author.id, "work", 3600)
        if restant:
            m, s = divmod(restant, 60)
            return await ctx.send(embed=err(f"Vous etes fatigue. Reposez-vous encore **{m}m {s}s**."))
        acc           = self.compte(ctx.author.id)
        metier, lo, hi = random.choice(METIERS)
        montant        = random.randint(lo, hi)
        # Bonus travail si dans l'inventaire
        if "Bonus Travail" in acc["inventory"]:
            acc["inventory"].remove("Bonus Travail")
            montant *= 2
            note = " (bonus x2 applique !)"
        else:
            note = ""
        acc["wallet"] += montant
        self.set_cooldown(ctx.author.id, "work")
        e = discord.Embed(
            title="Travail effectue",
            description=f"Vous avez travaille en tant que **{metier}** et gagne **{montant:,}** coins.{note}",
            color=0x2ECC71,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_footer(text=f"Solde : {acc['wallet']:,} coins")
        await ctx.send(embed=e)

    # ── DEPOSIT ─────────────────────────────────────────────────────────────

    @commands.command(name="deposit", aliases=["dep", "deposer"], help="Deposer des coins dans la banque.")
    async def deposit(self, ctx, montant: str):
        acc = self.compte(ctx.author.id)
        n   = acc["wallet"] if montant.lower() == "all" else (int(montant) if montant.isdigit() else None)
        if n is None or n <= 0:
            return await ctx.send(embed=err("Montant invalide. Entrez un nombre ou `all`."))
        if n > acc["wallet"]:
            return await ctx.send(embed=err(f"Vous n'avez que **{acc['wallet']:,}** coins dans votre portefeuille."))
        acc["wallet"] -= n
        acc["bank"]   += n
        await ctx.send(embed=ok(
            f"**{n:,}** coins deposes a la banque.\n"
            f"Banque : **{acc['bank']:,}** coins"
        ))

    # ── WITHDRAW ────────────────────────────────────────────────────────────

    @commands.command(name="withdraw", aliases=["wit", "retirer"], help="Retirer des coins de la banque.")
    async def withdraw(self, ctx, montant: str):
        acc = self.compte(ctx.author.id)
        n   = acc["bank"] if montant.lower() == "all" else (int(montant) if montant.isdigit() else None)
        if n is None or n <= 0:
            return await ctx.send(embed=err("Montant invalide. Entrez un nombre ou `all`."))
        if n > acc["bank"]:
            return await ctx.send(embed=err(f"Vous n'avez que **{acc['bank']:,}** coins en banque."))
        acc["bank"]   -= n
        acc["wallet"] += n
        await ctx.send(embed=ok(
            f"**{n:,}** coins retires de la banque.\n"
            f"Portefeuille : **{acc['wallet']:,}** coins"
        ))

    # ── TRANSFER ────────────────────────────────────────────────────────────

    @commands.command(name="transfer", aliases=["pay", "payer", "donner"], help="Envoyer des coins a un autre membre.")
    async def transfer(self, ctx, membre: discord.Member, montant: int):
        if membre == ctx.author:
            return await ctx.send(embed=err("Vous ne pouvez pas vous envoyer des coins a vous-meme."))
        if membre.bot:
            return await ctx.send(embed=err("Vous ne pouvez pas envoyer des coins a un bot."))
        acc    = self.compte(ctx.author.id)
        cible  = self.compte(membre.id)
        if montant <= 0 or montant > acc["wallet"]:
            return await ctx.send(embed=err(f"Montant invalide. Vous avez **{acc['wallet']:,}** coins disponibles."))
        acc["wallet"]   -= montant
        cible["wallet"] += montant
        e = discord.Embed(
            title="Transfert effectue",
            description=f"**{ctx.author.mention}** a envoye **{montant:,}** coins a **{membre.mention}**.",
            color=0x2ECC71,
            timestamp=datetime.datetime.utcnow()
        )
        await ctx.send(embed=e)

    # ── ROB ─────────────────────────────────────────────────────────────────

    @commands.command(name="rob", aliases=["voler"], help="Tenter de voler des coins a un membre (cooldown 1h, risque d'amende).")
    async def rob(self, ctx, membre: discord.Member):
        if membre == ctx.author:
            return await ctx.send(embed=err("Vous ne pouvez pas vous voler vous-meme."))
        restant = self.cooldown_restant(ctx.author.id, "rob", 3600)
        if restant:
            m, s = divmod(restant, 60)
            return await ctx.send(embed=err(f"Trop risque pour l'instant. Attendez **{m}m {s}s**."))
        acc   = self.compte(ctx.author.id)
        cible = self.compte(membre.id)
        if cible["wallet"] < 300:
            return await ctx.send(embed=err(f"**{membre.display_name}** n'a pas assez de coins dans son portefeuille."))
        # Protection
        if "Protection" in cible["inventory"]:
            cible["inventory"].remove("Protection")
            amende = random.randint(200, 600)
            acc["wallet"] = max(0, acc["wallet"] - amende)
            return await ctx.send(embed=_base(
                "Vol echoue — Protection activee",
                f"**{membre.display_name}** etait protege !\nVous payez **{amende:,}** coins d'amende.",
                0xE74C3C
            ))
        self.set_cooldown(ctx.author.id, "rob")
        if random.random() < 0.45:  # 45% succes
            vole = random.randint(200, min(cible["wallet"] // 2, 1500))
            cible["wallet"] -= vole
            acc["wallet"]   += vole
            await ctx.send(embed=_base(
                "Vol reussi !",
                f"Vous avez vole **{vole:,}** coins a **{membre.display_name}**.",
                0xF39C12
            ))
        else:
            amende = random.randint(200, 700)
            acc["wallet"] = max(0, acc["wallet"] - amende)
            await ctx.send(embed=_base(
                "Arrete par la police !",
                f"Le vol a echoue. Vous payez **{amende:,}** coins d'amende.",
                0xE74C3C
            ))

    # ── SLOTS ───────────────────────────────────────────────────────────────

    @commands.command(name="slots", aliases=["machine"], help="Jouer a la machine a sous.")
    async def slots(self, ctx, mise: int = 100):
        acc = self.compte(ctx.author.id)
        if not 10 <= mise <= acc["wallet"]:
            return await ctx.send(embed=err(f"Mise entre **10** et **{acc['wallet']:,}** coins."))
        symboles = ["Cerise", "Citron", "Orange", "Raisin", "Diamant", "777",   "Etoile"]
        poids    = [30,       25,       20,       15,       5,         3,        2      ]
        rouleaux = random.choices(symboles, weights=poids, k=3)
        affichage = f"| {rouleaux[0]:^8} | {rouleaux[1]:^8} | {rouleaux[2]:^8} |"

        assurance = "Assurance" in acc["inventory"]

        if rouleaux[0] == rouleaux[1] == rouleaux[2]:
            multiplicateur = {"Diamant": 50, "777": 30, "Etoile": 20}.get(rouleaux[0], 10)
            gain   = mise * multiplicateur
            acc["wallet"] += gain - mise
            result = f"JACKPOT x{multiplicateur} ! Gain net : **+{gain - mise:,}** coins"
            color  = 0xF1C40F
        elif rouleaux[0] == rouleaux[1] or rouleaux[1] == rouleaux[2]:
            gain   = int(mise * 1.5)
            acc["wallet"] += gain - mise
            result = f"Deux identiques ! Gain net : **+{gain - mise:,}** coins"
            color  = 0x2ECC71
        else:
            if assurance:
                acc["inventory"].remove("Assurance")
                remboursement = mise // 2
                acc["wallet"] -= remboursement
                result = f"Perdu. Assurance activee : -**{remboursement:,}** coins (50% rembourse)"
            else:
                acc["wallet"] -= mise
                result = f"Perdu. Perte : -**{mise:,}** coins"
            color = 0xE74C3C

        e = discord.Embed(title="Machine a sous", color=color, timestamp=datetime.datetime.utcnow())
        e.add_field(name="Rouleaux",  value=f"```{affichage}```", inline=False)
        e.add_field(name="Resultat",  value=result,              inline=False)
        e.add_field(name="Solde",     value=f"**{acc['wallet']:,}** coins", inline=True)
        await ctx.send(embed=e)

    # ── BET ─────────────────────────────────────────────────────────────────

    @commands.command(name="bet", aliases=["pari"], help="Parier des coins sur un resultat aleatoire 50/50.")
    async def bet(self, ctx, mise: int):
        acc = self.compte(ctx.author.id)
        if not 10 <= mise <= acc["wallet"]:
            return await ctx.send(embed=err(f"Mise entre **10** et **{acc['wallet']:,}** coins."))
        assurance = "Assurance" in acc["inventory"]
        n = random.randint(1, 100)
        if n > 50:
            gain = int(mise * 1.9)
            acc["wallet"] += gain - mise
            e = _base("Pari gagne !", f"De : **{n}** (> 50)\nGain net : **+{gain - mise:,}** coins", 0x2ECC71)
        else:
            if assurance:
                acc["inventory"].remove("Assurance")
                perte = mise // 2
                acc["wallet"] -= perte
                e = _base("Pari perdu", f"De : **{n}** (<= 50)\nAssurance activee : -**{perte:,}** coins", 0xE74C3C)
            else:
                acc["wallet"] -= mise
                e = _base("Pari perdu", f"De : **{n}** (<= 50)\nPerte : -**{mise:,}** coins", 0xE74C3C)
        e.set_footer(text=f"Solde : {acc['wallet']:,} coins")
        await ctx.send(embed=e)

    # ── SHOP ────────────────────────────────────────────────────────────────

    @commands.command(name="shop", aliases=["boutique"], help="Afficher les articles disponibles a l'achat.")
    async def shop(self, ctx):
        e = discord.Embed(
            title="Boutique",
            description="Utilisez `!buy <article>` pour acheter un article.",
            color=0xF1C40F,
            timestamp=datetime.datetime.utcnow()
        )
        for nom, data in BOUTIQUE.items():
            e.add_field(
                name=f"{nom}  —  {data['prix']:,} coins",
                value=data["desc"],
                inline=False
            )
        await ctx.send(embed=e)

    # ── BUY ─────────────────────────────────────────────────────────────────

    @commands.command(name="buy", aliases=["acheter"], help="Acheter un article de la boutique.")
    async def buy(self, ctx, *, article: str):
        acc   = self.compte(ctx.author.id)
        found = next(((n, d) for n, d in BOUTIQUE.items() if article.lower() in n.lower()), None)
        if not found:
            return await ctx.send(embed=err("Article introuvable. Consultez `!shop` pour la liste."))
        nom, data = found
        if acc["wallet"] < data["prix"]:
            return await ctx.send(embed=err(
                f"Fonds insuffisants. Cet article coute **{data['prix']:,}** coins.\n"
                f"Votre portefeuille : **{acc['wallet']:,}** coins."
            ))
        acc["wallet"] -= data["prix"]
        if nom == "Caisse Mystere":
            recompense = random.randint(500, 20000)
            acc["wallet"] += recompense
            e = discord.Embed(
                title="Caisse Mystere ouverte !",
                description=f"Vous avez obtenu **{recompense:,}** coins !",
                color=0xF1C40F
            )
        else:
            acc["inventory"].append(nom)
            e = ok(f"Vous avez achete **{nom}** pour **{data['prix']:,}** coins.\nIl est maintenant dans votre inventaire.")
        e.set_footer(text=f"Solde : {acc['wallet']:,} coins")
        await ctx.send(embed=e)

    # ── INVENTORY ───────────────────────────────────────────────────────────

    @commands.command(name="inventory", aliases=["inv", "inventaire"], help="Afficher votre inventaire.")
    async def inventory(self, ctx, membre: discord.Member = None):
        membre = membre or ctx.author
        acc    = self.compte(membre.id)
        items  = acc.get("inventory", [])
        e = discord.Embed(
            title=f"Inventaire de {membre.display_name}",
            color=0xF1C40F,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_thumbnail(url=membre.display_avatar)
        if not items:
            e.description = "Inventaire vide. Utilisez `!shop` pour acheter des articles."
        else:
            for nom, qte in Counter(items).items():
                desc = next((d["desc"] for n, d in BOUTIQUE.items() if nom == n), "")
                e.add_field(name=f"{nom}  x{qte}", value=desc, inline=False)
        await ctx.send(embed=e)

    # ── LEADERBOARD ─────────────────────────────────────────────────────────

    @commands.command(name="leaderboard", aliases=["lb", "classement", "top"], help="Afficher le classement economique global.")
    async def leaderboard(self, ctx):
        classes = sorted(
            self.bot.economy.items(),
            key=lambda x: x[1].get("wallet", 0) + x[1].get("bank", 0),
            reverse=True
        )[:10]
        e = discord.Embed(
            title="Classement economique",
            description="Top 10 des membres les plus riches.",
            color=0xF1C40F,
            timestamp=datetime.datetime.utcnow()
        )
        medailles = {1: "1er", 2: "2eme", 3: "3eme"}
        for i, (uid, data) in enumerate(classes, 1):
            try:
                user = self.bot.get_user(int(uid)) or await self.bot.fetch_user(int(uid))
                nom  = user.display_name
            except:
                nom  = f"Utilisateur #{uid[-4:]}"
            total  = data.get("wallet", 0) + data.get("bank", 0)
            label  = medailles.get(i, f"#{i}")
            e.add_field(name=f"{label}  {nom}", value=f"**{total:,}** coins", inline=False)
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Economy(bot))
