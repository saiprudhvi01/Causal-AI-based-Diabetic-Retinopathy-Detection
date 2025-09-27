"""
Main entry point for the Diabetic Retinopathy Risk Predictor application.
"""
import sys
import logging
import tkinter as tk
from tkinter import messagebox

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

def handle_exception(exc_type, exc_value, exc_traceback):
    """Handle uncaught exceptions."""
    logging.error("Uncaught exception", 
                 exc_info=(exc_type, exc_value, exc_traceback))

sys.excepthook = handle_exception

def main():
    """Initialize and run the application."""
    try:
        # Import here to avoid circular imports
        from .models import DummyModel
        from .views import MainWindow
        
        logger = logging.getLogger(__name__)
        logger.info("Starting application...")
        
        # Create root window
        root = tk.Tk()
        
        # Initialize model and main window
        model = DummyModel()
        app = MainWindow(root, model)
        
        # Start the application
        root.mainloop()
        
    except Exception as e:
        error_msg = f"Application error: {str(e)}"
        logging.error(error_msg, exc_info=True)
        messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    main()
