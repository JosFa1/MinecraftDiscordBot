# Quick Start Guide

## 1. Run Setup

```powershell
python setup.py
```

This will:
- Check Python version
- Install dependencies
- Create .env file
- Initialize database

## 2. Configure Bot

Edit `.env` file with your settings:

### Required
- `DISCORD_TOKEN` - Get from https://discord.com/developers/applications
- `MC_RCON_PASSWORD` - Your Minecraft server RCON password

### Recommended
- `DISCORD_GUILD_ID` - Your Discord server ID (right-click server → Copy ID)
- `MC_RCON_HOST` - Your Minecraft server IP (default: localhost)
- `MC_RCON_PORT` - RCON port (default: 25575)

### Optional (get after bot is running)
- Channel IDs - Right-click channels → Copy ID
- Role IDs - Right-click roles → Copy ID

## 3. Enable RCON on Minecraft Server

Edit `server.properties`:
```properties
enable-rcon=true
rcon.port=25575
rcon.password=your_secure_password_here
```

Restart your Minecraft server.

## 4. Invite Bot to Discord

1. Go to https://discord.com/developers/applications
2. Select your application
3. Go to OAuth2 → URL Generator
4. Select scopes: `bot`, `applications.commands`
5. Select bot permissions: `Administrator` (or customize)
6. Copy and open the generated URL
7. Invite bot to your server

## 5. Run Bot

```powershell
python main.py
```

## 6. Get Channel and Role IDs

1. Enable Developer Mode in Discord:
   - Settings → Advanced → Developer Mode

2. Right-click channels and roles to copy their IDs

3. Add IDs to `.env` file:
   ```
   CHANNEL_CHAT=123456789
   CHANNEL_CONSOLE=123456789
   ROLE_ADMIN=123456789
   # etc.
   ```

4. Restart the bot

## 7. Test Commands

Try these commands in Discord:

- `/whitelist YourMinecraftName` - Add yourself to whitelist
- `/status` - Check server status
- `/player YourName` - View your stats

## Common Issues

### Bot doesn't respond
- Make sure bot has correct permissions
- Check DISCORD_TOKEN is correct
- Look at console for errors

### RCON errors
- Verify RCON is enabled in server.properties
- Check RCON password matches
- Ensure Minecraft server is running

### Commands don't appear
- Wait a few minutes for Discord to sync
- Make sure DISCORD_GUILD_ID is set correctly
- Try restarting the bot

## Full Documentation

See `FEATURE_PLAN.md` for complete feature documentation.

See `README.md` for project structure and details.
