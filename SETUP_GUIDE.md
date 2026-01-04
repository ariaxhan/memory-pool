# Synthesis Pool Setup Guide

This guide is designed for non-coders who want to set up Synthesis Pool on their computer. You can copy the prompts in this guide and give them to an AI assistant (like Claude or ChatGPT) to help you through each step.

## What You'll Need

- A Mac, Windows, or Linux computer
- Internet connection (for initial setup only)
- About 30 minutes for setup
- An AI assistant to help you (Claude, ChatGPT, etc.)

## Overview

Synthesis Pool runs entirely on your computer. Your data never leaves your machine. The system uses:
- **Python** (for the backend server)
- **Node.js** (for the web interface)
- **Ollama** (for local AI analysis)

---

## Step 1: Check Your System

Copy this prompt and give it to your AI assistant:

```
I want to set up Synthesis Pool on my computer. Can you help me check if I have the required software installed?

Please give me commands to check for:
1. Python (need version 3.11 or higher)
2. Node.js (need version 18 or higher)
3. npm (comes with Node.js)
4. Git (for cloning the repository)

I'm using [Mac/Windows/Linux] (replace with your OS).
```

## Step 2: Install Missing Software

If you're missing any software, use this prompt:

```
I need to install [Python/Node.js/Git] on my [Mac/Windows/Linux] computer.

Please give me:
1. The safest way to download and install it
2. How to verify the installation worked
3. Any important settings I should configure
```

## Step 3: Install Ollama (Local AI)

Ollama runs the AI that analyzes your memories. Copy this prompt:

```
I need to install Ollama on my [Mac/Windows/Linux] computer so I can run AI models locally.

Please help me:
1. Download and install Ollama
2. Download the llama3.2 model (this is what Synthesis Pool uses)
3. Verify Ollama is running correctly

After installation, I should be able to run: ollama run llama3.2
```

## Step 4: Clone and Set Up the Project

Once you have all prerequisites, use this prompt:

```
I've downloaded the Synthesis Pool code to my computer at [location].

Please help me set it up. I need to:
1. Open a terminal in that folder
2. Create a Python virtual environment
3. Install Python dependencies (pip install -r requirements.txt)
4. Install API dependencies (cd api && pip install -r requirements.txt)
5. Install frontend dependencies (cd frontend && npm install)
6. Initialize the data files (python pool.py observe)

Walk me through each step and tell me what output to expect.
```

## Step 5: Start the Application

Use this prompt to start Synthesis Pool:

```
I want to start Synthesis Pool. I need to run three things:

1. Ollama (the AI server) - if not already running
2. The Python API backend (port 8000)
3. The Svelte frontend (port 5173)

Please give me the exact commands to run in separate terminal windows, and tell me how to know each one is working correctly.

My Synthesis Pool folder is at: [your folder path]
```

### Quick Start Commands

For reference, here are the commands (but use your AI assistant for guidance):

**Terminal 1 - Start Ollama (if needed):**
```bash
ollama serve
```

**Terminal 2 - Start the API:**
```bash
cd [your-synthesis-pool-folder]/api
source ../venv/bin/activate  # On Windows: ..\venv\Scripts\activate
python -m uvicorn main:app --reload --port 8000
```

**Terminal 3 - Start the Frontend:**
```bash
cd [your-synthesis-pool-folder]/frontend
npm run dev
```

**Open in Browser:**
Navigate to: http://localhost:5173

---

## Step 6: First-Time Configuration

Once the app is running:

1. Go to **Settings** (in the left navigation)
2. Enter your name - this personalizes the AI analysis
3. Add any people you frequently mention in your journals
4. Go to **Handbook** to learn how to use the system

---

## Troubleshooting

### "Port already in use" Error

Use this prompt:
```
I'm getting a "port already in use" error when trying to start Synthesis Pool.
The error mentions port [8000/5173].

How do I:
1. Find what's using that port
2. Stop it so I can use the port
3. Or use a different port instead

I'm on [Mac/Windows/Linux].
```

### API Not Connecting

Use this prompt:
```
My Synthesis Pool frontend loads but shows errors about API connections.
The frontend is at localhost:5173 and the API should be at localhost:8000.

Help me:
1. Check if the API is actually running
2. Check for any error messages in the API terminal
3. Verify the frontend can reach the API
```

### Ollama Not Responding

Use this prompt:
```
The Synthesis Pool chat and analysis features aren't working.
I think Ollama might not be running or responding.

Help me:
1. Check if Ollama is running
2. Verify the llama3.2 model is installed
3. Test that Ollama is responding to requests
4. Restart Ollama if needed
```

---

## Shutting Down

To stop Synthesis Pool:
1. In each terminal window, press `Ctrl+C` to stop the process
2. Close the terminal windows
3. (Optional) Stop Ollama: `ollama stop llama3.2`

---

## Updating

When updates are available, use this prompt:

```
I want to update my Synthesis Pool installation.

Help me:
1. Pull the latest code (if using git)
2. Update Python dependencies
3. Update frontend dependencies
4. Restart the application
```

---

## Getting Help

If you get stuck, copy any error messages and give them to your AI assistant with this context:

```
I'm setting up Synthesis Pool, a personal memory archaeology system.
It uses Python (FastAPI), Node.js (SvelteKit), and Ollama (llama3.2).

I got this error:
[paste your error here]

The error happened when I was trying to:
[describe what you were doing]

Please help me understand and fix this error.
```

---

## Daily Usage

Once set up, starting Synthesis Pool becomes simple:

1. Open 2-3 terminal windows
2. Run `ollama serve` (if not running)
3. Run the API: `cd api && source ../venv/bin/activate && python -m uvicorn main:app --reload --port 8000`
4. Run the frontend: `cd frontend && npm run dev`
5. Open http://localhost:5173 in your browser

Consider creating a simple script or shortcut to automate this process - ask your AI assistant:

```
I want to create a simple script that starts all the Synthesis Pool components at once.
I'm on [Mac/Windows/Linux].

Please create a script that:
1. Starts Ollama (if not running)
2. Starts the API backend
3. Starts the frontend
4. Opens my browser to localhost:5173
```

---

## What's Next?

Once you have Synthesis Pool running:

1. **Read the Handbook** (in the app's navigation) to understand the system
2. **Add your name** in Settings for personalized insights
3. **Try the Ingest feature** to add your first journal entries
4. **Explore the Chat** to ask questions about your experiences

Your data stays on your computer. There are no accounts, no cloud sync, and no tracking.
