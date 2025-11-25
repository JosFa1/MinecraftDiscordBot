# Minecraft Discord Bot - Feature Plan

**Last Updated:** November 25, 2025

## Core Principles

* **No economy or trading systems**
* **No coordinates in any Discord info commands**
* **Simple self-service whitelisting** (no approval process)
* **Message batching** to prevent rate limiting
* **Unique fun features** beyond standard bot functionality

---

## 1. Simple Whitelist System

**Self-service whitelist**

* Server runs in whitelist mode to block port scanners and random joins.
* Any Discord member can whitelist themselves immediately.
* **No approval process** - this is just for basic protection, not vetting.

**Basic flow**

* Player runs `/mc whitelist <minecraft_name>` in Discord.
* Bot immediately:
  * Runs `whitelist add <minecraft_name>` on the server.
  * Links the Discord account to that Minecraft name.
  * Sends confirmation DM with server IP and basic rules.
  * Posts a simple log in a whitelist log channel.

**Anti-abuse measures**

* Cooldown: One whitelist request per Discord user per 24 hours.
* Limit: Max 3 Minecraft names per Discord account.
* If a whitelisted player gets banned, their Discord account is flagged.

**Staff override**

* Staff can manually remove whitelist entries.
* Staff can block a Discord user from whitelisting.
* `/mc whitelist remove <minecraft_name>` (staff only)
* `/mc whitelist block @user` (staff only)

**Lock mode**

* `/server lock` command prevents ALL joins (even whitelisted).
* Good for maintenance or private testing.
* `/server unlock` re-enables normal whitelist mode.

---

## 2. Core Rule: No Coordinates in Info Commands

**Strict coordinate filtering**

* All player info, stats, and lookup commands never show coordinates.
* Bot automatically strips anything that looks like coordinates from Discord messages.
* Safe information only:
  * Player name
  * Rank/role
  * First joined date
  * Last seen time
  * Playtime hours
  * World name ("Overworld", "Nether", "End")
  * Death count, kills, milestones

**Staff location info (optional)**

* Separate staff-only command: `/mc locate <player>`
* Shows rough region only: "Near spawn", "Far overworld base", "In Nether"
* Still no exact coordinates in Discord - staff check in game if needed.

**Safety filter**

* Bot checks all outgoing messages for patterns like:
  * `X: -123, Y: 64, Z: 456`
  * `(-123, 64, 456)`
  * Any number triplets separated by commas
* Replaces with `[coordinates hidden]` before sending.

---

## 3. Chat Bridge and Social Features

**Standard chat bridge**

* `#minecraft-chat` channel mirrors in-game chat.
* Messages from Discord appear in game with `[Discord] PlayerName: message` format.
* Messages from game appear in Discord with player name.
* Filters:
  * Toggle to include/exclude system messages (joins, leaves, deaths).
  * Toggle to enable/disable entire bridge.

**Staff chat**

* `#staff-mc-chat` is a private channel.
* Messages here show in game only to players with staff permission.
* Format: `[Staff] DiscordName: message`
* Good for silent coordination during events or moderation.

**Reaction shortcuts**

* React to messages in `#minecraft-chat` to trigger in-game actions:
  * ⚠️ Warning: Send "Please follow server rules" message to that player.
  * 🔇 Mute: Temp mute the player for 5 minutes.
  * ❤️ Heart: Give small particle effect or "appreciated" title.
  * 🎉 Celebrate: Broadcast "Congrats to PlayerName!" in game.

**Message batching for logs**

* When logging multiple events (joins, leaves, deaths), batch them together.
* Example: Instead of 5 separate messages:
  ```
  Alex joined the game
  Sam joined the game
  Jordan joined the game
  Alex left the game
  Sam left the game
  ```
* Send one combined message every 30 seconds:
  ```
  **Activity Update:**
  • Alex joined
  • Sam joined
  • Jordan joined
  • Alex left
  • Sam left
  ```
* Reduces spam and prevents rate limiting.

---

## 4. Console and Server Control

**Console channel**

* `#server-console` for staff only.
* Messages typed here are executed as console commands.
* Command output is sent back to Discord (with coordinate filtering).
* Permissions:
  * **Watch only:** Can see output, cannot send commands.
  * **Safe commands:** Can run status, list, whitelist commands.
  * **Admin:** Can run any command.

**Server control commands**

* `/server status`:
  * Shows: Online/Offline, Player count, TPS, Uptime, Memory usage.
