# keygen.py
import subprocess
import hashlib

def get_hwid():
    # Example: Read MAC address
    mac = subprocess.check_output("cat /sys/class/net/enp1s0/address", shell=True).decode().strip()
    return mac

hwid = get_hwid()
print(f"Hardware ID: {hwid}")






def generate_license(hwid):
    # Compute MD5 of the HWID string
    md5_input = hwid.encode('ascii')
    md5_digest = hashlib.md5(md5_input).digest()
    
    # Reverse the MD5 digest bytes
    reversed_md5 = md5_digest[::-1]
    
    # Convert to lowercase hex string
    license_key = ''.join(f"{b:02x}" for b in reversed_md5)
    return license_key

if __name__ == "__main__":
    # Get HWID from user (displayed by the target app)
    hwid = input("Enter the HWID (e.g., 12345678ABCDEF00): ").strip()
    license = generate_license(hwid)
    print(f"License Key: {license}")
