

import os
import time
from datetime import datetime
import sys

class LiveDashboard:
    def __init__(self):
        self.display_width = 70
        self.update_count = 0
        
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_real_time(self, monitor):
        self.update_count = 0
        print("Starting real-time monitoring...")
        print("Continous Updates")
        print("Press Ctrl+C to stop\n")
        time.sleep(1)
        
        try:
            while monitor.running:
                self.clear_screen()
                self._print_dashboard_header()
                
                try:
                    current_state = monitor.get_current_state()
                    self._print_health_score(current_state)
                    self._print_connectivity_panel(current_state)
                    self._print_performance_panel(current_state)
                    self._print_alerts_panel(current_state)
                    self._print_monitoring_stats(current_state)
                except Exception as e:
                    print(f"\n Error getting data: {e}")
                    print(" Retrying...")
                
                self._print_dashboard_footer()
                self.update_count += 1
                time.sleep(2)
                
        except KeyboardInterrupt:
            print("\n Dashboard stopped")
        except Exception as e:
            print(f"\n Dashboard error: {e}")
    
    def _print_dashboard_header(self):
     
        print("━" * self.display_width)
        print("NETWORK HEALTH MONITOR - LIVE DASHBOARD".center(self.display_width))
        print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Update #{self.update_count}".center(self.display_width))
        print("━" * self.display_width)
    
    def _print_health_score(self, data):
        health_score = data.get('health_score', 0)
        initialized = data.get('initialized', True)
        
        if not initialized:
            print("\n⏳ Initializing... Please wait")
            print("─" * self.display_width)
            return
        
        if health_score >= 80:
            health_icon = "💚"
            health_status = "EXCELLENT"
            health_bar = "█" * 20
        elif health_score >= 60:
            health_icon = "💛"
            health_status = "GOOD"
            health_bar = "█" * 15 + "░" * 5
        elif health_score >= 40:
            health_icon = "🧡"
            health_status = "FAIR"
            health_bar = "█" * 10 + "░" * 10
        else:
            health_icon = "❤️"
            health_status = "POOR"
            health_bar = "█" * 5 + "░" * 15
        
        print(f"\n{health_icon} HEALTH SCORE: {health_score}/100")
        print(f"[{health_bar}] {health_status}")
        print()
    
    def _print_connectivity_panel(self, data):
        status = data.get('status', {})
        
        print("🔗 CONNECTIVITY")
        
        internet = status.get('internet_connected', False)
        gateway = status.get('gateway_reachable', False)
        dns = status.get('dns_working', False)
        
        internet_icon = "✅" if internet else "❌"
        gateway_icon = "✅" if gateway else "❌"
        dns_icon = "✅" if dns else "❌"
        
        print(f"{internet_icon} Internet")
        print(f"{gateway_icon} Gateway")
        print(f"{dns_icon} DNS")
        print()
    
    def _print_performance_panel(self, data):
        metrics = data.get('metrics', {})
        status = data.get('status', {})

        print("⚡ PERFORMANCE")

        label_width = 14
        value_width = 6

        if metrics.get('latency'):
            latency = metrics['latency'][-1]
            icon = "🟢" if latency < 50 else "🟡" if latency < 100 else "🔴"
            print(f"{icon} {'Latency':<{label_width}}: {latency:>{value_width}.0f} ms")

        if metrics.get('packet_loss'):
            loss = metrics['packet_loss'][-1]
            icon = "🟢" if loss < 5 else "🟡" if loss < 20 else "🔴"
            print(f"{icon} {'Packet Loss':<{label_width}}: {loss:>{value_width}.1f} %")

        if metrics.get('cpu_usage'):
            cpu = metrics['cpu_usage'][-1]
            icon = "🟢" if cpu < 70 else "🟡" if cpu < 85 else "🔴"
            print(f"{icon} {'CPU':<{label_width}}: {cpu:>{value_width}.0f} %")

        if metrics.get('memory_usage'):
            mem = metrics['memory_usage'][-1]
            icon = "🟢" if mem < 70 else "🟡" if mem < 85 else "🔴"
            print(f"{icon} {'Memory':<{label_width}}: {mem:>{value_width}.0f} %")

        print()
    
    def _print_alerts_panel(self, data):
        alerts = data.get('alert_history', [])
        
        print("🚨 ALERTS")
        if not alerts:
            print("✅ No recent alerts")
        else:
            for i, alert in enumerate(alerts[-3:]):
                time_str = alert['timestamp'].strftime('%H:%M:%S')
                message = alert['message'][:40] + "..." if len(alert['message']) > 40 else alert['message']
                print(f"[{time_str}] {message}")
        
        print()
    
    def _print_monitoring_stats(self, data):
        stats = data.get('monitoring_stats', {})
        
        print("STATISTICS")
        print(f"🕐 Uptime: {self._format_duration(stats.get('uptime', 0))}")
        print(f"🔄 Checks: {stats.get('checks_performed', 0)}")
        print(f"⚠️  Alerts: {stats.get('alerts_triggered', 0)}")
        print("─" * self.display_width)
    
    def _print_dashboard_footer(self):
        print("━" * self.display_width)
        print("CTRL+C to stop | Continous Updates".center(self.display_width))
        print("━" * self.display_width)
    
    def _format_duration(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def display_health_report(self, health_data):
        self.clear_screen()
        
        print("⚡ INSTANT NETWORK CHECK")
        print("═" * 50)
        
        print(f" Health Score: {health_data.get('health_score', 0)}/100")
        print(f" Time: {health_data.get('timestamp', datetime.now()).strftime('%H:%M:%S')}")
        
        if 'check_duration' in health_data:
            print(f" Duration: {health_data['check_duration']:.1f} seconds")
        
        print("\n🔗 CONNECTIVITY:")
        conn = health_data.get('connectivity', {})
        print(f"Internet: {'✅ Connected' if conn.get('internet') else '❌ Disconnected'}")
        print(f"Gateway: {'✅ Reachable' if conn.get('gateway') else '❌ Unreachable'}")
        print(f"DNS: {'✅ Working' if conn.get('dns') else '❌ Failing'}")
        
        print("\n📈 PERFORMANCE:")
        perf = health_data.get('performance', {})
        latency = perf.get('latency', {})
        bandwidth = perf.get('bandwidth', {})
        
        print(f"Latency: {latency.get('average', 0):.0f} ms")
        print(f"Packet Loss: {latency.get('packet_loss', 0):.1f}%")
        print(f"Download: {bandwidth.get('download', 0):.1f} Mbps")
        print(f"Upload: {bandwidth.get('upload', 0):.1f} Mbps")
        
        print("\n🖥️  SYSTEM:")
        system = health_data.get('system', {})
        print(f"  CPU: {system.get('cpu', 0):.0f}%")
        print(f"  Memory: {system.get('memory', 0):.0f}%")
        
        print("\n💡 RESULT:")
        recommendations = health_data.get('recommendations', [])
        if recommendations:
            for rec in recommendations[:3]:
                print(f"  • {rec}")
        else:
            print("  • No recommendations available")
    
    def display_performance_snapshot(self, snapshot):
        self.clear_screen()
        print("📸 PERFORMANCE SNAPSHOT")
        print("═" * 50)
        
        print(f"Time: {snapshot.get('timestamp', datetime.now()).strftime('%H:%M:%S')}")
        
        print("\n🔗 CONNECTIVITY:")
        conn = snapshot.get('connectivity', {})
        print(f"Internet: {'✅' if conn.get('internet') else '❌'}")
        print(f"Gateway: {'✅' if conn.get('gateway') else '❌'}")
        print(f"DNS: {'✅' if conn.get('dns') else '❌'}")
        
        print("\n⚡ PERFORMANCE:")
        perf = snapshot.get('performance', {})
        print(f"Latency: {perf.get('current_latency', 0):.0f} ms")
        print(f"CPU: {perf.get('current_cpu', 0):.0f}%")
        print(f"Download: {perf.get('current_download', 0):.1f} Mbps")
        print(f"Upload: {perf.get('current_upload', 0):.1f} Mbps")
        
        print(f"\n🏆 Health Score: {snapshot.get('health_score', 0)}/100")