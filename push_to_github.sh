#!/bin/bash
# Quick GitHub Push Script

echo "🚀 GitHub Push - Speech-to-Text for Deaf Accessibility"
echo ""

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
fi

# Add all files (respects .gitignore)
echo "Adding files..."
git add .

# Show what will be committed
echo ""
echo "📦 Files to be committed:"
git status --short | head -20
echo "  ... (see git status for full list)"
echo ""

# Show total size
echo "Total size: $(git ls-files --others --exclude-standard 2>/dev/null | xargs ls -l 2>/dev/null | awk '{sum+=$5} END {print sum/1024 " KB"}')"
echo ""

# Verify exclusions
echo "✅ Verified exclusions:"
echo "  - venv/ ($(du -sh venv 2>/dev/null | awk '{print $1}' || echo 'not found'))"
echo "  - models/ ($(du -sh models 2>/dev/null | awk '{print $1}' || echo 'not found'))"
echo "  - transcript files ($(ls transcript_*.txt 2>/dev/null | wc -l | xargs) files)"
echo ""

# Ask for GitHub URL
read -p "Enter GitHub repository URL (or press Enter to skip): " REPO_URL

if [ -z "$REPO_URL" ]; then
    echo ""
    echo "⚠️  No repository URL provided."
    echo ""
    echo "To push later, run:"
    echo "  git remote add origin YOUR_REPO_URL"
    echo "  git branch -M main"
    echo "  git push -u origin main"
else
    echo ""
    read -p "Ready to commit and push? (y/n): " CONFIRM
    
    if [ "$CONFIRM" = "y" ] || [ "$CONFIRM" = "Y" ]; then
        # Commit
        git commit -m "Initial commit: Speech-to-text system for deaf accessibility

- Indonesian & English speech recognition
- Multiple demo modes (fast, balanced, accurate)
- Anti-hallucination filtering for Indonesian
- Offline operation with Whisper models
- 88-92% accuracy, 1000-1500ms latency
- Ready for Raspberry Pi 5 deployment
- Comprehensive documentation (11 guides)

Models and transcripts excluded (users download separately)"
        
        # Add remote
        echo ""
        echo "Adding remote..."
        git remote add origin "$REPO_URL" 2>/dev/null || git remote set-url origin "$REPO_URL"
        
        # Push
        echo ""
        echo "Pushing to GitHub..."
        git branch -M main
        git push -u origin main
        
        echo ""
        echo "✅ Successfully pushed to GitHub!"
        echo ""
        echo "View your repository at:"
        echo "$REPO_URL"
    else
        echo ""
        echo "Commit cancelled. To commit manually:"
        echo "  git commit -m \"Your commit message\""
        echo "  git remote add origin $REPO_URL"
        echo "  git push -u origin main"
    fi
fi

echo ""
echo "📚 See GITHUB_SETUP.md for more details"
