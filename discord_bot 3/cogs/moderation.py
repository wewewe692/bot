"""
Moderation
----------
ban, unban, kick, mute, unmute, warn, warnings,
clearwarns, clear, renew, lock, unlock, slowmode, nick,
role, voicekick, snipe
"""

import discord
from discord.ext import commands
import datetime


# ─── Helpers embed ──────────────────────────────────────────────────────────

def _base(title, description, color):
    return discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.datetime.utcnow()
    )

def ok(desc):   return _base("Succes",        desc, 0x2ECC71)
def err(desc):  return _base("Erreur",        desc, 0xE74C3C)
def info(desc): return _base("Information",   desc, 0x5865F2)
def warn(desc): return _base("Avertissement", desc, 0xF39C12)


class Moderation(commands.Cog, name="Moderation"):
    """Commandes de gestion et de moderation du serveur."""

    def __init__(self, bot):
        self.bot = bot

    # ── Helpers internes ────────────────────────────────────────────────────

    def _can_act(self, ctx, target):
        if target == ctx.guild.owner:
            return False, "Impossible d'agir sur le proprietaire du serveur."
        if target.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
            return False, "Ce membre a un role egal ou superieur au votre."
        if target.top_role >= ctx.guild.me.top_role:
            return False, "Ce membre a un role superieur au mien."
        return True, None

    def _parse_dur(self, s: str):
        units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
        try:
            return int(s[:-1]) * units[s[-1].lower()]
        except:
            return None

    async def _log(self, ctx, action, target, reason):
        cfg   = self.bot.configs.get(str(ctx.guild.id), {})
        ch_id = cfg.get("log_channel")
        if not ch_id:
            return
        ch = ctx.guild.get_channel(int(ch_id))
        if not ch:
            return
        colors = {"BAN": 0xE74C3C, "KICK": 0xE67E22, "MUTE": 0xF39C12, "WARN": 0xF1C40F}
        e = discord.Embed(
            title=f"Journal : {action}",
            color=colors.get(action, 0x95A5A6),
            timestamp=datetime.datetime.utcnow()
        )
        e.add_field(name="Membre",      value=f"{target.mention} (`{target}` — `{target.id}`)", inline=False)
        e.add_field(name="Moderateur",  value=f"{ctx.author.mention} (`{ctx.author}`)",          inline=False)
        e.add_field(name="Salon",       value=ctx.channel.mention,                               inline=False)
        e.add_field(name="Raison",      value=reason,                                            inline=False)
        e.set_thumbnail(url=target.display_avatar)
        await ch.send(embed=e)

    # ── BAN ─────────────────────────────────────────────────────────────────

    @commands.command(name="ban", help="Bannir definitivement un membre du serveur.")
    @commands.has_permissions(ban_members=True)
    @commands.guild_only()
    async def ban(self, ctx, membre: discord.Member, *, raison: str = "Aucune raison precisee"):
        ok_flag, msg = self._can_act(ctx, membre)
        if not ok_flag:
            return await ctx.send(embed=err(msg))
        try:
            await membre.send(embed=_base(
                f"Vous avez ete banni de {ctx.guild.name}",
                f"Raison : {raison}\nModerateur : {ctx.author}",
                0xE74C3C
            ))
        except:
            pass
        await membre.ban(reason=f"{ctx.author} : {raison}", delete_message_days=0)
        await ctx.send(embed=ok(f"**{membre}** a ete banni.\nRaison : {raison}"))
        await self._log(ctx, "BAN", membre, raison)

    # ── UNBAN ───────────────────────────────────────────────────────────────

    @commands.command(name="unban", help="Lever le ban d'un utilisateur.")
    @commands.has_permissions(ban_members=True)
    @commands.guild_only()
    async def unban(self, ctx, *, utilisateur: str):
        bans  = [entry async for entry in ctx.guild.bans()]
        found = next(
            (e.user for e in bans if str(e.user) == utilisateur or str(e.user.id) == utilisateur),
            None
        )
        if not found:
            return await ctx.send(embed=err(f"Aucun ban trouve pour `{utilisateur}`.\nFormat : `Nom#0000` ou ID."))
        await ctx.guild.unban(found)
        await ctx.send(embed=ok(f"**{found}** a ete debanni."))

    # ── KICK ────────────────────────────────────────────────────────────────

    @commands.command(name="kick", help="Expulser un membre du serveur (il peut revenir).")
    @commands.has_permissions(kick_members=True)
    @commands.guild_only()
    async def kick(self, ctx, membre: discord.Member, *, raison: str = "Aucune raison precisee"):
        ok_flag, msg = self._can_act(ctx, membre)
        if not ok_flag:
            return await ctx.send(embed=err(msg))
        try:
            await membre.send(embed=_base(
                f"Vous avez ete expulse de {ctx.guild.name}",
                f"Raison : {raison}",
                0xE67E22
            ))
        except:
            pass
        await membre.kick(reason=f"{ctx.author} : {raison}")
        await ctx.send(embed=ok(f"**{membre}** a ete expulse.\nRaison : {raison}"))
        await self._log(ctx, "KICK", membre, raison)

    # ── MUTE ────────────────────────────────────────────────────────────────

    @commands.command(name="mute", help="Rendre un membre muet temporairement (timeout).")
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def mute(self, ctx, membre: discord.Member, duree: str = "10m", *, raison: str = "Aucune raison"):
        ok_flag, msg = self._can_act(ctx, membre)
        if not ok_flag:
            return await ctx.send(embed=err(msg))
        secs = self._parse_dur(duree)
        if secs is None:
            return await ctx.send(embed=err(
                "Format de duree invalide.\n"
                "Exemples valides : `30s` `10m` `2h` `1d`"
            ))
        until = datetime.datetime.utcnow() + datetime.timedelta(seconds=secs)
        await membre.timeout(until, reason=raison)
        await ctx.send(embed=ok(f"**{membre}** est mute pour **{duree}**.\nRaison : {raison}"))
        await self._log(ctx, "MUTE", membre, f"{raison} ({duree})")

    # ── UNMUTE ──────────────────────────────────────────────────────────────

    @commands.command(name="unmute", help="Retirer le mute d'un membre.")
    @commands.has_permissions(moderate_members=True)
    @commands.guild_only()
    async def unmute(self, ctx, membre: discord.Member):
        await membre.timeout(None)
        await ctx.send(embed=ok(f"**{membre}** peut de nouveau parler."))

    # ── WARN ────────────────────────────────────────────────────────────────

    @commands.command(name="warn", help="Donner un avertissement a un membre.")
    @commands.has_permissions(manage_messages=True)
    @commands.guild_only()
    async def warn(self, ctx, membre: discord.Member, *, raison: str = "Aucune raison"):
        gid = str(ctx.guild.id)
        uid = str(membre.id)
        self.bot.warnings.setdefault(gid, {}).setdefault(uid, [])
        self.bot.warnings[gid][uid].append({
            "raison": raison,
            "mod":    str(ctx.author),
            "date":   str(datetime.datetime.utcnow())[:19],
        })
        count = len(self.bot.warnings[gid][uid])
        try:
            await membre.send(embed=_base(
                f"Avertissement — {ctx.guild.name}",
                f"Raison : {raison}\nTotal : {count}/5",
                0xF1C40F
            ))
        except:
            pass
        await ctx.send(embed=warn(
            f"**{membre}** a recu un avertissement ({count}/5).\nRaison : {raison}"
        ))
        # Sanctions automatiques
        if count >= 5:
            await membre.ban(reason="5 avertissements accumules")
            await ctx.send(embed=_base(
                "Sanction automatique — Ban",
                f"**{membre}** a ete banni apres 5 avertissements.",
                0xE74C3C
            ))
        elif count >= 3:
            until = datetime.datetime.utcnow() + datetime.timedelta(hours=1)
            await membre.timeout(until, reason="3 avertissements accumules")
            await ctx.send(embed=_base(
                "Sanction automatique — Mute",
                f"**{membre}** a ete mute 1h apres 3 avertissements.",
                0xF39C12
            ))
        await self._log(ctx, "WARN", membre, raison)

    # ── WARNINGS ────────────────────────────────────────────────────────────

    @commands.command(name="warnings", aliases=["warns", "infractions"], help="Voir les avertissements d'un membre.")
    @commands.guild_only()
    async def warnings(self, ctx, membre: discord.Member = None):
        membre = membre or ctx.author
        warns  = self.bot.warnings.get(str(ctx.guild.id), {}).get(str(membre.id), [])
        if not warns:
            return await ctx.send(embed=ok(f"**{membre}** n'a aucun avertissement."))
        e = discord.Embed(
            title=f"Avertissements de {membre.display_name}",
            color=0xF1C40F,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_thumbnail(url=membre.display_avatar)
        for i, w in enumerate(warns, 1):
            e.add_field(
                name=f"Avertissement #{i} — {w['date']}",
                value=f"Raison : {w['raison']}\nPar : {w['mod']}",
                inline=False
            )
        e.set_footer(text=f"Total : {len(warns)}/5")
        await ctx.send(embed=e)

    # ── CLEARWARNS ──────────────────────────────────────────────────────────

    @commands.command(name="clearwarns", aliases=["resetwarns"], help="Effacer tous les avertissements d'un membre.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def clearwarns(self, ctx, membre: discord.Member):
        self.bot.warnings.get(str(ctx.guild.id), {}).pop(str(membre.id), None)
        await ctx.send(embed=ok(f"Tous les avertissements de **{membre}** ont ete effaces."))

    # ── PURGE ───────────────────────────────────────────────────────────────

    @commands.command(name="clear", aliases=["purge"], help="Supprimer un nombre de messages dans le salon.")
    @commands.has_permissions(manage_messages=True)
    @commands.guild_only()
    async def clear(self, ctx, nombre: int = None, membre: discord.Member = None):
        if nombre is None:
            prefix = await self.bot._prefix(self.bot, ctx.message)
            return await ctx.send(embed=_base(
                "Comment utiliser !clear",
                f"**Usage :** `{prefix}clear <nombre> [@membre]`\n\n"
                f"**Exemples :**\n"
                f"`{prefix}clear 50` — supprime les 50 derniers messages\n"
                f"`{prefix}clear 20 @Pseudo` — supprime 20 messages de ce membre\n\n"
                f"**Limite :** entre **1** et **500** messages.",
                0x5865F2
            ), delete_after=10)
        if not 1 <= nombre <= 500:
            prefix = await self.bot._prefix(self.bot, ctx.message)
            return await ctx.send(embed=_base(
                "Nombre invalide",
                f"Le nombre doit etre entre **1** et **500**.\n\n"
                f"**Exemple correct :** `{prefix}clear 50`",
                0xE74C3C
            ), delete_after=6)
        await ctx.message.delete()
        check   = (lambda m: m.author == membre) if membre else None
        deleted = await ctx.channel.purge(limit=nombre, check=check)
        msg = await ctx.send(embed=ok(
            f"**{len(deleted)}** message(s) supprime(s)"
            + (f" de **{membre.display_name}**" if membre else "") + "."
        ))
        await msg.delete(delay=4)

    # ── RENEW ────────────────────────────────────────────────────────────────

    @commands.command(name="renew", help="Reinitialiser un salon (supprime et recrée avec les memes parametres).")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def renew(self, ctx, salon: discord.TextChannel = None):
        salon = salon or ctx.channel
        try:
            nouveau = await salon.clone(reason=f"Reinitialisation par {ctx.author}")
            await nouveau.edit(position=salon.position)
            await salon.delete(reason=f"Reinitialisation par {ctx.author}")
            e = discord.Embed(
                title="Salon reinitialise",
                description=(
                    f"Le salon **#{nouveau.name}** a ete reinitialise avec succes.\n"
                    f"Tous les messages ont ete supprimes."
                ),
                color=0x2ECC71,
                timestamp=datetime.datetime.utcnow()
            )
            e.set_footer(text=f"Reinitialise par {ctx.author}")
            await nouveau.send(embed=e)
        except discord.Forbidden:
            await ctx.send(embed=_base(
                "Permission manquante",
                "Je n'ai pas la permission de gerer ce salon.\n\n"
                "Assurez-vous que le bot a le droit **Gerer les salons**.",
                0xE74C3C
            ), delete_after=8)

    # ── LOCK / UNLOCK ───────────────────────────────────────────────────────

    @commands.command(name="lock", help="Interdire l'envoi de messages dans un salon.")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def lock(self, ctx, salon: discord.TextChannel = None):
        salon = salon or ctx.channel
        await salon.set_permissions(ctx.guild.default_role, send_messages=False)
        await salon.send(embed=_base(
            "Salon verrouille",
            f"Ce salon a ete verrouille par {ctx.author.mention}.",
            0xE74C3C
        ))

    @commands.command(name="unlock", help="Autoriser a nouveau l'envoi de messages dans un salon.")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def unlock(self, ctx, salon: discord.TextChannel = None):
        salon = salon or ctx.channel
        await salon.set_permissions(ctx.guild.default_role, send_messages=True)
        await salon.send(embed=ok(f"Salon deverrouille par {ctx.author.mention}."))

    # ── SLOWMODE ────────────────────────────────────────────────────────────

    @commands.command(name="slowmode", help="Regler le delai entre les messages d'un salon.")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def slowmode(self, ctx, secondes: int = 0):
        if not 0 <= secondes <= 21600:
            return await ctx.send(embed=err("Valeur entre **0** (desactiver) et **21600** secondes."))
        await ctx.channel.edit(slowmode_delay=secondes)
        if secondes == 0:
            await ctx.send(embed=ok("Slowmode desactive."))
        else:
            await ctx.send(embed=ok(f"Slowmode regle sur **{secondes}** secondes."))

    # ── NICK ────────────────────────────────────────────────────────────────

    @commands.command(name="nick", help="Changer le surnom d'un membre sur le serveur.")
    @commands.has_permissions(manage_nicknames=True)
    @commands.guild_only()
    async def nick(self, ctx, membre: discord.Member, *, surnom: str = None):
        ancien = membre.display_name
        await membre.edit(nick=surnom)
        nouveau = surnom or membre.name
        await ctx.send(embed=ok(f"Surnom modifie : **{ancien}** → **{nouveau}**"))

    # ── ROLE ────────────────────────────────────────────────────────────────

    @commands.command(name="role", help="Ajouter ou retirer un role a un membre.")
    @commands.has_permissions(manage_roles=True)
    @commands.guild_only()
    async def role(self, ctx, membre: discord.Member, *, role: discord.Role):
        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.send(embed=err("Je ne peux pas gerer ce role (trop haut dans la hierarchie)."))
        if role in membre.roles:
            await membre.remove_roles(role)
            await ctx.send(embed=ok(f"Role **{role.name}** retire de **{membre.display_name}**."))
        else:
            await membre.add_roles(role)
            await ctx.send(embed=ok(f"Role **{role.name}** attribue a **{membre.display_name}**."))

    # ── VOICEKICK ───────────────────────────────────────────────────────────

    @commands.command(name="voicekick", aliases=["vkick"], help="Expulser un membre d'un salon vocal.")
    @commands.has_permissions(move_members=True)
    @commands.guild_only()
    async def voicekick(self, ctx, membre: discord.Member):
        if not membre.voice:
            return await ctx.send(embed=err(f"**{membre.display_name}** n'est pas dans un salon vocal."))
        await membre.move_to(None)
        await ctx.send(embed=ok(f"**{membre.display_name}** a ete expulse du salon vocal."))

    # ── SNIPE ───────────────────────────────────────────────────────────────

    @commands.command(name="snipe", help="Afficher le dernier message supprime dans ce salon.")
    @commands.has_permissions(manage_messages=True)
    async def snipe(self, ctx):
        cached = self.bot.snipe_cache.get(ctx.channel.id)
        if not cached:
            return await ctx.send(embed=info("Aucun message supprime recemment dans ce salon."))
        e = discord.Embed(
            description=cached["content"],
            color=0x5865F2,
            timestamp=cached["time"]
        )
        e.set_author(name=cached["author"], icon_url=cached["avatar"])
        e.set_footer(text="Message supprime")
        await ctx.send(embed=e)

    # ── Erreurs de commandes ─────────────────────────────────────────────────

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        prefix = await self.bot._prefix(self.bot, ctx.message)

        # Usages detailles par commande
        USAGES = {
            "ban":         f"`{prefix}ban @membre [raison]`\nEx: `{prefix}ban @Pseudo comportement inapproprie`",
            "unban":       f"`{prefix}unban Nom#0000` ou `{prefix}unban ID`\nEx: `{prefix}unban Pseudo#1234`",
            "kick":        f"`{prefix}kick @membre [raison]`\nEx: `{prefix}kick @Pseudo non-respect des regles`",
            "mute":        f"`{prefix}mute @membre <duree> [raison]`\nDurees valides : `30s` `10m` `2h` `1d`\nEx: `{prefix}mute @Pseudo 30m spam`",
            "unmute":      f"`{prefix}unmute @membre`\nEx: `{prefix}unmute @Pseudo`",
            "warn":        f"`{prefix}warn @membre [raison]`\nEx: `{prefix}warn @Pseudo premiere infraction`",
            "warnings":    f"`{prefix}warnings [@membre]`\nEx: `{prefix}warnings @Pseudo`",
            "clearwarns":  f"`{prefix}clearwarns @membre`\nEx: `{prefix}clearwarns @Pseudo`",
            "clear":       f"`{prefix}clear <nombre> [@membre]`\nEx: `{prefix}clear 50` ou `{prefix}clear 20 @Pseudo`",
            "purge":       f"`{prefix}clear <nombre> [@membre]`\nEx: `{prefix}clear 50` ou `{prefix}clear 20 @Pseudo`",
            "renew":       f"`{prefix}renew [#salon]`\nEx: `{prefix}renew` ou `{prefix}renew #general`",
            "lock":        f"`{prefix}lock [#salon]`\nEx: `{prefix}lock` ou `{prefix}lock #annonces`",
            "unlock":      f"`{prefix}unlock [#salon]`\nEx: `{prefix}unlock` ou `{prefix}unlock #general`",
            "slowmode":    f"`{prefix}slowmode <secondes>`\n0 pour desactiver. Max : 21600\nEx: `{prefix}slowmode 5` ou `{prefix}slowmode 0`",
            "nick":        f"`{prefix}nick @membre [surnom]`\nLaissez vide pour retirer le surnom.\nEx: `{prefix}nick @Pseudo NouveauNom`",
            "role":        f"`{prefix}role @membre @role`\nEx: `{prefix}role @Pseudo @Membre`",
            "voicekick":   f"`{prefix}voicekick @membre`\nEx: `{prefix}voicekick @Pseudo`",
            "snipe":       f"`{prefix}snipe`\nAffiche le dernier message supprime dans ce salon.",
        }

        cmd_name = ctx.command.name if ctx.command else ""
        usage = USAGES.get(cmd_name, f"`{prefix}help {cmd_name}` pour voir l'usage complet.")

        if isinstance(error, commands.MissingPermissions):
            await ctx.send(embed=_base(
                "Permission manquante",
                f"Vous n'avez pas la permission d'utiliser cette commande.\n\n"
                f"**Usage :** {usage}",
                0xE74C3C
            ), delete_after=8)
        elif isinstance(error, commands.MemberNotFound):
            await ctx.send(embed=_base(
                "Membre introuvable",
                f"Impossible de trouver ce membre. Mentionnez-le avec @ ou utilisez son ID.\n\n"
                f"**Usage :** {usage}",
                0xE74C3C
            ), delete_after=8)
        elif isinstance(error, commands.RoleNotFound):
            await ctx.send(embed=_base(
                "Role introuvable",
                f"Ce role n'existe pas. Mentionnez-le avec @ ou verifiez son nom.\n\n"
                f"**Usage :** {usage}",
                0xE74C3C
            ), delete_after=8)
        elif isinstance(error, commands.ChannelNotFound):
            await ctx.send(embed=_base(
                "Salon introuvable",
                f"Ce salon n'existe pas. Mentionnez-le avec # ou verifiez son nom.\n\n"
                f"**Usage :** {usage}",
                0xE74C3C
            ), delete_after=8)
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(embed=_base(
                f"Argument manquant : `{error.param.name}`",
                f"Il manque un argument obligatoire.\n\n"
                f"**Usage correct :** {usage}",
                0xE74C3C
            ), delete_after=10)
        elif isinstance(error, commands.BadArgument):
            await ctx.send(embed=_base(
                "Argument invalide",
                f"Un argument n'a pas le bon format.\n\n"
                f"**Usage correct :** {usage}",
                0xE74C3C
            ), delete_after=10)
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(embed=_base(
                "Commande en cooldown",
                f"Reessayez dans **{error.retry_after:.0f} secondes**.",
                0xF39C12
            ), delete_after=5)
        elif isinstance(error, commands.BotMissingPermissions):
            await ctx.send(embed=_base(
                "Permission manquante pour le bot",
                f"Je n'ai pas les droits necessaires pour executer cette action.\n"
                f"Verifiez les permissions du bot sur ce serveur.",
                0xE74C3C
            ), delete_after=8)
        elif isinstance(error, commands.NoPrivateMessage):
            await ctx.send(embed=_base(
                "Commande indisponible",
                "Cette commande ne peut pas etre utilisee en message prive.",
                0xE74C3C
            ), delete_after=5)
        elif isinstance(error, commands.CommandNotFound):
            pass


async def setup(bot):
    await bot.add_cog(Moderation(bot))
