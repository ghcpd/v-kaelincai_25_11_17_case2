#!/bin/bash

# Project B Test Runner
echo "Running Project B - Enhanced Installations API tests..."

# Create necessary directories
mkdir -p logs results

# Install dependencies
pip install -r requirements.txt > /dev/null 2>&1

# Run tests
python test_handler.py

exit_code=$?

echo "Tests completed with exit code: $exit_code"
exit $exit_code
