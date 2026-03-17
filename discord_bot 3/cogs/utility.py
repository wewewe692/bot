"""
Utilitaires
-----------
ping, uptime, userinfo, serverinfo, avatar, botinfo,
remind, poll, embed, say, calc, invite,
membercount, roleinfo, channelinfo, color
"""

import discord
from discord.ext import commands
import datetime
import math
import platform


def _base(title, description, color):
    return discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.datetime.utcnow()
    )

def ok(desc):   return _base("Succes",      desc, 0x2ECC71)
def err(desc):  return _base("Erreur",      desc, 0xE74C3C)
def info(title, desc=""):
    return discord.Embed(title=title, description=desc, color=0x5865F2,
                         timestamp=datetime.datetime.utcnow())


class Utility(commands.Cog, name="Utilitaires"):
    """Outils pratiques d'information et de gestion."""

    def __init__(self, bot):
        self.bot = bot

    # ── PING ────────────────────────────────────────────────────────────────

    @commands.command(name="ping", help="Afficher la latence du bot.")
    async def ping(self, ctx):
        t1  = datetime.datetime.utcnow()
        msg = await ctx.send("Calcul...")
        t2  = datetime.datetime.utcnow()
        api = round(self.bot.latency * 1000)
        msg_lat = round((t2 - t1).total_seconds() * 1000)
        color = 0x2ECC71 if api < 100 else (0xF39C12 if api < 200 else 0xE74C3C)
        qualite = "Excellente" if api < 100 else ("Correcte" if api < 200 else "Mauvaise")
        e = discord.Embed(title="Ping", color=color, timestamp=datetime.datetime.utcnow())
        e.add_field(name="Latence API",     value=f"`{api} ms`",     inline=True)
        e.add_field(name="Latence message", value=f"`{msg_lat} ms`", inline=True)
        e.add_field(name="Qualite",         value=qualite,           inline=True)
        await msg.edit(content=None, embed=e)

    # ── UPTIME ──────────────────────────────────────────────────────────────

    @commands.command(name="uptime", help="Afficher depuis combien de temps le bot est en ligne.")
    async def uptime(self, ctx):
        delta  = datetime.datetime.utcnow() - self.bot.start_time
        h, rem = divmod(int(delta.total_seconds()), 3600)
        m, s   = divmod(rem, 60)
        j, h   = divmod(h, 24)
        e = info("Uptime du bot")
        e.add_field(name="Duree",       value=f"`{j}j {h}h {m}m {s}s`",                       inline=True)
        e.add_field(name="Demarre le",  value=f"<t:{int(self.bot.start_time.timestamp())}:F>", inline=True)
        await ctx.send(embed=e)

    # ── USERINFO ────────────────────────────────────────────────────────────

    @commands.command(name="userinfo", aliases=["ui", "profil"], help="Afficher les informations d'un membre.")
    @commands.guild_only()
    async def userinfo(self, ctx, membre: discord.Member = None):
        membre = membre or ctx.author
        roles  = [r.mention for r in reversed(membre.roles) if r != ctx.guild.default_role]
        statuts = {
            discord.Status.online:  "En ligne",
            discord.Status.idle:    "Inactif",
            discord.Status.dnd:     "Ne pas deranger",
            discord.Status.offline: "Hors ligne",
        }
        e = discord.Embed(
            title=f"Profil de {membre.display_name}",
            color=membre.color if membre.color.value else 0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_thumbnail(url=membre.display_avatar)
        e.add_field(name="Identifiant",   value=f"`{membre.id}`",                                    inline=True)
        e.add_field(name="Nom complet",   value=str(membre),                                         inline=True)
        e.add_field(name="Bot",           value="Oui" if membre.bot else "Non",                      inline=True)
        e.add_field(name="Compte cree",   value=f"<t:{int(membre.created_at.timestamp())}:R>",       inline=True)
        e.add_field(name="A rejoint le",  value=f"<t:{int(membre.joined_at.timestamp())}:R>",        inline=True)
        e.add_field(name="Statut",        value=statuts.get(membre.status, "Inconnu"),               inline=True)
        if roles:
            e.add_field(
                name=f"Roles ({len(roles)})",
                value=" ".join(roles[:15]) + (" ..." if len(roles) > 15 else ""),
                inline=False
            )
        e.set_footer(text=f"Demande par {ctx.author.display_name}")
        await ctx.send(embed=e)

    # ── SERVERINFO ──────────────────────────────────────────────────────────

    @commands.command(name="serverinfo", aliases=["si"], help="Afficher les informations du serveur.")
    @commands.guild_only()
    async def serverinfo(self, ctx):
        g      = ctx.guild
        texte  = sum(1 for c in g.channels if isinstance(c, discord.TextChannel))
        vocal  = sum(1 for c in g.channels if isinstance(c, discord.VoiceChannel))
        bots   = sum(1 for m in g.members if m.bot)
        humains = g.member_count - bots
        e = discord.Embed(
            title=g.name,
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        if g.icon:
            e.set_thumbnail(url=g.icon)
        if g.banner:
            e.set_image(url=g.banner)
        e.add_field(name="Identifiant",   value=f"`{g.id}`",                                   inline=True)
        e.add_field(name="Proprietaire",  value=g.owner.mention,                               inline=True)
        e.add_field(name="Cree le",       value=f"<t:{int(g.created_at.timestamp())}:R>",      inline=True)
        e.add_field(name="Membres",       value=f"{g.member_count} ({humains} humains, {bots} bots)", inline=True)
        e.add_field(name="Salons",        value=f"{texte} texte / {vocal} vocal",              inline=True)
        e.add_field(name="Roles",         value=str(len(g.roles)),                             inline=True)
        e.add_field(name="Emojis",        value=str(len(g.emojis)),                            inline=True)
        e.add_field(name="Boosts",        value=f"{g.premium_subscription_count} (Niveau {g.premium_tier})", inline=True)
        e.add_field(name="Verification",  value=str(g.verification_level).replace("_", " ").title(), inline=True)
        await ctx.send(embed=e)

    # ── AVATAR ──────────────────────────────────────────────────────────────

    @commands.command(name="avatar", aliases=["pfp"], help="Afficher l'avatar d'un membre en grand.")
    async def avatar(self, ctx, membre: discord.Member = None):
        membre = membre or ctx.author
        e = discord.Embed(
            title=f"Avatar de {membre.display_name}",
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_image(url=membre.display_avatar.url)
        e.description = (
            f"[PNG]({membre.display_avatar.replace(format='png').url})  |  "
            f"[JPG]({membre.display_avatar.replace(format='jpg').url})  |  "
            f"[WEBP]({membre.display_avatar.replace(format='webp').url})"
        )
        await ctx.send(embed=e)

    # ── BOTINFO ─────────────────────────────────────────────────────────────

    @commands.command(name="botinfo", aliases=["about"], help="Afficher les informations techniques du bot.")
    async def botinfo(self, ctx):
        delta  = datetime.datetime.utcnow() - self.bot.start_time
        h, rem = divmod(int(delta.total_seconds()), 3600)
        m, s   = divmod(rem, 60)
        j, h   = divmod(h, 24)
        e = discord.Embed(
            title=f"Informations — {self.bot.user.name}",
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_thumbnail(url=self.bot.user.display_avatar)
        e.add_field(name="Python",        value=platform.python_version(),            inline=True)
        e.add_field(name="discord.py",    value=discord.__version__,                  inline=True)
        e.add_field(name="Systeme",       value=platform.system(),                    inline=True)
        e.add_field(name="Serveurs",      value=str(len(self.bot.guilds)),            inline=True)
        e.add_field(name="Utilisateurs",  value=str(len(self.bot.users)),             inline=True)
        e.add_field(name="Ping",          value=f"{round(self.bot.latency*1000)} ms", inline=True)
        e.add_field(name="Uptime",        value=f"{j}j {h}h {m}m",                   inline=True)
        e.add_field(name="Commandes",     value=str(len(self.bot.commands)),          inline=True)
        await ctx.send(embed=e)

    # ── REMIND ──────────────────────────────────────────────────────────────

    @commands.command(name="remind", aliases=["rappel"], help="Creer un rappel personnalise.")
    async def remind(self, ctx, duree: str, *, message: str):
        units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
        try:
            secs = int(duree[:-1]) * units[duree[-1].lower()]
        except:
            return await ctx.send(embed=err(
                "Format de duree invalide.\n"
                "Exemples : `30s` `10m` `2h` `3d`"
            ))
        remind_time = datetime.datetime.utcnow() + datetime.timedelta(seconds=secs)
        self.bot.reminders.append({
            "user_id": ctx.author.id,
            "message": message,
            "time":    remind_time,
        })
        e = ok(
            f"Rappel cree !\n\n"
            f"Je vous enverrai un message en DM dans **{duree}**.\n"
            f"Message : *{message}*"
        )
        e.add_field(name="Date", value=f"<t:{int(remind_time.timestamp())}:F>", inline=False)
        await ctx.send(embed=e)

    # ── POLL ────────────────────────────────────────────────────────────────

    @commands.command(name="poll", aliases=["sondage"], help="Lancer un sondage avec plusieurs options.")
    @commands.guild_only()
    async def poll(self, ctx, question: str, *options):
        if len(options) < 2:
            return await ctx.send(embed=err(
                "Vous devez fournir au moins 2 options.\n"
                "Mettez la question et les options entre guillemets.\n"
                "Exemple : `!poll \"Votre question\" \"Option 1\" \"Option 2\"`"
            ))
        if len(options) > 10:
            return await ctx.send(embed=err("Maximum **10 options** par sondage."))
        nombres = ["1️⃣","2️⃣","3️⃣","4️⃣","5️⃣","6️⃣","7️⃣","8️⃣","9️⃣","🔟"]
        desc    = "\n\n".join(f"{nombres[i]}  **{opt}**" for i, opt in enumerate(options))
        e = discord.Embed(
            title=question,
            description=desc,
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_footer(text=f"Sondage lance par {ctx.author.display_name}")
        msg = await ctx.send(embed=e)
        for i in range(len(options)):
            await msg.add_reaction(nombres[i])

    # ── EMBED ───────────────────────────────────────────────────────────────

    @commands.command(name="embed", help="Envoyer un message formate dans un salon.")
    @commands.has_permissions(manage_messages=True)
    @commands.guild_only()
    async def embed_cmd(self, ctx, salon: discord.TextChannel, titre: str, *, contenu: str):
        e = discord.Embed(
            title=titre,
            description=contenu,
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_footer(text=f"Par {ctx.author.display_name}", icon_url=ctx.author.display_avatar)
        await salon.send(embed=e)
        await ctx.send(embed=ok(f"Message envoye dans {salon.mention}."), delete_after=4)

    # ── SAY ─────────────────────────────────────────────────────────────────

    @commands.command(name="say", aliases=["dire"], help="Faire dire un message au bot dans le salon actuel.")
    @commands.has_permissions(manage_messages=True)
    async def say(self, ctx, *, message: str):
        await ctx.message.delete()
        await ctx.send(message)

    # ── CALC ────────────────────────────────────────────────────────────────

    @commands.command(name="calc", aliases=["calcul"], help="Effectuer un calcul mathematique.")
    async def calc(self, ctx, *, expression: str):
        safe = expression.replace("^", "**")
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in safe):
            return await ctx.send(embed=err(
                "Expression invalide.\n"
                "Operateurs autorises : `+ - * / % ^ ( )`"
            ))
        try:
            result = eval(safe, {"__builtins__": {}, "math": math})
            e = info("Calculatrice")
            e.add_field(name="Expression", value=f"`{expression}`", inline=False)
            e.add_field(name="Resultat",   value=f"`{result}`",     inline=False)
            await ctx.send(embed=e)
        except Exception as ex:
            await ctx.send(embed=err(f"Erreur de calcul : {ex}"))

    # ── INVITE ──────────────────────────────────────────────────────────────

    @commands.command(name="invite", help="Obtenir le lien pour ajouter le bot a un serveur.")
    async def invite(self, ctx):
        perms = discord.Permissions(administrator=True)
        url   = discord.utils.oauth_url(self.bot.user.id, permissions=perms)
        e = discord.Embed(
            title="Inviter le bot",
            description=f"[Cliquez ici pour ajouter le bot a votre serveur.]({url})",
            color=0x5865F2
        )
        e.set_thumbnail(url=self.bot.user.display_avatar)
        await ctx.send(embed=e)

    # ── MEMBERCOUNT ─────────────────────────────────────────────────────────

    @commands.command(name="membercount", aliases=["membres"], help="Afficher le nombre de membres du serveur.")
    @commands.guild_only()
    async def membercount(self, ctx):
        g      = ctx.guild
        humains = sum(1 for m in g.members if not m.bot)
        bots   = sum(1 for m in g.members if m.bot)
        en_ligne = sum(1 for m in g.members if m.status != discord.Status.offline)
        e = info("Membres du serveur")
        e.add_field(name="Total",    value=f"**{g.member_count}**", inline=True)
        e.add_field(name="Humains",  value=f"**{humains}**",        inline=True)
        e.add_field(name="Bots",     value=f"**{bots}**",           inline=True)
        e.add_field(name="En ligne", value=f"**{en_ligne}**",       inline=True)
        await ctx.send(embed=e)

    # ── ROLEINFO ────────────────────────────────────────────────────────────

    @commands.command(name="roleinfo", aliases=["ri"], help="Afficher les informations d'un role.")
    @commands.guild_only()
    async def roleinfo(self, ctx, *, role: discord.Role):
        perms = [p.replace("_", " ").title() for p, v in role.permissions if v]
        e = discord.Embed(title=f"Role : {role.name}", color=role.color or discord.Color.default())
        e.add_field(name="Identifiant",   value=f"`{role.id}`",                               inline=True)
        e.add_field(name="Couleur",       value=str(role.color),                              inline=True)
        e.add_field(name="Membres",       value=str(len(role.members)),                       inline=True)
        e.add_field(name="Mentionnable",  value="Oui" if role.mentionable else "Non",         inline=True)
        e.add_field(name="Affiche seul",  value="Oui" if role.hoist else "Non",               inline=True)
        e.add_field(name="Cree le",       value=f"<t:{int(role.created_at.timestamp())}:R>",  inline=True)
        if perms:
            e.add_field(name="Permissions cles", value=", ".join(perms[:12]), inline=False)
        await ctx.send(embed=e)

    # ── CHANNELINFO ─────────────────────────────────────────────────────────

    @commands.command(name="channelinfo", aliases=["ci"], help="Afficher les informations d'un salon.")
    @commands.guild_only()
    async def channelinfo(self, ctx, salon: discord.TextChannel = None):
        salon = salon or ctx.channel
        e = info(f"Salon : #{salon.name}")
        e.add_field(name="Identifiant",  value=f"`{salon.id}`",                              inline=True)
        e.add_field(name="Categorie",    value=str(salon.category) or "Aucune",              inline=True)
        e.add_field(name="Cree le",      value=f"<t:{int(salon.created_at.timestamp())}:R>", inline=True)
        e.add_field(name="Slowmode",     value=f"{salon.slowmode_delay}s",                   inline=True)
        e.add_field(name="NSFW",         value="Oui" if salon.is_nsfw() else "Non",          inline=True)
        e.add_field(name="Position",     value=str(salon.position),                          inline=True)
        if salon.topic:
            e.add_field(name="Description", value=salon.topic, inline=False)
        await ctx.send(embed=e)

    # ── COLOR ───────────────────────────────────────────────────────────────

    @commands.command(name="color", aliases=["couleur"], help="Visualiser une couleur a partir de son code hexadecimal.")
    async def color(self, ctx, hex_code: str):
        hex_code = hex_code.strip("#")
        if len(hex_code) != 6:
            return await ctx.send(embed=err("Format invalide.\nExemple : `!color FF5733` ou `!color #FF5733`"))
        try:
            r = int(hex_code[0:2], 16)
            g = int(hex_code[2:4], 16)
            b = int(hex_code[4:6], 16)
        except ValueError:
            return await ctx.send(embed=err("Code hexadecimal invalide."))
        e = discord.Embed(
            title=f"Couleur #{hex_code.upper()}",
            description=f"HEX : `#{hex_code.upper()}`\nRGB : `({r}, {g}, {b})`",
            color=int(hex_code, 16)
        )
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Utility(bot))
