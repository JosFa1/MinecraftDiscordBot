"""
Personal alert system
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import get_db_session, Player, Alert
from config import Config
import logging

logger = logging.getLogger(__name__)


class AlertsCog(commands.Cog):
    """Personal activity alert system"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="alert-friend", description="Get notified when a friend joins")
    @app_commands.describe(minecraft_name="Your friend's Minecraft name")
    async def alert_friend(self, interaction: discord.Interaction, minecraft_name: str):
        """Set up a friend join alert"""
        if not Config.ENABLE_ALERTS:
            await interaction.response.send_message(
                "Alerts are currently disabled.",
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
            
            # Check limit
            active_alerts = session.query(Alert).filter_by(
                player_id=player.id,
                is_active=True
            ).count()
            
            if active_alerts >= 5:
                await interaction.response.send_message(
                    "❌ You've reached the limit of 5 active alerts.",
                    ephemeral=True
                )
                return
            
            # Check if alert already exists
            existing = session.query(Alert).filter_by(
                player_id=player.id,
                alert_type='friend',
                target_player=minecraft_name,
                is_active=True
            ).first()
            
            if existing:
                await interaction.response.send_message(
                    f"You already have an alert for `{minecraft_name}`.",
                    ephemeral=True
                )
                return
            
            # Create alert
            alert = Alert(
                player_id=player.id,
                alert_type='friend',
                target_player=minecraft_name,
                is_active=True
            )
            session.add(alert)
        
        await interaction.response.send_message(
            f"🔔 You'll be notified when `{minecraft_name}` joins the server!",
            ephemeral=True
        )
    
    @app_commands.command(name="alert-players", description="Get notified when X players are online")
    @app_commands.describe(count="Minimum number of players (e.g., 3)")
    async def alert_players(self, interaction: discord.Interaction, count: int):
        """Set up a player count alert"""
        if not Config.ENABLE_ALERTS:
            await interaction.response.send_message(
                "Alerts are currently disabled.",
                ephemeral=True
            )
            return
        
        if count < 1 or count > 20:
            await interaction.response.send_message(
                "❌ Player count must be between 1 and 20.",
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
            
            # Check limit
            active_alerts = session.query(Alert).filter_by(
                player_id=player.id,
                is_active=True
            ).count()
            
            if active_alerts >= 5:
                await interaction.response.send_message(
                    "❌ You've reached the limit of 5 active alerts.",
                    ephemeral=True
                )
                return
            
            # Create alert
            alert = Alert(
                player_id=player.id,
                alert_type='player_count',
                target_count=count,
                is_active=True
            )
            session.add(alert)
        
        await interaction.response.send_message(
            f"🔔 You'll be notified when at least {count} players are online!",
            ephemeral=True
        )
    
    @app_commands.command(name="alert-list", description="View your active alerts")
    async def list_alerts(self, interaction: discord.Interaction):
        """List user's alerts"""
        if not Config.ENABLE_ALERTS:
            await interaction.response.send_message(
                "Alerts are currently disabled.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "You don't have any alerts.",
                    ephemeral=True
                )
                return
            
            alerts = session.query(Alert).filter_by(
                player_id=player.id,
                is_active=True
            ).all()
            
            if not alerts:
                await interaction.response.send_message(
                    "You don't have any active alerts.",
                    ephemeral=True
                )
                return
            
            embed = discord.Embed(
                title="🔔 Your Alerts",
                description=f"{len(alerts)} active alert(s)",
                color=discord.Color.blue()
            )
            
            for alert in alerts:
                if alert.alert_type == 'friend':
                    value = f"Notify when `{alert.target_player}` joins"
                elif alert.alert_type == 'player_count':
                    value = f"Notify when at least {alert.target_count} players are online"
                elif alert.alert_type == 'staff':
                    value = "Notify when any staff member joins"
                else:
                    value = "Unknown alert type"
                
                embed.add_field(
                    name=f"Alert #{alert.id}",
                    value=value,
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="alert-remove", description="Remove an alert")
    @app_commands.describe(alert_id="The ID of the alert to remove")
    async def remove_alert(self, interaction: discord.Interaction, alert_id: int):
        """Remove an alert"""
        if not Config.ENABLE_ALERTS:
            await interaction.response.send_message(
                "Alerts are currently disabled.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "❌ Alert not found.",
                    ephemeral=True
                )
                return
            
            alert = session.query(Alert).filter_by(
                id=alert_id,
                player_id=player.id
            ).first()
            
            if not alert:
                await interaction.response.send_message(
                    "❌ Alert not found.",
                    ephemeral=True
                )
                return
            
            session.delete(alert)
        
        await interaction.response.send_message(
            f"✅ Alert #{alert_id} removed.",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(AlertsCog(bot))
