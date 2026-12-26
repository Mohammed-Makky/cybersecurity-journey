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
-Removed ubuntummad from the sudo group with: sudo gpasswd -d ubuntummad sudo 
- Tested in a fresh session: an allowed command (sudo ufw status) worked, a command not on the list (sudo cat /etc/shadow) was refused with "sudo: I'm sorry ubuntummad. I'm afraid I can't do that"
