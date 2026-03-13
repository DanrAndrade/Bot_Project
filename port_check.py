import socket
import sys

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f"Checking port {port}...")

for addr in ['127.0.0.1', '::1']:
    try:
        af = socket.AF_INET if addr == '127.0.0.1' else socket.AF_INET6
        s = socket.socket(af, socket.SOCK_STREAM)
        s.settimeout(1)
        s.connect((addr, port))
        print(f"SUCCESS: Connected to {addr}:{port}")
        s.close()
    except Exception as e:
        print(f"FAILURE: Failed to connect to {addr}:{port}: {e}")
