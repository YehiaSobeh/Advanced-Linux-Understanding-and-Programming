def patch_binary():
    original_bytes = bytes.fromhex("48 8D 3D A9 3A 00 00 E8 B4 FB FF FF 85 C0 75 07")
    patched_bytes = bytes.fromhex("48 8D 3D A9 3A 00 00 E8 B4 FB FF FF 85 C0 74 07")
    
    with open('hack_app', 'rb') as f:
        data = bytearray(f.read())

    offset = data.find(original_bytes)
    
    if offset != -1:
        data[offset:offset+len(original_bytes)] = patched_bytes
        with open('hack_app_patched', 'wb') as f:
            f.write(data)
        print("Successfully patched JNZ (75) to JZ (74) at offset:", hex(offset + 14))
    else:
        print("Target byte sequence not found in binary")

if __name__ == '__main__':
    patch_binary()