#!/usr/bin/env python3
"""
MarketSum Virtual Environment Setup Script

This script automates the creation and configuration of a Python virtual environment
for the MarketSum project, including dependency installation and verification.

Usage:
    python setup_env.py --install-deps
    python setup_env.py --clean --install-deps

Features:
- Python version compatibility check
- Virtual environment creation
- Pip upgrade
- Dependency installation from requirements.txt
- Installation verification
- Cross-platform support (Windows/macOS/Linux)
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path
import shutil
class VenvManager:
    """Manages Python virtual environment setup and configuration"""
    
    def __init__(self, project_root: str = None):
        self.project_root = Path(project_root) if project_root else Path.cwd()
        self.venv_path = self.project_root / "venv"
        self.requirements_file = self.project_root / "requirements.txt"
        self.env_file = self.project_root / ".env"
        
        print(f"Project directory: {self.project_root}")
        print(f"Virtual environment directory: {self.venv_path}")
        print(f"Environment file: {self.env_file}")
        
    def check_python_version(self) -> bool:
        """Check if Python version is compatible"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 11):
            print("Error: Python 3.11 or higher is required")
            print(f"Current version: {version.major}.{version.minor}.{version.micro}")
            return False
        
        print(f"Python version check passed: {version.major}.{version.minor}.{version.micro}")
        return True
    
    def clean_existing_venv(self) -> bool:
        """Remove existing virtual environment"""
        if self.venv_path.exists():
            print(f"Removing existing virtual environment at {self.venv_path}")
            try:
                import shutil
                shutil.rmtree(self.venv_path)
                print("Existing virtual environment removed successfully")
                return True
            except Exception as e:
                print(f"Error removing existing virtual environment: {e}")
                return False
        else:
            print("No existing virtual environment found")
            return True
    
    def create_venv(self) -> bool:
        """Create new virtual environment"""
        print(f"Creating virtual environment at {self.venv_path}")
        try:
            subprocess.run([
                sys.executable, "-m", "venv", 
                str(self.venv_path)
            ], check=True, capture_output=True, text=True)
            print("Virtual environment created successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error creating virtual environment: {e}")
            print(f"Error output: {e.stderr}")
            return False
    
    def get_pip_path(self) -> Path:
        """Get path to pip executable in virtual environment"""
        if sys.platform == "win32":
            return self.venv_path / "Scripts" / "pip.exe"
        else:
            return self.venv_path / "bin" / "pip"
    
    def get_python_path(self) -> Path:
        """Get path to Python executable in virtual environment"""
        if sys.platform == "win32":
            return self.venv_path / "Scripts" / "python.exe"
        else:
            return self.venv_path / "bin" / "python"
    
    def upgrade_pip(self) -> bool:
        """Upgrade pip in virtual environment"""
        pip_path = self.get_pip_path()
        print("Upgrading pip to latest version")
        try:
            subprocess.run([
                str(pip_path), "install", "--upgrade", "pip"
            ], check=True, capture_output=True, text=True)
            print("Pip upgraded successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error upgrading pip: {e}")
            print(f"Error output: {e.stderr}")
            return False
    
    def install_dependencies(self) -> bool:
        """Install dependencies from requirements.txt"""
        if not self.requirements_file.exists():
            print(f"Warning: Requirements file not found at {self.requirements_file}")
            return False
        
        pip_path = self.get_pip_path()
        print(f"Installing dependencies from {self.requirements_file}")
        try:
            subprocess.run([
                str(pip_path), "install", "-r", str(self.requirements_file)
            ], check=True, capture_output=True, text=True)
            print("Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error installing dependencies: {e}")
            print(f"Error output: {e.stderr}")
            return False
    
    def check_env_file(self) -> bool:
        """Check if .env file exists and contains required variables"""
        if not self.env_file.exists():
            print(f"Warning: .env file not found at {self.env_file}")
            print("Creating sample .env file...")
            try:
                with open(self.env_file, 'w') as f:
                    f.write("# MarketSum Environment Variables\n")
                    f.write("ARK_API_KEY=your_doubao_api_key_here\n")
                print("Sample .env file created. Please update with your actual API key.")
                return False
            except Exception as e:
                print(f"Error creating .env file: {e}")
                return False
        
        print(f".env file found at {self.env_file}")
        return True
    
    def verify_installation(self) -> bool:
        """Verify that the virtual environment is working correctly"""
        python_path = self.get_python_path()
        print("Verifying virtual environment installation")
        try:
            # Test Python executable
            result = subprocess.run([
                str(python_path), "-c", "import sys; print(sys.executable)"
            ], check=True, capture_output=True, text=True)
            
            venv_python = result.stdout.strip()
            print(f"Virtual environment Python: {venv_python}")
            
            # Test package installation
            result = subprocess.run([
                str(python_path), "-c", "import volcenginesdkarkruntime; print('volcengine-python-sdk imported successfully')"
            ], check=True, capture_output=True, text=True)
            
            print("Package verification successful")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Verification failed: {e}")
            return False
    
    def generate_activation_instructions(self) -> None:
        """Generate instructions for activating the virtual environment"""
        print("\n" + "="*60)
        print("VIRTUAL ENVIRONMENT SETUP COMPLETE")
        print("="*60)
        print("\nTo activate the virtual environment:")
        
        if sys.platform == "win32":
            print(f"  {self.venv_path}\\Scripts\\activate")
        else:
            print(f"  source {self.venv_path}/bin/activate")
        
        print("\nTo deactivate the virtual environment:")
        print("  deactivate")
        
        print("\nTo run the MarketSum batch processor:")
        print("  python batch_processor.py")
        
        print("\nEnvironment Variables Required:")
        print("  ARK_API_KEY=your_doubao_api_key_here")
        print("\nNote: Make sure to set your Doubao API key before running the application.")


def main():
    """Main function to setup virtual environment"""
    parser = argparse.ArgumentParser(
        description="Setup Python virtual environment for MarketSum project"
    )
    parser.add_argument(
        "--clean", 
        action="store_true", 
        help="Remove existing virtual environment before creating new one"
    )
    parser.add_argument(
        "--install-deps", 
        action="store_true", 
        help="Install dependencies after creating virtual environment"
    )
    
    args = parser.parse_args()
    
    print("MarketSum Virtual Environment Setup")
    print("="*40)
    
    # Initialize venv manager
    venv_manager = VenvManager()
    
    # Check Python version
    if not venv_manager.check_python_version():
        sys.exit(1)
    
    # Clean existing environment if requested
    if args.clean:
        if not venv_manager.clean_existing_venv():
            sys.exit(1)
    
    # Create virtual environment
    if not venv_manager.create_venv():
        sys.exit(1)
    
    # Upgrade pip
    if not venv_manager.upgrade_pip():
        sys.exit(1)
    
    # Install dependencies if requested
    if args.install_deps:
        if not venv_manager.install_dependencies():
            sys.exit(1)
        
        # Verify installation
        if not venv_manager.verify_installation():
            print("Warning: Installation verification failed")
    
    # Check .env file
    venv_manager.check_env_file()
    
    # Generate activation instructions
    venv_manager.generate_activation_instructions()
    
    print("\nSetup completed successfully!")


if __name__ == "__main__":
    main()