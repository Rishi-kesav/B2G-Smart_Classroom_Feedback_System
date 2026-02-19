# Setup Instructions for Smart Classroom Feedback System

## Prerequisites

You need to install Python and MongoDB on your system before running this application.

## Step 1: Install Python

1. Download Python from https://www.python.org/downloads/
2. Install Python 3.8 or higher
3. Make sure to check "Add Python to PATH" during installation
4. Verify installation by opening Command Prompt and typing:
   ```
   python --version
   ```

## Step 2: Install MongoDB

1. Download MongoDB Community Server from https://www.mongodb.com/try/download/community
2. Install MongoDB with default settings
3. Start MongoDB service:
   - Windows: Search for "MongoDB" in Start Menu and run "MongoDBCompassCommunity"
   - Or run as service: `net start MongoDB`

## Step 3: Install Python Dependencies

1. Open Command Prompt
2. Navigate to project directory:
   ```
   cd d:\Project\AI_SDG
   ```
3. Install required packages:
   ```
   python -m pip install -r requirements.txt
   ```

## Step 4: Run the Application

1. Make sure MongoDB is running
2. Start the Flask application:
   ```
   python app.py
   ```
3. Open browser and go to: http://localhost:5000

## Alternative: Use Docker (Recommended)

If you have Docker installed, you can run everything with:

```
docker-compose up
```

This will automatically set up Python, MongoDB, and run the application.

## Troubleshooting

### Python not found
- Make sure Python is installed and added to PATH
- Try using `py` instead of `python` on Windows

### MongoDB connection issues
- Ensure MongoDB service is running
- Check if MongoDB is installed on default port 27017
- Verify connection string in app.py

### Port already in use
- Change port in app.py (line 254) to another port like 5001
- Or stop other applications using port 5000

## Quick Test

Once running, test the application:
1. Go to http://localhost:5000
2. Click "Teacher" → Register a new account
3. Create a session
4. Open new tab, go to http://localhost:5000/student
5. Join session with the code
6. Submit a test doubt
