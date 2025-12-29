# medieval_moderator_fixed.py — Complete Fixed Version with Working Role System
import os
import random
import sqlite3
import discord
from discord.ext import commands, tasks
from discord import app_commands
from dotenv import load_dotenv
from datetime import timedelta, datetime as dt, timezone
from discord.utils import utcnow
import asyncio
import re

# ---------- ENVIRONMENT ----------
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("PREFIX", "!")
DB_NAME = "medieval_moderator.db"

# ---------- MEDIEVAL FLAIR ----------
MEDIEVAL_COLORS = {
    "gold": discord.Colour.gold(),
    "red": discord.Colour.dark_red(),
    "green": discord.Colour.dark_green(),
    "blue": discord.Colour.dark_blue(),
    "purple": discord.Colour.purple(),
    "orange": discord.Colour.dark_orange(),
    "teal": discord.Colour.teal(),
    "blurple": discord.Colour.blurple(),
}

MEDIEVAL_PREFIXES = [
    "Hark!", "Verily,", "By mine honour,", "Prithee,", "Forsooth,", "Hear ye, hear ye!",
    "Lo and behold,", "By mine troth,", "Marry,", "Gadzooks!", "Zounds!", "By the saints,",
    "By my halidom,", "In faith,", "By my beard,", "By the rood,", "Alack,", "Alas,", "Fie!",
    "Good my lord,", "Noble sir,", "Fair lady,", "By the mass,", "Gramercy,", "Well met,",
    "God ye good den,", "What ho!", "Avaunt!", "By cock and pie,", "Odds bodikins!",
]

MEDIEVAL_SUFFIXES = [
    "m'lord.", "good sir.", "fair maiden.", "noble knight.", "worthy peasant.", "gentle soul.",
    "brave warrior.", "wise sage.", "royal subject.", "courtier.", "squire.", "yeoman.",
    "varlet.", "knave.", "villager.", "my liege.", "thou valiant soul.", "thou stout yeoman.",
    "thou gracious dame.", "as the saints bear witness.", "upon mine honour.", "by the Virgin's grace.",
]

MEDIEVAL_GREETINGS = [
    "Hail, good traveler!", "Well met in these fair lands!", "God's greeting to thee!",
    "May fortune favor thee this day!", "A joyous day to thee, wanderer!",
    "The realm welcomes thy presence!", "Blessings upon thee, wayfarer!",
]

# Enhanced pillory messages with @here instead of @everyone
PILLORY_SHAME_MESSAGES = [
    """@here
🔥======================================================================🔥
🔔 **H E A R   Y E ,   H E A R   Y E !** 🔔
⛓️ **THE PILLORY CLAIMS ANOTHER SOUL** ⛓️
🔥 Victim        :  **{user}** (forever disgraced)
📜 Crime         :  *{reason}*
⏳ Sentence      :  **{duration} minute(s)** of public humiliation
👑 Presiding Tyrant :  **{moderator}**

**PEASANTS!** Bring your rotten fruit, your loudest jeers, your dankest memes!
Let the bells of shame ring until the heavens themselves beg for silence!
**S H A M E !  S H A M E !  S H A M E !**
🔥======================================================================🔥""",

    """@here
🔥======================================================================🔥
🏰 **ROYAL DECREE OF PUBLIC SHAME** 🏰
⚔️ **ANOTHER WRETCH FACES JUSTICE** ⚔️
🔥 Condemned     :  **{user}** (lowest of the low)
📜 Offense       :  *{reason}*
⏳ Duration      :  **{duration} minute(s)** in the stocks
👑 Judged By     :  **{moderator}**

**GATHER ROUND, GOOD FOLK!** Witness this sorry spectacle of shame!
Throw your vegetables, speak your jeers, unleash your mockery!
**S H A M E !  S H A M E !  S H A M E !**
🔥======================================================================🔥""",
]

PILLORY_UPDATE_MESSAGES = [
    """@here
🔥======================================================================🔥
📢 **UPDATE FROM THE PILLORY** 📢
⏰ **{elapsed} MINUTES ELAPSED** ⏰
🔥 Still Shamed  :  **{user}** (eternally disgraced)
📜 Original Crime:  *{reason}*
⏳ Time Remaining:  **{remaining} minute(s)** of torture

**THE SHAME CONTINUES!** This wretch still languishes in our stocks!
**MORE JEERS! MORE MOCKERY! MORE SHAME!**
**S H A M E !  S H A M E !  S H A M E !**
🔥======================================================================🔥""",
]

PILLORY_INSULTS_EXTENDED = [
    "Even the rats do scorn this pitiful creature!",
    "The village stocks welcome their most frequent guest!",
    "Witness the shame of this craven wretch!",
    "This sorry soul brings dishonor to his very name!",
    "The gods themselves laugh at this sorry spectacle!",
    "What folly! What shame! What utter disgrace!",
    "The village idiot hath found his rightful place!",
    "Behold this wretch - lower than a worm's belly!",
    "This knave's shame shall echo through the ages!",
    "Even the stones cry out against this fool's folly!",
    "The crows themselves would not feast on such dishonor!",
    "This pitiful soul doth shame his ancestors!",
    "The very air recoils from this wretch's presence!",
    "Witness! The greatest fool in all the realm!",
    "This sorry knave brings shame to all who know him!",
    "Even the dunghill rejects this base-born fool!",
    "Behold! The missing link between man and beast!",
    "This creature's stupidity could blot out the sun!",
    "May their name become a curse among honest folk!",
    "Their intellect rivals that of moldy cheese!",
    "The gods weep seeing such potential wasted on this fool!",
    "Even the fleas would abandon this sorry host!",
    "Their family tree must be a straight line!",
    "Behold the pride of Ignorance and the joy of Stupidity!",
    "This wretch's shame could fertilize all the fields of England!",
    "The bells of shame ring for this fool alone!",
    "Their wit is as sharp as a sack of wet mice!",
    "May their memory be erased from the annals of history!",
    "This knave's foolishness could sink a thousand ships!",
    "Even the gibbets reject this craven soul!",
    "Their shame shines brighter than the noonday sun!",
]

