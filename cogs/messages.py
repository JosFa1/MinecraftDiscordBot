"""
Offline messages system
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import get_db_session, Player, OfflineMessage
from config import Config
import logging

logger = logging.getLogger(__name__)


class MessagesCog(commands.Cog):
    """Offline message system"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="msg", description="Send a message to an offline player")
    @app_commands.describe(
        minecraft_name="The player to message",
        message="Your message"
    )
    async def send_message(
        self,
        interaction: discord.Interaction,
        minecraft_name: str,
        message: str
    ):
        """Send an offline message"""
        if len(message) > 500:
            await interaction.response.send_message(
                "❌ Message must be 500 characters or less.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            # Find recipient
            recipient = session.query(Player).filter_by(minecraft_name=minecraft_name).first()
            
            if not recipient:
                await interaction.response.send_message(
                    f"❌ Player `{minecraft_name}` not found.",
                    ephemeral=True
                )
                return
            
            # Create message
            offline_msg = OfflineMessage(
                recipient_id=recipient.id,
                sender_discord_id=interaction.user.id,
                sender_name=str(interaction.user),
                message=message,
                read=False
            )
            session.add(offline_msg)
        
        await interaction.response.send_message(
            f"✅ Message sent to `{minecraft_name}`. They'll see it when they next join.",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(MessagesCog(bot))
