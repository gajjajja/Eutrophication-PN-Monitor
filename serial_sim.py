"""
serial_sim.py  -  EutroDetector Serial Simulator · TERMINAL

Run this SECOND in a separate terminal (after backend_sim.py is running):
    python3 serial_sim.py

Type fake Arduino serial messages and see what the Python backend returns.

━━━  ARDUINO SERIAL PROTOCOL  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Calibration:   C:v1,v2,v3,...,v100
  Scan Nitrate:  N<zero>:v1,v2,...,v100
  Scan Phosphate:P<zero>:v1,v2,...,v100

  <zero> = the filtered calibration reading stored in n0/p0, e.g. 850.5

━━━  EXAMPLES  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  C:850,851,849,852,850,848,851,850,849,851
  N850.5:300,299,302,301,300,298,301,300,299,302
  P850.5:700,701,698,702,700,699,701,700,698,702

━━━  BUILT-IN SHORTCUTS  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  help               — show this message again
  gen C              — calibration with values averaging ~850
  gen C <avg>        — calibration with values averaging close to <avg>
  gen N <zero>       — random nitrate scan
  gen N <zero> <avg> — nitrate scan with values averaging close to <avg>
  gen P <zero>       — random phosphate scan
  gen P <zero> <avg> — phosphate scan with values averaging close to <avg>
  quit / exit        — close the simulator
"""

import socket
import random
from typing import Optional

HOST = "127.0.0.1"
PORT = 65432

BANNER = """
╔══════════════════════════════════════════════════════╗
║        EutroDetector · Serial Simulator              ║
║        Terminal  ──  type 'help' for usage           ║
╚══════════════════════════════════════════════════════╝
"""

HELP = __doc__


def make_values(center: float, count: int = 20, noise: int = 15) -> str:
    """
    Generate a comma-separated list of realistic photodiode readings whose
    average lands within ~1 of center.  We generate (count-1) random values
    around center, then compute the exact final value needed to hit the target
    average, clamped to [0, 1023], with ±1 jitter so it never looks robotic.
    """
    target_sum = center * count
    vals = [int(center + random.randint(-noise, noise)) for _ in range(count - 1)]
    vals = [max(0, min(1023, v)) for v in vals]

    last = target_sum - sum(vals)
    last = int(last) + random.randint(-1, 1)  # ±1 jitter
    last = max(0, min(1023, last))
    vals.append(last)

    random.shuffle(vals)  # don't leave the corrective value obviously at the end
    return ",".join(str(v) for v in vals)


def handle_shortcut(cmd: str) -> Optional[str]:
    """
    If the user typed a shortcut, return the serial line to send.
    Otherwise return None so the raw input is sent as-is.
    """
    parts = cmd.strip().split()
    if not parts:
        return None

    keyword = parts[0].lower()

    if keyword == "help":
        print(HELP)
        return ""

    if keyword in ("quit", "exit"):
        raise SystemExit(0)

    if keyword == "gen":
        if len(parts) < 2:
            print("[!] Usage:  gen C [avg]  |  gen N <zero> [avg]  |  gen P <zero> [avg]")
            return ""

        nutrient = parts[1].upper()

        if nutrient == "C":
            # gen C          → default center 850
            # gen C <avg>    → user-specified center
            if len(parts) >= 3:
                try:
                    center = float(parts[2])
                except ValueError:
                    print("[!] <avg> must be a number.")
                    return ""
            else:
                center = 850
            line = f"C:{make_values(center)}"
            print(f"[gen] {line}")
            return line

        if nutrient in ("N", "P"):
            if len(parts) < 3:
                print(f"[!] Usage:  gen {nutrient} <zero> [avg]   e.g.  gen {nutrient} 850  or  gen {nutrient} 850 400")
                return ""
            try:
                zero = float(parts[2])
            except ValueError:
                print("[!] <zero> must be a number.")
                return ""

            # gen N <zero>        → random center between zero and 1023
            # gen N <zero> <avg>  → user-specified target average
            if len(parts) >= 4:
                try:
                    center = float(parts[3])
                except ValueError:
                    print("[!] <avg> must be a number.")
                    return ""
            else:
                center = random.uniform(min(zero, 1023), max(zero, 1023))

            line = f"{nutrient}{zero}:{make_values(center)}"
            print(f"[gen] {line}")
            return line

    return None


def run_terminal():
    print(BANNER)

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((HOST, PORT))
    except ConnectionRefusedError:
        print(f"[ERROR] Could not connect to backend on {HOST}:{PORT}")
        print("  → Make sure backend_sim.py is running first!\n")
        return

    print(f"[terminal] Connected to backend on {HOST}:{PORT}\n")

    try:
        while True:
            try:
                raw = input("arduino> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n[terminal] Closing.")
                break

            if not raw:
                continue

            line_to_send = handle_shortcut(raw)

            if line_to_send is None:
                line_to_send = raw

            if line_to_send == "":
                continue

            try:
                sock.sendall((line_to_send + "\n").encode("utf-8"))
            except BrokenPipeError:
                print("[ERROR] Lost connection to backend.")
                break

            try:
                sock.settimeout(5.0)
                response_data = ""
                while "\n" not in response_data:
                    chunk = sock.recv(4096).decode("utf-8")
                    if not chunk:
                        print("[terminal] Backend disconnected. Closing.")
                        return
                    response_data += chunk
                sock.settimeout(None)
            except socket.timeout:
                print("[!] No response from backend within 5 s — is it still running?")
                continue
            except ConnectionResetError:
                print("[terminal] Backend disconnected. Closing.")
                return

            response = response_data.strip().split("\n")[0]

            if response.startswith("ERROR:"):
                print(f"  ✗  {response}\n")
            else:
                try:
                    val = float(response)
                    first_char = line_to_send[0].upper()
                    if first_char == "C":
                        print(f"  ✓  Calibration avg returned: {val:.2f}  ← store this as your zero value\n")
                    elif first_char == "N":
                        label = classify("N", val)
                        print(f"  ✓  Nitrate:   {val:.2f} ppm  [{label}]\n")
                    elif first_char == "P":
                        label = classify("P", val)
                        print(f"  ✓  Phosphate: {val:.2f} ppm  [{label}]\n")
                    else:
                        print(f"  ✓  Response: {response}\n")
                except ValueError:
                    print(f"  →  {response}\n")

    finally:
        sock.close()


def classify(nutrient: str, ppm: float) -> str:
    if nutrient == "P":
        if ppm >= 0.03:  return "EUTROPHIC"
        if ppm >= 0.01:  return "Mesotrophic"
        return "Oligotrophic"
    else:
        if ppm >= 1.0:   return "EUTROPHIC"
        if ppm >= 0.3:   return "Mesotrophic"
        return "Oligotrophic"


if __name__ == "__main__":
    run_terminal()