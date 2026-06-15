import subprocess
import xml.etree.ElementTree as ET
import datetime
import time
import json
import os
import urllib.request

NETWORK = "192.168.29.0/24"
KNOWN_DEVICES_FILE = "known_devices.json"
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

def send_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps({
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        urllib.request.urlopen(req)
        print("Alert sent to Telegram!")
    except Exception as e:
        print(f"Alert failed: {e}")

def scan_network(network):
    print(f"\nScanning {network} at {datetime.datetime.now().strftime('%H:%M:%S')}")
    result = subprocess.run(
        ["sudo", "nmap", "-sn", "--send-ip", network, "-oX", "-"],
        capture_output=True,
        text=True
    )
    return result.stdout

def parse_hosts(xml_output):
    hosts = []
    try:
        root = ET.fromstring(xml_output)
        for host in root.findall('host'):
            device = {}
            for address in host.findall('address'):
                addr_type = address.get('addrtype')
                if addr_type == 'ipv4':
                    device['ip'] = address.get('addr')
                elif addr_type == 'mac':
                    device['mac'] = address.get('addr')
                    device['vendor'] = address.get('vendor', 'Unknown')
            hostname_el = host.find('hostnames/hostname')
            if hostname_el is not None:
                device['hostname'] = hostname_el.get('name', '')
            else:
                device['hostname'] = ''
            device['timestamp'] = str(datetime.datetime.now())
            if 'ip' in device:
                hosts.append(device)
    except ET.ParseError as e:
        print(f"XML parse error: {e}")
    return hosts

def load_known_devices():
    if os.path.exists(KNOWN_DEVICES_FILE):
        with open(KNOWN_DEVICES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_known_devices(devices):
    with open(KNOWN_DEVICES_FILE, 'w') as f:
        json.dump(devices, f, indent=2)

def main():
    known_devices = load_known_devices()
    print("Network Guardian started")
    print(f"Monitoring: {NETWORK}")
    print(f"Known devices loaded: {len(known_devices)}")

    send_alert("🛡 <b>Network Guardian started</b>\nMonitoring your home network...")

    while True:
        xml_output = scan_network(NETWORK)
        current_hosts = parse_hosts(xml_output)

        print(f"\nDevices online: {len(current_hosts)}")
        print("-" * 60)

        for device in current_hosts:
            ip = device['ip']
            mac = device.get('mac', 'N/A')
            vendor = device.get('vendor', 'Unknown')
            hostname = device.get('hostname', '')

            is_new = mac not in known_devices and mac != 'N/A'

            if is_new:
                print(f"  *** NEW DEVICE DETECTED ***")
                alert = (
                    f"🚨 <b>NEW DEVICE ON YOUR NETWORK</b>\n\n"
                    f"📍 IP: <code>{ip}</code>\n"
                    f"🔌 MAC: <code>{mac}</code>\n"
                    f"🏭 Vendor: {vendor}\n"
                    f"🕐 Time: {datetime.datetime.now().strftime('%H:%M:%S')}"
                )
                send_alert(alert)

            print(f"  IP: {ip:<16} MAC: {mac}")
            print(f"  Vendor: {vendor:<20} Hostname: {hostname}")
            print()

            if mac != 'N/A' and mac not in known_devices:
                known_devices[mac] = {
                    'ip': ip,
                    'vendor': vendor,
                    'hostname': hostname,
                    'first_seen': str(datetime.datetime.now())
                }
                save_known_devices(known_devices)

        print(f"Next scan in 5 minutes...")
        time.sleep(300)

if __name__ == "__main__":
    main()
