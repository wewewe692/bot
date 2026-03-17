"""
Ultimate Discord Bot
====================
Moderation - Utilitaires - Economie - Niveaux - Administration
"""

import discord
from discord.ext import commands, tasks
import asyncio
import os
import random
import datetime

# ─────────────────────────────────────────────────────
# CONFIGURATION — Remplissez ces 3 valeurs
# ─────────────────────────────────────────────────────

TOKEN    = "MTQ4MzE3OTMyNzQ1MjYxNDc5OA.GudEJ6.qF9LFDK1COeBPG1tmpQdvQMIA5Lw2MkuiIef8Q"       # Votre token Discord
PREFIX   = "!"                     # Prefixe des commandes
OWNER_ID = 1468243027339513918                     # Votre ID Discord (nombre entier)

# ─────────────────────────────────────────────────────

intents = discord.Intents.all()

COGS = [
    "cogs.moderation",
    "cogs.utility",
    "cogs.economy",
    "cogs.levels",
    "cogs.admin",
    "cogs.help",
]


class Bot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=self._prefix,
            intents=intents,
            owner_id=OWNER_ID,
            help_command=None,
            case_insensitive=True,
            strip_after_prefix=True,
        )
        self.start_time      = datetime.datetime.utcnow()
        self.prefixes        = {}
        self.economy         = {}
        self.warnings        = {}
        self.configs         = {}
        self.snipe_cache     = {}
        self.custom_commands = {}
        self.reminders       = []
        self.giveaways       = {}

    async def _prefix(self, bot, message):
        if not message.guild:
            return PREFIX
        return self.prefixes.get(str(message.guild.id), PREFIX)

    async def setup_hook(self):
        for cog in COGS:
            try:
                await self.load_extension(cog)
                print(f"  [OK] {cog}")
            except Exception as e:
                print(f"  [ERREUR] {cog}: {e}")

    async def on_ready(self):
        print(f"\nConnecte en tant que {self.user}")
        print(f"Serveurs : {len(self.guilds)}  |  Utilisateurs : {len(self.users)}")
        print(f"Prefixe par defaut : {PREFIX}\n")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=f"{PREFIX}help"
            )
        )
        self.check_reminders.start()
        self.check_giveaways.start()

    async def on_message(self, message):
        if message.author.bot:
            return
        if message.guild:
            gcmds  = self.custom_commands.get(str(message.guild.id), {})
            prefix = await self._prefix(self, message)
            content = message.content.lower()
            if content.startswith(prefix):
                name = content[len(prefix):].split()[0] if content[len(prefix):].split() else ""
                if name in gcmds:
                    await message.channel.send(gcmds[name])
                    return
        await self.process_commands(message)

    async def on_message_delete(self, message):
        if not message.author.bot:
            self.snipe_cache[message.channel.id] = {
                "content": message.content or "[Pas de texte]",
                "author":  str(message.author),
                "avatar":  str(message.author.display_avatar),
                "time":    datetime.datetime.utcnow(),
            }

    @tasks.loop(seconds=30)
    async def check_reminders(self):
        now  = datetime.datetime.utcnow()
        done = []
        for r in self.reminders:
            if now >= r["time"]:
                try:
                    user = await self.fetch_user(r["user_id"])
                    e = discord.Embed(
                        title="Rappel",
                        description=r["message"],
                        color=0x5865F2,
                        timestamp=now
                    )
                    await user.send(embed=e)
                except:
                    pass
                done.append(r)
        for r in done:
            self.reminders.remove(r)

    @tasks.loop(seconds=15)
    async def check_giveaways(self):
        now = datetime.datetime.utcnow()
        for msg_id, data in list(self.giveaways.items()):
            if now >= data["end_time"] and not data.get("ended"):
                data["ended"] = True
                try:
                    channel = self.get_channel(data["channel_id"])
                    msg     = await channel.fetch_message(msg_id)
                    for rxn in msg.reactions:
                        users = [u async for u in rxn.users() if not u.bot]
                        if users:
                            winners = random.sample(users, min(data["winners"], len(users)))
                            mentions = ", ".join(w.mention for w in winners)
                            e = discord.Embed(
                                title="Giveaway termine",
                                description=f"Prix : **{data['prize']}**\nGagnant(s) : {mentions}",
                                color=0x00CC66
                            )
                            await channel.send(embed=e)
                            break
                    else:
                        await channel.send(f"Giveaway termine ({data['prize']}) — aucun participant.")
                except:
                    pass


bot = Bot()

if __name__ == "__main__":
    bot.run(TOKEN)
