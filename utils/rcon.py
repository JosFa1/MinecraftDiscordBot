"""
RCON connection manager for Minecraft server communication
"""
from mcrcon import MCRcon
from typing import Optional
import asyncio
from config import Config
import logging

logger = logging.getLogger(__name__)


class RCONManager:
    """Manages RCON connections to the Minecraft server"""
    
    def __init__(self):
        self.host = Config.MC_RCON_HOST
        self.port = Config.MC_RCON_PORT
        self.password = Config.MC_RCON_PASSWORD
        self._connection: Optional[MCRcon] = None
    
    async def execute_command(self, command: str) -> str:
        """
        Execute a command on the Minecraft server via RCON
        
        Args:
            command: The command to execute (without leading /)
        
        Returns:
            The command output as a string
        """
        try:
            # Run RCON in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._execute_sync, command)
            return result
        except Exception as e:
            logger.error(f"RCON command failed: {command} - {e}")
            return f"Error: {str(e)}"
    
    def _execute_sync(self, command: str) -> str:
        """Synchronous RCON execution"""
        with MCRcon(self.host, self.password, port=self.port) as mcr:
            response = mcr.command(command)
            return response
    
    async def is_server_online(self) -> bool:
        """Check if the Minecraft server is online and responding"""
        try:
            result = await self.execute_command("list")
            return "players online" in result.lower() or "there are" in result.lower()
        except Exception:
            return False
    
    async def get_player_list(self) -> list[str]:
        """Get list of online players"""
        try:
            result = await self.execute_command("list")
            # Parse output: "There are 3 of a max of 20 players online: Player1, Player2, Player3"
            if ":" in result:
                players_str = result.split(":", 1)[1].strip()
                if players_str:
                    return [p.strip() for p in players_str.split(",")]
            return []
        except Exception as e:
            logger.error(f"Failed to get player list: {e}")
            return []
    
    async def get_player_count(self) -> int:
        """Get number of online players"""
        players = await self.get_player_list()
        return len(players)
    
    async def whitelist_add(self, minecraft_name: str) -> bool:
        """Add a player to the whitelist"""
        try:
            result = await self.execute_command(f"whitelist add {minecraft_name}")
            return "added" in result.lower() or "already" in result.lower()
        except Exception as e:
            logger.error(f"Failed to add {minecraft_name} to whitelist: {e}")
            return False
    
    async def whitelist_remove(self, minecraft_name: str) -> bool:
        """Remove a player from the whitelist"""
        try:
            result = await self.execute_command(f"whitelist remove {minecraft_name}")
            return "removed" in result.lower()
        except Exception as e:
            logger.error(f"Failed to remove {minecraft_name} from whitelist: {e}")
            return False
    
    async def kick_player(self, minecraft_name: str, reason: str = "") -> bool:
        """Kick a player from the server"""
        try:
            cmd = f"kick {minecraft_name} {reason}".strip()
            result = await self.execute_command(cmd)
            return "kicked" in result.lower() or minecraft_name in result
        except Exception as e:
            logger.error(f"Failed to kick {minecraft_name}: {e}")
            return False
    
    async def ban_player(self, minecraft_name: str, reason: str = "") -> bool:
        """Ban a player from the server"""
        try:
            cmd = f"ban {minecraft_name} {reason}".strip()
            result = await self.execute_command(cmd)
            return "banned" in result.lower()
        except Exception as e:
            logger.error(f"Failed to ban {minecraft_name}: {e}")
            return False
    
    async def broadcast(self, message: str) -> bool:
        """Broadcast a message to all players"""
        try:
            result = await self.execute_command(f"say {message}")
            return True
        except Exception as e:
            logger.error(f"Failed to broadcast message: {e}")
            return False
    
    async def send_title(self, minecraft_name: str, title: str, subtitle: str = "") -> bool:
        """Send a title to a specific player"""
        try:
            if subtitle:
                await self.execute_command(f'title {minecraft_name} subtitle {{"text":"{subtitle}"}}')
            result = await self.execute_command(f'title {minecraft_name} title {{"text":"{title}"}}')
            return True
        except Exception as e:
            logger.error(f"Failed to send title to {minecraft_name}: {e}")
            return False
    
    async def get_server_info(self) -> dict:
        """Get basic server information"""
        try:
            online = await self.is_server_online()
            if not online:
                return {"online": False}
            
            player_count = await self.get_player_count()
            players = await self.get_player_list()
            
            return {
                "online": True,
                "player_count": player_count,
                "players": players
            }
        except Exception as e:
            logger.error(f"Failed to get server info: {e}")
            return {"online": False, "error": str(e)}


# Global RCON instance
rcon_manager = RCONManager()
