#!/usr/bin/env python3

import threading
import time
import psutil
import ping3
import socket
import requests
from datetime import datetime
from collections import deque
import warnings

warnings.filterwarnings("ignore")

class NetworkMonitor:
    def __init__(self):
        self.running = False
        self.thread = None
        self.start_time = datetime.now()
        
        self.metrics = {
            'latency': deque(maxlen=20),
            'packet_loss': deque(maxlen=20),
            'cpu_usage': deque(maxlen=20),
            'memory_usage': deque(maxlen=20),
            'download_speed': deque(maxlen=5),
            'upload_speed': deque(maxlen=5),
        }
        
        self.current_status = {
            'internet_connected': False,
            'gateway_reachable': False,
            'dns_working': False,
            'services_status': {},
            'last_update': None,
            'current_bandwidth': {'download': 0, 'upload': 0},
            'system_uptime': 0,
            'initialized': True
        }
        
        self.alert_thresholds = {
            'high_latency': 150,
            'critical_latency': 300,
            'high_packet_loss': 10,
            'critical_packet_loss': 30,
            'high_cpu': 90,
            'critical_cpu': 95,
            'high_memory': 90,
            'critical_memory': 95
        }
        
        self.alert_history = []
        self.monitoring_stats = {
            'checks_performed': 0,
            'alerts_triggered': 0,
            'uptime': 0
        }
        
        self._initialize_with_defaults()
    
    def _initialize_with_defaults(self):
        self.metrics['latency'].append(0)
        self.metrics['packet_loss'].append(0)
        self.metrics['cpu_usage'].append(psutil.cpu_percent(interval=0.1))
        self.metrics['memory_usage'].append(psutil.virtual_memory().percent)
        self.metrics['download_speed'].append(0)
        self.metrics['upload_speed'].append(0)
    
    def start(self):
        if self.running:
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.thread.start()
        return True
    
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
    
    def _monitoring_loop(self):
        iteration = 0
        
        while self.running:
            try:
                now = datetime.now()
                self.current_status['last_update'] = now
                self.current_status['system_uptime'] = (now - self.start_time).total_seconds()
                self.monitoring_stats['uptime'] = self.current_status['system_uptime']
                
                self._check_system_metrics()
                
                if iteration % 3 == 0:
                    self._check_connectivity_fast()
                
                if iteration % 30 == 0:
                    threading.Thread(target=self._check_bandwidth_lightweight, daemon=True).start()
                
                if iteration % 15 == 0:
                    threading.Thread(target=self._check_services_lightweight, daemon=True).start()
                
                if iteration % 10 == 0:
                    self._check_alerts()
                
                self.monitoring_stats['checks_performed'] += 1
                iteration += 1
                
                time.sleep(1)
                
            except Exception as e:
                print(f"Monitor error: {e}")
                time.sleep(2)
    
    def _check_system_metrics(self):
        try:
            cpu = psutil.cpu_percent(interval=0.1)
            self.metrics['cpu_usage'].append(cpu)
            
            memory = psutil.virtual_memory()
            self.metrics['memory_usage'].append(memory.percent)
        except:
            pass
    
    def _check_connectivity_fast(self):
        try:
            def check_internet():
                try:
                    socket.setdefaulttimeout(2)
                    socket.create_connection(("8.8.8.8", 53), timeout=2)
                    return True
                except:
                    return False
            
            internet = check_internet()
            self.current_status['internet_connected'] = internet
            
            def check_dns():
                try:
                    socket.gethostbyname("google.com")
                    return True
                except:
                    return False
            
            self.current_status['dns_working'] = check_dns() if internet else False
            
            def check_gateway():
                try:
                    for ip in ['192.168.1.1', '192.168.0.1', '10.0.0.1']:
                        try:
                            socket.create_connection((ip, 80), timeout=1)
                            return True
                        except:
                            continue
                    return False
                except:
                    return False
            
            self.current_status['gateway_reachable'] = check_gateway()
            
            if internet:
                try:
                    latency = ping3.ping("8.8.8.8", timeout=1, unit='ms')
                    if latency and latency < 1000:
                        self.metrics['latency'].append(latency)
                        self.metrics['packet_loss'].append(0)
                    else:
                        self.metrics['latency'].append(500)
                        self.metrics['packet_loss'].append(100)
                except:
                    self.metrics['latency'].append(500)
                    self.metrics['packet_loss'].append(100)
            else:
                self.metrics['latency'].append(1000)
                self.metrics['packet_loss'].append(100)
                
        except Exception as e:
            print(f"Connectivity check error: {e}")
            self.current_status['internet_connected'] = False
            self.current_status['dns_working'] = False
            self.current_status['gateway_reachable'] = False
            self.metrics['latency'].append(1000)
            self.metrics['packet_loss'].append(100)
    
    def _check_bandwidth_lightweight(self):
        try:
            import urllib.request
            import ssl
            
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            test_urls = [
                "http://speedtest.ftp.otenet.gr/files/test1Mb.db",
                "http://ipv4.download.thinkbroadband.com/1MB.zip"
            ]
            
            download_speed = 0
            
            for url in test_urls:
                try:
                    start_time = time.time()
                    
                    with urllib.request.urlopen(url, timeout=5, context=ssl_context) as response:
                        data = response.read()
                    
                    end_time = time.time()
                    
                    file_size = len(data)
                    duration = end_time - start_time
                    
                    if duration > 0:
                        speed_bps = file_size / duration
                        speed_mbps = (speed_bps * 8) / 1_000_000
                        download_speed = max(download_speed, speed_mbps)
                    
                    if download_speed > 0:
                        break
                        
                except:
                    continue
            
            if download_speed > 0:
                self.metrics['download_speed'].append(download_speed)
                self.metrics['upload_speed'].append(download_speed * 0.2)
                self.current_status['current_bandwidth'] = {
                    'download': download_speed,
                    'upload': download_speed * 0.2
                }
            
        except Exception as e:
            pass
    
    def _check_services_lightweight(self):
        services = {
            'Google HTTP': lambda: self._check_service("http://www.google.com"),
            'Cloudflare DNS': lambda: self._check_port("1.1.1.1", 53),
        }
        
        for name, check_func in services.items():
            try:
                self.current_status['services_status'][name] = check_func()
            except:
                self.current_status['services_status'][name] = False
    
    def _check_service(self, url):
        try:
            response = requests.get(url, timeout=3, verify=False)
            return response.status_code == 200
        except:
            return False
    
    def _check_port(self, host, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def _check_alerts(self):
        alerts = []
        
        if self.metrics['latency']:
            latency = self.metrics['latency'][-1]
            if latency > self.alert_thresholds['critical_latency']:
                alerts.append(f"CRITICAL: High latency {latency:.0f}ms")
        
        if self.metrics['packet_loss']:
            loss = self.metrics['packet_loss'][-1]
            if loss > self.alert_thresholds['critical_packet_loss']:
                alerts.append(f"CRITICAL: High packet loss {loss:.1f}%")
        
        if not self.current_status['internet_connected']:
            alerts.append("CRITICAL: Internet disconnected")
        
        for alert in alerts:
            self._add_alert(alert)
    
    def _add_alert(self, message):
        self.alert_history.append({
            'timestamp': datetime.now(),
            'message': message,
            'type': 'SYSTEM'
        })
        self.monitoring_stats['alerts_triggered'] += 1
        
        if len(self.alert_history) > 10:
            self.alert_history.pop(0)
    
    def instant_health_check(self):
        start_time = time.time()
        
        self._check_system_metrics()
        self._check_connectivity_fast()
        
        health_score = self._calculate_health_score()
        
        result = {
            'health_score': health_score,
            'connectivity': {
                'internet': self.current_status['internet_connected'],
                'gateway': self.current_status['gateway_reachable'],
                'dns': self.current_status['dns_working']
            },
            'performance': {
                'latency': {
                    'average': self.metrics['latency'][-1] if self.metrics['latency'] else 0,
                    'current': self.metrics['latency'][-1] if self.metrics['latency'] else 0,
                    'packet_loss': self.metrics['packet_loss'][-1] if self.metrics['packet_loss'] else 0
                },
                'bandwidth': self.current_status['current_bandwidth'].copy()
            },
            'system': {
                'cpu': self.metrics['cpu_usage'][-1] if self.metrics['cpu_usage'] else 0,
                'memory': self.metrics['memory_usage'][-1] if self.metrics['memory_usage'] else 0,
                'cpu_count': psutil.cpu_count(),
                'memory_gb': psutil.virtual_memory().total / 1024**3
            },
            'timestamp': datetime.now(),
            'check_duration': time.time() - start_time,
            'recommendations': self._generate_recommendations(health_score)
        }
        
        return result
    
    def _calculate_health_score(self):
        score = 100
        
        if not self.current_status['internet_connected']:
            score -= 40
        if not self.current_status['gateway_reachable']:
            score -= 15
        if not self.current_status['dns_working']:
            score -= 5
        
        if self.metrics['latency']:
            latency = self.metrics['latency'][-1]
            if latency > 500:
                score -= 30
            elif latency > 300:
                score -= 20
            elif latency > 150:
                score -= 10
            elif latency > 100:
                score -= 5
        
        if self.metrics['packet_loss']:
            loss = self.metrics['packet_loss'][-1]
            if loss > 50:
                score -= 10
            elif loss > 20:
                score -= 5
        
        return max(0, min(100, int(score)))
    
    def _generate_recommendations(self, health_score):
        recommendations = []
        
        if health_score >= 80:
            recommendations.append("✅ Your network is in excellent condition!")
        elif health_score >= 60:
            recommendations.append("⚠️  Network performance is acceptable")
        elif health_score >= 40:
            recommendations.append("🔄 Consider restarting your router")
        else:
            recommendations.append("🚨 Check internet connection and cables")
        
        if not self.current_status['internet_connected']:
            recommendations.append("🔌 Check modem and network cables")
        
        if self.metrics['latency'] and self.metrics['latency'][-1] > 200:
            recommendations.append("📡 Try switching DNS servers (1.1.1.1)")
        
        return recommendations
    
    def comprehensive_health_check(self):
        return self.instant_health_check()
    
    def get_performance_snapshot(self):
        return {
            'timestamp': datetime.now(),
            'connectivity': {
                'internet': self.current_status['internet_connected'],
                'gateway': self.current_status['gateway_reachable'],
                'dns': self.current_status['dns_working']
            },
            'performance': {
                'current_latency': self.metrics['latency'][-1] if self.metrics['latency'] else 0,
                'current_packet_loss': self.metrics['packet_loss'][-1] if self.metrics['packet_loss'] else 0,
                'current_cpu': self.metrics['cpu_usage'][-1] if self.metrics['cpu_usage'] else 0,
                'current_memory': self.metrics['memory_usage'][-1] if self.metrics['memory_usage'] else 0,
                'current_download': self.current_status['current_bandwidth']['download'],
                'current_upload': self.current_status['current_bandwidth']['upload']
            },
            'services': self.current_status['services_status'].copy(),
            'health_score': self._calculate_health_score()
        }
    
    def get_current_state(self):
        return {
            'status': self.current_status.copy(),
            'metrics': {
                'latency': list(self.metrics['latency'])[-5:],
                'packet_loss': list(self.metrics['packet_loss'])[-5:],
                'cpu_usage': list(self.metrics['cpu_usage'])[-5:],
                'memory_usage': list(self.metrics['memory_usage'])[-5:],
                'download_speed': list(self.metrics['download_speed'])[-5:],
                'upload_speed': list(self.metrics['upload_speed'])[-5:]
            },
            'health_score': self._calculate_health_score(),
            'monitoring_stats': self.monitoring_stats.copy(),
            'alert_history': self.alert_history[-5:],
            'initialized': self.current_status['initialized']
        }