* `/server restart`:
  * Starts countdown (60 seconds by default).
  * Warns players in game and Discord every 15 seconds.
  * Saves world, then restarts server.
  * Requires confirmation: `/server restart confirm`
* `/server stop`:
  * Same countdown and confirmation as restart.
* `/server start`:
  * If you set up systemd or screen, bot can start the server.

**Safety measures**

* All destructive actions require confirmation within 60 seconds.
* Cooldown: Cannot restart more than once per 5 minutes.
* Lock mode prevents restarts (must unlock first).

---

## 5. Unique Feature: Story Recap System

**Automated story posts**

* At a set time (daily or weekly), bot posts a "Server Recap" in `#server-stories`.
* Recap includes:
  * New players who joined for the first time.
  * Most active player (playtime).
  * Most deaths and who died the most.
  * Boss defeats (Ender Dragon, Wither).
  * Funny stats (blocks mined, distance traveled).

**Story style writing**

* Bot writes recaps in narrative style:
  ```
  📖 **This Week on the Server**
  
  Three brave adventurers joined our world: Alex, Sam, and Jordan.
  
  Casey was our most dedicated player with 15 hours of playtime,
  while Morgan took a more... explosive approach to mining, dying
  to lava 8 times. Classic Morgan.
  
  The Ender Dragon fell twice this week - congrats to the
  dragon slayers! 🐉
  
  In total, players traveled 450,000 blocks and placed 
  32,000 blocks. Keep building! 🏗️
  ```
* Choose tone: Serious, Silly, or Neutral.

**Milestone announcements**

* When someone hits a milestone, post it:
  * First death
  * 100th death (with celebration)
  * First Nether entry
  * First End entry
  * 100 hours playtime
  * 1000 hours playtime

---

## 6. Unique Feature: Time Capsule System

**Create time capsules**

* Players can send messages to their future selves:
  * `/timecapsule create "Remember to finish the castle!" 30d`
  * `/timecapsule create "Check if the gold farm is done" 7d`

**Delivery**

* After the specified duration:
  * Bot DMs the player with their message.
  * Optionally posts in `#time-capsules`: "🕰️ Alex opened a time capsule!"

**Management**

* `/timecapsule list` shows your pending capsules.
* `/timecapsule cancel <id>` cancels a capsule.
* Limit: 5 active capsules per player.

**Use cases**

* Remind yourself about long-term projects.
* Set goals ("In 30 days, have I built that farm?").
* Fun messages to yourself.

---

## 7. Unique Feature: Build Showcase System

**Tagging builds in-game**

* Player runs `/buildtag MyCoolCastle` at their build location.
* Plugin stores:
  * Build name
  * Owner
  * Date created
  * Coordinates (kept internal, never shown in Discord)

**Linking screenshots**

* In Discord: `/build link MyCoolCastle <screenshot>`
* Bot attaches the screenshot to the build entry.
* Players can upload multiple screenshots per build.

**Build gallery**

* `/builds list` in Discord shows:
  * Build names
  * Owners
  * Short descriptions
  * Thumbnail of first screenshot
* `/build view <name>` shows full gallery for that build.

**Build of the week**

* Staff can nominate builds.
* Community votes with reactions.
* Winner gets:
  * Pinned showcase post
  * Special "Featured Builder" Discord role for the week
  * Optional in-game title or particle effect

**No coordinates shared**

* All build data stays internal.
* Screenshots are player-submitted, not auto-generated.
* Safe from griefers and coordinate leaks.

---

## 8. Unique Feature: "Ping Me When" Alerts

**Personal activity alerts**

* Players set conditions for Discord notifications:
  * `/alert friend <minecraft_name>` - Ping me when this friend joins.
  * `/alert players 3` - Ping me when at least 3 players are online.
  * `/alert staff` - Ping me when any staff member joins.

**How it works**

* Bot monitors join/leave events.
* When condition is met, bot sends:
  * Direct DM to the user, or
  * Ping in a designated `#alerts` channel (user preference).

**Management**

* `/alert list` shows your active alerts.
* `/alert remove <id>` removes an alert.
* Limit: 5 active alerts per player.

**Perfect for small servers**

* "I only want to play when my friends are on."
* "Let me know when the server is active."

---

## 9. Unique Feature: Offline Messages

**Send messages to offline players**

* From Discord: `/msg <minecraft_name> <message>`
* Bot stores the message.
* When that player next joins the server:
  * They see: "You have 2 offline messages. Type /mail to read them."
  * Messages show sender, timestamp, and content.

**In-game mailbox**

* `/mail` shows unread messages.
* `/mail clear` marks all as read.

