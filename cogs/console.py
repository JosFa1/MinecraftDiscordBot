"""
Console command handler
"""
import discord
from discord.ext import commands
from utils import rcon_manager, filter_coordinates, is_admin, is_staff
from config import Config
import logging

logger = logging.getLogger(__name__)


class ConsoleCog(commands.Cog):
    """Console command handler for staff"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Listen for messages in console channel"""
        # Ignore bots
        if message.author.bot:
            return
        
        # Check if this is the console channel
        if message.channel.id != Config.CHANNEL_CONSOLE:
            return
        
        # Check permissions
        if not isinstance(message.author, discord.Member):
            return
        
        if not is_staff(message.author):
            await message.channel.send(
                f"{message.author.mention} You need staff permissions to use the console."
            )
            return
        
        # Execute command
        command = message.content.strip()
        
        if not command:
            return
        
        # Log command
        logger.info(f"Console command from {message.author}: {command}")
        
        # Execute via RCON
        try:
            result = await rcon_manager.execute_command(command)
            
            # Filter coordinates from output
            filtered_result = filter_coordinates(result)
            
            # Split long results
            if len(filtered_result) > 1900:
                # Send in chunks
                chunks = [filtered_result[i:i+1900] for i in range(0, len(filtered_result), 1900)]
                for chunk in chunks:
                    await message.channel.send(f"```\n{chunk}\n```")
            else:
                await message.channel.send(f"```\n{filtered_result}\n```")
        
        except Exception as e:
            logger.error(f"Console command error: {e}")
            await message.channel.send(f"❌ Error executing command: {str(e)}")


async def setup(bot):
    await bot.add_cog(ConsoleCog(bot))
