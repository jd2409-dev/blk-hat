import os
import subprocess
import sys
import time
import requests

def check_wsl():
    try:
        subprocess.run(["wsl", "-l"], capture_output=True, check=True)
        return True
    except:
        return False

def start_hexstrike():
    print("[*] Starting HexStrike server in WSL...")
    # Run in background
    cmd = 'wsl -d kali-linux -e bash -c "cd hexstrike && ./nyxstrike-env/bin/python3 nyxstrike_server.py"'
    subprocess.Popen(cmd, shell=True)
    
    # Wait for it to be up
    print("[*] Waiting for HexStrike to initialize...")
    for _ in range(30):
        try:
            requests.get("http://localhost:8888/api/tools")
            print("[+] HexStrike is up and running.")
            return True
        except:
            time.sleep(2)
    print("[-] Failed to connect to HexStrike.")
    return False

def check_nyxstrike_setup():
    print("[*] Checking NyxStrike setup in WSL...")
    check_cmd = 'wsl -d kali-linux -e ls hexstrike/nyxstrike-env/bin/python3'
    result = subprocess.run(check_cmd, shell=True, capture_output=True)
    if result.returncode != 0:
        print("[!] NyxStrike environment not found in WSL. Running setup...")
        setup_cmd = 'wsl -d kali-linux -e bash -c "cd hexstrike && ./nyxstrike.sh -a"'
        subprocess.run(setup_cmd, shell=True)
    return True

def main():
    if not check_wsl():
        print("[-] WSL not found. Please install WSL and Kali Linux.")
        sys.exit(1)

    if not check_nyxstrike_setup():
        print("[-] Failed to setup NyxStrike in WSL.")
        sys.exit(1)

    # Start hexstrike if needed
    try:
        requests.get("http://localhost:8888/api/tools", timeout=2)
        print("[+] HexStrike is already running.")
    except:
        if not start_hexstrike():
            print("[-] Could not start HexStrike server. Check WSL logs.")
            sys.exit(1)

    print("[*] Launching BLK-HAT UI...")
    subprocess.run([sys.executable, "src/main.py"])

if __name__ == "__main__":
    main()
