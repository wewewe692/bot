"""
Niveaux
-------
XP gagne automatiquement (1 message/min)
rank, levelboard, setlevel, givexp, resetxp
"""

import discord
from discord.ext import commands
import datetime
import random


def xp_requis(niveau: int) -> int:
    """XP necessaire pour passer au niveau suivant."""
    return int(100 * (niveau ** 1.5))


class Levels(commands.Cog, name="Niveaux"):
    """Systeme de niveaux et d'experience automatique."""

    def __init__(self, bot):
        self.bot       = bot
        self._cooldown = {}  # {user_id: datetime}

    def user_data(self, uid: int) -> dict:
        key = str(uid)
        if key not in self.bot.economy:
            self.bot.economy[key] = {
                "wallet": 500, "bank": 0, "inventory": [],
                "xp": 0, "level": 1,
                "last_daily": None, "last_work": None, "last_rob": None, "streak": 0,
            }
        d = self.bot.economy[key]
        d.setdefault("xp",    0)
        d.setdefault("level", 1)
        return d

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return
        now  = datetime.datetime.utcnow()
        last = self._cooldown.get(message.author.id)
        if last and (now - last).total_seconds() < 60:
            return
        self._cooldown[message.author.id] = now
        d     = self.user_data(message.author.id)
        gain  = random.randint(15, 35)
        d["xp"] += gain
        requis  = xp_requis(d["level"])
        if d["xp"] >= requis:
            d["xp"]    -= requis
            d["level"] += 1
            recompense  = d["level"] * 100
            d["wallet"] = d.get("wallet", 0) + recompense
            try:
                e = discord.Embed(
                    title="Niveau superieur !",
                    description=(
                        f"Felicitations {message.author.mention} !\n\n"
                        f"Vous etes maintenant **niveau {d['level']}**.\n"
                        f"Recompense : **{recompense:,}** coins credites."
                    ),
                    color=0x9B59B6,
                    timestamp=now
                )
                e.set_thumbnail(url=message.author.display_avatar)
                await message.channel.send(embed=e, delete_after=20)
            except:
                pass

    @commands.command(name="rank", aliases=["niveau", "xp", "profil"], help="Afficher votre niveau, XP et progression.")
    @commands.guild_only()
    async def rank(self, ctx, membre: discord.Member = None):
        membre = membre or ctx.author
        d      = self.user_data(membre.id)
        niveau = d["level"]
        xp     = d["xp"]
        requis = xp_requis(niveau)
        prog   = int((xp / requis) * 20)
        barre  = "█" * prog + "░" * (20 - prog)

        # Calcul du rang
        tous = sorted(
            self.bot.economy.items(),
            key=lambda x: (x[1].get("level", 1), x[1].get("xp", 0)),
            reverse=True
        )
        rang = next((i + 1 for i, (k, _) in enumerate(tous) if k == str(membre.id)), "?")

        e = discord.Embed(
            title=f"Profil de {membre.display_name}",
            color=0x9B59B6,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_thumbnail(url=membre.display_avatar)
        e.add_field(name="Rang global",  value=f"**#{rang}**",                  inline=True)
        e.add_field(name="Niveau",       value=f"**{niveau}**",                 inline=True)
        e.add_field(name="XP",           value=f"**{xp}** / **{requis}**",      inline=True)
        e.add_field(
            name="Progression",
            value=f"`{barre}` **{int(xp / requis * 100)}%**",
            inline=False
        )
        e.add_field(name="XP prochain niveau", value=f"**{requis - xp}** XP restants", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="levelboard", aliases=["xptop", "niveauxlb"], help="Afficher le classement par niveau.")
    @commands.guild_only()
    async def levelboard(self, ctx):
        classes = sorted(
            self.bot.economy.items(),
            key=lambda x: (x[1].get("level", 1), x[1].get("xp", 0)),
            reverse=True
        )[:10]
        e = discord.Embed(
            title="Classement des niveaux",
            description="Top 10 des membres avec le plus d'experience.",
            color=0x9B59B6,
            timestamp=datetime.datetime.utcnow()
        )
        for i, (uid, data) in enumerate(classes, 1):
            try:
                user = self.bot.get_user(int(uid)) or await self.bot.fetch_user(int(uid))
                nom  = user.display_name
            except:
                nom  = f"Utilisateur #{uid[-4:]}"
            e.add_field(
                name=f"#{i}  {nom}",
                value=f"Niveau **{data.get('level', 1)}**  |  **{data.get('xp', 0)}** XP",
                inline=False
            )
        await ctx.send(embed=e)

    @commands.command(name="setlevel", help="(Admin) Definir le niveau d'un membre.")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def setlevel(self, ctx, membre: discord.Member, niveau: int):
        if not 1 <= niveau <= 1000:
            return await ctx.send(embed=discord.Embed(
                title="Erreur", description="Niveau entre 1 et 1000.", color=0xE74C3C
            ))
        d = self.user_data(membre.id)
        d["level"] = niveau
        d["xp"]    = 0
        await ctx.send(embed=discord.Embed(
            title="Succes",
            description=f"**{membre.display_name}** est maintenant niveau **{niveau}**.",
            color=0x2ECC71
        ))

    @commands.command(name="givexp", help="(Admin) Donner de l'XP a un membre.")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def givexp(self, ctx, membre: discord.Member, quantite: int):
        if quantite <= 0:
            return await ctx.send(embed=discord.Embed(
                title="Erreur", description="La quantite doit etre positive.", color=0xE74C3C
            ))
        d = self.user_data(membre.id)
        d["xp"] = d.get("xp", 0) + quantite
        await ctx.send(embed=discord.Embed(
            title="Succes",
            description=f"**{quantite}** XP accordes a **{membre.display_name}**.",
            color=0x2ECC71
        ))

    @commands.command(name="resetxp", help="(Admin) Remettre a zero le niveau et l'XP d'un membre.")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def resetxp(self, ctx, membre: discord.Member):
        d = self.user_data(membre.id)
        d["level"] = 1
        d["xp"]    = 0
        await ctx.send(embed=discord.Embed(
            title="Succes",
            description=f"Le niveau et l'XP de **{membre.display_name}** ont ete reinitialises.",
            color=0x2ECC71
        ))


async def setup(bot):
    await bot.add_cog(Levels(bot))
