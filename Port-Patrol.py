import socket
import threading
from queue import Queue
from datetime import datetime
from colorama import Fore, Style, init

# ---------------------------------------------------------
# Tool Name: Port-Patrol v3.0 (CVE HUNTER) ☢️
# Author: Cyber Man
# Description: Port Scan + Banner Grab + VULNERABILITY MATCHING
# ---------------------------------------------------------

init(autoreset=True)

# 1. قاعدة بيانات الثغرات (مخ الأداة)
# بنربط اسم الإصدار باسم الثغرة بتاعته
VULN_DB = {
    "vsFTPd 2.3.4": "Backdoor Command Execution (Danger!) 💀",
    "ProFTPD 1.3.3c": "Backdoor Exploit",
    "OpenSSH 4.7": "Debian Predictable PRNG",
    "OpenSSH 6.6.1": "User Enumeration / Bypass Potential ⚠️", # اللي احنا لقيناها
    "Microsoft-IIS/6.0": "Buffer Overflow / Remote Code Exec",
    "Apache/2.2.8": "Mod_SSL Exploit",
    "Telnet": "Clear Text Protocol (Sniffing Risk) ⚠️"
}

COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 443: "HTTPS", 445: "SMB",
    3306: "MySQL", 3389: "RDP"
}

print_lock = threading.Lock()
target = ""
vuln_report = [] # قائمة لحفظ الثغرات المكتشفة

def banner_display():
    print(Fore.RED + Style.BRIGHT + r"""
    ___________________________________________________
    |  __     __     _        _   _             _     |
    |  \ \   / /   _| |_ __  | | | |_   _ _ __ | |_   |
    |   \ \ / / | | | | '_ \ | |_| | | | | '_ \| __|  |
    |    \ V /| |_| | | | | ||  _  | |_| | | | | |_   |
    |     \_/  \__,_|_|_| |_||_| |_|\__,_|_| |_|\__|  |
    |                                                 |
    |     v3.0 (CVE HUNTER - VULNERABILITY SCAN) ☢️   |
    |___________________________________________________|
    """ + Style.RESET_ALL)

def check_vulnerability(banner):
    # الدالة دي بتقارن البانر بقاعدة البيانات
    for vuln_app in VULN_DB:
        if vuln_app.lower() in banner.lower():
            return VULN_DB[vuln_app]
    return None

def grab_banner(s, port):
    try:
        if port in [80, 8080]:
            s.send(b'HEAD / HTTP/1.0\r\n\r\n')
        banner = s.recv(1024).decode().strip()
        return banner
    except:
        return ""

def portscan(port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.5)
        result = s.connect_ex((target, port))
        
        if result == 0:
            banner = grab_banner(s, port)
            
            # تنظيف البانر
            if not banner:
                display_banner = "Unknown Service"
            else:
                display_banner = banner.split('\n')[0][:60]

            # فحص الثغرات (الطفرة هنا)
            vuln_found = check_vulnerability(display_banner)

            with print_lock:
                if vuln_found:
                    # لو لقينا ثغرة، نطبعها بالأحمر ونعمل فرح
                    print(Fore.WHITE + f"[+] Port {port:<5}: {Fore.RED}OPEN [VULNERABLE!] 💀")
                    print(Fore.RED + f"    └── Service: {display_banner}")
                    print(Fore.YELLOW + f"    └── EXPLOIT: {vuln_found}")
                    vuln_report.append(f"Port {port}: VULNERABLE! | {vuln_found}")
                else:
                    # لو مفيش ثغرة معروفة، نطبعها عادي
                    print(Fore.WHITE + f"[+] Port {port:<5}: {Fore.GREEN}OPEN  {Fore.CYAN}| {display_banner}")
        s.close()
    except:
        pass

def threader():
    while True:
        worker = q.get()
        portscan(worker)
        q.task_done()

q = Queue()

if __name__ == "__main__":
    banner_display()
    
    target_input = input(Fore.WHITE + "[?] Enter Target IP: ").strip()
    try:
        target = socket.gethostbyname(target_input)
    except:
        print(Fore.RED + "[!] Invalid Target!")
        exit()

    print(Fore.YELLOW + "-" * 60)
    print(Fore.CYAN + f"[*] Scanning & Analyzing Vulnerabilities on: {target}")
    print(Fore.YELLOW + "-" * 60)

    for x in range(100):
        t = threading.Thread(target=threader)
        t.daemon = True
        t.start()

    # فحص
    for worker in range(1, 1025):
        q.put(worker)

    q.join()
    
    if vuln_report:
        print(Fore.RED + "\n[!] VULNERABILITIES DETECTED!")
        print(Fore.RED + f"[!] Found {len(vuln_report)} potential exploits.")
    else:
        print(Fore.GREEN + "\n[✓] System seems clean (No known exploits in DB).")