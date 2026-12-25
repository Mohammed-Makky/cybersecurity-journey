# Project 4: Harden a Linux server

## step 1: Firewall
- Enabled ufw, allowed only port 22
- Verified with portscan.py: only port 22 open 

## Step 2: SSH key-only login 
- Generated a new pair just for Ubuntu: ~/.ssh/ubuntu_lab
- Copied the public key to Ubuntu with ssh-copy-id
- Set PasswordAuthentication no in /etc/ssh/sshd_config AND /etc/ssh/sshd_config.d/50-cloud-init.conf (the second file overrides the first)
- Restarted ssh, confirmed key login works and password login is refused 
