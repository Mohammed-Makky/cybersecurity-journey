# cybersecurity-journey
I am Mohammed Musa Elfadil. A Sudanese BOIT student first year. Here I am trying to push myself as hard as I can from the comfort zone to start my cybersecurity journey. 
 The first thing i did is creating an account in GitHub to track my progress 

## Progress 
- [x] Created GitHub account and repository
- [x] Project 1: Build the lab (Kali + Ubuntu Server)
- [X] Project 2: Read the wire (Wireshark)
- [X] Project 3: Python security tools
- [X] Project 4: Harden a Linux server
So fare, I will explain everything that happened step by step so, keep up with me:

1. First checks on Kali
I pooted Kali and ran three basic commands:
- (whoami) to shows which user I am.
- (ip a) to show network cards and IP addresses, which is VirtualBox's default address in NAT mode.
- (ping -c 4 google.com) to check my internet connection.

2. The first problem that I faced: the disk filled up during the upgrade
I started a full system update with (sudo apt update && sudo apt full-upgrade -y). A "Low Disk Space" pop-up appeared saying only 691.8 MB was left.
- Cause: 2,266 packages needed upgrading (my Kali image was too old) and the downloads alone were several GB. My virtual disk was only 25 GB.
- What I did: While apt was still on "Get:" lines (downloading, not installing), I pressed Ctrl + C. That is safe during the downloads. Then I ran (sudo apt clean) to delete partial downloads, and (df -h /) showed 24 CB size,  18 GB used, 4.0 GB free (83% full).
- What I learned from this is to check free space before a big upgrade, and never interrupt apt once it reaches (Unpacking).

3. Resizing the virtual disk from (25GB to 60GB)
My VirtualBox version has no disk-size tool in the menus I could find, so I used the command line in Windows (Command Prompt) with the VM powered off:
"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" modifymedium disk
"C:\Users\<my-user>\VirtualBox VMs\KaliMmad\KaliMmad.vdi" --resize 61440
61440 is the size in MB (60GB). VirtualBox's details panel then showed ('my Kali name' Normal, 60.00GB).
Then I took a snapshot, snapshot is a save point i can roll bask to if something breaks.

4. Making Linux use the new space
A bigger virtual disk dose nothing until the partition and filesystem inside it grow too. (lsblk) showed:
sda     60G   disk
├─sda1  23.7G  /       (system)
├─sda2  1K             (container for swap)
└─sda5  1.3G   [SWAP]
The new 35GB sat after the swap partition, so (sda1) could not grow into it. My steps:
sudo swapoff -a                         # stop using swap
sudo apt install -y cloud-guest-utils   # gives me growpart
sudo parted /dev/sda rm 5               # delete swap partition
sudo parted /dev/sda rm 2               # delete its container
sudo growpart /dev/sda 1                # grow partition 1 to fill the disk
sudo resize2fs /dev/sda1                # grow the filesystem inside it
df -h /                                 # now 59G, 39G free

5. Replacing swap with a swap file
Swap is a overflow space Linux uses when RAM runs low. I deleted the old swap partition, so I made a 2GB swap file instead:
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile      # only root can read it (swap can contain memory fragments)
sudo mkswap /swapfile
sudo swapon /swapfile
Then I told the system to load it at every boot by editing (/etc/fstab), the  file that lists what gets mounted at startup. I backed it up first:
sudo cp /etc/fstab /etc/fstab.bak
sudo sed -i '/<old-swap-UUID>/d' /etc/fstab            # delete the old swap line
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab   # add the new one (run once only)
I tested with (sudo swapoff -a && sudo swapon -a) and (free -h) showed 2.0GB swap.