def get_medieval_prefix():
    return random.choice(MEDIEVAL_PREFIXES)

def get_medieval_suffix():
    return random.choice(MEDIEVAL_SUFFIXES) if random.random() > 0.4 else ""

def medieval_greeting():
    return random.choice(MEDIEVAL_GREETINGS)

def medieval_embed(title="", description="", color_name="gold"):
    color = MEDIEVAL_COLORS.get(color_name, MEDIEVAL_COLORS["gold"])
    embed = discord.Embed(
        title=f"🏰 {title}" if "🏰" not in title and "💰" not in title and "🏪" not in title else title,
        description=description,
        colour=color,
        timestamp=utcnow()
    )
    embed.set_footer(text="By royal decree of the realm")
    return embed

def medieval_response(message, success=True, extra=""):
    prefix = get_medieval_prefix()
    suffix = get_medieval_suffix()
    color = "green" if success else "red"
    full_message = f"{prefix} {message} {suffix}".strip().capitalize()
    if extra:
        full_message += f"\n\n{extra}"
    return medieval_embed(description=full_message, color_name=color)

# ---------- BOT ----------
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None, case_insensitive=True)
tree = bot.tree

# ---------- DATABASE ----------
def init_db():
    try:
        with sqlite3.connect(DB_NAME) as db:
            # Pillory system tables
            db.execute("""
            CREATE TABLE IF NOT EXISTS pillory_config (
                guild_id INTEGER PRIMARY KEY,
                pillory_channel INTEGER,
                pillory_role INTEGER,
                bypass_roles TEXT,
                allowed_roles TEXT
            )""")

            db.execute("""
            CREATE TABLE IF NOT EXISTS active_pillories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                user_id INTEGER,
                start_time TEXT,
                end_time TEXT,
                reason TEXT,
                active INTEGER DEFAULT 1
            )""")

            # Moderation logs
            db.execute("""
            CREATE TABLE IF NOT EXISTS moderation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                moderator_id INTEGER,
                target_id INTEGER,
                action TEXT,
                reason TEXT,
                timestamp TEXT
            )""")

            # Warning system
            db.execute("""
            CREATE TABLE IF NOT EXISTS warnings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                user_id INTEGER,
                moderator_id INTEGER,
                reason TEXT,
                timestamp TEXT
            )""")

            # Mute system
            db.execute("""
            CREATE TABLE IF NOT EXISTS mutes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                user_id INTEGER,
                moderator_id INTEGER,
                end_time TEXT,
                active INTEGER DEFAULT 1
            )""")

            db.commit()
    except sqlite3.Error as e:
        print(f"Database initialization error: {e}")

