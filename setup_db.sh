#!/bin/bash

# Database Setup Script

echo ""
echo "===================================="
echo "Database Setup Utility"
echo "===================================="
echo ""

if [ "$1" == "reset" ]; then
    echo "Resetting database..."
    python setup_db.py reset
elif [ "$1" == "init" ]; then
    echo "Initializing database..."
    python setup_db.py init
elif [ "$1" == "sample" ]; then
    echo "Creating sample data..."
    python setup_db.py sample
elif [ -z "$1" ]; then
    echo "Running default setup..."
    python setup_db.py
else
    echo "Usage: ./setup_db.sh [command]"
    echo ""
    echo "Commands:"
    echo "  reset   - Drop all tables and create fresh database with sample data"
    echo "  init    - Initialize database tables only"
    echo "  sample  - Create sample data only"
fi
