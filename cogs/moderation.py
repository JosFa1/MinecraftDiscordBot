"""
Moderation commands
"""
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime
from database import get_db_session, Player, Warning, ModAction, StaffNote
from utils import rcon_manager, check_moderator
from config import Config
import logging

logger = logging.getLogger(__name__)


class ModerationCog(commands.Cog):
    """Moderation and player management commands"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="kick", description="[Mod] Kick a player from the server")
    @app_commands.describe(
        minecraft_name="The player to kick",
        reason="Reason for kicking"
    )
    async def kick(self, interaction: discord.Interaction, minecraft_name: str, reason: str = "No reason provided"):
        """Kick a player"""
        if not await check_moderator(interaction):
            return
        
        await interaction.response.defer()
        
        success = await rcon_manager.kick_player(minecraft_name, reason)
        
        if success:
            # Log to database
            with get_db_session() as session:
                mod_action = ModAction(
                    action_type='kick',
                    target_minecraft_name=minecraft_name,
                    moderator_discord_id=interaction.user.id,
                    moderator_name=str(interaction.user),
                    reason=reason
                )
                session.add(mod_action)
            
            await interaction.followup.send(f"✅ Kicked `{minecraft_name}`: {reason}")
            
            # Log to mod channel
            if Config.CHANNEL_LOG_MOD:
                log_channel = self.bot.get_channel(Config.CHANNEL_LOG_MOD)
                if log_channel:
                    embed = discord.Embed(
                        title="👢 Player Kicked",
                        color=discord.Color.orange()
                    )
                    embed.add_field(name="Player", value=f"`{minecraft_name}`", inline=True)
                    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
                    embed.add_field(name="Reason", value=reason, inline=False)
                    embed.timestamp = datetime.utcnow()
                    await log_channel.send(embed=embed)
        else:
            await interaction.followup.send("❌ Failed to kick player.")
    
    @app_commands.command(name="ban", description="[Mod] Ban a player from the server")
    @app_commands.describe(
        minecraft_name="The player to ban",
        reason="Reason for banning"
    )
    async def ban(self, interaction: discord.Interaction, minecraft_name: str, reason: str = "No reason provided"):
        """Ban a player"""
        if not await check_moderator(interaction):
            return
        
        await interaction.response.defer()
        
        success = await rcon_manager.ban_player(minecraft_name, reason)
        
        if success:
            # Update database
            with get_db_session() as session:
                # Mark player as banned
                player = session.query(Player).filter_by(minecraft_name=minecraft_name).first()
                if player:
                    player.is_banned = True
                
                # Log action
                mod_action = ModAction(
                    action_type='ban',
                    target_minecraft_name=minecraft_name,
                    moderator_discord_id=interaction.user.id,
                    moderator_name=str(interaction.user),
                    reason=reason
                )
                session.add(mod_action)
            
            await interaction.followup.send(f"🔨 Banned `{minecraft_name}`: {reason}")
            
            # Log to mod channel
            if Config.CHANNEL_LOG_MOD:
                log_channel = self.bot.get_channel(Config.CHANNEL_LOG_MOD)
                if log_channel:
                    embed = discord.Embed(
                        title="🔨 Player Banned",
                        color=discord.Color.red()
                    )
                    embed.add_field(name="Player", value=f"`{minecraft_name}`", inline=True)
                    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
                    embed.add_field(name="Reason", value=reason, inline=False)
                    embed.timestamp = datetime.utcnow()
                    await log_channel.send(embed=embed)
        else:
            await interaction.followup.send("❌ Failed to ban player.")
    
    @app_commands.command(name="warn", description="[Mod] Warn a player")
    @app_commands.describe(
        minecraft_name="The player to warn",
        reason="Reason for warning"
    )
    async def warn(self, interaction: discord.Interaction, minecraft_name: str, reason: str):
        """Warn a player"""
        if not await check_moderator(interaction):
            return
        
        with get_db_session() as session:
            # Get or create player
            player = session.query(Player).filter_by(minecraft_name=minecraft_name).first()
            
            if not player:
                await interaction.response.send_message(
                    f"❌ Player `{minecraft_name}` not found in database.",
                    ephemeral=True
                )
                return
            
            # Add warning
            warning = Warning(
                player_id=player.id,
                moderator_discord_id=interaction.user.id,
                moderator_name=str(interaction.user),
                reason=reason
            )
            session.add(warning)
            
            # Count total warnings
            warning_count = session.query(Warning).filter_by(player_id=player.id).count()
            
            # Log action
            mod_action = ModAction(
                action_type='warn',
                target_minecraft_name=minecraft_name,
                moderator_discord_id=interaction.user.id,
                moderator_name=str(interaction.user),
                reason=reason
            )
            session.add(mod_action)
        
        await interaction.response.send_message(
            f"⚠️ Warned `{minecraft_name}`: {reason}\n"
            f"Total warnings: {warning_count}"
        )
        
        # Send message to player in game
        await rcon_manager.send_title(
            minecraft_name,
            "⚠ Warning",
            reason
        )
        
        # Log to mod channel
        if Config.CHANNEL_LOG_MOD:
            log_channel = self.bot.get_channel(Config.CHANNEL_LOG_MOD)
            if log_channel:
                embed = discord.Embed(
                    title="⚠️ Player Warned",
                    color=discord.Color.gold()
                )
                embed.add_field(name="Player", value=f"`{minecraft_name}`", inline=True)
                embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
                embed.add_field(name="Total Warnings", value=str(warning_count), inline=True)
                embed.add_field(name="Reason", value=reason, inline=False)
                embed.timestamp = datetime.utcnow()
                await log_channel.send(embed=embed)
    
    @app_commands.command(name="staffnote", description="[Staff] Add a note about a player")
    @app_commands.describe(
        minecraft_name="The player",
        note="The note to add"
    )
    async def staff_note(self, interaction: discord.Interaction, minecraft_name: str, note: str):
        """Add a staff note about a player"""
        if not await check_moderator(interaction):
            return
        
        with get_db_session() as session:
            staff_note = StaffNote(
                minecraft_name=minecraft_name,
                staff_discord_id=interaction.user.id,
                staff_name=str(interaction.user),
                note=note
            )
            session.add(staff_note)
        
        await interaction.response.send_message(
            f"📝 Added staff note for `{minecraft_name}`",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(ModerationCog(bot))