6. The second problem: the download crawled at 5 to 15 KB/s
The upgrade summary said 3,779 MB to download. Early on it ran about 12 MB/s, then dropped to a few KB/s near 83%.
- How I found the cause: In the (Get:) lines, the slow files all came from (mirror.aktkn.sg). The fast ones came from (kali.download). The same slow mirror also appeared in my very first attempt. My internet was fine, one server was slow.
- Why it happens: Kali's setting (http.kali.org) is a redirector that picks a mirror (download server) for you, and sometimes picks a bad one.
- Fix: I pinned the fast mirror in (/etc/apt/sources.list.d/kali.sources). My first guess, (/etc/apt/sources.list), doesn't exist on new Kali versions, so I listed (/etc/apt/sources.list.d/) and found (kali.sources).
- sudo cp /etc/apt/sources.list.d/kali.sources /etc/apt/sources.list.d/kali.sources.bak
sudo sed -i 's|http://http.kali.org/kali/|http://kali.download/kali/|' /etc/apt/sources.list.d/kali.sources
sudo apt update
sudo apt full-upgrade
The download size then showed 693 MB instead of 3,779 MB (the rest was already on disk), at about 3 MB/s.

7. The third problem: black screen, then a half-finished upgrade
After about 45 minutes the VM window went black and did not react to keys. VirtualBox's Resources view showed low CPU and 0B/0B RAM reporting.
- I shut it down with VirtualBox's Machine>Stop>ACPI Shutdown (a polite "please shut down" signal) and started it again. Kali reached the desktop.
- I ran (sudo dpkg --configure -a) to finish half-configured packages. It stalled and printed (Reload daemon failed: Connection timed out), then (Transport endpoint is not connected). That meant systemd (the service manager) had stopped answering, probably because it was being upgraded in the middle of the run.
- I restarted the VM again and re-ran (dpkg --configure -a). The screen bounced back to the login screen (the desktop packages restart it when they are set up), but the terminal kept going.
- One package, (kali-desktop-gnome), failed because (gst-video-thumbnailer) had never been installed. I fixed that with (sudo apt --fix-broken install), which installed 3 small packages and removed nothing. Then (sudo apt full-upgrade) finished the remaining packages.
- Final check: (sudo dpkg --audit) printed nothing, then I rebooted into the new kernel.
Lesson: apt and dpkg can resume after interruptions. Fix with (dpkg --configure -a), then (apt --fix-broken install), then (apt full-upgrade). 

