import socket

ip = "192.168.56.102"

for port in range(1, 1025):
    s = socket.socket()
    s.settimeout(1)
    result = s.connect_ex((ip, port))
    s.close()
    if result == 0:
        print(f"Port {port} is open")
    else:
        print(f"Port {port} is closed")

