"""
Custom join messages
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import get_db_session, Player
from config import Config
import logging

logger = logging.getLogger(__name__)


class JoinMessagesCog(commands.Cog):
    """Custom join message system"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="joinmessage-set", description="Set your custom join message")
    @app_commands.describe(message="Your custom join message")
    async def set_join_message(self, interaction: discord.Interaction, message: str):
        """Set custom join message"""
        if not Config.ENABLE_CUSTOM_JOIN_MESSAGES:
            await interaction.response.send_message(
                "Custom join messages are currently disabled.",
                ephemeral=True
            )
            return
        
        if len(message) > 200:
            await interaction.response.send_message(
                "❌ Join message must be 200 characters or less.",
                ephemeral=True
            )
            return
        
        # Basic content filter
        banned_words = ['discord.gg', 'http://', 'https://']
        if any(word in message.lower() for word in banned_words):
            await interaction.response.send_message(
                "❌ Join message cannot contain links or invites.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "❌ You need to whitelist yourself first with `/whitelist <minecraft_name>`",
                    ephemeral=True
                )
                return
            
            player.custom_join_message = message
        
        await interaction.response.send_message(
            f"✅ Your custom join message has been set!\n\n"
            f"Preview: `{message}`",
            ephemeral=True
        )
    
    @app_commands.command(name="joinmessage-clear", description="Clear your custom join message")
    async def clear_join_message(self, interaction: discord.Interaction):
        """Clear custom join message"""
        if not Config.ENABLE_CUSTOM_JOIN_MESSAGES:
            await interaction.response.send_message(
                "Custom join messages are currently disabled.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "❌ Player not found.",
                    ephemeral=True
                )
                return
            
            player.custom_join_message = None
        
        await interaction.response.send_message(
            "✅ Your custom join message has been cleared.",
            ephemeral=True
        )
    
    @app_commands.command(name="joinmessage-view", description="View your current join message")
    async def view_join_message(self, interaction: discord.Interaction):
        """View current join message"""
        if not Config.ENABLE_CUSTOM_JOIN_MESSAGES:
            await interaction.response.send_message(
                "Custom join messages are currently disabled.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player or not player.custom_join_message:
                await interaction.response.send_message(
                    "You don't have a custom join message set.\n"
                    "Use `/joinmessage-set` to create one!",
                    ephemeral=True
                )
                return
            
            await interaction.response.send_message(
                f"Your current join message:\n`{player.custom_join_message}`",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(JoinMessagesCog(bot))
