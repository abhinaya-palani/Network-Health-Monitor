

import sys
import tkinter as tk
from tkinter import ttk, messagebox
from monitor import NetworkMonitor
from guidashboard import NetworkHealthGUI

class NetworkHealthMonitorGUI:
    def __init__(self):
        self.monitor = NetworkMonitor()
        self.gui = None
        
    def start_gui(self):
        
        try:
         
            root = tk.Tk()
            root.title("🌐 Network Health Monitor")
        
            try:
                root.iconbitmap('icon.ico')
            except:
                pass
            
            self.gui = NetworkHealthGUI(root, self.monitor)
            
          
            root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
      
            root.mainloop()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start GUI: {e}")
            sys.exit(1)
    
    def on_closing(self):
        if messagebox.askokcancel("Quit", "Do you want to quit the Network Health Monitor?"):
            if self.gui:
                self.gui.stop_updates()
            self.monitor.stop()
            sys.exit()

def main():
    print("🚀 Launching Network Health Monitor GUI...")
    
    app = NetworkHealthMonitorGUI()
    app.start_gui()

if __name__ == "__main__":
    main()