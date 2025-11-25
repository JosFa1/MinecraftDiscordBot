"""
Server control commands
"""
import discord
from discord import app_commands
from discord.ext import commands
import asyncio
from utils import rcon_manager, check_admin
from config import Config
import logging

logger = logging.getLogger(__name__)


class ServerCog(commands.Cog):
    """Server control and management commands"""
    
    def __init__(self, bot):
        self.bot = bot
        self.server_locked = False
        self.restart_pending = {}
    
    @app_commands.command(name="status", description="Check server status")
    async def status(self, interaction: discord.Interaction):
        """Get server status"""
        await interaction.response.defer()
        
        info = await rcon_manager.get_server_info()
        
        embed = discord.Embed(
            title="🎮 Server Status",
            color=discord.Color.green() if info.get('online') else discord.Color.red()
        )
        
        if info.get('online'):
            embed.add_field(name="Status", value="🟢 Online", inline=True)
            embed.add_field(name="Players", value=f"{info['player_count']} online", inline=True)
            
            if info.get('players'):
                players_list = ", ".join(f"`{p}`" for p in info['players'])
                embed.add_field(name="Online Players", value=players_list, inline=False)
            
            if self.server_locked:
                embed.add_field(name="⚠️ Server Locked", value="No one can join right now", inline=False)
        else:
            embed.add_field(name="Status", value="🔴 Offline", inline=True)
            if 'error' in info:
                embed.add_field(name="Error", value=info['error'], inline=False)
        
        embed.set_footer(text=f"Server: {Config.MC_SERVER_HOST}:{Config.MC_SERVER_PORT}")
        
        await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="restart", description="[Admin] Restart the server with countdown")
    @app_commands.describe(seconds="Countdown duration in seconds (default: 60)")
    async def restart(self, interaction: discord.Interaction, seconds: int = 60):
        """Restart the server with countdown"""
        if not await check_admin(interaction):
            return
        
        user_id = interaction.user.id
        
        # Check if restart already pending
        if user_id in self.restart_pending:
            await interaction.response.send_message(
                "⏳ You already have a restart pending. Use `/restart-confirm` to proceed.",
                ephemeral=True
            )
            return
        
        self.restart_pending[user_id] = seconds
        
        await interaction.response.send_message(
            f"⚠️ **Server Restart Requested**\n"
            f"Countdown: {seconds} seconds\n"
            f"Use `/restart-confirm` within 60 seconds to proceed.",
            ephemeral=True
        )
        
        # Auto-cancel after 60 seconds
        await asyncio.sleep(60)
        if user_id in self.restart_pending:
            del self.restart_pending[user_id]
    
    @app_commands.command(name="restart-confirm", description="[Admin] Confirm server restart")
    async def restart_confirm(self, interaction: discord.Interaction):
        """Confirm the restart"""
        if not await check_admin(interaction):
            return
        
        user_id = interaction.user.id
        
        if user_id not in self.restart_pending:
            await interaction.response.send_message(
                "❌ No restart pending. Use `/restart` first.",
                ephemeral=True
            )
            return
        
        countdown = self.restart_pending.pop(user_id)
        
        await interaction.response.send_message(
            f"✅ Server restart confirmed! Countdown starting: {countdown} seconds",
            ephemeral=True
        )
        
        # Start countdown
        await self._execute_restart(countdown)
    
    async def _execute_restart(self, countdown: int):
        """Execute the restart with countdown"""
        intervals = [60, 30, 15, 10, 5, 4, 3, 2, 1]
        
        for i in range(countdown, 0, -1):
            if i in intervals:
                message = f"⚠️ Server restarting in {i} seconds!"
                await rcon_manager.broadcast(message)
                
                # Also post in Discord chat channel
                if Config.CHANNEL_CHAT:
                    channel = self.bot.get_channel(Config.CHANNEL_CHAT)
                    if channel:
                        await channel.send(f"🔄 **{message}**")
            
            await asyncio.sleep(1)
        
        # Save and restart
        await rcon_manager.execute_command("save-all")
        await asyncio.sleep(2)
        await rcon_manager.execute_command("stop")
        
        # Log to technical channel
        if Config.CHANNEL_LOG_TECHNICAL:
            log_channel = self.bot.get_channel(Config.CHANNEL_LOG_TECHNICAL)
            if log_channel:
                await log_channel.send(
                    f"🔄 **Server Restarted**\n"
                    f"Server has been stopped for restart."
                )
    
    @app_commands.command(name="lock", description="[Admin] Lock the server (prevent all joins)")
    async def lock(self, interaction: discord.Interaction):
        """Lock the server"""
        if not await check_admin(interaction):
            return
        
        self.server_locked = True
        await rcon_manager.broadcast("⚠️ Server is now locked. No new players can join.")
        
        await interaction.response.send_message("🔒 Server locked successfully.")
        
        # Log
        if Config.CHANNEL_LOG_TECHNICAL:
            log_channel = self.bot.get_channel(Config.CHANNEL_LOG_TECHNICAL)
            if log_channel:
                await log_channel.send(
                    f"🔒 **Server Locked**\n"
                    f"By: {interaction.user.mention}"
                )
    
    @app_commands.command(name="unlock", description="[Admin] Unlock the server")
    async def unlock(self, interaction: discord.Interaction):
        """Unlock the server"""
        if not await check_admin(interaction):
            return
        
        self.server_locked = False
        await rcon_manager.broadcast("✅ Server is now unlocked.")
        
        await interaction.response.send_message("🔓 Server unlocked successfully.")
        
        # Log
        if Config.CHANNEL_LOG_TECHNICAL:
            log_channel = self.bot.get_channel(Config.CHANNEL_LOG_TECHNICAL)
            if log_channel:
                await log_channel.send(
                    f"🔓 **Server Unlocked**\n"
                    f"By: {interaction.user.mention}"
                )
    
    @app_commands.command(name="broadcast", description="[Admin] Broadcast a message to all players")
    @app_commands.describe(message="The message to broadcast")
    async def broadcast(self, interaction: discord.Interaction, message: str):
        """Broadcast a message to all players"""
        if not await check_admin(interaction):
            return
        
        success = await rcon_manager.broadcast(message)
        
        if success:
            await interaction.response.send_message(
                f"📢 Broadcasted: `{message}`",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                "❌ Failed to broadcast message.",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(ServerCog(bot))
