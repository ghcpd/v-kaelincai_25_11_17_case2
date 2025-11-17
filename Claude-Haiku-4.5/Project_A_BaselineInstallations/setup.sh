#!/bin/bash

# Project A Setup Script
echo "Setting up Project A - Baseline Installations API..."

# Create directories
mkdir -p tests logs results

# Install dependencies
pip install -r requirements.txt

echo "Project A setup complete!"
