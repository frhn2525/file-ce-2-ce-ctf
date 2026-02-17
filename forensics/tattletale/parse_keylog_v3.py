#!/usr/bin/env python3
"""
Advanced keylogger parser with full Shift mapping for US keyboard layout
"""

import struct

# Linux input event codes
KEY_CODES = {
    1: 'ESC', 2: '1', 3: '2', 4: '3', 5: '4', 6: '5', 7: '6', 8: '7', 9: '8', 10: '9', 11: '0',
    12: '-', 13: '=', 14: 'BACKSPACE', 15: 'TAB', 16: 'q', 17: 'w', 18: 'e', 19: 'r', 20: 't',
    21: 'y', 22: 'u', 23: 'i', 24: 'o', 25: 'p', 26: '[', 27: ']', 28: 'ENTER', 29: 'CTRL',
    30: 'a', 31: 's', 32: 'd', 33: 'f', 34: 'g', 35: 'h', 36: 'j', 37: 'k', 38: 'l', 39: ';',
    40: "'", 41: '`', 42: 'SHIFT', 43: '\\', 44: 'z', 45: 'x', 46: 'c', 47: 'v', 48: 'b',
    49: 'n', 50: 'm', 51: ',', 52: '.', 53: '/', 54: 'RSHIFT', 55: '*', 56: 'ALT', 57: 'SPACE',
    58: 'CAPSLOCK', 59: 'F1', 60: 'F2', 61: 'F3', 62: 'F4', 63: 'F5', 64: 'F6', 65: 'F7',
    66: 'F8', 67: 'F9', 68: 'F10', 69: 'NUMLOCK', 70: 'SCROLLLOCK', 87: 'F11', 88: 'F12',
    97: 'RCTRL', 100: 'RALT', 103: 'UP', 105: 'LEFT', 106: 'RIGHT', 108: 'DOWN'
}

# Shift mappings for US Keyboard
SHIFT_MAP = {
    '1': '!', '2': '@', '3': '#', '4': '$', '5': '%', '6': '^', '7': '&', '8': '*', '9': '(', '0': ')',
    '-': '_', '=': '+',
    '[': '{', ']': '}', '\\': '|',
    ';': ':', "'": '"',
    ',': '<', '.': '>', '/': '?',
    '`': '~'
}

def parse_keylog(filename):
    with open(filename, 'rb') as f:
        data = f.read()
    
    event_size = struct.calcsize('QQHHi')
    num_events = len(data) // event_size
    
    typed_text = []
    shift_pressed = False
    capslock_on = False
    
    # We will also print a log to debug specific sequences
    debug_log = []

    for i in range(num_events):
        offset = i * event_size
        event_data = data[offset:offset + event_size]
        
        if len(event_data) < event_size:
            break
            
        tv_sec, tv_usec, type_, code, value = struct.unpack('QQHHi', event_data)
        
        # Type 1 = EV_KEY
        if type_ == 1:
            if value == 1: # READ PRESS only (repeats value=2 ignored for simplicity, though crucial for some passwords)
                 # Note: value 2 is autorepeat. If user holds backspace, we might miss it if we ignore 2.
                 # But usually passwords are typed carefully. Let's ignore 2 for now to avoid spam.
                 if code in KEY_CODES:
                    key = KEY_CODES[code]
                    
                    if key == 'CAPSLOCK':
                        capslock_on = not capslock_on
                        debug_log.append(f"[CAPS:{capslock_on}]")
                    elif key in ['SHIFT', 'RSHIFT']:
                        shift_pressed = True
                        debug_log.append("[SHIFT:ON]")
                    elif key == 'SPACE':
                        typed_text.append(' ')
                        debug_log.append(" ")
                    elif key == 'ENTER':
                        typed_text.append('\n')
                        debug_log.append("[ENTER]\n")
                    elif key == 'BACKSPACE':
                        if typed_text:
                            # debug_log.append(f"[BS:{typed_text[-1]}]")
                            typed_text.pop()
                            debug_log.append("[BS]")
                    elif key in ['CTRL', 'ALT', 'RCTRL', 'RALT', 'TAB']:
                        pass
                    else:
                        out_char = key
                        if key.isalpha():
                            if (capslock_on and not shift_pressed) or (not capslock_on and shift_pressed):
                                out_char = key.upper()
                        else:
                            # Apply shift map for symbols/numbers
                            if shift_pressed and key in SHIFT_MAP:
                                out_char = SHIFT_MAP[key]
                        
                        typed_text.append(out_char)
                        debug_log.append(out_char)
                        
            elif value == 0: # RELEASE
                 if code in KEY_CODES:
                    key = KEY_CODES[code]
                    if key in ['SHIFT', 'RSHIFT']:
                        shift_pressed = False
                        debug_log.append("[SHIFT:OFF]")

    print("=== DEBUG LOG (Sequence of inputs) ===")
    print("".join(debug_log[-500:])) # Show last 500 actions
    
    print("\n=== RECONSTRUCTED TEXT ===")
    full_text = "".join(typed_text)
    print(full_text)
    
    return full_text

if __name__ == '__main__':
    parse_keylog('cron.aseng')
