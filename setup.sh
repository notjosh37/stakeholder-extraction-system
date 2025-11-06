#!/bin/bash

echo "Stakeholder Communication Extraction System - Setup"
echo "=================================================="
echo ""

# Check if .env exists
if [ -f .env ]; then
    echo ".env file already exists"
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env and add your ANTHROPIC_API_KEY"
    echo ""
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Error: Docker is not running. Please start Docker first."
    exit 1
fi

echo "Building and starting services..."
docker-compose up -d --build

echo ""
echo "Waiting for services to be ready..."
sleep 10

echo ""
echo "Setup complete!"
echo ""
echo "Access the application at:"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop services:"
echo "  docker-compose down"
