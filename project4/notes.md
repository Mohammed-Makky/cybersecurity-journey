# Project 4: Harden a Linux server

## step 1: Firewall
- Enabled ufw, allowed only port 22
- Verified with portscan.py: only port 22 open 

## Step 2: SSH key-only login 
- Generated a new pair just for Ubuntu: ~/.ssh/ubuntu_lab
- Copied the public key to Ubuntu with ssh-copy-id
- Set PasswordAuthentication no in /etc/ssh/sshd_config AND /etc/ssh/sshd_config.d/50-cloud-init.conf (the second file overrides the first)
- Restarted ssh, confirmed key login works and password login is refused 

## Step 3: Least privilege (sudo restriction)
- Checked ubuntummad's sudo access: it came from group membership (%sudo ALL= (ALL:ALL) ALL), not a personal rule.
- Wrote a restricted rule in /etc/sudoers.d/ubuntummad using visudo, listing only the commands this account actually needs: apt, ufw, systemctl restart/status ssh, nano on the two sshd_config files only, poweroff, and visudo (kept as a safety net to fix the rule later if needed).
- Removed ubuntummad from the sudo group with: sudo gpasswd -d ubuntummad sudo 
- Tested in a fresh session: an allowed command (sudo ufw status) worked, a command not on the list (sudo cat /etc/shadow) was refused with "sudo: I'm sorry ubuntummad. I'm afraid I can't do that"

## Step 4: fail2ban
- Installed fail2ban. 5 failed logins in 10 minutes = 10 minute ban
- Tested from Kali with: ssh fakeuser@192.168.56.102
- Result: 5 times "Permission denied", then "Connection refused"
- My own SSH window froze too, because fail2ban blocked Kali's IP address, not only fakeuser

## Problem: I locked myself out of fixing sudo
- Cause: I typed /user/sbin/visudo instead of /usr/sbin/visudo
- visudo did not warn me, because it only checks how rule is written, but it doesn't check whether the file really exists
- How I fixed it: I opened GRUB with Esc, chose root in the recovery menu, made the disk writable, and deleted the "e" using visudo
- lesson: "parsed OK" does not mean the path is real. After I write a path in a rule, I check it with ls or command -v

## Step 5: Two accounts

I made a new account, labadmin, because if someone steals my SSH key, they only get access to my limited ubuntummad account, and they cannot install programs or change the SSH settings
ubuntummad can now only do a few exact commands

## Stretch goal: the ban in Wireshark

When Kali was banned, Ubuntu replied with ICMP port unreachable
This is different from the closed port 2222 because on 2222 nothing was listening, so Ubuntu answered RST, ACK. On 22 SSH was listening, but fail2ban's firewall rule blocked Kali

![fail2ban refusing Kali with ICMP](../images/fail2ban-icmp.png) 
