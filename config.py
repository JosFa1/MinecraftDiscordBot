"""
Configuration management for the Minecraft Discord Bot
"""
import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables
load_dotenv()


class Config:
    """Main configuration class"""
    
    # Discord Configuration
    DISCORD_TOKEN: str = os.getenv('DISCORD_TOKEN', '')
    DISCORD_GUILD_ID: int = int(os.getenv('DISCORD_GUILD_ID', '0'))
    BOT_PREFIX: str = os.getenv('BOT_PREFIX', '/')
    
    # Minecraft Server Configuration
    MC_SERVER_HOST: str = os.getenv('MC_SERVER_HOST', 'localhost')
    MC_SERVER_PORT: int = int(os.getenv('MC_SERVER_PORT', '25565'))
    MC_RCON_HOST: str = os.getenv('MC_RCON_HOST', 'localhost')
    MC_RCON_PORT: int = int(os.getenv('MC_RCON_PORT', '25575'))
    MC_RCON_PASSWORD: str = os.getenv('MC_RCON_PASSWORD', '')
    
    # Database Configuration
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'sqlite:///bot_data.db')
    
    # Timezone
    TIMEZONE: str = os.getenv('TIMEZONE', 'America/New_York')
    
    # Channel IDs
    CHANNEL_CHAT: Optional[int] = int(os.getenv('CHANNEL_CHAT', '0')) or None
    CHANNEL_CONSOLE: Optional[int] = int(os.getenv('CHANNEL_CONSOLE', '0')) or None
    CHANNEL_LOG_JOINS: Optional[int] = int(os.getenv('CHANNEL_LOG_JOINS', '0')) or None
    CHANNEL_LOG_MOD: Optional[int] = int(os.getenv('CHANNEL_LOG_MOD', '0')) or None
    CHANNEL_LOG_WHITELIST: Optional[int] = int(os.getenv('CHANNEL_LOG_WHITELIST', '0')) or None
    CHANNEL_LOG_TECHNICAL: Optional[int] = int(os.getenv('CHANNEL_LOG_TECHNICAL', '0')) or None
    CHANNEL_EVENTS: Optional[int] = int(os.getenv('CHANNEL_EVENTS', '0')) or None
    CHANNEL_STORIES: Optional[int] = int(os.getenv('CHANNEL_STORIES', '0')) or None
    CHANNEL_STAFF_CHAT: Optional[int] = int(os.getenv('CHANNEL_STAFF_CHAT', '0')) or None
    
    # Role IDs
    ROLE_ADMIN: Optional[int] = int(os.getenv('ROLE_ADMIN', '0')) or None
    ROLE_MODERATOR: Optional[int] = int(os.getenv('ROLE_MODERATOR', '0')) or None
    ROLE_STAFF: Optional[int] = int(os.getenv('ROLE_STAFF', '0')) or None
    
    # Feature Toggles
    ENABLE_CHAT_BRIDGE: bool = os.getenv('ENABLE_CHAT_BRIDGE', 'true').lower() == 'true'
    ENABLE_STORY_RECAPS: bool = os.getenv('ENABLE_STORY_RECAPS', 'true').lower() == 'true'
    ENABLE_TIME_CAPSULES: bool = os.getenv('ENABLE_TIME_CAPSULES', 'true').lower() == 'true'
    ENABLE_BUILD_SHOWCASE: bool = os.getenv('ENABLE_BUILD_SHOWCASE', 'true').lower() == 'true'
    ENABLE_ALERTS: bool = os.getenv('ENABLE_ALERTS', 'true').lower() == 'true'
    ENABLE_CUSTOM_JOIN_MESSAGES: bool = os.getenv('ENABLE_CUSTOM_JOIN_MESSAGES', 'true').lower() == 'true'
    
    # Rate Limiting
    MESSAGE_BATCH_INTERVAL: int = int(os.getenv('MESSAGE_BATCH_INTERVAL', '30'))
    MAX_MESSAGES_PER_BATCH: int = int(os.getenv('MAX_MESSAGES_PER_BATCH', '10'))
    
    # Whitelist Settings
    WHITELIST_COOLDOWN_HOURS: int = int(os.getenv('WHITELIST_COOLDOWN_HOURS', '24'))
    MAX_MINECRAFT_NAMES_PER_USER: int = int(os.getenv('MAX_MINECRAFT_NAMES_PER_USER', '3'))
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration"""
        if not cls.DISCORD_TOKEN:
            raise ValueError("DISCORD_TOKEN is required in .env file")
        if not cls.MC_RCON_PASSWORD:
            print("Warning: MC_RCON_PASSWORD not set - RCON features will not work")
        return True


# Validate config on import
Config.validate()
