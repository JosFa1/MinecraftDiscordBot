"""
Test script to verify bot setup
"""
import sys
import os


def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import discord
        print("✅ discord.py")
    except ImportError:
        print("❌ discord.py not installed")
        return False
    
    try:
        import sqlalchemy
        print("✅ SQLAlchemy")
    except ImportError:
        print("❌ SQLAlchemy not installed")
        return False
    
    try:
        from mcrcon import MCRcon
        print("✅ mcrcon")
    except ImportError:
        print("❌ mcrcon not installed")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv")
    except ImportError:
        print("❌ python-dotenv not installed")
        return False
    
    return True


def test_config():
    """Test if configuration is valid"""
    print("\nTesting configuration...")
    
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("   Run: cp .env.example .env")
        return False
    
    print("✅ .env file exists")
    
    try:
        from config import Config
        Config.validate()
        print("✅ Configuration valid")
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    return True


def test_database():
    """Test if database can be initialized"""
    print("\nTesting database...")
    
    try:
        from database.models import Base
        from sqlalchemy import create_engine
        from config import Config
        
        engine = create_engine(Config.DATABASE_URL)
        Base.metadata.create_all(engine)
        print("✅ Database initialization successful")
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False


def test_rcon():
    """Test RCON connection (if server is running)"""
    print("\nTesting RCON connection...")
    
    try:
        from config import Config
        from mcrcon import MCRcon
        
        if not Config.MC_RCON_PASSWORD:
            print("⚠️  RCON password not set in .env")
            print("   RCON features will not work")
            return True  # Not a failure, just a warning
        
        try:
            with MCRcon(Config.MC_RCON_HOST, Config.MC_RCON_PASSWORD, port=Config.MC_RCON_PORT) as mcr:
                response = mcr.command("list")
                print(f"✅ RCON connected: {response}")
                return True
        except Exception as e:
            print(f"⚠️  RCON connection failed: {e}")
            print("   Make sure Minecraft server is running with RCON enabled")
            return True  # Warning, not failure
            
    except Exception as e:
        print(f"❌ RCON test error: {e}")
        return False


def test_discord_token():
    """Test if Discord token is set"""
    print("\nTesting Discord configuration...")
    
    try:
        from config import Config
        
        if not Config.DISCORD_TOKEN or Config.DISCORD_TOKEN == 'your_discord_bot_token_here':
            print("❌ DISCORD_TOKEN not set in .env")
            print("   Get your token from https://discord.com/developers/applications")
            return False
        
        print("✅ Discord token is set")
        
        if not Config.DISCORD_GUILD_ID:
            print("⚠️  DISCORD_GUILD_ID not set")
            print("   Commands will sync globally (slower)")
        else:
            print(f"✅ Guild ID set: {Config.DISCORD_GUILD_ID}")
        
        return True
    except Exception as e:
        print(f"❌ Discord config error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 50)
    print("Minecraft Discord Bot - Setup Test")
    print("=" * 50)
    print()
    
    results = []
    
    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("Database", test_database()))
    results.append(("Discord Token", test_discord_token()))
    results.append(("RCON Connection", test_rcon()))
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name:.<30} {status}")
    
    print()
    
    if all(r[1] for r in results):
        print("✅ All tests passed! Bot is ready to run.")
        print("   Start the bot with: python main.py")
        return 0
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("   See QUICKSTART.md for setup instructions.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
