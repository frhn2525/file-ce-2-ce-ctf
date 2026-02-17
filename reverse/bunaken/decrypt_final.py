#!/usr/bin/env python3
import base64
import hashlib
from Crypto.Cipher import AES
import zstandard as zstd

with open("flag.txt.bunakencrypted", "r") as f:
    encrypted_b64 = f.read().strip()

encrypted_data = base64.b64decode(encrypted_b64)

iv = encrypted_data[:16]
ciphertext = encrypted_data[16:]

key_material = b"sulawesi"
key_hash = hashlib.sha256(key_material).digest()
key = key_hash[:16]

print(f"Key (hex): {key.hex()}")
print(f"IV (hex): {iv.hex()}")

cipher = AES.new(key, AES.MODE_CBC, iv)
plaintext = cipher.decrypt(ciphertext)

print(f"Decrypted (hex): {plaintext.hex()}")

if plaintext:
    padding_length = plaintext[-1]
    print(f"Padding length: {padding_length}")
    
    if 1 <= padding_length <= 16:
        padding = plaintext[-padding_length:]
        if all(b == padding_length for b in padding):
            print("Valid PKCS7 padding detected!")
            plaintext_unpadded = plaintext[:-padding_length]
            
            try:
                dctx = zstd.ZstdDecompressor()
                decompressed = dctx.decompress(plaintext_unpadded)
                print(f"\nFlag: {decompressed.decode()}")
            except:
                print(f"\nFlag (not compressed): {plaintext_unpadded.decode()}")
        else:
            print("Invalid padding")
    else:
        print("Padding length out of range")