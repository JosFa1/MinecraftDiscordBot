"""
Whitelist management commands
"""
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta
from database import get_db_session, Player, Whitelist
from utils import rcon_manager, check_admin
from config import Config
import logging

logger = logging.getLogger(__name__)


class WhitelistCog(commands.Cog):
    """Self-service whitelist commands"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="whitelist", description="Add yourself to the server whitelist")
    @app_commands.describe(minecraft_name="Your Minecraft username")
    async def whitelist_add(self, interaction: discord.Interaction, minecraft_name: str):
        """Add a player to the whitelist"""
        # Validate minecraft name
        if not minecraft_name.isalnum() or len(minecraft_name) > 16:
            await interaction.response.send_message(
                "Invalid Minecraft username. Must be alphanumeric and max 16 characters.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            # Check if player exists
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if player:
                # Check cooldown
                last_whitelist = session.query(Whitelist).filter_by(
                    player_id=player.id
                ).order_by(Whitelist.added_at.desc()).first()
                
                if last_whitelist:
                    cooldown_end = last_whitelist.added_at + timedelta(hours=Config.WHITELIST_COOLDOWN_HOURS)
                    if datetime.utcnow() < cooldown_end:
                        remaining = cooldown_end - datetime.utcnow()
                        hours = int(remaining.total_seconds() / 3600)
                        await interaction.response.send_message(
                            f"⏳ You're on cooldown. Try again in {hours} hours.",
                            ephemeral=True
                        )
                        return
                
                # Check max names limit
                active_whitelists = session.query(Whitelist).filter_by(
                    player_id=player.id,
                    is_active=True
                ).count()
                
                if active_whitelists >= Config.MAX_MINECRAFT_NAMES_PER_USER:
                    await interaction.response.send_message(
                        f"❌ You've reached the limit of {Config.MAX_MINECRAFT_NAMES_PER_USER} whitelisted names.",
                        ephemeral=True
                    )
                    return
            else:
                # Create new player
                player = Player(
                    discord_id=interaction.user.id,
                    minecraft_name=minecraft_name
                )
                session.add(player)
                session.flush()
            
            # Check if already whitelisted
            existing = session.query(Whitelist).filter_by(
                minecraft_name=minecraft_name,
                is_active=True
            ).first()
            
            if existing:
                await interaction.response.send_message(
                    f"✅ `{minecraft_name}` is already whitelisted!",
                    ephemeral=True
                )
                return
            
            # Add to whitelist via RCON
            await interaction.response.defer(ephemeral=True)
            
            success = await rcon_manager.whitelist_add(minecraft_name)
            
            if success:
                # Add to database
                whitelist_entry = Whitelist(
                    player_id=player.id,
                    minecraft_name=minecraft_name,
                    is_active=True
                )
                session.add(whitelist_entry)
                
                # Send confirmation
                await interaction.followup.send(
                    f"✅ Successfully added `{minecraft_name}` to the whitelist!\n\n"
                    f"**Server IP:** {Config.MC_SERVER_HOST}:{Config.MC_SERVER_PORT}\n"
                    f"Please follow server rules and be respectful to others.",
                    ephemeral=True
                )
                
                # Log to whitelist channel
                if Config.CHANNEL_LOG_WHITELIST:
                    log_channel = self.bot.get_channel(Config.CHANNEL_LOG_WHITELIST)
                    if log_channel:
                        await log_channel.send(
                            f"✅ **Whitelist Added**\n"
                            f"Player: `{minecraft_name}`\n"
                            f"Discord: {interaction.user.mention}\n"
                            f"Time: <t:{int(datetime.utcnow().timestamp())}:R>"
                        )
            else:
                await interaction.followup.send(
                    "❌ Failed to add you to the whitelist. The server may be offline. Try again later.",
                    ephemeral=True
                )
    
    @app_commands.command(name="whitelist-remove", description="[Staff] Remove a player from the whitelist")
    @app_commands.describe(minecraft_name="The Minecraft username to remove")
    async def whitelist_remove(self, interaction: discord.Interaction, minecraft_name: str):
        """Remove a player from the whitelist (staff only)"""
        if not await check_admin(interaction):
            return
        
        await interaction.response.defer()
        
        # Remove via RCON
        success = await rcon_manager.whitelist_remove(minecraft_name)
        
        if success:
            with get_db_session() as session:
                # Deactivate in database
                whitelist = session.query(Whitelist).filter_by(
                    minecraft_name=minecraft_name,
                    is_active=True
                ).first()
                
                if whitelist:
                    whitelist.is_active = False
            
            await interaction.followup.send(f"✅ Removed `{minecraft_name}` from the whitelist.")
            
            # Log
            if Config.CHANNEL_LOG_WHITELIST:
                log_channel = self.bot.get_channel(Config.CHANNEL_LOG_WHITELIST)
                if log_channel:
                    await log_channel.send(
                        f"🗑️ **Whitelist Removed**\n"
                        f"Player: `{minecraft_name}`\n"
                        f"By: {interaction.user.mention}\n"
                        f"Time: <t:{int(datetime.utcnow().timestamp())}:R>"
                    )
        else:
            await interaction.followup.send("❌ Failed to remove from whitelist.")
    
    @app_commands.command(name="whitelist-list", description="[Staff] View all whitelisted players")
    async def whitelist_list(self, interaction: discord.Interaction):
        """List all whitelisted players (staff only)"""
        if not await check_admin(interaction):
            return
        
        await interaction.response.defer()
        
        with get_db_session() as session:
            whitelists = session.query(Whitelist).filter_by(is_active=True).all()
            
            if not whitelists:
                await interaction.followup.send("No players are whitelisted.")
                return
            
            # Create embed
            embed = discord.Embed(
                title="📋 Whitelisted Players",
                description=f"Total: {len(whitelists)} players",
                color=discord.Color.blue()
            )
            
            # Group by batches of 20
            names = [w.minecraft_name for w in whitelists]
            for i in range(0, len(names), 20):
                batch = names[i:i+20]
                embed.add_field(
                    name=f"Players {i+1}-{i+len(batch)}",
                    value="\n".join(f"• `{name}`" for name in batch),
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)


async def setup(bot):
    await bot.add_cog(WhitelistCog(bot))
