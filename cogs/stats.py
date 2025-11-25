"""
Player statistics and information commands
"""
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime
from database import get_db_session, Player, Warning, StaffNote
from utils import filter_coordinates, get_world_name_from_dimension
from config import Config
import logging

logger = logging.getLogger(__name__)


class StatsCog(commands.Cog):
    """Player statistics and information"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="player", description="View player information")
    @app_commands.describe(minecraft_name="The player to look up")
    async def player_info(self, interaction: discord.Interaction, minecraft_name: str):
        """Get player information"""
        await interaction.response.defer()
        
        with get_db_session() as session:
            player = session.query(Player).filter_by(minecraft_name=minecraft_name).first()
            
            if not player:
                await interaction.followup.send(
                    f"❌ Player `{minecraft_name}` not found.",
                    ephemeral=True
                )
                return
            
            # Create embed
            embed = discord.Embed(
                title=f"📊 Player Info: {minecraft_name}",
                color=discord.Color.blue()
            )
            
            # Basic info
            discord_user = interaction.guild.get_member(player.discord_id)
            if discord_user:
                embed.add_field(
                    name="Discord Account",
                    value=discord_user.mention,
                    inline=True
                )
            
            # Playtime
            hours = player.total_playtime_seconds // 3600
            minutes = (player.total_playtime_seconds % 3600) // 60
            embed.add_field(
                name="Total Playtime",
                value=f"{hours}h {minutes}m",
                inline=True
            )
            
            # Deaths
            embed.add_field(
                name="Deaths",
                value=str(player.death_count),
                inline=True
            )
            
            # First joined
            if player.first_joined:
                timestamp = int(player.first_joined.timestamp())
                embed.add_field(
                    name="First Joined",
                    value=f"<t:{timestamp}:R>",
                    inline=True
                )
            
            # Last seen
            if player.last_seen:
                timestamp = int(player.last_seen.timestamp())
                embed.add_field(
                    name="Last Seen",
                    value=f"<t:{timestamp}:R>",
                    inline=True
                )
            
            # Status
            status = "🔴 Offline"
            if player.is_banned:
                status = "🔨 Banned"
            embed.add_field(name="Status", value=status, inline=True)
            
            # Warnings (if staff)
            from utils import is_staff
            if isinstance(interaction.user, discord.Member) and is_staff(interaction.user):
                warnings = session.query(Warning).filter_by(player_id=player.id).all()
                if warnings:
                    warning_text = "\n".join(
                        f"• {w.reason} (by {w.moderator_name})"
                        for w in warnings[-3:]  # Last 3 warnings
                    )
                    embed.add_field(
                        name=f"⚠️ Warnings ({len(warnings)} total)",
                        value=warning_text or "None",
                        inline=False
                    )
                
                # Staff notes
                notes = session.query(StaffNote).filter_by(
                    minecraft_name=minecraft_name
                ).order_by(StaffNote.created_at.desc()).limit(3).all()
                
                if notes:
                    note_text = "\n".join(
                        f"• {n.note} - {n.staff_name}"
                        for n in notes
                    )
                    embed.add_field(
                        name="📝 Staff Notes (recent)",
                        value=note_text,
                        inline=False
                    )
            
            embed.set_footer(text="Coordinates are never shown for security")
            
            await interaction.followup.send(embed=embed)


async def setup(bot):
    await bot.add_cog(StatsCog(bot))
