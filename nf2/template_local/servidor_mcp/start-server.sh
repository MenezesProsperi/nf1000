#!/bin/bash

# Script to start the MCP File Server

echo "Building TypeScript files..."
npm run build

if [ $? -ne 0 ]; then
    echo "Build failed. Please fix TypeScript errors."
    exit 1
fi

echo "Starting MCP File Server..."
echo "Base directory: ${MCP_BASE_DIR:-$(pwd)}"

# Start the server
node dist/index.js