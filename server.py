import socket, pyotp, hashlib                                                                                                                           # type: ignore
import sys
from cryptography.fernet import Fernet                                                                                                  # type: ignore

PASSWORD = "KmahztocttecsrePassword326"
SALT = b'\x22\xcb\x84\xcd' 
PASSWORD_HASH = hashlib.pbkdf2_hmac('sha256', PASSWORD.encode(), SALT, 100000)
OTP_SECRET = "KQVUZ3DPEHPK3RTS"
FERNET_KEY = b'cY9Z-2X_YgB6m3J4Q-f_N8_aAn8V7t5XfV-A0X_FtS3='

print("...STARTING SERVER...")
def main():
    totp = pyotp.TOTP(OTP_SECRET)
    cipher = Fernet(FERNET_KEY)
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('127.0.0.1', 65432))
    sock.listen(5)
    while True:
        try:
            conn, addr = sock.accept()
            print(f"\nCLIENT CONNECTED")
            #receive auth cred
            auth_data = conn.recv(1024)
            print(f"AUTH DATA: {repr(auth_data)}")
            if b'|' in auth_data:
                creds = auth_data.decode('utf-8').split('|', 1)
                username = creds[0]
                otp_code = creds[1]
                #verify password hash
                hash_check = hashlib.pbkdf2_hmac('sha256', username.encode(), SALT, 100000)
                if hash_check == PASSWORD_HASH and totp.verify(otp_code):
                    print("MFA AUTHENTICATION SUCCESSFUL!")
                    conn.send(b"AUTH_SUCCESS")
                    #receive encrypted 
                    encrypted_data = conn.recv(4096)
                    if encrypted_data:
                        decrypted = cipher.decrypt(encrypted_data).decode('utf-8')
                        print("DECRYPTED MANIFESTO:")
                        print(decrypted)
                        print("="*50)
                    else:
                        print("No encrypted data received")
                else:
                    print("MFA FAILED")
                    conn.send(b"AUTH_FAILED")
            else:
                print("Invalid auth format")
                conn.send(b"AUTH_FAILED")     
        except Exception as e:
            print(f"ERROR: {e}")
        finally:
            try:
                conn.close()
            except:
                pass
            print("Connection closed")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nServer stopped")
        sys.exit(0)