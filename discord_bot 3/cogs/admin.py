"""
Administration
--------------
Configuration : prefix, setlog, setwelcome, setleave, autorole,
                addcmd, delcmd, listcmds, config
Giveaways     : gcreate, gend, greroll, glist
Tickets       : setuptickets, close, adduser, removeuser
AutoMod       : automod (status / on / off)
"""

import discord
from discord.ext import commands
import datetime
import asyncio
import random
import re


# ─── Helpers embed ──────────────────────────────────────────────────────────

def _base(title, description, color):
    return discord.Embed(title=title, description=description, color=color,
                         timestamp=datetime.datetime.utcnow())

def ok(desc):  return _base("Succes", desc, 0x2ECC71)
def err(desc): return _base("Erreur", desc, 0xE74C3C)

LIEN_INVITE = re.compile(r"(discord\.gg|discord\.com/invite)/[a-zA-Z0-9]+", re.IGNORECASE)


def _parse_duree(s: str):
    units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    try:
        return int(s[:-1]) * units[s[-1].lower()]
    except:
        return None


# ─── Vues UI (boutons) ──────────────────────────────────────────────────────

class TicketOuvrirVue(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Ouvrir un ticket", style=discord.ButtonStyle.green, custom_id="ticket_ouvrir")
    async def ouvrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild   = interaction.guild
        nom_ch  = f"ticket-{interaction.user.name.lower()[:20]}"
        existant = discord.utils.get(guild.channels, name=nom_ch)
        if existant:
            return await interaction.response.send_message(
                f"Vous avez deja un ticket ouvert : {existant.mention}", ephemeral=True
            )
        categorie = discord.utils.get(guild.categories, name="Tickets")
        if not categorie:
            categorie = await guild.create_category("Tickets")
        permissions = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user:   discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me:           discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }
        # Donne acces aux moderateurs si le role existe
        for nom_role in ("Moderateur", "Moderator", "Staff", "Admin"):
            r = discord.utils.get(guild.roles, name=nom_role)
            if r:
                permissions[r] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
                break
        salon = await categorie.create_text_channel(nom_ch, overwrites=permissions)
        e = discord.Embed(
            title="Ticket ouvert",
            description=(
                f"Bienvenue {interaction.user.mention}.\n\n"
                "Decrivez votre probleme en detail et un membre du staff vous repondra dans les plus brefs delais.\n\n"
                "Pour fermer ce ticket, utilisez le bouton ci-dessous ou la commande `!close`."
            ),
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        e.set_footer(text=f"Ticket de {interaction.user}")
        await salon.send(embed=e, view=TicketFermerVue())
        await interaction.response.send_message(f"Ticket cree : {salon.mention}", ephemeral=True)


class TicketFermerVue(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Fermer le ticket", style=discord.ButtonStyle.red, custom_id="ticket_fermer")
    async def fermer(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not (interaction.user.guild_permissions.manage_channels or
                interaction.channel.name.startswith("ticket-")):
            return await interaction.response.send_message("Permission insuffisante.", ephemeral=True)
        await interaction.response.send_message("Fermeture du ticket dans 5 secondes...")
        await asyncio.sleep(5)
        await interaction.channel.delete()


# ─── Cog ────────────────────────────────────────────────────────────────────

class Admin(commands.Cog, name="Administration"):
    """Configuration du serveur, giveaways, tickets et moderation automatique."""

    def __init__(self, bot):
        self.bot          = bot
        self._spam_count  = {}  # {user_id: [timestamps]}
        self._spam_warns  = {}  # {user_id: int}

    # ═══ CONFIGURATION ═══════════════════════════════════════════════════════

    @commands.command(name="prefix", help="Changer le prefixe du bot sur ce serveur.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def prefix(self, ctx, nouveau: str):
        if len(nouveau) > 5:
            return await ctx.send(embed=err("Le prefixe ne peut pas depasser **5 caracteres**."))
        self.bot.prefixes[str(ctx.guild.id)] = nouveau
        await ctx.send(embed=ok(f"Nouveau prefixe : `{nouveau}`"))

    @commands.command(name="setlog", help="Definir le salon ou les logs de moderation seront envoyes.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def setlog(self, ctx, salon: discord.TextChannel):
        self.bot.configs.setdefault(str(ctx.guild.id), {})["log_channel"] = salon.id
        await ctx.send(embed=ok(f"Les logs seront envoyes dans {salon.mention}."))

    @commands.command(name="setwelcome", help="Configurer le message de bienvenue des nouveaux membres.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def setwelcome(self, ctx, salon: discord.TextChannel, *, message: str = None):
        cfg = self.bot.configs.setdefault(str(ctx.guild.id), {})
        cfg["welcome_channel"] = salon.id
        cfg["welcome_message"] = message or "Bienvenue {member} sur **{server}** ! Tu es le membre **#{count}**."
        await ctx.send(embed=ok(
            f"Message de bienvenue configure dans {salon.mention}.\n\n"
            f"Variables disponibles : `{{member}}` `{{server}}` `{{count}}`"
        ))

    @commands.command(name="setleave", help="Configurer le message affiche quand un membre quitte le serveur.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def setleave(self, ctx, salon: discord.TextChannel, *, message: str = None):
        cfg = self.bot.configs.setdefault(str(ctx.guild.id), {})
        cfg["leave_channel"] = salon.id
        cfg["leave_message"] = message or "**{member}** a quitte le serveur."
        await ctx.send(embed=ok(f"Message de depart configure dans {salon.mention}."))

    @commands.command(name="autorole", help="Attribuer automatiquement un role aux nouveaux membres.")
    @commands.has_permissions(manage_roles=True, manage_guild=True)
    @commands.guild_only()
    async def autorole(self, ctx, role: discord.Role = None):
        cfg = self.bot.configs.setdefault(str(ctx.guild.id), {})
        if role is None:
            cfg.pop("autorole", None)
            return await ctx.send(embed=ok("Auto-role desactive."))
        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.send(embed=err("Je ne peux pas attribuer ce role (trop haut dans la hierarchie)."))
        cfg["autorole"] = role.id
        await ctx.send(embed=ok(f"Le role **{role.name}** sera attribue a chaque nouveau membre."))

    @commands.command(name="addcmd", help="Creer une commande personnalisee qui repond un texte fixe.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def addcmd(self, ctx, nom: str, *, reponse: str):
        self.bot.custom_commands.setdefault(str(ctx.guild.id), {})[nom.lower()] = reponse
        await ctx.send(embed=ok(f"Commande `{nom}` creee. Utilisez `!{nom}` pour la tester."))

    @commands.command(name="delcmd", help="Supprimer une commande personnalisee.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def delcmd(self, ctx, nom: str):
        gcmds = self.bot.custom_commands.get(str(ctx.guild.id), {})
        if nom.lower() not in gcmds:
            return await ctx.send(embed=err(f"La commande `{nom}` n'existe pas."))
        del gcmds[nom.lower()]
        await ctx.send(embed=ok(f"Commande `{nom}` supprimee."))

    @commands.command(name="listcmds", aliases=["cmds"], help="Lister toutes les commandes personnalisees du serveur.")
    @commands.guild_only()
    async def listcmds(self, ctx):
        cmds = self.bot.custom_commands.get(str(ctx.guild.id), {})
        if not cmds:
            return await ctx.send(embed=discord.Embed(
                title="Commandes personnalisees",
                description="Aucune commande personnalisee. Utilisez `!addcmd` pour en creer.",
                color=0x5865F2
            ))
        e = discord.Embed(
            title="Commandes personnalisees",
            description="\n".join(
                f"`!{n}` — {r[:80]}{'...' if len(r) > 80 else ''}" for n, r in cmds.items()
            ),
            color=0x5865F2
        )
        await ctx.send(embed=e)

    @commands.command(name="config", aliases=["settings"], help="Afficher la configuration actuelle du serveur.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def config(self, ctx):
        cfg    = self.bot.configs.get(str(ctx.guild.id), {})
        prefix = self.bot.prefixes.get(str(ctx.guild.id), "!")
        log_ch      = ctx.guild.get_channel(cfg.get("log_channel",      0))
        welcome_ch  = ctx.guild.get_channel(cfg.get("welcome_channel",  0))
        leave_ch    = ctx.guild.get_channel(cfg.get("leave_channel",    0))
        ar          = ctx.guild.get_role(cfg.get("autorole",            0))
        automod_cfg = cfg.get("automod", {})
        nb_cmds     = len(self.bot.custom_commands.get(str(ctx.guild.id), {}))
        e = discord.Embed(
            title=f"Configuration de {ctx.guild.name}",
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        if ctx.guild.icon:
            e.set_thumbnail(url=ctx.guild.icon)
        e.add_field(name="Prefixe",           value=f"`{prefix}`",                                    inline=True)
        e.add_field(name="Salon de logs",      value=log_ch.mention if log_ch else "Non configure",   inline=True)
        e.add_field(name="Bienvenue",          value=welcome_ch.mention if welcome_ch else "Non configure", inline=True)
        e.add_field(name="Depart",             value=leave_ch.mention if leave_ch else "Non configure", inline=True)
        e.add_field(name="Auto-role",          value=ar.mention if ar else "Non configure",           inline=True)
        e.add_field(name="Cmds personnalisees",value=str(nb_cmds),                                    inline=True)
        e.add_field(
            name="AutoMod",
            value=(
                f"Anti-Spam : {'Actif' if automod_cfg.get('anti_spam', True) else 'Inactif'}\n"
                f"Anti-Invitations : {'Actif' if automod_cfg.get('anti_invites', True) else 'Inactif'}\n"
                f"Anti-Majuscules : {'Actif' if automod_cfg.get('anti_caps', True) else 'Inactif'}\n"
                f"Anti-Gros mots : {'Actif' if automod_cfg.get('anti_badwords', False) else 'Inactif'}"
            ),
            inline=False
        )
        await ctx.send(embed=e)

    # ═══ WELCOME / LEAVE ════════════════════════════════════════════════════

    @commands.Cog.listener()
    async def on_member_join(self, member):
        cfg = self.bot.configs.get(str(member.guild.id), {})
        if "autorole" in cfg:
            role = member.guild.get_role(cfg["autorole"])
            if role:
                try:
                    await member.add_roles(role)
                except:
                    pass
        if "welcome_channel" in cfg:
            ch = member.guild.get_channel(cfg["welcome_channel"])
            if ch:
                msg = cfg.get("welcome_message", "Bienvenue {member} sur **{server}** !")
                msg = msg.replace("{member}", member.mention)
                msg = msg.replace("{server}", member.guild.name)
                msg = msg.replace("{count}", str(member.guild.member_count))
                e = discord.Embed(description=msg, color=0x2ECC71, timestamp=datetime.datetime.utcnow())
                e.set_author(name=str(member), icon_url=member.display_avatar)
                e.set_thumbnail(url=member.display_avatar)
                e.set_footer(text=f"Membre #{member.guild.member_count}")
                await ch.send(embed=e)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        cfg = self.bot.configs.get(str(member.guild.id), {})
        if "leave_channel" in cfg:
            ch = member.guild.get_channel(cfg["leave_channel"])
            if ch:
                msg = cfg.get("leave_message", "**{member}** a quitte le serveur.")
                msg = msg.replace("{member}", str(member))
                msg = msg.replace("{server}", member.guild.name)
                e = discord.Embed(description=msg, color=0x95A5A6, timestamp=datetime.datetime.utcnow())
                e.set_author(name=str(member), icon_url=member.display_avatar)
                await ch.send(embed=e)

    # ═══ GIVEAWAYS ══════════════════════════════════════════════════════════

    @commands.command(name="gcreate", aliases=["giveaway", "gstart"], help="Lancer un giveaway avec duree et nombre de gagnants.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def gcreate(self, ctx, duree: str, gagnants: int, *, prix: str):
        secs = _parse_duree(duree)
        if secs is None:
            return await ctx.send(embed=err("Duree invalide. Exemples : `30m` `2h` `1d`"))
        if not 1 <= gagnants <= 20:
            return await ctx.send(embed=err("Le nombre de gagnants doit etre entre **1** et **20**."))
        fin = datetime.datetime.utcnow() + datetime.timedelta(seconds=secs)
        e = discord.Embed(
            title=f"Giveaway — {prix}",
            description=(
                f"Reagissez avec la reaction pour participer !\n\n"
                f"**Prix :** {prix}\n"
                f"**Gagnants :** {gagnants}\n"
                f"**Fin :** <t:{int(fin.timestamp())}:R>\n"
                f"**Lance par :** {ctx.author.mention}"
            ),
            color=0x9B59B6,
            timestamp=fin
        )
        e.set_footer(text=f"Fin le {fin.strftime('%d/%m/%Y a %H:%M')} UTC")
        msg = await ctx.send(embed=e)
        await msg.add_reaction("🎉")
        self.bot.giveaways[msg.id] = {
            "prix":       prix,
            "gagnants":   gagnants,
            "end_time":   fin,
            "channel_id": ctx.channel.id,
            "ended":      False,
        }
        try:
            await ctx.message.delete()
        except:
            pass

    @commands.command(name="gend", help="Terminer un giveaway avant sa fin. Usage: !gend <ID du message>")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def gend(self, ctx, message_id: int):
        if message_id not in self.bot.giveaways:
            return await ctx.send(embed=err("Giveaway introuvable. Verifiez l'ID du message."))
        self.bot.giveaways[message_id]["end_time"] = datetime.datetime.utcnow()
        await ctx.send(embed=ok("Giveaway termine manuellement. Le resultat sera affiche sous peu."))

    @commands.command(name="greroll", help="Retirer un nouveau gagnant pour un giveaway termine. Usage: !greroll <ID du message>")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def greroll(self, ctx, message_id: int):
        if message_id not in self.bot.giveaways:
            return await ctx.send(embed=err("Giveaway introuvable."))
        data = self.bot.giveaways[message_id]
        try:
            channel = self.bot.get_channel(data["channel_id"])
            msg     = await channel.fetch_message(message_id)
            for rxn in msg.reactions:
                users = [u async for u in rxn.users() if not u.bot]
                if users:
                    gagnant = random.choice(users)
                    await ctx.send(embed=ok(
                        f"Nouveau gagnant de **{data['prix']}** : {gagnant.mention} !"
                    ))
                    return
            await ctx.send(embed=err("Aucun participant dans ce giveaway."))
        except Exception as ex:
            await ctx.send(embed=err(str(ex)))

    @commands.command(name="glist", help="Afficher tous les giveaways actifs sur ce serveur.")
    @commands.guild_only()
    async def glist(self, ctx):
        ch_ids  = {c.id for c in ctx.guild.channels}
        actifs  = {
            mid: d for mid, d in self.bot.giveaways.items()
            if d["channel_id"] in ch_ids and not d.get("ended")
        }
        if not actifs:
            return await ctx.send(embed=discord.Embed(
                title="Giveaways", description="Aucun giveaway actif sur ce serveur.", color=0x5865F2
            ))
        e = discord.Embed(title="Giveaways actifs", color=0x9B59B6, timestamp=datetime.datetime.utcnow())
        for mid, d in list(actifs.items())[:10]:
            ch = self.bot.get_channel(d["channel_id"])
            e.add_field(
                name=d["prix"],
                value=(
                    f"Salon : {ch.mention if ch else '?'}\n"
                    f"Fin : <t:{int(d['end_time'].timestamp())}:R>\n"
                    f"Gagnants : {d['gagnants']}"
                ),
                inline=False
            )
        await ctx.send(embed=e)

    # ═══ TICKETS ════════════════════════════════════════════════════════════

    @commands.command(name="setuptickets", help="Installer le panneau de tickets dans un salon.")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def setuptickets(self, ctx, salon: discord.TextChannel = None):
        salon = salon or ctx.channel
        e = discord.Embed(
            title="Support — Tickets",
            description=(
                "Vous avez besoin d'aide ou vous souhaitez contacter le staff ?\n\n"
                "Cliquez sur le bouton ci-dessous pour ouvrir un ticket prive."
            ),
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        if ctx.guild.icon:
            e.set_thumbnail(url=ctx.guild.icon)
        view = TicketOuvrirVue(self.bot)
        await salon.send(embed=e, view=view)
        await ctx.send(embed=ok(f"Systeme de tickets installe dans {salon.mention}."), delete_after=4)
        try:
            await ctx.message.delete()
        except:
            pass

    @commands.command(name="close", help="Fermer le ticket actuel (uniquement dans un salon de ticket).")
    @commands.guild_only()
    async def close(self, ctx):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send(embed=err("Cette commande ne fonctionne que dans un salon de ticket."))
        await ctx.send("Fermeture du ticket dans 5 secondes...")
        await asyncio.sleep(5)
        await ctx.channel.delete()

    @commands.command(name="adduser", help="Ajouter un membre a un ticket existant.")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def adduser(self, ctx, membre: discord.Member):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send(embed=err("Commande reservee aux tickets."))
        await ctx.channel.set_permissions(membre, read_messages=True, send_messages=True)
        await ctx.send(embed=ok(f"**{membre.display_name}** a ete ajoute au ticket."))

    @commands.command(name="removeuser", help="Retirer un membre d'un ticket.")
    @commands.has_permissions(manage_channels=True)
    @commands.guild_only()
    async def removeuser(self, ctx, membre: discord.Member):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send(embed=err("Commande reservee aux tickets."))
        await ctx.channel.set_permissions(membre, overwrite=None)
        await ctx.send(embed=ok(f"**{membre.display_name}** a ete retire du ticket."))

    # ═══ AUTOMOD ════════════════════════════════════════════════════════════

    @commands.group(name="automod", invoke_without_command=True, help="Afficher le statut des protections automatiques.")
    @commands.has_permissions(manage_guild=True)
    @commands.guild_only()
    async def automod_group(self, ctx):
        cfg = self.bot.configs.get(str(ctx.guild.id), {}).get("automod", {})
        prefix = await self.bot._prefix(self.bot, ctx.message)
        protections = {
            "anti_spam":     ("Anti-Spam",          True),
            "anti_invites":  ("Anti-Invitations",   True),
            "anti_caps":     ("Anti-Majuscules",     True),
            "anti_badwords": ("Anti-Gros mots",      False),
        }
        e = discord.Embed(
            title="AutoMod — Protections automatiques",
            description=(
                f"Utilisez `{prefix}automod on <protection>` ou `{prefix}automod off <protection>` pour activer/desactiver."
            ),
            color=0x5865F2,
            timestamp=datetime.datetime.utcnow()
        )
        for cle, (nom, defaut) in protections.items():
            actif = cfg.get(cle, defaut)
            e.add_field(name=nom, value="Actif" if actif else "Inactif", inline=True)
        await ctx.send(embed=e)

    @automod_group.command(name="on", help="Activer une protection AutoMod. Usage: !automod on anti_spam")
    @commands.has_permissions(manage_guild=True)
    async def automod_on(self, ctx, protection: str):
        self.bot.configs.setdefault(str(ctx.guild.id), {}).setdefault("automod", {})[protection] = True
        await ctx.send(embed=ok(f"Protection `{protection}` activee."))

    @automod_group.command(name="off", help="Desactiver une protection AutoMod. Usage: !automod off anti_caps")
    @commands.has_permissions(manage_guild=True)
    async def automod_off(self, ctx, protection: str):
        self.bot.configs.setdefault(str(ctx.guild.id), {}).setdefault("automod", {})[protection] = False
        await ctx.send(embed=ok(f"Protection `{protection}` desactivee."))

    # ─── Ecouteur AutoMod ────────────────────────────────────────────────────

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return
        if message.author.guild_permissions.manage_messages:
            return
        gid = str(message.guild.id)
        cfg = self.bot.configs.get(gid, {}).get("automod", {})

        # Anti-spam
        if cfg.get("anti_spam", True):
            now = datetime.datetime.utcnow()
            uid = message.author.id
            self._spam_count.setdefault(uid, [])
            self._spam_count[uid] = [t for t in self._spam_count[uid] if (now - t).total_seconds() < 5]
            self._spam_count[uid].append(now)
            if len(self._spam_count[uid]) >= 6:
                await message.delete()
                self._spam_warns[uid] = self._spam_warns.get(uid, 0) + 1
                if self._spam_warns[uid] >= 3:
                    try:
                        until = now + datetime.timedelta(minutes=5)
                        await message.author.timeout(until, reason="AutoMod : spam excessif")
                        await message.channel.send(
                            f"{message.author.mention} a ete mute 5 minutes pour spam.", delete_after=6
                        )
                        self._spam_warns[uid] = 0
                    except:
                        pass
                else:
                    await message.channel.send(
                        f"{message.author.mention} arretez le spam ({self._spam_warns[uid]}/3).", delete_after=5
                    )
                return

        # Anti-invitations
        if cfg.get("anti_invites", True):
            if LIEN_INVITE.search(message.content):
                await message.delete()
                await message.channel.send(
                    f"{message.author.mention} les liens d'invitation Discord ne sont pas autorises.", delete_after=6
                )
                return

        # Anti-majuscules
        if cfg.get("anti_caps", True):
            contenu = message.content
            if len(contenu) > 10:
                majuscules = sum(1 for c in contenu if c.isupper())
                if majuscules / len(contenu) > 0.7:
                    await message.delete()
                    await message.channel.send(
                        f"{message.author.mention} evitez d'ecrire tout en majuscules.", delete_after=5
                    )
                    return

        # Anti-gros mots
        if cfg.get("anti_badwords", False):
            mots_bannis = self.bot.configs.get(gid, {}).get("badwords", [])
            contenu_lower = message.content.lower()
            for mot in mots_bannis:
                if mot in contenu_lower:
                    await message.delete()
                    await message.channel.send(
                        f"{message.author.mention} langage inapproprie.", delete_after=5
                    )
                    return

    @commands.command(name="addbadword", help="(Admin) Ajouter un mot interdit a l'AutoMod.")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def addbadword(self, ctx, *, mot: str):
        self.bot.configs.setdefault(str(ctx.guild.id), {}).setdefault("badwords", []).append(mot.lower())
        await ctx.send(embed=ok(f"Mot `{mot}` ajoute a la liste des mots interdits."))

    @commands.command(name="removebadword", help="(Admin) Retirer un mot interdit de l'AutoMod.")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def removebadword(self, ctx, *, mot: str):
        liste = self.bot.configs.get(str(ctx.guild.id), {}).get("badwords", [])
        if mot.lower() in liste:
            liste.remove(mot.lower())
            await ctx.send(embed=ok(f"Mot `{mot}` retire."))
        else:
            await ctx.send(embed=err(f"Le mot `{mot}` n'est pas dans la liste."))


async def setup(bot):
    await bot.add_cog(Admin(bot))
