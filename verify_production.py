#!/usr/bin/env python
"""
Production Readiness Verification Script

This script checks if the project is ready for production deployment.
Run this before deploying to ensure all components are properly configured.
"""

import os
import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def check_environment_files():
    """Check if required environment files exist"""
    logger.info("Checking environment files...")
    
    if os.path.exists(".env"):
        logger.info("✓ .env file exists")
    else:
        logger.warning("✗ .env file not found. Copy .env.example to .env and configure it.")
        return False
    
    if os.path.exists(".env.example"):
        logger.info("✓ .env.example file exists")
    else:
        logger.warning("✗ .env.example file not found")
        return False
    
    return True


def check_directories():
    """Check if required directories exist"""
    logger.info("Checking directories...")
    
    required_dirs = [
        "app",
        "app/uploads",
        "app/static",
        "app/templates",
        "app/templates/blockchain",
        "app/templates/errors",
        "data",
    ]
    
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            logger.info(f"✓ {dir_path} exists")
        else:
            logger.warning(f"✗ {dir_path} not found")
            os.makedirs(dir_path, exist_ok=True)
            logger.info(f"  Created {dir_path}")
    
    return True


def check_python_version():
    """Check Python version"""
    logger.info("Checking Python version...")
    
    if sys.version_info >= (3, 8):
        logger.info(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} is supported")
        return True
    else:
        logger.error(f"✗ Python {sys.version_info.major}.{sys.version_info.minor} is not supported (3.8+ required)")
        return False


def check_dependencies():
    """Check if dependencies are installed"""
    logger.info("Checking dependencies...")
    
    required_packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "dotenv",
        "pydantic",
        "passlib",
        "jinja2",
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            logger.info(f"✓ {package} is installed")
        except ImportError:
            logger.warning(f"✗ {package} is not installed")
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Install missing packages with: pip install -r requirements.txt")
        return False
    
    return True


def check_database():
    """Check if database is initialized"""
    logger.info("Checking database...")
    
    try:
        from app.database import engine, init_db
        from sqlalchemy import inspect
        
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        if "users" in tables:
            logger.info(f"✓ Database has {len(tables)} tables")
            return True
        else:
            logger.warning("✗ Database not initialized. Run: python setup_db.py")
            return False
    except Exception as e:
        logger.error(f"✗ Database check failed: {str(e)}")
        return False


def check_app_configuration():
    """Check if app configuration is valid"""
    logger.info("Checking app configuration...")
    
    try:
        from app.config import config
        
        if config.SECRET_KEY and "your-secret-key" not in config.SECRET_KEY:
            logger.info("✓ SECRET_KEY is configured")
        else:
            logger.warning("✗ SECRET_KEY is not properly configured")
            return False
        
        if config.DATABASE_URL:
            logger.info(f"✓ DATABASE_URL is configured")
        else:
            logger.error("✗ DATABASE_URL is not configured")
            return False
        
        logger.info(f"✓ Max upload size: {config.MAX_UPLOAD_SIZE / 1024 / 1024} MB")
        
        return True
    except Exception as e:
        logger.error(f"✗ Configuration check failed: {str(e)}")
        return False


def main():
    """Run all checks"""
    logger.info("=" * 60)
    logger.info("Production Readiness Verification")
    logger.info("=" * 60)
    logger.info("")
    
    checks = [
        ("Python Version", check_python_version),
        ("Environment Files", check_environment_files),
        ("Directories", check_directories),
        ("Dependencies", check_dependencies),
        ("App Configuration", check_app_configuration),
        ("Database", check_database),
    ]
    
    results = {}
    for check_name, check_func in checks:
        try:
            result = check_func()
            results[check_name] = result
        except Exception as e:
            logger.error(f"Error running {check_name} check: {str(e)}")
            results[check_name] = False
        logger.info("")
    
    # Summary
    logger.info("=" * 60)
    logger.info("Summary")
    logger.info("=" * 60)
    
    total_checks = len(results)
    passed_checks = sum(1 for v in results.values() if v)
    
    for check_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {check_name}")
    
    logger.info("")
    logger.info(f"Passed: {passed_checks}/{total_checks}")
    
    if passed_checks == total_checks:
        logger.info("")
        logger.info("✓ All checks passed! The app is ready for production.")
        logger.info("")
        logger.info("To start the application, run:")
        logger.info("  uvicorn app.main:app --reload")
        return 0
    else:
        logger.error("")
        logger.error("✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
