import uvicorn
import webbrowser
import threading
import time

def open_browser():
    """Waits 2 seconds for the server to start, then opens the browser."""
    time.sleep(2)
    webbrowser.open("http://localhost:8000")

def main():
    """Configures and runs the FastAPI application."""
    print("--- Starting Dynamic Report Generator ---")
    print("📊 Dashboard will open automatically in your browser.")
    print("🔗 API is available at: http://localhost:8000")
    print("📖 API docs are available at: http://localhost:8000/docs")
    print("="*50)

    # Open the browser in a separate thread so it doesn't block the server startup
    threading.Thread(target=open_browser).start()

    # Start the FastAPI server
    uvicorn.run(
        "scripts.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()