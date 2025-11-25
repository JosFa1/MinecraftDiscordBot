"""
Setup script for Minecraft Discord Bot
"""
import os
import sys
from pathlib import Path


def create_env_file():
    """Create .env file if it doesn't exist"""
    if os.path.exists('.env'):
        print("✅ .env file already exists")
        return
    
    print("📝 Creating .env file from template...")
    
    if os.path.exists('.env.example'):
        # Copy example
        with open('.env.example', 'r') as src:
            content = src.read()
        with open('.env', 'w') as dst:
            dst.write(content)
        print("✅ Created .env file")
        print("⚠️  Please edit .env and fill in your configuration!")
    else:
        print("❌ .env.example not found")


def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")


def install_requirements():
    """Install Python dependencies"""
    print("\n📦 Installing dependencies...")
    os.system(f"{sys.executable} -m pip install -r requirements.txt")
    print("✅ Dependencies installed")


def initialize_database():
    """Initialize the database"""
    print("\n🗄️ Initializing database...")
    try:
        from database.models import init_db
        init_db()
        print("✅ Database initialized")
    except Exception as e:
        print(f"❌ Failed to initialize database: {e}")
        sys.exit(1)


def main():
    """Main setup process"""
    print("=" * 50)
    print("Minecraft Discord Bot - Setup")
    print("=" * 50)
    print()
    
    # Check Python version
    check_python_version()
    
    # Install requirements
    install_requirements()
    
    # Create .env file
    print()
    create_env_file()
    
    # Initialize database
    print()
    initialize_database()
    
    print()
    print("=" * 50)
    print("✅ Setup complete!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Edit .env file with your configuration")
    print("   - DISCORD_TOKEN (required)")
    print("   - DISCORD_GUILD_ID (recommended)")
    print("   - MC_RCON_HOST, MC_RCON_PORT, MC_RCON_PASSWORD")
    print("   - Channel and role IDs")
    print()
    print("2. Enable RCON on your Minecraft server:")
    print("   Edit server.properties:")
    print("   enable-rcon=true")
    print("   rcon.port=25575")
    print("   rcon.password=your_password")
    print()
    print("3. Run the bot:")
    print("   python main.py")
    print()


if __name__ == "__main__":
    main()
