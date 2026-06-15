# Network Guardian 🛡️

A Raspberry Pi-based home network monitor that automatically detects new devices and sends real-time Telegram alerts.

## What it does
- Scans your home network every 5 minutes using nmap
- Detects every device connected to your WiFi
- Alerts you instantly on Telegram when an unknown device joins
- Remembers known devices so it only alerts on genuinely new ones

## How it works
The scanner runs on a Raspberry Pi connected to your home network. It uses nmap to send ICMP probes across the entire subnet, parses the XML output to extract IP addresses, MAC addresses and vendor information, then cross-references against a local database of known devices. New devices trigger an instant Telegram notification.

## Tech stack
- Python 3
- nmap
- Telegram Bot API
- Raspberry Pi OS

## Setup

### 1. Install nmap
sudo apt install nmap -y

### 2. Clone the repo
git clone https://github.com/TurboCoder21/network-guardian.git
cd network-guardian

### 3. Add your credentials
Open scanner.py and replace:
- YOUR_TELEGRAM_BOT_TOKEN with your bot token from @BotFather
- YOUR_TELEGRAM_CHAT_ID with your chat ID

### 4. Run it
sudo python3 scanner.py

## Skills demonstrated
- Network programming and packet analysis
- Linux system administration
- Python scripting and automation
- IoT and home network security
- Raspberry Pi deployment