8. A leftover warning from deleting the swap partition:
   Every time the boot image was rebuilt I saw (cryptsetup: ERROR: Couldn't resolve device UUID=...) and (no matching swap device is available).
   - Cause: The file (/etc/initramfs-tools/conf.d/resume) still pointed to the swap partition I deleted.
   - Fix:
   echo "RESUME=none" | sudo tee /etc/initramfs-tools/conf.d/resume
sudo update-initramfs -u
My first attempt wrote to wrong place (/etc/initramfs-tools/conf), so I found the stray file with (grep -rn RESUME /etc/initramfs-tools/) and removed it with (sudo rm). After the correct fix the warnings were gone.

9. The fourth problem: Kali lost its internet (eth0).
After the upgrade, "ip a" showed "eth0" with no IP address, and "ping google.com" failed with "Temporary failure in name resolution".
- "nmcli device status" showed "eth0" as disconnected with on connection profile.
- The only profile, "Wired connection 1", belonged to "eth1".
- Fix: I created a profile for "eth0". NetworkManager uses automatic DHCP (the router-style service that hands out IP addresses) by default.
sudo nmcli connection add type ethernet ifname eth0 con-name nat-eth0
sudo nmcli connection up nat-eth0
"eth0" got "IP address" again and the ping worked.

10. Adding the privet lab network:
In VirtualBox (Settings > Expert > Network > Adapter 2) I enabled a second card set to Host-only Adapter. The Basic view only showed NAT and Bridged, so I switched to Expert mode. Kali now has:
- "eht0" on NAT (IP address) for internet and updates.
- "eth1" no host-only (IP address) for the lab network.
Before practicing attacks later I will untick Enable Network Adapter on Adapter 1, so the lab has no internet path.

Mini glossary (so I remember later) 
- VM: a computer running inside my computer as a window.
- NAT: the VM shares my laptop's internet but cannot be reached from outside.
- Host-only: a private network shared only by my laptop and my VMs.
- Partition/filesystem: a section of the disk, and the structure inside it that stores files. Both must be resized.
- Swap: disk space used as emergency memory when RAM is full.
- Mirror: one of many servers that host Kali's software downloads.
- apt / dpkg: the tools that download and install software. "apt" fetches, "dpkg" installs.
- Snapshot: a save point for a VM, so I can roll back after a mistake.
- systemd: the service manager that starts and tracks background services.
- sudo: run one command as administrator.

What I learned:
1. Check free disk space before a big upgrade (df -h /)
2. Read the logs. The slow mirror's name was visible the whole time.
3. Take a snapshot before risky changes, and keep backups of config files (.bak).
4. Troubleshoot one thing at a time, and write down the exact error text.
5. Typos are normal. Compare what I typed with what I was given, character by character.

## Progress
- [x] Create GitHub account and repository.
- [x] Kali VM running and fully upgraded
- [x] Virtual disk resized to 60 GB, swap rebuilt
- [x] Take snapshot "Kali-upgraded-clean"
- [x] Create Ubuntu Server VM (the target)
- [x] Ping test between Kali and Ubuntu over host-only network
- [x] Add a network diagram and the lab IP addresses to this repo 


## Project 1: Building the Lab (Kali attacker + Ubuntu Server target)

Date: 2026-12-16

### Goal
Build an isolated virtual lab with two machines that can talk to each other, so I can practise legally and safely.

### The machines

| | KaliMmad (attacker) | UbuntuTarget (target) |
| --- | --- | --- |
| OS | Kali Linux (kernel 7.2.15+kali-amd64) | Ubuntu Server 26.04.1 LTS (kernel 7.0.0-48-generic) |
| Interface | Desktop | Text only (no desktop) |
| Disk | 60 GB | 20 GB |
| NAT card (internet) | eth0, 10.0.2.15 | enp0s3, 10.0.2.15 |
| Host-only card (lab) | eth1, 192.168.56.101 | enp0s8, 192.168.56.102 |
| Extras | | OpenSSH server installed |

Host: HP laptop, 16 GB RAM, Windows, VirtualBox.

### Network diagram

```
            Windows host (VirtualBox)
                      |
   +------------------+------------------+
   |                                     |
KaliMmad                           UbuntuTarget
eth0  10.0.2.15    (NAT, internet)  enp0s3 10.0.2.15    (NAT, internet)
eth1  192.168.56.101 --------------- enp0s8 192.168.56.102
        host-only lab network 192.168.56.0/24
```

Both VMs use the same NAT address (10.0.2.15) because VirtualBox gives each VM its own private NAT network.

### What I did
1. Built and fully upgraded Kali, grew its disk from 25 GB to 60 GB and rebuilt swap as a 2 GB swap file.
2. Downloaded the Ubuntu Server 26.04.1 LTS ISO and created the UbuntuTarget VM (20 GB disk, Adapter 1 NAT, Adapter 2 host-only).
3. Installed Ubuntu Server manually, one installer screen at a time (DHCP on both cards, entire disk, OpenSSH server ticked, no extra snaps).
4. Removed the ISO and rebooted from the virtual disk.
5. Checked the addresses with `ip a` on both machines.
6. Tested the link with `ping -c 4`, in both directions.
7. Took the snapshot `ubuntu-installed-clean` on UbuntuTarget.

### Result
Both pings got 4 of 4 replies with 0% packet loss, in under 4 ms:
- Kali to Ubuntu: `ping -c 4 192.168.56.102`
- Ubuntu to Kali: `ping -c 4 192.168.56.101`

### Snapshots
- Kali: after-disk-resize, before-upgrade, kali-upgraded-clean
- Ubuntu: ubuntu-installed-clean

### Why Ubuntu Server 26.04.1 LTS
LTS releases get five years of updates, and 26.10 would get them only until July 2027.

### What I learned
What an ISO is: An ISO is a single file that holds an exact copy of an installation disc. It contains the installer and everything needed to put an operating system on a computer.
Why the target has no desktop: Ubuntu Server is only a text terminal on purpose, it fits these roles in my lab:
- Kali is the attacker machine. So I will sit at it and run tools, so a desktop helps.
- Ubuntu Server is the target. Real servers usually have no desktop, so it uses less RAM and CPU.
Moreover, fewer installed programs means less to attack or maintain. I will mostly reach it from Kali.
I run a ping test in Kali and Ubuntu and in both I got a good connection result. Both directions work, so the lab is complete. Kali reached Ubuntu, all 4 pings were sent and all 4 got replies, with 0% packet loss. Ubuntu got 4 replies from Kali, with 0% packet loss.

## Project 2: Read the wire (Wireshark)

Date: 2026-12-22

### Goal
Capture my own network traffic in Wireshark and read it packet by packet: a ping (ICMP), a TCP handshake, and a DNS lookup. HTTP vs HTTPS comes next.

### Setup
- Tool: Wireshark 4.6.9 on KaliMmad.
- `eth1` (host-only, 192.168.56.101) carries the lab traffic between Kali and Ubuntu.
- `eth0` (NAT, 10.0.2.15) carries the traffic that goes out to the internet.
- A display filter hides everything except the packets I want to read.

### Capture 1: ping (ICMP)
Capture on `eth1` while running `ping -c 4 192.168.56.102`. Display filter: `icmp`.

![ICMP ping capture in Wireshark](images/ping-icmp.png)

What I saw:
- 19 packets were captured and 8 matched the filter: 4 echo requests and 4 echo replies.
- Requests went from 192.168.56.101 (Kali) to 192.168.56.102 (Ubuntu), and the replies came back. The `seq` numbers 1 to 4 pair each request with its reply.
- The first reply arrived about 3 ms after its request.
- The IP header shows version 4, header length 20 bytes, TTL 64 and protocol ICMP (1). In the raw bytes, `45` is the version and the header length.
- ICMP has no connection and no ports. It just sends a message and waits for a reply.

### Capture 2: the TCP handshake (SSH)
Capture on `eth1` while running `ssh ubuntummad@192.168.56.102`. Display filter: `tcp.port == 22`. The handshake is the first three packets.

![TCP three-way handshake in Wireshark](images/tcp-handshake.png)

What I saw:

| Packet | Direction | Flags | Raw sequence number | Raw acknowledgment number |
| --- | --- | --- | --- | --- |
| 22 | Kali to Ubuntu | SYN (0x002) | 2668749213 | 0 |
| 23 | Ubuntu to Kali | SYN, ACK (0x012) | 4104030736 | 2668749214 |
| 24 | Kali to Ubuntu | ACK (0x010) | 2668749214 | 4104030737 |

- Kali used a random source port (53582) to reach port 22, where the SSH server listens.
- Each acknowledgment number is the other side's sequence number plus 1.
- The three packets took about 1.6 ms in total, because both machines are on my laptop.
- After the handshake come the SSH version exchange, `Key Exchange Init` and `New Keys`. From then on every packet shows as `Encrypted packet`.

### Capture 3: a DNS lookup
Capture on `eth0` while running `nslookup example.com`. Display filter: `dns`.

![DNS query and response in Wireshark](images/dns-lookup.png)

What I saw:
- Four DNS packets: an `A` query (IPv4) with its response, and an `AAAA` query (IPv6) with its response.
- Kali (10.0.2.15) asked the DNS server 10.255.28.220 on port 53 over UDP, with no handshake.
- The response has the same transaction ID as the query (`0xb836`). Wireshark links them with `Request In: 149`.
- The A answer holds two addresses, 172.66.147.243 and 104.20.23.154. In the raw bytes they appear as `ac 42 93 f3` and `68 14 17 9a`.
- The lookup took about 50 ms, much longer than the 1 to 3 ms pings inside the lab.

### Capture 4: HTTP vs HTTPS
Capture on `eth0` while running `curl http://neverssl.com` and then `curl https://example.com`.

**HTTP (port 80).** Display filter: `http`, then right-click a packet > Follow > TCP Stream.

![HTTP request and response as plain text](images/http-stream.png)

What I saw:
- The whole conversation is readable text: `GET / HTTP/1.1`, `Host: neverssl.com`, `User-Agent: curl/8.22.0`.
- The server answered `HTTP/1.1 200 OK` (Server: nginx, Content-Length: 6365) and then sent the HTML page, also in plain text.
- Anyone on the network path could read this, because nothing is encrypted.

**HTTPS (port 443).** Display filter: `tls`.

![TLS Client Hello with the server name visible](images/https-client-hello.png)

- The first packet, `Client Hello (SNI=example.com)`, is still readable. It shows which site I am visiting and offers 90 cipher suites.

![TLS Application Data rows, encrypted](images/https-encrypted.png)

- After the Server Hello and Change Cipher Spec, every packet is just `Application Data`. The request and the page are encrypted, and Follow > TCP Stream shows nothing readable.
- Two TLSv1.2 rows in the capture came from another program on Kali and are not part of this test.

**Takeaway:** HTTP shows the full content. HTTPS hides the content but still shows the website name and the IP addresses.

### What I learned (Project 2)
- **Ping:** `ping` sends a small "are you there?" message (an ICMP echo request) to another machine, and the machine answers with an echo reply. In Wireshark I saw 4 requests and 4 replies between Kali and Ubuntu. The replies came back in about 3 ms, so the lab network is fast and the target is alive.
- **TCP handshake:** Before two computers exchange data over TCP, they agree to talk in 3 steps. Kali sends `SYN` ("can we talk?"), Ubuntu answers `SYN-ACK` ("yes, I'm ready"), and Kali sends `ACK` ("great, let's go"). At the start, SYN counts as 1. After that, the number goes up by how many bytes I sent, which is how both sides keep track of the data. This makes sure both sides are ready and nothing gets lost.
- **DNS:** Computers talk with IP addresses, but people use names. A DNS lookup is a question to a DNS server, "what is the IP address of example.com?", and the server replies with the address. It uses UDP on port 53, with no handshake, and it is quick and small.
- **HTTP vs HTTPS:** HTTP sends everything as plain text, so anyone watching the network can read the request and the page, as Follow > TCP Stream showed me. HTTPS encrypts the data with TLS. I could still see the website name (SNI) in the Client Hello, but after that all I saw was unreadable `Application Data`.
- **Tools and ideas:** `eth0` is Kali's internet connection (NAT) and `eth1` is the private lab network. A display filter such as `dns` or `tcp.port == 22` shows only the packets I want.

### Stretch goal: what a closed port looks like
Capture on `eth1` (the lab network) while running `ssh -p 2222 ubuntummad@192.168.56.102`. Nothing on Ubuntu listens on port 2222, because SSH runs on port 22. Display filter: `tcp.port == 2222`.

![SYN followed by RST, ACK on a closed port](images/closed-port-rst.png)

What I saw:
- Only two packets: Kali (192.168.56.101) sent `[SYN]` to port 2222, and Ubuntu (192.168.56.102) answered `[RST, ACK]` straight away.
- No SYN-ACK and no handshake. `RST` means "reset: nobody is listening here". SSH printed `Connection refused`.
- Compare with port 22, where the answer was `SYN-ACK` and the handshake finished. This is how a port scanner can tell an open port from a closed one.

## Project 3: Python security tools

### Tool 1: a simple port scanner
File: [`project3/portscan.py`](project3/portscan.py). It tries to connect to ports 1 to 1024 on my own lab target (Ubuntu, 192.168.56.102) and prints whether each one is open or closed.

How it works:
- `socket.socket()` makes a socket, `settimeout(1)` stops it waiting forever, and `connect_ex((ip, port))` tries to connect.
- `connect_ex` returns `0` when the connection succeeds, which means the target answered `SYN-ACK`. Any other number means the connection failed, for example because the target answered `RST` (a closed port, as I saw in the Wireshark stretch goal).
- A `for port in range(1, 1025)` loop repeats this for every port, with a fresh socket each time.

Result: `python3 portscan.py | grep open` shows only **port 22 (SSH)** open on UbuntuTarget. Every other port in the first 1024 is closed, so the server exposes just one service.

What went wrong while writing it:
- The message said "2222" but the code still scanned port 22, because text in `print` is only text. The fix was to use an f-string, `print(f"Port {port} is open")`, so the message always shows the real port.
- A missing `:` after the `for` line gave `SyntaxError: expected ':'`.

Only scan systems you own. This scanner is only ever pointed at my own lab network.

### Tool 2: a password-strength checker
File: [`project3/passcheck.py`](project3/passcheck.py). It asks for a password, checks three rules and prints a score out of 3.

Rules it checks:
- **Length:** at least 8 characters (`len(password) >= 8`).
- **Digit:** at least one number. A loop goes through the password one character at a time, and a `has_digit` switch turns on when `char.isdigit()` is true.
- **Uppercase:** the same pattern with `char.isupper()`.

Each rule that passes adds 1 to `score`, and the last line prints `Score: N out of 3`.

Tests I ran:

| Password | Result |
| --- | --- |
| `hi` | 0 out of 3 |
| `hello1234` | 2 out of 3 (no uppercase) |
| `Hello1234` | 3 out of 3 |

What I learned:
- `len()` counts every character, including spaces. A space at the end of my test password made it 13 instead of 12.
- This checker is only a learning exercise. A password that passes three simple rules can still be weak (for example `Password1`), because real attackers use lists of common passwords.
- I only tested it with made-up passwords, never real ones.

### Tool 3: a hash tool
File: [`project3/hashtool.py`](project3/hashtool.py). It asks for some text and prints its MD5, SHA1 and SHA256 hashes.

How it works:
- `hashlib` is Python's toolbox for hashes. `text.encode()` turns the typed text into bytes, and `.hexdigest()` shows the result as letters and numbers.
- A hash is a fingerprint of the text: the same input always gives the same hash, a tiny change gives a completely different hash, and the hash cannot be turned back into the text. This is why websites store password hashes instead of passwords.

Tests I ran with `hello`:

| Hash | Length | Starts with |
| --- | --- | --- |
| MD5 | 32 characters | `5d41402a` |
| SHA1 | 40 characters | `aaf4c61d` |
| SHA256 | 64 characters | `2cf24dba` |

- Running it twice with `hello` gave exactly the same hashes. Changing `hello` to `Hello` (one capital letter) changed the whole SHA256 hash.
- MD5 and SHA1 are old and considered broken for security. SHA256 is bad for storing passwords because it is very fast, so an attacker with a stolen hash can try billions of guesses quickly. It is better to use bcrypt or Argon2.

What went wrong while writing it:
- Python is case-sensitive: `hashlib.MD5` failed and `hashlib.md5` worked.
- I used the same variable name for all three hashes, so only the last one was printed. Each hash needs its own `print` line.

### Stretch goal: a tiny hash cracker
File: [`project3/crack.py`](project3/crack.py). It takes one "stolen" hash and a short list of candidate words, hashes each word with SHA256, and checks it against the target hash.

How it works:
- `words` is a list of guesses. A `for` loop hashes each one and compares it with `target` using `==`.
- A `found` switch (same pattern as my password checker) stays `False` until a match is found, so the script can say `Not found in the word list` when nothing matches.
- When a match is found, the word itself is printed, which is the cracked password.

Test: with `target` set to the SHA256 hash of `admin`, the script printed `Found it! The password is: admin`. Changing one character of `target` made it print `Not found in the word list`.

What this shows: if a password is weak (in a common word list), a stolen hash can be reversed in seconds just by hashing guesses and comparing. A hash alone does not keep a weak password safe; the password itself has to be strong.

All words and hashes here are made up for this test, not real passwords.

### What I learned (Project 3), in my own words
- **Port scanner:** It checks if a port is open or closed or filtered. If the port is open, Ubuntu answers with SYN-ACK and I get 0, if the port is closed, Ubuntu answers with RST and I get 111, if the port is filteredit tells you that the knock happened but no one answered. The firewall throws the knock away on Ubuntu and I get 11. 
- **Password checker:** It checks three separate rules on the password I type: one for the length (at least 8 characters), one for whether it contains a digit, and one for whether it contains an uppercase letter. Each rule that passes adds 1 point, so the final score is out of 3.
- **Hash tool and cracker:** A hash is like a fingerprint of text. The same input always gives the same hash, but a tiny change gives a totally different hash. You can't reverse a hash back into the original text, which is why websites store password hashes, not the passwords themselves. Then the cracker shows the danger side: if you have a stolen hash and a list of common passwords, you can hash each guess and compare it to the stolen hash. If one matches, you've found the real password. This proves that hashing alone doesn't protect a weak password.

## Project 4: Harden a Linux server

Date: started 2026-12-25

### Goal
Make UbuntuTarget harder to break into, and test every protection instead of trusting that it works. My step-by-step notes are in [`project4/notes.md`](project4/notes.md).

### What I did

| Step | Protection | How I tested it |
| --- | --- | --- |
| 1. Firewall | `ufw` allows only port 22 (SSH) | My own `portscan.py` from Project 3 found only port 22 open |
| 2. SSH keys | Login with a key only, passwords turned off | Key login worked, password login was refused |
| 3. Least privilege | `ubuntummad` left the `sudo` group and may run only a list of commands | `sudo ufw status` worked, `sudo cat /etc/shadow` was refused |
| 4. fail2ban | 5 failed logins in 10 minutes give a 10 minute ban | I attacked the server from Kali and got banned |

I also installed all 28 waiting updates (13 of them security updates) and restarted into the new kernel, 7.0.0-56.

### Testing fail2ban: attacking my own server
From Kali I ran `ssh fakeuser@192.168.56.102`, a user that does not exist. Tries 1 to 5 were refused with `Permission denied`. On try 6 the answer changed to `Connection refused`, because Kali was now banned.

![Five refused logins, then connection refused](images/fail2ban-attack.png)

On Ubuntu, fail2ban counted 5 failures and put Kali (192.168.56.101) on the ban list.

![fail2ban status with Kali in the banned IP list](images/fail2ban-banned.png)

### What went wrong
- **I locked myself out of fixing sudo.** My rule said `/user/sbin/visudo` instead of `/usr/sbin/visudo`. That entry was my safety net, so the typo blocked its own repair. I opened GRUB with Esc, chose root in the recovery menu, made the disk writable with `mount -o remount,rw /`, and removed the extra `e` with `visudo`.
- **Password login stayed on after I turned it off.** `/etc/ssh/sshd_config.d/50-cloud-init.conf` overrides the main SSH file, so I had to change both.
- **My own SSH window froze during the fail2ban test.** I used the VirtualBox window to look at the ban and remove it.
- **Both VMs got stuck after a break.** I had put the laptop to sleep while they were running. Now I shut them down first or keep the laptop awake.

### What I learned (Project 4), in my own words
- **fail2ban blocks an address, not a person:** My own SSH window froze too, because fail2ban blocked Kali's IP address, not only `fakeuser`.
- **`parsed OK` is not enough:** `visudo` did not warn me, because it only checks how the rule is written. It doesn't check whether the file really exists. After I write a path in a rule, I check it with `ls` or `command -v`.

### Two accounts and the Wireshark test
- **Two accounts:** I made labadmin because if someone steals my SSH key, they only get access to my limited ubuntummad account, and they cannot install programs or change the SSH settings and I can still manage the server from labadmin.
- **How the ban looks:** When Kali was banned, Ubuntu answered with ICMP Port unreachable, because fail2ban added a firewall against Kali so its blocks an attacker while i'm away.

![fail2ban refusing Kali with ICMP](images/fail2ban-icmp.png)