**Staff notes**

* Staff can add notes visible only to staff:
  * `/staffnote <player> <note>`
* When staff run `/mc player <name>`, notes are shown.
* Good for tracking warnings, concerns, or follow-ups.

---

## 10. Unique Feature: Custom Join Messages

**Set personal join messages**

* `/joinmessage set "Alex arrives with snacks for everyone!"`
* When player joins:
  * Custom message shows in game: `→ Alex arrives with snacks for everyone!`
  * Same message appears in `#minecraft-chat`.

**Moderation**

* Staff can review and approve/deny custom messages.
* Inappropriate messages can be reset.
* Optional: Require approval before a custom message goes live.

**Defaults**

* If no custom message: `Alex joined the game` (standard).

---

## 11. Player Info and Stats (Coordinate-Safe)

**Player lookup**

* `/mc player <name>` in Discord shows:
  * Minecraft username
  * Linked Discord account
  * First joined: `December 1, 2025`
  * Last seen: `3 hours ago`
  * Total playtime: `47 hours`
  * Deaths: `12`
  * Boss kills: `Ender Dragon (2), Wither (1)`
  * Current world: `Overworld` (no coordinates)

**Session recaps**

* When a player logs off, post in `#session-recaps`:
  ```
  Alex played for 2h 15m
  • Mined 1,204 blocks
  • Placed 856 blocks
  • Died 1 time (fell from a high place)
  ```

**Weekly leaderboards**

* Most playtime
* Most blocks mined
* Most mobs killed
* Most deaths (funny award)

**Discord roles based on stats**

* Automatically assign roles:
  * "Active Player" for 10+ hours this week
  * "Veteran" for 100+ total hours
  * "Adventurer" for visiting all three dimensions

---

## 12. Event Management

**Create events**

* `/event create "Ender Dragon Fight" 2025-12-15 20:00 EST`
* Bot posts event in `#events` with:
  * Title, date, time
  * Description
  * ✅ React to join, ❌ to decline

**Reminders**

* Automatic reminders:
  * 24 hours before
  * 1 hour before
  * At event start time
* Reminders sent in `#events` and in-game broadcast.

**Team picker**

* `/event teams make` randomly splits participants into teams.
* Shows teams in Discord and announces in game.
* Good for PvP events, build competitions, scavenger hunts.

**Event history**

* `/event history` shows past events and who participated.

---

## 13. Moderation Tools

**Basic commands**

* `/mc kick <player> <reason>`
* `/mc ban <player> <reason>`
* `/mc tempban <player> <duration> <reason>`
* `/mc mute <player> <duration> <reason>`
* `/mc unmute <player>`
* `/mc warn <player> <reason>`

**Mod log**

* All actions logged in `#mod-log` with:
  * Moderator name
  * Target player
  * Action type
  * Reason
  * Timestamp
  * Duration (if temp action)

**Warn system**

* Warnings are stored and displayed in `/mc player <name>`.
* After X warnings (configurable), auto-action:
  * Option 1: Temp mute for 1 hour
  * Option 2: Temp ban for 24 hours
  * Option 3: Notify staff only

**Grief alerts**

* If plugin detects suspicious behavior:
  * Many blocks broken near spawn in short time
  * Many chests opened by non-trusted player
* Bot posts alert in `#staff-alerts`:
  ```
  ⚠️ **Grief Alert**
  Player: Steve
  Action: Broke 200 blocks in 30 seconds
  Location: Near spawn
  ```
* Staff can investigate and take action.

---

## 14. Logging System with Message Batching

**Log channels**

* `#log-joins` - Join and leave events
* `#log-mod` - Moderation actions
* `#log-whitelist` - Whitelist additions and removals
* `#log-technical` - Server restarts, crashes, TPS warnings

**Batching strategy**

* Instead of sending each event immediately, batch them.
* **Joins/Leaves:** Combine events that happen within 30 seconds:
  ```
  **Join Activity (3:45 PM - 3:46 PM)**
  • Alex joined
  • Sam joined
  • Jordan left
  • Alex left
  ```
* **Deaths:** Batch deaths every 60 seconds:
  ```
  **Recent Deaths**
  • Alex was slain by Zombie
  • Sam fell from a high place
  • Jordan tried to swim in lava
  ```
* **Technical logs:** Batch within 2 minutes if multiple events occur.

**Immediate logs (no batching)**

* Moderation actions (bans, kicks) - always immediate
* Server crashes - always immediate
* Grief alerts - always immediate

**Batching prevents rate limiting**

