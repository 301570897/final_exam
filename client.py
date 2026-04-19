import socket, pyotp, stepic, nmap                                                                                                                    # type: ignore                                                                                                                                # type: ignore
from PIL import Image                                                                                                                        # type: ignore
import os
from cryptography.fernet import Fernet                                                                                                      # type: ignore

PASSWORD = "KmahztocttecsrePassword326"
OTP_SECRET = "KQVUZ3DPEHPK3RTS"
FERNET_KEY = b'cY9Z-2X_YgB6m3J4Q-f_N8_aAn8V7t5XfV-A0X_FtS3='

def extract_manifesto():
    if not os.path.exists("evidence.png"):
        print("ERROR: evidence.png not found!")
        return False
    try:
        print("Extracting manifesto from evidence.png...")
        img = Image.open("evidence.png")
        raw_data = stepic.decode(img)
        manifesto = raw_data.decode('utf-8') if isinstance(raw_data, bytes) else str(raw_data)
        with open("manifesto.txt", "w") as f:
            f.write(manifesto)
        print("Manifesto extracted to manifesto.txt")
        return True
    except Exception as e:
        print(f"Extraction failed: {e}")
        return False

def send_manifesto():
    if not os.path.exists("manifesto.txt"):
        print("No manifesto.txt found!")
        return False
    totp = pyotp.TOTP(OTP_SECRET)
    cipher = Fernet(FERNET_KEY)
    #encrypt manifesto
    with open("manifesto.txt", "r") as f:
        message = f.read()
    encrypted = cipher.encrypt(message.encode())
    #Connect to the server
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        print("\nConnecting to server")
        sock.connect(('127.0.0.1', 65432))
        #send MFA
        otp = totp.now()
        auth = f"{PASSWORD}|{otp}"
        print(f"Sending MFA: {auth[:25]}...")
        sock.send(auth.encode())
        
        #response
        response = sock.recv(1024)
        print(f"Server respond: {response.decode()}")
        if b"AUTH_SUCCESS" in response:
            print("Auth passed! Sending encrypted manifesto...")
            sock.send(encrypted)
            print(f"Sent {len(encrypted)} bytes!")
            return True
        else:
            print("Authentication failure")
            return False
    except ConnectionRefusedError:
        print("Server not running!")
        return False
    except Exception as e:
        print(f"Connection Error: {e}")
        return False
    finally:
        sock.close()

def run_scan():
    nm = nmap.PortScanner()
    nm.scan('127.0.0.1', '22,80,443')
    with open("logs.txt", "w") as f:
        for host in nm.all_hosts():
            f.write(f"Target: {host}\n")
            f.write(f"State: {nm[host].state()}\n")
            for proto in nm[host].all_protocols():
                f.write(f"Protocol: {proto}\n")
                ports = nm[host][proto].keys()
                for port in ports:
                    f.write(f"  Port {port}: {nm[host][proto][port]['state']}\n")
    
    print("results of scans in the logs.txt")

def main():
    print("=" * 50)
    #extract
    if extract_manifesto():
        #send to the server  
        if send_manifesto():
            run_scan()
        else:
            print("eror occured! server failure")
    else:
        print("extraction failure")

if __name__ == "__main__":
    main()