# ---------- PILLORY FUNCTIONS ----------
def get_pillory_channel(guild_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            row = db.execute("SELECT pillory_channel FROM pillory_config WHERE guild_id=?", (guild_id,)).fetchone()
            return row[0] if row else None
    except sqlite3.Error:
        return None

def set_pillory_channel(guild_id, channel_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            db.execute("INSERT OR REPLACE INTO pillory_config (guild_id, pillory_channel) VALUES (?,?)", (guild_id, channel_id))
            db.commit()
    except sqlite3.Error:
        pass

def get_pillory_role(guild_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            row = db.execute("SELECT pillory_role FROM pillory_config WHERE guild_id=?", (guild_id,)).fetchone()
            return row[0] if row else None
    except sqlite3.Error:
        return None

def set_pillory_role(guild_id, role_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            db.execute("INSERT OR REPLACE INTO pillory_config (guild_id, pillory_role) VALUES (?,?)", (guild_id, role_id))
            db.commit()
    except sqlite3.Error:
        pass

def get_pillory_bypass_roles(guild_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            row = db.execute("SELECT bypass_roles FROM pillory_config WHERE guild_id=?", (guild_id,)).fetchone()
            return row[0] if row else None
    except sqlite3.Error:
        return None

def set_pillory_bypass_roles(guild_id, role_ids):
    try:
        roles_str = ",".join(map(str, role_ids))
        with sqlite3.connect(DB_NAME) as db:
            db.execute("INSERT OR REPLACE INTO pillory_config (guild_id, bypass_roles) VALUES (?,?)", (guild_id, roles_str))
            db.commit()
    except sqlite3.Error:
        pass

def get_pillory_allowed_roles(guild_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            row = db.execute("SELECT allowed_roles FROM pillory_config WHERE guild_id=?", (guild_id,)).fetchone()
            return row[0] if row else None
    except sqlite3.Error:
        return None

def set_pillory_allowed_roles(guild_id, role_ids):
    try:
        roles_str = ",".join(map(str, role_ids))
        with sqlite3.connect(DB_NAME) as db:
            db.execute("INSERT OR REPLACE INTO pillory_config (guild_id, allowed_roles) VALUES (?,?)", (guild_id, roles_str))
            db.commit()
    except sqlite3.Error:
        pass

def can_use_pillory(guild_id, user_id):
    """Check if user can use pillory commands based on allowed roles"""
    try:
        allowed_roles_str = get_pillory_allowed_roles(guild_id)
        if not allowed_roles_str:
            return True  # No restrictions set

        allowed_role_ids = [int(r) for r in allowed_roles_str.split(',') if r]
        if not allowed_role_ids:
            return True

        guild = bot.get_guild(guild_id)
        if not guild:
            return False

        member = guild.get_member(user_id)
        if not member:
            return False

        # Check if user has any of the allowed roles or mod permissions
        return any(role.id in allowed_role_ids for role in member.roles) or member.guild_permissions.moderate_members
    except Exception:
        return True

def has_pillory_bypass(guild_id, user_id):
    """Check if user has pillory bypass role"""
    try:
        bypass_roles_str = get_pillory_bypass_roles(guild_id)
        if not bypass_roles_str:
            return False

        bypass_role_ids = [int(r) for r in bypass_roles_str.split(',') if r]
        if not bypass_role_ids:
            return False

        guild = bot.get_guild(guild_id)
        if not guild:
            return False

        member = guild.get_member(user_id)
        if not member:
            return False

        # Check if user has any bypass role
        return any(role.id in bypass_role_ids for role in member.roles)
    except Exception:
        return False

def add_pillory(guild_id, user_id, duration_minutes, reason):
    try:
        start_time = utcnow()
        end_time = start_time + timedelta(minutes=duration_minutes)

        with sqlite3.connect(DB_NAME) as db:
            db.execute("""
            INSERT INTO active_pillories (guild_id, user_id, start_time, end_time, reason)
            VALUES (?,?,?,?,?)
            """, (guild_id, user_id, start_time.isoformat(), end_time.isoformat(), reason))
            pillory_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
            db.commit()

        return pillory_id
    except Exception as e:
        print(f"Error adding pillory: {e}")
        return None

def get_active_pillories(guild_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            rows = db.execute("""
            SELECT id, user_id, start_time, end_time, reason
            FROM active_pillories
            WHERE guild_id=? AND active=1
            """, (guild_id,)).fetchall()
            return rows
    except Exception:
        return []

def end_pillory(pillory_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            db.execute("UPDATE active_pillories SET active=0 WHERE id=?", (pillory_id,))
            db.commit()
    except Exception:
        pass

def is_user_pilloried(guild_id, user_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            row = db.execute("""
            SELECT id FROM active_pillories
            WHERE guild_id=? AND user_id=? AND active=1
            """, (guild_id, user_id)).fetchone()
            return row[0] if row else None
    except Exception:
        return None

# ---------- MODERATION FUNCTIONS ----------
def add_warning(guild_id, user_id, moderator_id, reason):
    try:
        with sqlite3.connect(DB_NAME) as db:
            db.execute("""
            INSERT INTO warnings (guild_id, user_id, moderator_id, reason, timestamp)
            VALUES (?,?,?,?,?)
            """, (guild_id, user_id, moderator_id, reason, utcnow().isoformat()))
            db.commit()
    except Exception:
        pass

def get_warnings(guild_id, user_id):
    try:
        with sqlite3.connect(DB_NAME) as db:
            rows = db.execute("""
            SELECT moderator_id, reason, timestamp
            FROM warnings
            WHERE guild_id=? AND user_id=?
            ORDER BY timestamp DESC
            """, (guild_id, user_id)).fetchall()
            return rows
    except Exception:
        return []

def add_moderation_log(guild_id, moderator_id, target_id, action, reason):
    try:
        with sqlite3.connect(DB_NAME) as db:
            db.execute("""
            INSERT INTO moderation_logs (guild_id, moderator_id, target_id, action, reason, timestamp)
            VALUES (?,?,?,?,?,?)
            """, (guild_id, moderator_id, target_id, action, reason, utcnow().isoformat()))
            db.commit()
    except Exception:
        pass

# ---------- BACKGROUND TASKS ----------
@tasks.loop(minutes=1)
async def check_pillories():
    try:
        now = utcnow()
        with sqlite3.connect(DB_NAME) as db:
            rows = db.execute("""
            SELECT id, guild_id, user_id, end_time
            FROM active_pillories
            WHERE active=1
            """).fetchall()

            for pillory_id, guild_id, user_id, end_time_str in rows:
                try:
                    end_time = dt.fromisoformat(end_time_str).replace(tzinfo=timezone.utc)
                    if now >= end_time:
                        # End pillory
                        db.execute("UPDATE active_pillories SET active=0 WHERE id=?", (pillory_id,))

                        # Notify in pillory channel
                        guild = bot.get_guild(guild_id)
                        if guild:
                            pillory_channel_id = get_pillory_channel(guild_id)
                            if pillory_channel_id:
                                channel = guild.get_channel(pillory_channel_id)
                                if channel:
                                    member = guild.get_member(user_id)
                                    if member:
                                        embed = medieval_embed(
                                            title="⚖️ Pillory Ended",
                                            description=f"{member.mention} hath been released from the pillory by royal mercy!",
                                            color_name="green"
                                        )
                                        await channel.send(embed=embed)
                except ValueError:
                    continue
            db.commit()
    except Exception as e:
        print(f"Error in check_pillories: {e}")

@check_pillories.before_loop
async def before_pillories():
    await bot.wait_until_ready()

# ---------- COMMANDS ----------
@bot.command(name="help")
@commands.guild_only()
async def _help(ctx):
    try:
        embed = medieval_embed(
            title="📜 The Royal Charter of Commands",
            description=f"{medieval_greeting()}\n\nHere be the edicts and privileges granted by His Majesty's moderators:",
            color_name="purple"
        )

        mod_cmds = {
            "pillory": "Place a knave in public shame (pillory channel required)",
            "psetchannel": "Set the pillory channel for public shaming",
            "pbypass": "Set roles immune to pillory punishment",
            "pallow": "Set roles allowed to use pillory commands",
            "pbypasslist": "List roles with pillory immunity",
            "pallowlist": "List roles with pillory command privileges",
            "warnings": "Check warnings for a subject",
            "warn": "Issue a warning to a miscreant",
            "clearwarn": "Clear warnings from a repentant soul",
            "kick": "Banish a knave from the realm",
            "ban": "Permanently exile a criminal",
            "unban": "Grant royal pardon to an exile",
            "mute": "Silence a chatterer for a time",
            "unmute": "Restore voice to the silenced",
            "purge": "Cleanse the chat of messages",
            "pillories": "View active pillories in the realm",
            "pardon": "Show mercy and end a pillory early",
        }

        embed.add_field(
            name="⚔️ Moderation Commands",
            value="\n".join([f"**{PREFIX}{name}** - {desc}" for name, desc in mod_cmds.items()]),
            inline=False
        )

        embed.add_field(
            name="🔗 Slash Commands",
            value="All commands are also available as modern `/` commands!",
            inline=False
        )

        await ctx.send(embed=embed)
    except Exception as e:
        print(f"Error in help command: {e}")

@bot.command(name="psetchannel")
@commands.has_permissions(manage_channels=True)
@commands.guild_only()
async def set_pillory_channel_cmd(ctx, channel: discord.TextChannel):
    """Set the pillory channel for public shaming"""
    try:
        set_pillory_channel(ctx.guild.id, channel.id)
        embed = medieval_response(
            f"The pillory shall now be erected in {channel.mention}!",
            success=True
        )
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error setting channel: {str(e)}", success=False))

@bot.command(name="pbypass")
@commands.has_permissions(administrator=True)
@commands.guild_only()
async def set_pillory_bypass_cmd(ctx, *roles: discord.Role):
    """Set roles that can bypass pillory punishment (Admin)"""
    try:
        if not roles:
            return await ctx.send(embed=medieval_response(
                "Thou must specify at least one role for bypass!",
                success=False
            ))

        role_ids = [r.id for r in roles]
        set_pillory_bypass_roles(ctx.guild.id, role_ids)

        role_mentions = " ".join(r.mention for r in roles)
        embed = medieval_embed(
            title="👑 Royal Bypass Privilege",
            description=f"The following roles now possess royal immunity: {role_mentions}",
            color_name="purple"
        )
        embed.add_field(
            name="⚔️ Privilege Granted",
            value="Holders of these roles shall never face the shame of the pillory!",
            inline=False
        )
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error setting bypass roles: {str(e)}", success=False))

@bot.command(name="pallow")
@commands.has_permissions(administrator=True)
@commands.guild_only()
async def set_pillory_allowed_roles_cmd(ctx, *roles: discord.Role):
    """Set roles allowed to use pillory commands (Admin)"""
    try:
        if not roles:
            return await ctx.send(embed=medieval_response(
                "Thou must specify at least one role for pillory privileges!",
                success=False
            ))

        role_ids = [r.id for r in roles]
        set_pillory_allowed_roles(ctx.guild.id, role_ids)

        role_mentions = " ".join(r.mention for r in roles)
        embed = medieval_embed(
            title="⚔️ Royal Pillory Privileges",
            description=f"The following roles now command the power of the pillory: {role_mentions}",
            color_name="purple"
        )
        embed.add_field(
            name="🏰 Authority Bestowed",
            value="Only these chosen roles may condemn souls to public shame!",
            inline=False
        )
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error setting allowed roles: {str(e)}", success=False))

@bot.command(name="pbypasslist")
@commands.guild_only()
async def list_pillory_bypass_roles_cmd(ctx):
    """List roles with pillory bypass privilege"""
    try:
        bypass_roles_str = get_pillory_bypass_roles(ctx.guild.id)

        if not bypass_roles_str:
            return await ctx.send(embed=medieval_response(
                "No roles possess royal bypass privileges!",
                success=True
            ))

        bypass_role_ids = [int(r) for r in bypass_roles_str.split(',') if r]
        roles = [ctx.guild.get_role(role_id) for role_id in bypass_role_ids if ctx.guild.get_role(role_id)]

        if not roles:
            return await ctx.send(embed=medieval_response(
                "The bypass roles exist no more!",
                success=True
            ))

        role_mentions = " ".join(r.mention for r in roles)
        embed = medieval_embed(
            title="👑 Royal Bypass Privileges",
            description=f"These noble roles possess immunity: {role_mentions}",
            color_name="gold"
        )
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error listing bypass roles: {str(e)}", success=False))

@bot.command(name="pallowlist")
@commands.guild_only()
async def list_pillory_allowed_roles_cmd(ctx):
    """List roles allowed to use pillory commands"""
    try:
        allowed_roles_str = get_pillory_allowed_roles(ctx.guild.id)

        if not allowed_roles_str:
            return await ctx.send(embed=medieval_response(
                "All subjects may use the pillory - no restrictions set!",
                success=True
            ))

        allowed_role_ids = [int(r) for r in allowed_roles_str.split(',') if r]
        roles = [ctx.guild.get_role(role_id) for role_id in allowed_role_ids if ctx.guild.get_role(role_id)]

        if not roles:
            return await ctx.send(embed=medieval_response(
                "The privileged roles exist no more!",
                success=True
            ))

        role_mentions = " ".join(r.mention for r in roles)
        embed = medieval_embed(
            title="⚔️ Pillory Command Privileges",
            description=f"These chosen roles command the pillory: {role_mentions}",
            color_name="gold"
        )
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error listing allowed roles: {str(e)}", success=False))

@bot.command(name="pillory")
@commands.guild_only()
async def pillory_cmd(ctx, member: discord.Member, duration_minutes: int, *, reason: str):
    """Place a knave in public shame with dramatic enhanced formatting"""
    try:
        print(f"Pillory command triggered: {member.display_name}, {duration_minutes}, {reason}")

        # Check permissions
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the royal privilege to command the pillory!",
                success=False
            ))

        # Check if user can use pillory commands
        if not can_use_pillory(ctx.guild.id, ctx.author.id):
            return await ctx.send(embed=medieval_response(
                "Thou hast not the royal privilege to command the pillory!",
                success=False
            ))

        # Check if target has bypass - FIXED VERSION
        if has_pillory_bypass(ctx.guild.id, member.id):
            return await ctx.send(embed=medieval_response(
                f"{member.display_name} possesses royal immunity from the pillory!",
                success=False
            ))

        # Check if pillory channel is set
        pillory_channel_id = get_pillory_channel(ctx.guild.id)
        if not pillory_channel_id:
            return await ctx.send(embed=medieval_response(
                "No pillory channel hath been set! Use `!psetchannel` first.",
                success=False
            ))

        # Check if user is already pilloried
        existing_pillory = is_user_pilloried(ctx.guild.id, member.id)
        if existing_pillory:
            return await ctx.send(embed=medieval_response(
                f"{member.display_name} is already in the pillory!",
                success=False
            ))

        # Validate duration
        if duration_minutes < 1 or duration_minutes > 1440:  # Max 24 hours
            return await ctx.send(embed=medieval_response(
                "Duration must be between 1 and 1440 minutes!",
                success=False
            ))

        # Add pillory
        pillory_id = add_pillory(ctx.guild.id, member.id, duration_minutes, reason)
        if not pillory_id:
            return await ctx.send(embed=medieval_response(
                "Failed to create pillory! Check database.",
                success=False
            ))

        # Get pillory channel
        pillory_channel = ctx.guild.get_channel(pillory_channel_id)
        if not pillory_channel:
            return await ctx.send(embed=medieval_response(
                "The pillory channel exists not! Check thy settings.",
                success=False
            ))

        # Add pillory role if set
        pillory_role_id = get_pillory_role(ctx.guild.id)
        if pillory_role_id:
            pillory_role = ctx.guild.get_role(pillory_role_id)
            if pillory_role:
                try:
                    await member.add_roles(pillory_role)
                except discord.Forbidden:
                    pass

        # Create enhanced shame message with @here
        shame_message = random.choice(PILLORY_SHAME_MESSAGES).format(
            user=member.display_name.upper(),
            reason=reason,
            duration=duration_minutes,
            moderator=ctx.author.display_name.upper()
        )

        await pillory_channel.send(shame_message)

        # Add moderation log
        add_moderation_log(ctx.guild.id, ctx.author.id, member.id, "pillory", reason)

        # Schedule updates if duration > 5 minutes
        if duration_minutes > 5:
            async def schedule_dramatic_updates():
                try:
                    remaining = duration_minutes
                    update_count = 0

                    while remaining > 0:
                        await asyncio.sleep(300)  # Wait 5 minutes
                        remaining -= 5
                        update_count += 1

                        if remaining > 0:
                            # Check if pillory is still active
                            with sqlite3.connect(DB_NAME) as db:
                                row = db.execute("SELECT active FROM active_pillories WHERE id=?", (pillory_id,)).fetchone()
                                if row and row[0] == 1:
                                    # Create dramatic update with @here
                                    update_message = random.choice(PILLORY_UPDATE_MESSAGES).format(
                                        user=member.display_name.upper(),
                                        reason=reason,
                                        elapsed=update_count * 5,
                                        remaining=remaining
                                    )
                                    await pillory_channel.send(update_message)

                                    # Add extra insult for more shame
                                    insult = random.choice(PILLORY_INSULTS_EXTENDED)
                                    await pillory_channel.send(f"*{insult}*")
                                else:
                                    break
                except Exception as e:
                    print(f"Error in pillory updates: {e}")

            bot.loop.create_task(schedule_dramatic_updates())

        await ctx.send(embed=medieval_response(
            f"{member.display_name} hath been placed in the pillory for {duration_minutes} minutes by royal decree!",
            success=True
        ))

    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error creating pillory: {str(e)}", success=False))

@bot.command(name="pillories")
@commands.guild_only()
async def list_pillories(ctx):
    """View active pillories in the realm"""
    try:
        pillories = get_active_pillories(ctx.guild.id)

        if not pillories:
            return await ctx.send(embed=medieval_response(
                "The pillory stands empty this day!",
                success=True
            ))

        embed = medieval_embed(
            title="🎯 Active Pillories",
            description=f"There are **{len(pillories)}** souls in public shame:",
            color_name="orange"
        )

        for pillory_id, user_id, start_time, end_time, reason in pillories:
            member = ctx.guild.get_member(user_id)
            if member:
                try:
                    end_dt = dt.fromisoformat(end_time).replace(tzinfo=timezone.utc)
                    remaining = end_dt - utcnow()
                    minutes_left = max(0, int(remaining.total_seconds() / 60))

                    embed.add_field(
                        name=f"Pillory #{pillory_id} - {member.display_name}",
                        value=f"**Time left:** {minutes_left} minutes\n**Reason:** {reason}",
                        inline=False
                    )
                except ValueError:
                    pass

        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error listing pillories: {str(e)}", success=False))

@bot.command(name="pardon")
@commands.guild_only()
async def pardon_cmd(ctx, pillory_id: int):
    """Show mercy and end a pillory early with royal ceremony"""
    try:
        with sqlite3.connect(DB_NAME) as db:
            row = db.execute("SELECT user_id, active FROM active_pillories WHERE id=? AND guild_id=?",
                            (pillory_id, ctx.guild.id)).fetchone()

            if not row:
                return await ctx.send(embed=medieval_response(
                    f"No pillory with ID #{pillory_id} exists!",
                    success=False
                ))

            user_id, active = row
            if not active:
                return await ctx.send(embed=medieval_response(
                    f"Pillory #{pillory_id} is already ended!",
                    success=False
                ))

            # Check permissions
            if not ctx.author.guild_permissions.moderate_members:
                return await ctx.send(embed=medieval_response(
                    "Thou hast not the authority to grant pardons!",
                    success=False
                ))

            # End the pillory
            db.execute("UPDATE active_pillories SET active=0 WHERE id=?", (pillory_id,))
            db.commit()

        # Remove pillory role if set
        pillory_role_id = get_pillory_role(ctx.guild.id)
        if pillory_role_id:
            pillory_role = ctx.guild.get_role(pillory_role_id)
            if pillory_role:
                member = ctx.guild.get_member(user_id)
                if member:
                    try:
                        await member.remove_roles(pillory_role)
                    except discord.Forbidden:
                        pass

        # Get pillory channel and announce pardon with ceremony
        pillory_channel_id = get_pillory_channel(ctx.guild.id)
        if pillory_channel_id:
            pillory_channel = ctx.guild.get_channel(pillory_channel_id)
            if pillory_channel:
                member = ctx.guild.get_member(user_id)
                if member:
                    pardon_ceremonies = [
                        f"👑 **BY ROYAL MERCY** 👑\n\n@here\n\nThe Crown hath shown leniency! {member.mention} is released from the pillory by grace of {ctx.author.mention}!\n\n**Let this be a lesson learned, and may wisdom guide thee hereafter!**",

                        f"⚖️ **ROYAL PARDON GRANTED** ⚖️\n\n@here\n\n{ctx.author.mention} in their infinite wisdom hath granted mercy to {member.mention}!\n\n**The Crown shows clemency - walk henceforth with greater wisdom!**",

                        f"📜 **DECREE OF MERCY** 📜\n\n@here\n\nBy order of {ctx.author.mention}, {member.mention} is freed from yonder pillory!\n\n**Let all subjects mark this day when justice was tempered with mercy!**",

                        f"🕊️ **MERCY PREVAILS** 🕊️\n\n@here\n\nThe realm's heart grows soft! {ctx.author.mention} hath pardoned {member.mention} from their shame!\n\n**Go forth and sin no more, good subject!**",
                    ]

                    pardon_message = random.choice(pardon_ceremonies)
                    await pillory_channel.send(pardon_message)

        await ctx.send(embed=medieval_response(
            f"Pillory #{pillory_id} hath been ended by royal pardon!",
            success=True
        ))

    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error granting pardon: {str(e)}", success=False))

# Warning System Commands
@bot.command(name="warn")
@commands.guild_only()
async def warn_cmd(ctx, member: discord.Member, *, reason: str):
    """Issue a warning to a miscreant"""
    try:
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to issue warnings!",
                success=False
            ))

        if member.id == ctx.author.id:
            return await ctx.send(embed=medieval_response(
                "Thou cannot warn thyself!",
                success=False
            ))

        add_warning(ctx.guild.id, member.id, ctx.author.id, reason)

        embed = medieval_embed(
            title="⚠️ Royal Warning",
            description=f"{member.mention} hath been warned by {ctx.author.mention}!",
            color_name="orange"
        )
        embed.add_field(name="Reason", value=reason, inline=False)

        await ctx.send(embed=embed)

        # Try to DM the user
        try:
            dm_embed = medieval_embed(
                title="⚠️ Royal Warning Received",
                description=f"Thou hast been warned in **{ctx.guild.name}**!",
                color_name="orange"
            )
            dm_embed.add_field(name="Reason", value=reason, inline=False)
            dm_embed.add_field(name="Moderator", value=ctx.author.display_name, inline=False)
            await member.send(embed=dm_embed)
        except:
            pass

    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error issuing warning: {str(e)}", success=False))

@bot.command(name="warnings")
@commands.guild_only()
async def warnings_cmd(ctx, member: discord.Member = None):
    """Check warnings for a subject"""
    try:
        member = member or ctx.author
        warnings = get_warnings(ctx.guild.id, member.id)

        if not warnings:
            return await ctx.send(embed=medieval_response(
                f"{member.display_name} hath a clean record!",
                success=True
            ))

        embed = medieval_embed(
            title=f"⚠️ Warnings for {member.display_name}",
            description=f"Total warnings: **{len(warnings)}**",
            color_name="orange"
        )

        for i, (moderator_id, reason, timestamp) in enumerate(warnings[:5]):
            moderator = ctx.guild.get_member(moderator_id)
            mod_name = moderator.display_name if moderator else f"Moderator {moderator_id}"

            try:
                warn_time = dt.fromisoformat(timestamp).replace(tzinfo=timezone.utc)
                time_str = f"<t:{int(warn_time.timestamp())}:R>"
            except ValueError:
                time_str = "Unknown time"

            embed.add_field(
                name=f"Warning #{i+1}",
                value=f"**By:** {mod_name}\n**When:** {time_str}\n**Reason:** {reason}",
                inline=False
            )

        if len(warnings) > 5:
            embed.add_field(
                name="ℹ️ Note",
                value=f"Showing latest 5 of {len(warnings)} warnings",
                inline=False
            )

        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error checking warnings: {str(e)}", success=False))

@bot.command(name="clearwarn")
@commands.guild_only()
async def clearwarn_cmd(ctx, member: discord.Member):
    """Clear warnings from a repentant soul"""
    try:
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to clear warnings!",
                success=False
            ))

        with sqlite3.connect(DB_NAME) as db:
            db.execute("DELETE FROM warnings WHERE guild_id=? AND user_id=?", (ctx.guild.id, member.id))
            db.commit()

        await ctx.send(embed=medieval_response(
            f"All warnings for {member.display_name} have been cleared!",
            success=True
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error clearing warnings: {str(e)}", success=False))

# Moderation Commands
@bot.command(name="kick")
@commands.guild_only()
async def kick_cmd(ctx, member: discord.Member, *, reason: str = None):
    """Banish a knave from the realm"""
    try:
        if not ctx.author.guild_permissions.kick_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to banish souls!",
                success=False
            ))

        if member.id == ctx.author.id:
            return await ctx.send(embed=medieval_response(
                "Thou cannot banish thyself!",
                success=False
            ))

        if member.top_role >= ctx.author.top_role:
            return await ctx.send(embed=medieval_response(
                "Thou cannot banish one of equal or higher station!",
                success=False
            ))

        await member.kick(reason=reason)

        embed = medieval_embed(
            title="⚔️ Banishment",
            description=f"{member.display_name} hath been banished from the realm!",
            color_name="red"
        )
        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await ctx.send(embed=embed)
        add_moderation_log(ctx.guild.id, ctx.author.id, member.id, "kick", reason or "No reason given")

    except discord.Forbidden:
        await ctx.send(embed=medieval_response(
            "I lack the power to banish this soul!",
            success=False
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error banishing: {str(e)}", success=False))

@bot.command(name="ban")
@commands.guild_only()
async def ban_cmd(ctx, member: discord.Member, *, reason: str = None):
    """Permanently exile a criminal"""
    try:
        if not ctx.author.guild_permissions.ban_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to exile souls!",
                success=False
            ))

        if member.id == ctx.author.id:
            return await ctx.send(embed=medieval_response(
                "Thou cannot exile thyself!",
                success=False
            ))

        if member.top_role >= ctx.author.top_role:
            return await ctx.send(embed=medieval_response(
                "Thou cannot exile one of equal or higher station!",
                success=False
            ))

        await member.ban(reason=reason)

        embed = medieval_embed(
            title="🔨 Eternal Exile",
            description=f"{member.display_name} hath been forever exiled from the realm!",
            color_name="red"
        )
        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await ctx.send(embed=embed)
        add_moderation_log(ctx.guild.id, ctx.author.id, member.id, "ban", reason or "No reason given")

    except discord.Forbidden:
        await ctx.send(embed=medieval_response(
            "I lack the power to exile this soul!",
            success=False
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error exiling: {str(e)}", success=False))

@bot.command(name="unban")
@commands.guild_only()
async def unban_cmd(ctx, user_id: str, *, reason: str = None):
    """Grant royal pardon to an exile"""
    try:
        if not ctx.author.guild_permissions.ban_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to grant pardons!",
                success=False
            ))

        user = await bot.fetch_user(int(user_id))
        await ctx.guild.unban(user, reason=reason)

        embed = medieval_embed(
            title="⚖️ Royal Pardon",
            description=f"{user.display_name} hath been granted pardon and may return to the realm!",
            color_name="green"
        )
        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await ctx.send(embed=embed)
        add_moderation_log(ctx.guild.id, ctx.author.id, user.id, "unban", reason or "Royal pardon")

    except discord.NotFound:
        await ctx.send(embed=medieval_response(
            "This exile exists not in our records!",
            success=False
        ))
    except ValueError:
        await ctx.send(embed=medieval_response(
            "Provide a valid user ID, good sir!",
            success=False
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error granting pardon: {str(e)}", success=False))

@bot.command(name="mute")
@commands.guild_only()
async def mute_cmd(ctx, member: discord.Member, duration_minutes: int, *, reason: str = None):
    """Silence a chatterer for a time"""
    try:
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to silence souls!",
                success=False
            ))

        if member.id == ctx.author.id:
            return await ctx.send(embed=medieval_response(
                "Thou cannot silence thyself!",
                success=False
            ))

        if member.top_role >= ctx.author.top_role:
            return await ctx.send(embed=medieval_response(
                "Thou cannot silence one of equal or higher station!",
                success=False
            ))

        if duration_minutes < 1 or duration_minutes > 40320:  # Max 28 days
            return await ctx.send(embed=medieval_response(
                "Duration must be between 1 and 40320 minutes!",
                success=False
            ))

        duration = timedelta(minutes=duration_minutes)
        await member.timeout(duration, reason=reason)

        embed = medieval_embed(
            title="🔇 Silenced",
            description=f"{member.display_name} hath been silenced for {duration_minutes} minutes!",
            color_name="orange"
        )
        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await ctx.send(embed=embed)
        add_moderation_log(ctx.guild.id, ctx.author.id, member.id, "mute", reason or f"Muted for {duration_minutes} minutes")

    except discord.Forbidden:
        await ctx.send(embed=medieval_response(
            "I lack the power to silence this soul!",
            success=False
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error silencing: {str(e)}", success=False))

@bot.command(name="unmute")
@commands.guild_only()
async def unmute_cmd(ctx, member: discord.Member, *, reason: str = None):
    """Restore voice to the silenced"""
    try:
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to restore voices!",
                success=False
            ))

        await member.timeout(None, reason=reason)

        embed = medieval_embed(
            title="🔊 Voice Restored",
            description=f"{member.display_name} may speak once more!",
            color_name="green"
        )
        if reason:
            embed.add_field(name="Reason", value=reason, inline=False)

        await ctx.send(embed=embed)
        add_moderation_log(ctx.guild.id, ctx.author.id, member.id, "unmute", reason or "Mute lifted")

    except discord.Forbidden:
        await ctx.send(embed=medieval_response(
            "I cannot restore this soul's voice!",
            success=False
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error restoring voice: {str(e)}", success=False))

@bot.command(name="purge")
@commands.guild_only()
async def purge_cmd(ctx, amount: int):
    """Cleanse the chat of messages"""
    try:
        if not ctx.author.guild_permissions.manage_messages:
            return await ctx.send(embed=medieval_response(
                "Thou hast not the authority to cleanse messages!",
                success=False
            ))

        if amount < 1 or amount > 100:
            return await ctx.send(embed=medieval_response(
                "Thou mayest purge between 1 and 100 messages!",
                success=False
            ))

        deleted = await ctx.channel.purge(limit=amount + 1)  # +1 for the command message

        embed = medieval_embed(
            title="🧹 Chat Cleansed",
            description=f"**{len(deleted) - 1}** messages have been purged from the records!",
            color_name="green"
        )

        msg = await ctx.send(embed=embed)
        await asyncio.sleep(5)
        await msg.delete()

    except discord.Forbidden:
        await ctx.send(embed=medieval_response(
            "I lack the power to cleanse these messages!",
            success=False
        ))
    except Exception as e:
        await ctx.send(embed=medieval_response(f"Error cleansing chat: {str(e)}", success=False))

# ---------- SLASH COMMANDS ----------
@tree.command(name="help", description="View the royal charter of commands")
@app_commands.guild_only
async def slash_help(interaction: discord.Interaction):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await _help(ctx)

@tree.command(name="pillory", description="Place a knave in public shame")
@app_commands.describe(member="The miscreant to pillory", duration="Duration in minutes", reason="The offense committed")
@app_commands.guild_only
async def slash_pillory(interaction: discord.Interaction, member: discord.Member, duration: int, reason: str):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await pillory_cmd(ctx, member, duration, reason=reason)

@tree.command(name="pbypass", description="Set roles immune to pillory punishment")
@app_commands.describe(roles="The roles to grant bypass privilege (mention them)")
@app_commands.guild_only
async def slash_pbypass(interaction: discord.Interaction, roles: str):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)

    # Parse role mentions from string
    role_ids = [int(r.strip("<@&>")) for r in roles.split() if "<@&" in r]
    discord_roles = [ctx.guild.get_role(role_id) for role_id in role_ids if ctx.guild.get_role(role_id)]

    await set_pillory_bypass_cmd(ctx, *discord_roles)

@tree.command(name="pallow", description="Set roles allowed to use pillory commands")
@app_commands.describe(roles="The roles to grant pillory privileges (mention them)")
@app_commands.guild_only
async def slash_pallow(interaction: discord.Interaction, roles: str):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)

    # Parse role mentions from string
    role_ids = [int(r.strip("<@&>")) for r in roles.split() if "<@&" in r]
    discord_roles = [ctx.guild.get_role(role_id) for role_id in role_ids if ctx.guild.get_role(role_id)]

    await set_pillory_allowed_roles_cmd(ctx, *discord_roles)

@tree.command(name="pbypasslist", description="List roles with pillory bypass privilege")
@app_commands.guild_only
async def slash_pbypasslist(interaction: discord.Interaction):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await list_pillory_bypass_roles_cmd(ctx)

@tree.command(name="pallowlist", description="List roles allowed to use pillory commands")
@app_commands.guild_only
async def slash_pallowlist(interaction: discord.Interaction):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await list_pillory_allowed_roles_cmd(ctx)

@tree.command(name="pillories", description="View active pillories in the realm")
@app_commands.guild_only
async def slash_pillories(interaction: discord.Interaction):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await list_pillories(ctx)

@tree.command(name="pardon", description="Show mercy and end a pillory early")
@app_commands.describe(pillory_id="The ID of the pillory to end")
@app_commands.guild_only
async def slash_pardon(interaction: discord.Interaction, pillory_id: int):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await pardon_cmd(ctx, pillory_id)

@tree.command(name="warn", description="Issue a warning to a miscreant")
@app_commands.describe(member="The member to warn", reason="The reason for the warning")
@app_commands.guild_only
async def slash_warn(interaction: discord.Interaction, member: discord.Member, reason: str):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await warn_cmd(ctx, member, reason=reason)

@tree.command(name="warnings", description="Check warnings for a subject")
@app_commands.describe(member="The member to check (optional)")
@app_commands.guild_only
async def slash_warnings(interaction: discord.Interaction, member: discord.Member = None):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await warnings_cmd(ctx, member=member)

@tree.command(name="kick", description="Banish a knave from the realm")
@app_commands.describe(member="The member to kick", reason="The reason for banishment")
@app_commands.guild_only
async def slash_kick(interaction: discord.Interaction, member: discord.Member, reason: str = None):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await kick_cmd(ctx, member, reason=reason)

@tree.command(name="ban", description="Permanently exile a criminal")
@app_commands.describe(member="The member to ban", reason="The reason for exile")
@app_commands.guild_only
async def slash_ban(interaction: discord.Interaction, member: discord.Member, reason: str = None):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await ban_cmd(ctx, member, reason=reason)

@tree.command(name="mute", description="Silence a chatterer for a time")
@app_commands.describe(member="The member to mute", duration="Duration in minutes", reason="The reason for silence")
@app_commands.guild_only
async def slash_mute(interaction: discord.Interaction, member: discord.Member, duration: int, reason: str = None):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await mute_cmd(ctx, member, duration, reason=reason)

@tree.command(name="purge", description="Cleanse the chat of messages")
@app_commands.describe(amount="Number of messages to purge (1-100)")
@app_commands.guild_only
async def slash_purge(interaction: discord.Interaction, amount: int):
    class MockCtx:
        def __init__(self, interaction):
            self.author = interaction.user
            self.guild = interaction.guild
            self.send = interaction.response.send_message
    ctx = MockCtx(interaction)
    await purge_cmd(ctx, amount)

# ---------- ON READY ----------
@bot.event
async def on_ready():
    try:
        print(f'⚔️ Medieval Moderator Bot hath awakened as {bot.user} (ID: {bot.user.id})')
        print('🎯 Enhanced pillory system ready for dramatic public shaming!')
        print('⚖️ Moderation tools sharpened with medieval ceremony!')
        print('🔗 Slash commands loaded!')
        print('------')

        # Sync slash commands
        try:
            synced = await tree.sync()
            print(f"✅ Synced {len(synced)} slash commands")
        except Exception as e:
            print(f"❌ Failed to sync slash commands: {e}")

        # Start background tasks
        if not check_pillories.is_running():
            check_pillories.start()

    except Exception as e:
        print(f"Error in on_ready: {e}")

# ---------- ERROR HANDLER ----------
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return

    # Handle specific errors
    if isinstance(error, commands.MissingPermissions):
        await ctx.send(embed=medieval_response("🚫 Thou lacketh the royal seal for this command!", success=False))
    elif isinstance(error, commands.NoPrivateMessage):
        await ctx.send(embed=medieval_response("⚠️ This command may not be used in private chambers!", success=False))
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(embed=medieval_response("Thou hast forgotten a required argument!", success=False))
    elif isinstance(error, commands.BadArgument):
        await ctx.send(embed=medieval_response("Thy argument is flawed, good sir!", success=False))
    else:
        print(f"Unhandled error: {type(error).__name__}: {error}")
        await ctx.send(embed=medieval_response("An ill omen befell the royal guards!", success=False))

@tree.error
async def on_app_command_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("🚫 Thou lacketh the royal seal for this command!", ephemeral=True)
    else:
        await interaction.response.send_message("An ill omen befell the royal guards!", ephemeral=True)
        print(f"Slash command error: {type(error).__name__}: {error}")

# ---------- RUN ----------
if __name__ == "__main__":
    try:
        init_db()
        print("⚔️ Initializing Fixed Medieval Moderator Bot...")
        print("🎯 Setting up dramatic pillory system with @here notifications...")
        print("⚖️ Loading moderation tools with working role system...")
        print("🔗 Preparing slash commands...")
        print("👑 Bot ready for royal justice with working bypass!")
        bot.run(TOKEN)
    except Exception as e:
        print(f"Failed to start bot: {e}")
