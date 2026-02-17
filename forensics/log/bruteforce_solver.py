import socket
import time
import re
import sys

HOST = 'challenges.1pc.tf'
PORT = 26071

ANSWERS = {
    1: "182.8.97.244",
    2: "219.75.27.16"
}

def attempt_solve(q3_guess):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        s.connect((HOST, PORT))
        
        buffer = ""
        current_question_num = 0
        
        while True:
            try:
                data = s.recv(4096).decode('utf-8', errors='ignore')
                if not data:
                    break
                buffer += data
                
                if "Your Answer:" in buffer:
                    if "Question #1" in buffer:
                        current_question_num = 1
                    elif "Question #2" in buffer:
                        current_question_num = 2
                    elif "Question #3" in buffer:
                        current_question_num = 3
                    elif "Question #4" in buffer:
                        print(f"\n[+] SUCCESS! Question 3 Answer is: {q3_guess}")
                        print(buffer)
                        return True, s

                    answer = ""
                    if current_question_num == 1:
                        answer = ANSWERS[1]
                    elif current_question_num == 2:
                        answer = ANSWERS[2]
                    elif current_question_num == 3:
                        answer = str(q3_guess)
                    else:
                        if "cve" in buffer.lower(): answer = "CVE-2025-26943"
                        elif "plugin" in buffer.lower(): answer = "easy-quotes"
                        elif "endpoint" in buffer.lower(): answer = "/wp-json/layart/v1/fonts"
                        else: answer = "UNKNOWN"
                    
                    s.sendall((answer + "\n").encode())
                    buffer = ""
                    
                if "Incorrect!" in buffer:
                    s.close()
                    return False, None
                    
            except socket.timeout:
                break
        s.close()
        return False, None
    except Exception as e:
        print(f"Error: {e}")
        return False, None

def main():
    print("[*] Starting Brute-force for Question 3 (Login Attempts)...")
    for i in range(50):
        sys.stdout.write(f"\rTesting: {i}")
        sys.stdout.flush()
        success, sock = attempt_solve(i)
        if success:
            print(f"\n[!!!] FOUND CORRECT ANSWER: {i}")
            break

if __name__ == "__main__":
    main()