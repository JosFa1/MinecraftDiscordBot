"""
Minecraft Discord Bot - Main Entry Point
"""
import discord
from discord.ext import commands
import asyncio
import logging
from pathlib import Path
from config import Config
from database.models import init_db
from utils import MessageQueue

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Bot intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True


class MinecraftBot(commands.Bot):
    """Main bot class"""
    
    def __init__(self):
        super().__init__(
            command_prefix=Config.BOT_PREFIX,
            intents=intents,
            help_command=None
        )
        self.message_queue = None
    
    async def setup_hook(self):
        """Setup hook called before bot starts"""
        # Initialize database
        try:
            init_db()
            logger.info("Database initialized")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
        
        # Load cogs
        cog_files = [
            'cogs.whitelist',
            'cogs.server',
            'cogs.moderation',
            'cogs.stats',
            'cogs.time_capsules',
            'cogs.builds',
            'cogs.alerts',
            'cogs.messages',
            'cogs.events',
            'cogs.console',
            'cogs.join_messages',
        ]
        
        for cog in cog_files:
            try:
                await self.load_extension(cog)
                logger.info(f"Loaded cog: {cog}")
            except Exception as e:
                logger.error(f"Failed to load cog {cog}: {e}")
        
        # Sync commands
        try:
            if Config.DISCORD_GUILD_ID:
                guild = discord.Object(id=Config.DISCORD_GUILD_ID)
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
                logger.info(f"Commands synced to guild {Config.DISCORD_GUILD_ID}")
            else:
                await self.tree.sync()
                logger.info("Commands synced globally")
        except Exception as e:
            logger.error(f"Failed to sync commands: {e}")
        
        # Initialize message queue
        self.message_queue = MessageQueue(self)
        self.message_queue.start()
        logger.info("Message queue started")
        
        # Start background tasks
        from tasks import time_capsule_task, story_recap_task
        asyncio.create_task(time_capsule_task(self))
        asyncio.create_task(story_recap_task(self))
        logger.info("Background tasks started")
    
    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f"Bot is ready! Logged in as {self.user}")
        logger.info(f"Connected to {len(self.guilds)} guild(s)")
        
        # Set status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="the Minecraft server"
            )
        )
    
    async def on_command_error(self, ctx, error):
        """Handle command errors"""
        if isinstance(error, commands.CommandNotFound):
            return
        
        logger.error(f"Command error: {error}")
        
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to use this command.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Missing required argument: {error.param.name}")
        else:
            await ctx.send("❌ An error occurred while executing the command.")
    
    async def close(self):
        """Cleanup on bot shutdown"""
        if self.message_queue:
            self.message_queue.stop()
            await self.message_queue.flush_all()
        
        await super().close()
        logger.info("Bot shut down")


def main():
    """Main entry point"""
    bot = MinecraftBot()
    
    try:
        bot.run(Config.DISCORD_TOKEN)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")


if __name__ == "__main__":
    main()
