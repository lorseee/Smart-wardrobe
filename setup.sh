#!/bin/bash

echo "🚀 Smart Wardrobe Setup Script"
echo "================================"
echo ""

# Check Python version
echo "✅ Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if not exists
if [ ! -f .env ]; then
    echo ""
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your GROQ_API_KEY"
fi

# Create database directory
echo ""
echo "📁 Creating database directory..."
mkdir -p database

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your GROQ_API_KEY (get free at https://console.groq.com)"
echo "2. Run: python data_processor.py (to process the dataset)"
echo "3. Run: streamlit run app.py (to start the app)"
echo ""
echo "Happy coding! 🎉"
