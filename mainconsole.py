
import signal
import platform 
import psutil
import sys
import subprocess
import threading
import time
import threading
from monitor import NetworkMonitor
from dashboard import LiveDashboard

class NetworkHealthMonitorConsole:
    def __init__(self):
        self.monitor = NetworkMonitor()
        self.dashboard = LiveDashboard()
        self.version = "2.0"
        self.dashboard_active = False
        
    def display_banner(self):
        print("\n" + "━" * 60)
        print("NETWORK HEALTH MONITOR".center(60))
        print("━" * 60)
        print("📊 Real-time network monitoring and diagnostics")
        print("━" * 60)
        
    def setup_signal_handlers(self):
        def signal_handler(sig, frame):
            if self.dashboard_active:
                print("\n Stopping dashboard...")
                self.dashboard_active = False
                self.monitor.stop()
                time.sleep(0.5)
                print("✅ Returned to menu")
            else:
                print("\n👋 Goodbye!")
                sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
    
    def run_interactive(self):
        self.display_banner()
        
        while True:
            print("\n" + "MAIN MENU".center(40, "─"))
            print("1. 📊 LIVE DASHBOARD")
            print("2. ⚡ INSTANT HEALTH CHECK")
            print("3. 📈 PERFORMANCE SNAPSHOT")
            print("4. 🚨 RECENT ALERTS")
            print("5. ℹ️  SYSTEM INFO")
            print("6. 🚪 EXIT")
            print("─" * 40)
            
            try:
                choice = input("Choice (1-7): ").strip()
                
                if choice == "1":
                    self.start_real_time_dashboard()
                elif choice == "2":
                    self.instant_health_check()
                elif choice == "3":
                    self.performance_snapshot()
                elif choice == "4":
                    self.show_alert_history()
                elif choice == "5":
                    self.show_system_info()
                elif choice == "6":
                    print("\n Thank you for using Network Health Monitor!")
                    sys.exit(0)
                else:
                    print("❌ Invalid choice. Please enter 1-7.")
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                sys.exit(0)
            except Exception as e:
                print(f"\n⚠️  Error: {e}")
    
    def start_real_time_dashboard(self):
        print("\n STARTING LIVE DASHBOARD...")
        print("Continous updates")
        print("Press Ctrl+C to stop\n")
        
        self.dashboard_active = True
        
    
        if not self.monitor.running:
            self.monitor.start()
            time.sleep(1)  
        
        try:
            self.dashboard.display_real_time(self.monitor)
        except KeyboardInterrupt:
            print("\n📊 Dashboard stopped by user")
        except Exception as e:
            print(f"\n⚠️  Dashboard error: {e}")
        finally:
            self.dashboard_active = False
            if self.monitor.running:
                self.monitor.stop()
            print("\n✅ Back to main menu")
    
    def instant_health_check(self):
      
        print("\n⚡ RUNNING INSTANT HEALTH CHECK...")
       
      
        def show_progress():
            chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
            i = 0
            while not hasattr(self, '_progress_done') or not self._progress_done:
                print(f"\r{chars[i % len(chars)]} Checking...", end="", flush=True)
                time.sleep(0.1)
                i += 1
        
        self._progress_done = False
        progress_thread = threading.Thread(target=show_progress, daemon=True)
        progress_thread.start()
        
        try:
         
            results = self.monitor.instant_health_check()
            self._progress_done = True
            time.sleep(0.1)
            
            print("\r" + " " * 30 + "\r", end="")
            self.dashboard.display_health_report(results)
            
        except Exception as e:
            self._progress_done = True
            print(f"\r❌ Check failed: {e}")
        
        delattr(self, '_progress_done')
        input("\n🎯 Press Enter to return to menu...")
    
    def performance_snapshot(self):
        print("\n📸 TAKING PERFORMANCE SNAPSHOT...")
        
     
        snapshot = self.monitor.get_performance_snapshot()
        self.dashboard.display_performance_snapshot(snapshot)
        
        input("\n🎯 Press Enter to return to menu...")
    
    def show_alert_history(self):
        print("\n🚨 RECENT ALERT HISTORY")
        print("─" * 50)
        
        alerts = self.monitor.alert_history
        
        if not alerts:
            print("✅ No recent alerts")
        else:
            for i, alert in enumerate(alerts[-10:], 1):
                ts = alert['timestamp'].strftime("%H:%M:%S")
                msg = alert['message']
                print(f"{i}. [{ts}] {msg}")
        
        stats = self.monitor.monitoring_stats
        print(f"\n📊 Total alerts: {stats.get('alerts_triggered', 0)}")
        print(f"🔄 Checks performed: {stats.get('checks_performed', 0)}")
        
        input("\n🎯 Press Enter to return to menu...")
    
    def show_system_info(self):
        print("\nℹ️  SYSTEM INFORMATION")
        print("─" * 50)
        
         
        print(f"🖥️  System: {platform.system()} {platform.release()}")
        print(f"🐍 Python: {platform.python_version()}")
 
        mem = psutil.virtual_memory()
        mem_gb = mem.total / 1024**3
        print(f"💾 Memory: {mem_gb:.1f} GB ({mem.percent}% used)")
        
      
        cpu_count = psutil.cpu_count()
        cpu_percent = psutil.cpu_percent(interval=0.1)
        print(f"⚡ CPU: {cpu_count} cores ({cpu_percent:.0f}% used)")
        
        print("\n📡 NETWORK MONITOR:")
        print(f"  Version: {self.version}")
        print(f"  Monitoring: {'Active' if self.monitor.running else 'Inactive'}")
        print(f"  Uptime: {self._format_duration(self.monitor.monitoring_stats.get('uptime', 0))}")
        
        input("\n Press Enter to return to menu...")
    
    def _format_duration(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    

def main():
    app = NetworkHealthMonitorConsole()
    app.setup_signal_handlers()
    app.run_interactive()

if __name__ == "__main__":
    main()