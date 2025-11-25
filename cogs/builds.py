"""
Build showcase system
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import get_db_session, Player, Build, BuildScreenshot
from config import Config
import logging

logger = logging.getLogger(__name__)


class BuildsCog(commands.Cog):
    """Build showcase system"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="build-link", description="Link a screenshot to your build")
    @app_commands.describe(
        build_name="The name of your build",
        screenshot="Upload a screenshot"
    )
    async def link_screenshot(
        self,
        interaction: discord.Interaction,
        build_name: str,
        screenshot: discord.Attachment
    ):
        """Link a screenshot to a build"""
        if not Config.ENABLE_BUILD_SHOWCASE:
            await interaction.response.send_message(
                "Build showcase is currently disabled.",
                ephemeral=True
            )
            return
        
        # Validate attachment is an image
        if not screenshot.content_type or not screenshot.content_type.startswith('image/'):
            await interaction.response.send_message(
                "❌ Please upload an image file.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            # Get player
            player = session.query(Player).filter_by(discord_id=interaction.user.id).first()
            
            if not player:
                await interaction.response.send_message(
                    "❌ You need to whitelist yourself first with `/whitelist <minecraft_name>`",
                    ephemeral=True
                )
                return
            
            # Get or create build
            build = session.query(Build).filter_by(name=build_name).first()
            
            if build:
                # Verify ownership
                if build.owner_id != player.id:
                    await interaction.response.send_message(
                        f"❌ Build `{build_name}` belongs to someone else.",
                        ephemeral=True
                    )
                    return
            else:
                # Create new build
                build = Build(
                    owner_id=player.id,
                    name=build_name
                )
                session.add(build)
                session.flush()
            
            # Add screenshot
            screenshot_entry = BuildScreenshot(
                build_id=build.id,
                url=screenshot.url
            )
            session.add(screenshot_entry)
        
        await interaction.response.send_message(
            f"✅ Screenshot added to build `{build_name}`!",
            ephemeral=True
        )
    
    @app_commands.command(name="builds-list", description="View all builds")
    async def list_builds(self, interaction: discord.Interaction):
        """List all builds"""
        if not Config.ENABLE_BUILD_SHOWCASE:
            await interaction.response.send_message(
                "Build showcase is currently disabled.",
                ephemeral=True
            )
            return
        
        await interaction.response.defer()
        
        with get_db_session() as session:
            builds = session.query(Build).order_by(Build.vote_count.desc()).all()
            
            if not builds:
                await interaction.followup.send("No builds yet. Be the first to showcase!")
                return
            
            embed = discord.Embed(
                title="🏗️ Build Gallery",
                description=f"Total builds: {len(builds)}",
                color=discord.Color.gold()
            )
            
            for build in builds[:10]:  # Show top 10
                # Get owner
                owner = session.query(Player).filter_by(id=build.owner_id).first()
                owner_name = owner.minecraft_name if owner else "Unknown"
                
                # Get screenshot count
                screenshot_count = len(build.screenshots)
                
                value = f"By: `{owner_name}`\n"
                value += f"Screenshots: {screenshot_count}\n"
                value += f"Votes: ⭐ {build.vote_count}"
                
                if build.description:
                    value += f"\n{build.description[:100]}"
                
                embed.add_field(
                    name=build.name,
                    value=value,
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="build-view", description="View a specific build")
    @app_commands.describe(build_name="The name of the build")
    async def view_build(self, interaction: discord.Interaction, build_name: str):
        """View a build's details and screenshots"""
        if not Config.ENABLE_BUILD_SHOWCASE:
            await interaction.response.send_message(
                "Build showcase is currently disabled.",
                ephemeral=True
            )
            return
        
        await interaction.response.defer()
        
        with get_db_session() as session:
            build = session.query(Build).filter_by(name=build_name).first()
            
            if not build:
                await interaction.followup.send(f"❌ Build `{build_name}` not found.")
                return
            
            # Get owner
            owner = session.query(Player).filter_by(id=build.owner_id).first()
            owner_name = owner.minecraft_name if owner else "Unknown"
            
            embed = discord.Embed(
                title=f"🏗️ {build.name}",
                description=build.description or "No description",
                color=discord.Color.gold()
            )
            
            embed.add_field(name="Builder", value=f"`{owner_name}`", inline=True)
            embed.add_field(name="Votes", value=f"⭐ {build.vote_count}", inline=True)
            embed.add_field(name="World", value=build.world_name or "Unknown", inline=True)
            
            # Show first screenshot as thumbnail
            if build.screenshots:
                embed.set_image(url=build.screenshots[0].url)
                
                if len(build.screenshots) > 1:
                    embed.set_footer(text=f"{len(build.screenshots)} screenshots total")
            
            await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="build-description", description="Set a description for your build")
    @app_commands.describe(
        build_name="The name of your build",
        description="The description"
    )
    async def set_description(
        self,
        interaction: discord.Interaction,
        build_name: str,
        description: str
    ):
        """Set build description"""
        if not Config.ENABLE_BUILD_SHOWCASE:
            await interaction.response.send_message(
                "Build showcase is currently disabled.",
                ephemeral=True
            )
            return
        
        if len(description) > 500:
            await interaction.response.send_message(
                "❌ Description must be 500 characters or less.",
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
            
            build = session.query(Build).filter_by(
                name=build_name,
                owner_id=player.id
            ).first()
            
            if not build:
                await interaction.response.send_message(
                    f"❌ You don't have a build named `{build_name}`.",
                    ephemeral=True
                )
                return
            
            build.description = description
        
        await interaction.response.send_message(
            f"✅ Updated description for `{build_name}`",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(BuildsCog(bot))
