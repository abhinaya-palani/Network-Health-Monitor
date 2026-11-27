#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime, timedelta
import threading
import time

class NetworkHealthGUI:
    def __init__(self, root, monitor):
        self.root = root
        self.monitor = monitor
        self.updating = False
        self.data_history = {
            'latency': [],
            'packet_loss': [],
            'cpu_usage': [],
            'memory_usage': [],
            'health_score': [],
            'timestamps': []
        }
        
        if not self.monitor.running:
            self.monitor.start()
            time.sleep(0.5)
        
        self.setup_gui()
        self.start_updates()
    
    def setup_gui(self):
        self.root.geometry("1200x800")
        self.root.title("Network Health Monitor")
        self.root.configure(bg='#f0f0f0')
        
        style = ttk.Style()
        style.configure('TNotebook', background='#f0f0f0')
        style.configure('TNotebook.Tab', background='#e0e0e0', foreground='black')
        style.configure('Black.TLabelframe.Label', foreground='black')
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.performance_tab = ttk.Frame(self.notebook)
        self.alerts_tab = ttk.Frame(self.notebook)
        self.reports_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.dashboard_tab, text="📊 Dashboard")
        self.notebook.add(self.performance_tab, text="📈 Performance")
        self.notebook.add(self.alerts_tab, text="🚨 Alerts")
        self.notebook.add(self.reports_tab, text="📋 Reports")
        
        self.setup_dashboard_tab()
        self.setup_performance_tab()
        self.setup_alerts_tab()
        self.setup_reports_tab()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_dashboard_tab(self):
        health_frame = ttk.LabelFrame(self.dashboard_tab, text="Overall Health Score", 
                                     padding=10, style='Black.TLabelframe')
        health_frame.pack(fill='x', padx=10, pady=5)
        
        self.health_score_var = tk.StringVar(value="0/100")
        self.health_status_var = tk.StringVar(value="Loading...")
        
        ttk.Label(health_frame, textvariable=self.health_score_var, 
                 font=('Arial', 24, 'bold'), foreground='black').pack()
        ttk.Label(health_frame, textvariable=self.health_status_var,
                 font=('Arial', 12), foreground='black').pack()
        
        self.health_progress = ttk.Progressbar(health_frame, orient='horizontal', 
                                              length=300, mode='determinate')
        self.health_progress.pack(pady=5)
        
        conn_frame = ttk.LabelFrame(self.dashboard_tab, text="Connectivity Status", 
                                   padding=10, style='Black.TLabelframe')
        conn_frame.pack(fill='x', padx=10, pady=5)
        
        self.conn_vars = {}
        connectivity_items = [
            ('Internet', 'internet_connected'),
            ('Gateway', 'gateway_reachable'), 
            ('DNS', 'dns_working')
        ]
        
        for name, key in connectivity_items:
            frame = ttk.Frame(conn_frame)
            frame.pack(fill='x', pady=2)
            ttk.Label(frame, text=f"{name}:", width=10, foreground='black').pack(side='left')
            self.conn_vars[key] = tk.StringVar(value="Checking...")
            label = ttk.Label(frame, textvariable=self.conn_vars[key], foreground='black')
            label.pack(side='left')
            setattr(self, f"{key}_label", label)
        
        perf_frame = ttk.LabelFrame(self.dashboard_tab, text="Real-time Metrics", 
                                   padding=10, style='Black.TLabelframe')
        perf_frame.pack(fill='x', padx=10, pady=5)
        
        metrics_grid = ttk.Frame(perf_frame)
        metrics_grid.pack(fill='x')
        
        self.metric_vars = {}
        metrics = [
            ('Latency', 'latency', 'ms'),
            ('Packet Loss', 'packet_loss', '%'),
            ('CPU Usage', 'cpu_usage', '%'),
            ('Memory Usage', 'memory_usage', '%')
        ]
        
        for i, (name, key, unit) in enumerate(metrics):
            row = i // 2
            col = i % 2
            
            frame = ttk.Frame(metrics_grid)
            frame.grid(row=row, column=col, padx=10, pady=5, sticky='w')
            
            ttk.Label(frame, text=f"{name}:", foreground='black').pack(anchor='w')
            self.metric_vars[key] = tk.StringVar(value="--")
            value_label = ttk.Label(frame, textvariable=self.metric_vars[key], 
                                  font=('Arial', 12, 'bold'), foreground='black')
            value_label.pack(anchor='w')
            ttk.Label(frame, text=unit, font=('Arial', 8), foreground='black').pack(anchor='w')
            
            setattr(self, f"{key}_label", value_label)
    
    def setup_performance_tab(self):
        self.fig = Figure(figsize=(10, 8), dpi=100)
        self.fig.patch.set_facecolor('#f0f0f0')
        
        self.ax1 = self.fig.add_subplot(321)
        self.ax2 = self.fig.add_subplot(322)
        self.ax3 = self.fig.add_subplot(323)
        self.ax4 = self.fig.add_subplot(324)
        self.ax5 = self.fig.add_subplot(325)
        
        self.configure_plots()
        
        self.canvas = FigureCanvasTkAgg(self.fig, self.performance_tab)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def configure_plots(self):
        plots_config = [
            (self.ax1, 'Network Latency', 'Time', 'Latency (ms)', 'red'),
            (self.ax2, 'Packet Loss', 'Time', 'Loss (%)', 'orange'),
            (self.ax3, 'CPU Usage', 'Time', 'Usage (%)', 'green'),
            (self.ax4, 'Memory Usage', 'Time', 'Usage (%)', 'purple'),
            (self.ax5, 'Health Score', 'Time', 'Score (0-100)', 'cyan')
        ]
        
        for ax, title, xlabel, ylabel, color in plots_config:
            ax.set_facecolor('#ffffff')
            ax.set_title(title, color='black', pad=10)
            ax.set_xlabel(xlabel, color='black')
            ax.set_ylabel(ylabel, color='black')
            ax.tick_params(colors='black')
            ax.grid(True, alpha=0.3)
    
    def setup_alerts_tab(self):
        alerts_frame = ttk.LabelFrame(self.alerts_tab, text="Recent Alerts", 
                                     padding=10, style='Black.TLabelframe')
        alerts_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        style = ttk.Style()
        style.configure("Treeview", background="white", foreground="black", fieldbackground="white")
        style.configure("Treeview.Heading", background="#e0e0e0", foreground="black")
        
        columns = ('Time', 'Severity', 'Message')
        self.alerts_tree = ttk.Treeview(alerts_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.alerts_tree.heading(col, text=col)
            self.alerts_tree.column(col, width=150)
        
        self.alerts_tree.pack(fill='both', expand=True)
        
        controls_frame = ttk.Frame(alerts_frame)
        controls_frame.pack(fill='x', pady=5)
        
        ttk.Button(controls_frame, text="Clear Alerts", 
                  command=self.clear_alerts).pack(side='left', padx=5)
        ttk.Button(controls_frame, text="Refresh", 
                  command=self.refresh_alerts).pack(side='left', padx=5)
    
    def setup_reports_tab(self):
        reports_frame = ttk.LabelFrame(self.reports_tab, text="Reports & Export", 
                                      padding=10, style='Black.TLabelframe')
        reports_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        controls_frame = ttk.Frame(reports_frame)
        controls_frame.pack(fill='x', pady=10)
        
        self.generate_report_btn = ttk.Button(controls_frame, text="Generate Health Report",
                  command=self.generate_health_report)
        self.generate_report_btn.pack(side='left', padx=5)
        
        ttk.Button(controls_frame, text="Export Performance Data",
                  command=self.export_performance_data).pack(side='left', padx=5)
        ttk.Button(controls_frame, text="Save Charts as Image",
                  command=self.save_charts_image).pack(side='left', padx=5)
        
        report_text_frame = ttk.Frame(reports_frame)
        report_text_frame.pack(fill='both', expand=True)
        
        self.report_text = tk.Text(report_text_frame, wrap='word', height=20, 
                                  bg='white', fg='black')
        scrollbar = ttk.Scrollbar(report_text_frame, orient='vertical', 
                                 command=self.report_text.yview)
        self.report_text.configure(yscrollcommand=scrollbar.set)
        
        self.report_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def start_updates(self):
        self.updating = True
        self.update_gui()
    
    def stop_updates(self):
        self.updating = False
        if hasattr(self.monitor, 'stop'):
            self.monitor.stop()
    
    def on_closing(self):
        self.stop_updates()
        self.root.destroy()
    
    def update_gui(self):
        if not self.updating:
            return
            
        try:
            current_state = self.monitor.get_current_state()
            self.update_dashboard(current_state)
            
            if hasattr(self, 'chart_update_counter'):
                self.chart_update_counter += 1
            else:
                self.chart_update_counter = 0
            
            if self.chart_update_counter % 3 == 0:
                self.update_charts(current_state)
                self.update_alerts(current_state)
            
        except Exception as e:
            print(f"GUI update error: {e}")
        
        self.root.after(2000, self.update_gui)
    
    def update_dashboard(self, data):
        try:
            health_score = data.get('health_score', 0)
            self.health_score_var.set(f"{health_score}/100")
            self.health_progress['value'] = health_score
            
            if health_score >= 80:
                status = "EXCELLENT"
                color = "green"
            elif health_score >= 60:
                status = "GOOD"
                color = "orange"
            elif health_score >= 40:
                status = "FAIR"
                color = "yellow"
            else:
                status = "POOR"
                color = "red"
            
            self.health_status_var.set(status)
            
            status_info = data.get('status', {})
            for key, var in self.conn_vars.items():
                value = status_info.get(key, False)
                status_text = "Connected" if value else "Disconnected"
                color = "green" if value else "red"
                var.set(status_text)
                
                label = getattr(self, f"{key}_label", None)
                if label:
                    label.configure(foreground=color)
            
            metrics = data.get('metrics', {})
            
            metric_values = {
                'latency': metrics.get('latency', [0])[-1] if metrics.get('latency') else 0,
                'packet_loss': metrics.get('packet_loss', [0])[-1] if metrics.get('packet_loss') else 0,
                'cpu_usage': metrics.get('cpu_usage', [0])[-1] if metrics.get('cpu_usage') else 0,
                'memory_usage': metrics.get('memory_usage', [0])[-1] if metrics.get('memory_usage') else 0
            }
            
            for key, var in self.metric_vars.items():
                value = metric_values.get(key, 0)
                var.set(f"{value:.1f}")
                
                label = getattr(self, f"{key}_label", None)
                if label:
                    if key == 'latency':
                        color = "green" if value < 50 else "orange" if value < 100 else "red"
                    elif key == 'packet_loss':
                        color = "green" if value < 1 else "orange" if value < 5 else "red"
                    elif key in ['cpu_usage', 'memory_usage']:
                        color = "green" if value < 70 else "orange" if value < 85 else "red"
                    else:
                        color = "black"
                    
                    label.configure(foreground=color)
                    
        except Exception as e:
            print(f"Dashboard update error: {e}")
    
    def update_charts(self, data):
        current_time = datetime.now()
        
        metrics = data.get('metrics', {})
        if metrics.get('latency'):
            self.data_history['latency'].append(metrics['latency'][-1])
            self.data_history['packet_loss'].append(metrics['packet_loss'][-1] if metrics.get('packet_loss') else 0)
            self.data_history['cpu_usage'].append(metrics['cpu_usage'][-1] if metrics.get('cpu_usage') else 0)
            self.data_history['memory_usage'].append(metrics['memory_usage'][-1] if metrics.get('memory_usage') else 0)
            self.data_history['health_score'].append(data.get('health_score', 0))
            
            if len(self.data_history['timestamps']) == 0:
                self.data_history['timestamps'].append(current_time)
            else:
                last_time = self.data_history['timestamps'][-1]
                new_time = last_time + timedelta(seconds=5)
                self.data_history['timestamps'].append(new_time)
        
        max_points = 50
        for key in self.data_history:
            if len(self.data_history[key]) > max_points:
                self.data_history[key] = self.data_history[key][-max_points:]
        
        if len(self.data_history['timestamps']) < 2:
            return
        
        time_labels = [t.strftime('%H:%M:%S') for t in self.data_history['timestamps']]
        
        self.ax1.clear()
        self.ax1.plot(time_labels, self.data_history['latency'], 'red', linewidth=2)
        self.configure_plot_appearance(self.ax1, 'Network Latency', 'Time', 'Latency (ms)')
        
        self.ax2.clear()
        self.ax2.plot(time_labels, self.data_history['packet_loss'], 'orange', linewidth=2)
        self.configure_plot_appearance(self.ax2, 'Packet Loss', 'Time', 'Loss (%)')
        
        self.ax3.clear()
        self.ax3.plot(time_labels, self.data_history['cpu_usage'], 'green', linewidth=2)
        self.configure_plot_appearance(self.ax3, 'CPU Usage', 'Time', 'Usage (%)')
        
        self.ax4.clear()
        self.ax4.plot(time_labels, self.data_history['memory_usage'], 'purple', linewidth=2)
        self.configure_plot_appearance(self.ax4, 'Memory Usage', 'Time', 'Usage (%)')
        
        self.ax5.clear()
        self.ax5.plot(time_labels, self.data_history['health_score'], 'cyan', linewidth=2)
        self.configure_plot_appearance(self.ax5, 'Health Score', 'Time', 'Score (0-100)')
        
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4, self.ax5]:
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        self.canvas.draw()
    
    def configure_plot_appearance(self, ax, title, xlabel, ylabel):
        ax.set_facecolor('#ffffff')
        ax.set_title(title, color='black', pad=10)
        ax.set_xlabel(xlabel, color='black')
        ax.set_ylabel(ylabel, color='black')
        ax.tick_params(colors='black')
        ax.grid(True, alpha=0.3)
    
    def update_alerts(self, data):
        for item in self.alerts_tree.get_children():
            self.alerts_tree.delete(item)
        
        alerts = data.get('alert_history', [])
        for alert in alerts[-10:]:
            if isinstance(alert, dict) and 'timestamp' in alert and 'message' in alert:
                try:
                    time_str = alert['timestamp'].strftime('%H:%M:%S') if hasattr(alert['timestamp'], 'strftime') else str(alert['timestamp'])
                    severity = "CRITICAL" if "CRITICAL" in alert['message'] else "WARNING"
                    self.alerts_tree.insert('', 'end', values=(time_str, severity, alert['message']))
                except Exception as e:
                    print(f"Error adding alert to tree: {e}")
    
    def clear_alerts(self):
        if hasattr(self.monitor, 'alert_history'):
            self.monitor.alert_history.clear()
        if hasattr(self.monitor, 'monitoring_stats'):
            self.monitor.monitoring_stats['alerts_triggered'] = 0
        self.update_alerts({'alert_history': []})
        messagebox.showinfo("Alerts Cleared", "All alerts have been cleared.")
    
    def refresh_alerts(self):
        try:
            current_state = self.monitor.get_current_state()
            self.update_alerts(current_state)
            messagebox.showinfo("Refreshed", "Alerts list has been refreshed.")
        except Exception as e:
            messagebox.showerror("Refresh Error", f"Failed to refresh alerts: {e}")
    
    def generate_health_report(self):
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, "Generating health report... Please wait.")
        
        self.generate_report_btn.configure(state='disabled')
        
        report_thread = threading.Thread(target=self.generate_report_thread, daemon=True)
        report_thread.start()
    
    def generate_report_thread(self):
        try:
            health_data = self.monitor.comprehensive_health_check()
            
            health_score = health_data.get('health_score', 0)
            check_duration = health_data.get('check_duration', 0)
            
            connectivity = health_data.get('connectivity', {})
            internet = connectivity.get('internet', False)
            gateway = connectivity.get('gateway', False)
            dns = connectivity.get('dns', False)
            
            performance_data = health_data.get('performance', {})
            if not performance_data:
                performance_data = health_data.get('performance_metrics', {})
            
            latency_data = performance_data.get('latency', {})
            if isinstance(latency_data, dict):
                current_latency = latency_data.get('current', latency_data.get('average', 0))
                avg_latency = latency_data.get('average', current_latency)
                packet_loss = latency_data.get('packet_loss', 0)
            else:
                current_latency = avg_latency = 0
                packet_loss = 0
            
            bandwidth_data = performance_data.get('bandwidth', {})
            download_speed = bandwidth_data.get('download', bandwidth_data.get('current_download', 0))
            upload_speed = bandwidth_data.get('upload', bandwidth_data.get('current_upload', 0))
            
            system_data = health_data.get('system', {})
            cpu_usage = system_data.get('cpu', 0)
            memory_usage = system_data.get('memory', 0)
            
            monitoring_stats = health_data.get('monitoring_stats', {})
            checks_performed = monitoring_stats.get('checks_performed', 0)
            alerts_triggered = monitoring_stats.get('alerts_triggered', 0)
            
            recommendations = health_data.get('recommendations', [])
            if not recommendations:
                recommendations = ["No specific recommendations available."]
            
            report_text = f"""
NETWORK HEALTH REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*50}

OVERALL HEALTH SCORE: {health_score}/100
Check Duration: {check_duration:.1f} seconds

CONNECTIVITY STATUS:
  Internet: {'Connected [OK]' if internet else 'Disconnected [FAIL]'}
  Gateway: {'Reachable [OK]' if gateway else 'Unreachable [FAIL]'}
  DNS: {'Working [OK]' if dns else 'Failing [FAIL]'}

PERFORMANCE METRICS:
  Current Latency: {current_latency:.1f} ms
  Average Latency: {avg_latency:.1f} ms
  Packet Loss: {packet_loss:.1f}%
  Download Speed: {download_speed:.1f} Mbps
  Upload Speed: {upload_speed:.1f} Mbps

SYSTEM INFORMATION:
  CPU Usage: {cpu_usage:.1f}%
  Memory Usage: {memory_usage:.1f}%

MONITORING STATISTICS:
  Checks Performed: {checks_performed}
  Alerts Triggered: {alerts_triggered}

RESULT:
"""
            for recommendation in recommendations:
                report_text += f"  - {recommendation}\n"
            
            self.root.after(0, lambda: self.display_report(report_text, health_data))
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Report generation error details:\n{error_details}")
            
            self.root.after(0, lambda: self.show_report_error(str(e)))
    
    def display_report(self, report_text, health_data):
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report_text)
        
        self.generate_report_btn.configure(state='normal')
        
        messagebox.showinfo("Report Generated", 
                          f"Health report has been generated successfully!\n\nHealth Score: {health_data.get('health_score', 0)}/100")
    
    def show_report_error(self, error_msg):
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, f"Error generating report:\n{error_msg}\n\nPlease try again.")
        
        self.generate_report_btn.configure(state='normal')
        
        messagebox.showerror("Report Error", f"Failed to generate report: {error_msg}")
    
    def export_performance_data(self):
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            json_exported = self.export_as_json(timestamp)
            
            txt_exported = self.export_as_text(timestamp)
            
            if json_exported and txt_exported:
                messagebox.showinfo("Export Successful", 
                                  f"Data exported successfully")
            elif json_exported:
                messagebox.showinfo("Export Partially Successful", 
                                   f"TXT export failed.")
            elif txt_exported:
                messagebox.showinfo("Export Partially Successful", 
                                    f"JSON export failed.")
            else:
                messagebox.showerror("Export Failed", 
                                   "Both JSON and TXT export failed.")
            
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not export data: {str(e)}")

    def export_as_json(self, timestamp):
        try:
            health_data = self.monitor.comprehensive_health_check()
            
            data_to_export = {
                "export_timestamp": datetime.now().isoformat(),
                "health_data": health_data,
                "historical_metrics": self.data_history,
                "current_state": self.monitor.get_current_state()
            }
            
            import json
            filename = f"network_report_{timestamp}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data_to_export, f, indent=4, default=str)
            return True
            
        except Exception as e:
            print(f"JSON export error: {e}")
            return False

    def export_as_text(self, timestamp):
        try:
            report_text = self.report_text.get(1.0, tk.END)
            
            filename = f"network_report_{timestamp}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report_text)
            
            return True
                
        except Exception as e:
            print(f"Text export error: {e}")
            return False
    
    def save_charts_image(self):
        try:
            filename = f"network_charts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self.fig.savefig(filename, dpi=150, facecolor='white', edgecolor='black')
            messagebox.showinfo("Save Successful", f"Charts saved as {filename}")
        except Exception as e:
            messagebox.showerror("Save Failed", f"Could not save charts: {e}")


