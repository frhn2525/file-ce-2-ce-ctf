#!/usr/bin/env python3
"""
Reverse `od` dump to binary
Assumes default `od` format (2-byte octal, little endian)
"""

import sys
import struct

def reverse_od(input_file, output_file):
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    with open(output_file, 'wb') as f_out:
        for line in lines:
            parts = line.strip().split()
            if not parts:
                continue
                
            # Skip offset (first column)
            data_parts = parts[1:]
            
            for part in data_parts:
                try:
                    # Parse octal stirng to integer
                    val = int(part, 8)
                    # Pack as 2-byte little-endian unsigned short
                    # Note: od pads with zeros, so valid 16-bit integers
                    bytes_val = struct.pack('<H', val)
                    f_out.write(bytes_val)
                except Exception as e:
                    print(f"Error parsing {part}: {e}")

if __name__ == '__main__':
    reverse_od('whatisthis.baboi', 'whatisthis_recovered.txt')
    print("Reversed od dump to whatisthis_recovered.txt")
    
    # Peek at the content
    with open('whatisthis_recovered.txt', 'rb') as f:
        print("\n=== Header ===")
        print(f.read(100))
