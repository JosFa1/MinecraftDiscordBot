"""
Time capsule system
"""
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta
from database import get_db_session, Player, TimeCapsule
from config import Config
import re
import logging

logger = logging.getLogger(__name__)


def parse_duration(duration_str: str) -> timedelta:
    """Parse duration string like '30d', '2w', '12h' into timedelta"""
    match = re.match(r'^(\d+)([dhw])$', duration_str.lower())
    if not match:
        raise ValueError("Invalid duration format. Use: 30d, 2w, or 12h")
    
    amount = int(match.group(1))
    unit = match.group(2)
    
    if unit == 'd':
        return timedelta(days=amount)
    elif unit == 'w':
        return timedelta(weeks=amount)
    elif unit == 'h':
        return timedelta(hours=amount)


class TimeCapsuleCog(commands.Cog):
    """Time capsule system - send messages to your future self"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="timecapsule-create", description="Create a time capsule message")
    @app_commands.describe(
        message="The message to send to your future self",
        duration="How long until delivery (e.g., 30d, 2w, 12h)"
    )
    async def create(self, interaction: discord.Interaction, message: str, duration: str):
        """Create a time capsule"""
        if not Config.ENABLE_TIME_CAPSULES:
            await interaction.response.send_message(
                "Time capsules are currently disabled.",
                ephemeral=True
            )
            return
        
        try:
            duration_delta = parse_duration(duration)
        except ValueError as e:
            await interaction.response.send_message(
                f"❌ {str(e)}",
                ephemeral=True
            )
            return
        
        # Validate duration (between 1 hour and 1 year)
        if duration_delta < timedelta(hours=1):
            await interaction.response.send_message(
                "❌ Duration must be at least 1 hour.",
                ephemeral=True
            )
            return
        
        if duration_delta > timedelta(days=365):
            await interaction.response.send_message(
                "❌ Duration cannot exceed 1 year.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            # Get or create player
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "❌ You need to whitelist yourself first with `/whitelist <minecraft_name>`",
                    ephemeral=True
                )
                return
            
            # Check limit
            active_capsules = session.query(TimeCapsule).filter_by(
                player_id=player.id,
                delivered=False
            ).count()
            
            if active_capsules >= 5:
                await interaction.response.send_message(
                    "❌ You've reached the limit of 5 active time capsules.",
                    ephemeral=True
                )
                return
            
            # Create capsule
            deliver_at = datetime.utcnow() + duration_delta
            capsule = TimeCapsule(
                player_id=player.id,
                message=message,
                deliver_at=deliver_at,
                delivered=False
            )
            session.add(capsule)
            session.flush()
            
            capsule_id = capsule.id
        
        await interaction.response.send_message(
            f"🕰️ **Time Capsule Created!**\n\n"
            f"ID: `{capsule_id}`\n"
            f"Message: ||{message}||\n"
            f"Delivery: <t:{int(deliver_at.timestamp())}:R>\n\n"
            f"You'll receive a DM when it's time!",
            ephemeral=True
        )
    
    @app_commands.command(name="timecapsule-list", description="View your active time capsules")
    async def list_capsules(self, interaction: discord.Interaction):
        """List user's time capsules"""
        if not Config.ENABLE_TIME_CAPSULES:
            await interaction.response.send_message(
                "Time capsules are currently disabled.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "You don't have any time capsules.",
                    ephemeral=True
                )
                return
            
            capsules = session.query(TimeCapsule).filter_by(
                player_id=player.id,
                delivered=False
            ).order_by(TimeCapsule.deliver_at).all()
            
            if not capsules:
                await interaction.response.send_message(
                    "You don't have any active time capsules.",
                    ephemeral=True
                )
                return
            
            embed = discord.Embed(
                title="🕰️ Your Time Capsules",
                description=f"{len(capsules)} active capsule(s)",
                color=discord.Color.purple()
            )
            
            for capsule in capsules:
                deliver_timestamp = int(capsule.deliver_at.timestamp())
                embed.add_field(
                    name=f"Capsule #{capsule.id}",
                    value=(
                        f"Message: ||{capsule.message[:100]}||...\n"
                        f"Delivers: <t:{deliver_timestamp}:R>"
                    ),
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="timecapsule-cancel", description="Cancel a time capsule")
    @app_commands.describe(capsule_id="The ID of the capsule to cancel")
    async def cancel(self, interaction: discord.Interaction, capsule_id: int):
        """Cancel a time capsule"""
        if not Config.ENABLE_TIME_CAPSULES:
            await interaction.response.send_message(
                "Time capsules are currently disabled.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "❌ Time capsule not found.",
                    ephemeral=True
                )
                return
            
            capsule = session.query(TimeCapsule).filter_by(
                id=capsule_id,
                player_id=player.id,
                delivered=False
            ).first()
            
            if not capsule:
                await interaction.response.send_message(
                    "❌ Time capsule not found or already delivered.",
                    ephemeral=True
                )
                return
            
            session.delete(capsule)
        
        await interaction.response.send_message(
            f"✅ Time capsule #{capsule_id} cancelled.",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(TimeCapsuleCog(bot))
