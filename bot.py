import discord
from discord.ext import commands

TOKEN = "TOKEN_ICI"
PREFIX = "!"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

# ─── Liste des gros mots ──────────────────────────────────────────────────────
GROS_MOTS = [
    "putain", "merde", "connard", "connasse", "salope", "enculé",
    "fdp", "tg", "ntm", "pd", "batard", "bâtard", "ta gueule",
    "nique", "niquer", "fils de pute", "va te faire"
]

# ─── Événements ──────────────────────────────────────────────────────────────
@bot.event
async def on_ready():
    print(f"✅ Connecté en tant que {bot.user} (ID: {bot.user.id})")
    await bot.change_presence(activity=discord.Game(name="!help pour l'aide"))

@bot.event
async def on_member_join(membre):
    salon = discord.utils.get(membre.guild.text_channels, name="salut😁")
    if salon:
        await salon.send(f"👋 Bienvenue {membre.mention} sur **{membre.guild.name}** ! Bonne visite 🎉")

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    contenu = message.content.lower()
    for mot in GROS_MOTS:
        if mot in contenu:
            try:
                await message.delete()
                await message.author.ban(reason=f"Gros mot détecté : {mot}")
                await message.channel.send(f"🔨 **{message.author}** a été banni automatiquement pour langage inapproprié.")
            except discord.Forbidden:
                await message.channel.send("❌ Je n'ai pas la permission de bannir ce membre.")
            return
    await bot.process_commands(message)

# ─── Help ────────────────────────────────────────────────────────────────────
@bot.command(name="help")
async def help(ctx):
    est_admin = ctx.author.guild_permissions.administrator

    embed = discord.Embed(title="📖 Liste des commandes", color=discord.Color.blurple())
    embed.add_field(
        name="🔧 Général",
        value=(
            "`!ping` — Latence du bot\n"
            "`!bonjour` — Le bot te salue\n"
            "`!info` — Infos du serveur\n"
            "`!userinfo [@membre]` — Infos d'un membre"
        ),
        inline=False
    )

    if est_admin:
        embed.add_field(
            name="🛡️ Modération (admin uniquement)",
            value=(
                "`!kick @membre [raison]` — Expulse un membre\n"
                "`!ban @membre [raison]` — Bannit un membre\n"
                "`!unban NomUser#0000` — Débannit un membre\n"
                "`!mute @membre [raison]` — Mute un membre\n"
                "`!unmute @membre` — Unmute un membre\n"
                "`!clear [nombre]` — Supprime des messages"
            ),
            inline=False
        )
        embed.add_field(
            name="🤖 Auto-modération",
            value="`Gros mots` — Ban automatique + suppression du message",
            inline=False
        )

    embed.set_footer(text="Préfixe : !")
    await ctx.send(embed=embed)

# ─── Général ─────────────────────────────────────────────────────────────────
@bot.command(name="ping")
async def ping(ctx):
    latence = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong ! Latence : **{latence}ms**")

@bot.command(name="bonjour")
async def bonjour(ctx):
    await ctx.send(f"👋 Bonjour {ctx.author.mention} ! Comment ça va ?")

@bot.command(name="info")
async def info(ctx):
    guild = ctx.guild
    embed = discord.Embed(title=f"📋 Infos — {guild.name}", color=discord.Color.blurple())
    embed.add_field(name="👑 Propriétaire", value=guild.owner.mention, inline=True)
    embed.add_field(name="👥 Membres", value=guild.member_count, inline=True)
    embed.add_field(name="📅 Créé le", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
    await ctx.send(embed=embed)

@bot.command(name="userinfo")
async def userinfo(ctx, membre: discord.Member = None):
    membre = membre or ctx.author
    embed = discord.Embed(title=f"👤 {membre.display_name}", color=membre.color)
    embed.add_field(name="Tag", value=str(membre), inline=True)
    embed.add_field(name="ID", value=membre.id, inline=True)
    embed.add_field(name="Rejoint le", value=membre.joined_at.strftime("%d/%m/%Y"), inline=True)
    embed.set_thumbnail(url=membre.display_avatar.url)
    await ctx.send(embed=embed)

# ─── Modération ───────────────────────────────────────────────────────────────
@bot.command(name="kick")
@commands.has_permissions(kick_members=True)
async def kick(ctx, membre: discord.Member, *, raison: str = "Aucune raison fournie"):
    await membre.kick(reason=raison)
    await ctx.send(f"👢 **{membre}** a été expulsé. Raison : *{raison}*")

@bot.command(name="ban")
@commands.has_permissions(ban_members=True)
async def ban(ctx, membre: discord.Member, *, raison: str = "Aucune raison fournie"):
    await membre.ban(reason=raison)
    await ctx.send(f"🔨 **{membre}** a été banni. Raison : *{raison}*")

@bot.command(name="unban")
@commands.has_permissions(ban_members=True)
async def unban(ctx, *, user_tag: str):
    bans = [entry async for entry in ctx.guild.bans()]
    for ban_entry in bans:
        if str(ban_entry.user) == user_tag:
            await ctx.guild.unban(ban_entry.user)
            await ctx.send(f"✅ **{ban_entry.user}** a été débanni.")
            return
    await ctx.send(f"❌ Utilisateur **{user_tag}** introuvable dans les bans.")

@bot.command(name="mute")
@commands.has_permissions(manage_roles=True)
async def mute(ctx, membre: discord.Member, *, raison: str = "Aucune raison fournie"):
    role_muted = discord.utils.get(ctx.guild.roles, name="Muted")
    if not role_muted:
        role_muted = await ctx.guild.create_role(name="Muted")
        for channel in ctx.guild.channels:
            await channel.set_permissions(role_muted, send_messages=False, speak=False)
    await membre.add_roles(role_muted, reason=raison)
    await ctx.send(f"🔇 **{membre}** a été muted. Raison : *{raison}*")

@bot.command(name="unmute")
@commands.has_permissions(manage_roles=True)
async def unmute(ctx, membre: discord.Member):
    role_muted = discord.utils.get(ctx.guild.roles, name="Muted")
    if role_muted in membre.roles:
        await membre.remove_roles(role_muted)
        await ctx.send(f"🔊 **{membre}** a été unmuted.")
    else:
        await ctx.send(f"❌ **{membre}** n'est pas muted.")

@bot.command(name="clear")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, nombre: int = 5):
    nombre = min(nombre, 100)
    supprimés = await ctx.channel.purge(limit=nombre + 1)
    msg = await ctx.send(f"🗑️ {len(supprimés) - 1} message(s) supprimé(s).")
    await msg.delete(delay=3)

# ─── Erreurs ──────────────────────────────────────────────────────────────────
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Tu n'as pas la permission d'utiliser cette commande.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("❌ Membre introuvable.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Argument manquant. Utilise `!help` pour voir les commandes.")
    else:
        await ctx.send(f"❌ Erreur : `{error}`")

bot.run(TOKEN)
