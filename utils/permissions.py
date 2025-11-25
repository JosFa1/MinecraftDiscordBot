"""
Permission checking utilities
"""
import discord
from config import Config
from typing import Optional


def has_role(member: discord.Member, role_id: Optional[int]) -> bool:
    """Check if member has a specific role"""
    if not role_id:
        return False
    return any(role.id == role_id for role in member.roles)


def is_admin(member: discord.Member) -> bool:
    """Check if member has admin role"""
    return has_role(member, Config.ROLE_ADMIN) or member.guild_permissions.administrator


def is_moderator(member: discord.Member) -> bool:
    """Check if member has moderator role or higher"""
    return is_admin(member) or has_role(member, Config.ROLE_MODERATOR)


def is_staff(member: discord.Member) -> bool:
    """Check if member has staff role or higher"""
    return is_moderator(member) or has_role(member, Config.ROLE_STAFF)


async def check_admin(interaction: discord.Interaction) -> bool:
    """Check if interaction user is admin"""
    if not isinstance(interaction.user, discord.Member):
        await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
        return False
    
    if not is_admin(interaction.user):
        await interaction.response.send_message("You need admin permissions to use this command.", ephemeral=True)
        return False
    
    return True


async def check_moderator(interaction: discord.Interaction) -> bool:
    """Check if interaction user is moderator"""
    if not isinstance(interaction.user, discord.Member):
        await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
        return False
    
    if not is_moderator(interaction.user):
        await interaction.response.send_message("You need moderator permissions to use this command.", ephemeral=True)
        return False
    
    return True


async def check_staff(interaction: discord.Interaction) -> bool:
    """Check if interaction user is staff"""
    if not isinstance(interaction.user, discord.Member):
        await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
        return False
    
    if not is_staff(interaction.user):
        await interaction.response.send_message("You need staff permissions to use this command.", ephemeral=True)
        return False
    
    return True