if __name__ == "__main__":
    class MockMonitor:
        def __init__(self):
            self.running = False
            self.alert_history = []
            self.monitoring_stats = {'checks_performed': 0, 'alerts_triggered': 0}
        
        def start(self):
            self.running = True
            
        def stop(self):
            self.running = False
            
        def get_current_state(self):
            import random
            return {
                'health_score': random.randint(50, 100),
                'status': {
                    'internet_connected': random.choice([True, True, True, False]),
                    'gateway_reachable': random.choice([True, True, True, False]),
                    'dns_working': random.choice([True, True, True, False]),
                },
                'metrics': {
                    'latency': [random.uniform(10, 200)],
                    'packet_loss': [random.uniform(0, 5)],
                    'cpu_usage': [random.uniform(10, 90)],
                    'memory_usage': [random.uniform(20, 80)]
                },
                'alert_history': self.alert_history
            }
        
        def comprehensive_health_check(self):
            import random
            return {
                'health_score': random.randint(60, 95),
                'check_duration': 2.5,
                'connectivity': {
                    'internet': True,
                    'gateway': True,
                    'dns': True
                },
                'performance': {
                    'latency': {'current': random.uniform(20, 80), 'average': random.uniform(20, 60), 'packet_loss': random.uniform(0, 2)},
                    'bandwidth': {'download': random.uniform(50, 100), 'upload': random.uniform(10, 50)}
                },
                'system': {
                    'cpu': random.uniform(30, 80),
                    'memory': random.uniform(40, 75)
                },
                'monitoring_stats': {
                    'checks_performed': 150,
                    'alerts_triggered': random.randint(0, 5)
                },
                'recommendations': [
                    "Network performance is good.",
                    "Consider upgrading to fiber for better upload speeds.",
                    "Monitor memory usage during peak hours."
                ]
            }
    
    root = tk.Tk()
    monitor = MockMonitor()
    app = NetworkHealthGUI(root, monitor)
    root.mainloop()