* Discord has rate limits: 5 messages per 5 seconds per channel.
* Batching keeps bot under limits during busy times.
* Old version sent each event individually and hit rate limits.

---

## 15. Configuration System

**Channel mapping**

* Set which Discord channels are used for each feature:
  * Chat bridge channel
  * Console channel
  * Log channels (joins, mod, technical, whitelist)
  * Event channel
  * Story recap channel

**Role mapping**

* Define which Discord roles have permissions:
  * **Admin:** Full server control, all commands
  * **Moderator:** Moderation commands, view logs
  * **Staff:** Staff chat, console read-only
  * **Member:** Standard player commands

**Feature toggles**

* Enable or disable features individually:
  * Chat bridge (on/off)
  * Story recaps (on/off)
  * Time capsules (on/off)
  * Build showcase (on/off)
  * Alerts system (on/off)
  * Custom join messages (on/off)

**Presets**

* **Minimal:** Chat bridge, whitelist, basic commands
* **Standard:** Add player info, moderation, logs
* **Full:** Everything including story recaps, time capsules, build system

---

## 16. High-Level Architecture

**Components**

1. **Discord Bot** (Python with discord.py or JavaScript with discord.js)
   * Handles all Discord interactions
   * Manages commands, reactions, logs
   * Communicates with Minecraft server

2. **Minecraft Plugin** (Spigot/Paper/Fabric)
   * Captures in-game events (chat, joins, deaths, etc.)
   * Executes commands from Discord bot
   * Tracks stats, builds, player data

3. **Communication Layer**
   * RCON protocol for bot → server commands
   * WebSocket or TCP socket for server → bot events
   * Alternative: Shared database or file-based queue

4. **Database** (SQLite or PostgreSQL)
   * Discord-Minecraft account links
   * Whitelist entries
   * Player stats and playtime
   * Time capsules
   * Build entries
   * Offline messages
   * Warnings and mod actions
   * Event history

**Data flow examples**

* **Player joins in game:**
  1. Plugin detects join event
  2. Plugin sends event to bot via socket
  3. Bot adds event to batch queue
  4. After 30 seconds, bot sends batched join message to `#log-joins`
  5. Bot checks if any alerts match this player
  6. Bot sends DM to users with matching alerts

* **Player uses `/mc whitelist` in Discord:**
  1. Bot receives command
  2. Bot checks cooldown and limits
  3. Bot stores link in database
  4. Bot sends RCON command: `whitelist add <name>`
  5. Bot sends confirmation DM to user
  6. Bot logs to `#log-whitelist`

* **Story recap at midnight:**
  1. Bot queries database for weekly stats
  2. Bot generates narrative text from stats
  3. Bot posts recap to `#server-stories`

---

## 17. Anti-Rate-Limit Measures

**Message batching**

* Group rapid events into single messages (described in section 14).
* Use embeds to pack more information into fewer messages.

**Queue system**

* Bot maintains a queue for outgoing messages.
* Processes queue at safe rate (4 messages per 5 seconds).
* Prevents bursts that trigger rate limits.

**Priority levels**

* **High priority:** Mod actions, server crashes (send immediately)
* **Medium priority:** Player joins, deaths (batch within 30-60 seconds)
* **Low priority:** Stats, recaps (can wait several minutes)

**Embed consolidation**

* Use Discord embeds with multiple fields:
  ```
  **Server Activity**
  Joins: Alex, Sam, Jordan
  Leaves: Casey, Morgan
  Deaths: 3 total
  ```
* One embed = one message, but shows multiple events.

**Rate limit handling**

* If rate limited, bot waits and retries.
* Logs rate limit errors to `#log-technical`.
* Alerts admin if rate limits become frequent.

---

## Summary of Unique Features

This bot stands out with:

1. **Story Recaps** - Narrative summaries of server activity
2. **Time Capsules** - Messages to your future self
3. **Build Showcase** - Gallery system without coordinate leaks
4. **"Ping Me When" Alerts** - Personal activity notifications
5. **Offline Messages** - Cross-platform mailbox
6. **Custom Join Messages** - Personalized welcomes
7. **Batched Logging** - Prevents spam and rate limits
8. **No Coordinates Rule** - Safety from griefers

Combined with solid basics (whitelist, chat bridge, moderation, server control), this creates a feature-rich bot that's both practical and fun.

---

## Next Steps

Would you like me to:

* Sketch the database schema for storing all this data?
* Write the Discord bot command structure?
* Design the Minecraft plugin API?
* Create a detailed implementation plan with milestones?
