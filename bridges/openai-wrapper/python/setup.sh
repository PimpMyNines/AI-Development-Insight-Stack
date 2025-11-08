#!/bin/bash
# Setup script for OpenAI Wrapper with Telemetry

set -e

echo "=========================================="
echo "OpenAI Wrapper - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"
echo ""

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Virtual environment already exists."
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Check if .env exists
if [ -f ".env" ]; then
    echo "✓ .env file exists"
else
    echo "Creating .env from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY"
fi
echo ""

# Check if pricing table exists
pricing_file="../../../configs/pricing/pricing-table.yaml"
if [ -f "$pricing_file" ]; then
    echo "✓ Pricing table found: $pricing_file"
else
    echo "⚠️  Pricing table not found: $pricing_file"
    echo "   Cost calculation may use default values"
fi
echo ""

# Check if Docker is running
if docker ps > /dev/null 2>&1; then
    echo "✓ Docker is running"

    # Check if OTEL collector is running
    if docker ps | grep -q otel-collector; then
        echo "✓ OTEL Collector is running"
    else
        echo "⚠️  OTEL Collector not running"
        echo "   Start with: docker compose up -d (from project root)"
    fi
else
    echo "⚠️  Docker is not running"
    echo "   Start Docker and run: docker compose up -d (from project root)"
fi
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your OPENAI_API_KEY"
echo "2. Start the AI Development Insight Stack:"
echo "   cd ../../.."
echo "   docker compose up -d"
echo "3. Run the example:"
echo "   source venv/bin/activate"
echo "   python example.py"
echo "4. View telemetry in Grafana:"
echo "   open http://localhost:3000"
echo ""
