"""
backend_sim.py  —  EutroDetector Serial Simulator · BACKEND

Run this FIRST in one terminal:
    python backend_sim.py

It listens on localhost:65432 for the frontend (serial_sim.py).
"""

import socket
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from joblib import load
import os
import csv
from datetime import datetime

HOST = "127.0.0.1"
PORT = 65432

# -- Load ML models. Do not edit this part unless you know what you're doing.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def load_model(filename):
    path = os.path.join(SCRIPT_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"\n[ERROR] Could not find '{filename}' next to this script.\n"
            f"  Expected path: {path}\n"
            f"  Make sure both .pkl files are in the same folder as eutro_backend.py\n"
        )
    return load(path)

phos_mod = load_model("phosphate_model.pkl")
nitr_mod  = load_model("nitrate_model.pkl")
print("[backend] ML models loaded ✓")

#Code that you can edit: -------------------------------------------------------------
def readADC(info: list) -> float:
    info = sorted(info)
    sample_amount = len(info)

    median = np.median(info)

    bound = 15
    upper_bound = (100+bound)/100
    lower_bound = (100-bound)/100

    max_upper = median * upper_bound
    min_lower = median * lower_bound

    for i, index in enumerate(info):
        if index > max_upper or index < min_lower:
            info[i] = median  # fixed: was info[index]
    
    final_reading = sum(info) / sample_amount
    return final_reading


def predict(nutrient: str, zero: float, saturated: float, info: float) -> float:
    if nutrient == "N":
        limit = 160
        mppm = 70
        predicted_mppm = np.exp(nitr_mod.predict([[zero, saturated]])[0])

    elif nutrient == "P":
        limit = 10
        mppm = 1
        predicted_mppm = np.exp(phos_mod.predict([[zero, saturated]])[0])
    
    ppm_for_model = [0, mppm]

    raw_data = {
        "Raw": [zero, predicted_mppm],
        "PPM": [np.log(i+1) for i in ppm_for_model]
    }

    raw_ds = pd.DataFrame(raw_data)
    X = raw_ds[["Raw"]]
    y = raw_ds["PPM"]  
    prediction_mod = LinearRegression()
    prediction_mod.fit(X, y)

    predicted_ppm = round(
        np.exp(
            prediction_mod.predict(
                [[info]]
            ) [0]
        )-1 , 2
    )

    predicted_ppm = max(0, min(predicted_ppm, limit))

    fields = ["timestamp", "nutrient", "zero", "saturated", "raw", "ppm"]
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "nutrient": "Nitrate" if nutrient == "N" else "Phosphate",
        "zero": zero,
        "saturated": saturated,
        "raw": info,
        "ppm": predicted_ppm
    }

    csv_path = os.path.join(SCRIPT_DIR, "data.csv")
    file_exists = os.path.isfile(csv_path) and os.path.getsize(csv_path) > 0

    with open(csv_path, mode="a", newline="\n") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        if not file_exists:
            writer.writeheader()
        writer.writerow(log_entry)
    
    return predicted_ppm

#Do not edit below this line unless you know what you're doing. The TCP server code is a bit more complex, but it just listens for lines of text, processes them with process_line(), and sends back the response.

#------------------------------------------------------------------------------
def process_line(line: str):
    """
    Mirrors original main() logic.
    Returns (response_str, human_readable_str) or raises on bad input.

    Arduino serial protocol:
      Calibration:  C:v1,v2,v3,...
      Measurement:  N<zero>:v1,v2,...   or   P<zero>:v1,v2,...
    """
    line = line.strip()
    if not line:
        return None, None

    parts = line.split(":")
    if len(parts) < 2:
        raise ValueError("No colon found. Format:  C:v1,v2,...  or  N850:v1,v2,...")

    nutrient_field = parts[0]
    values_str     = ":".join(parts[1:])   # rejoin in case values contained colons

    raw_values = [float(v) for v in values_str.split(",") if v.strip()]
    if not raw_values:
        raise ValueError("No numeric values found after the colon.")

    info_sorted = sorted(raw_values)
    filtered    = readADC(info_sorted)

    is_measuring = len(nutrient_field) > 1   # 'C' → calibration; 'N850' → measurement

    if not is_measuring:
        # Calibration- return the filtered reading
        response  = f"{filtered:.2f}"
        human     = f"[Calibration]  filtered avg = {filtered:.2f}  ({len(raw_values)} samples)"
        return response, human
    else:
        nutrient = nutrient_field[0].upper()
        zero     = float(nutrient_field[1:])
        ppm      = predict(nutrient, zero, 1023, filtered)
        response = f"{ppm:.2f}"
        human    = (
            f"[{'Nitrate' if nutrient=='N' else 'Phosphate'}]  "
            f"raw_filtered={filtered:.1f}  zero={zero:.1f}  "
            f"→  {ppm:.2f} ppm"
        )
        return response, human


# -- TCP server ----------------------------------------------------------------------

def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)
        print(f"[backend] Listening on {HOST}:{PORT}  — waiting for terminal to connect …\n")

        while True:
            conn, addr = srv.accept()
            print(f"[backend] Terminal connected from {addr}")
            with conn:
                buf = ""
                while True:
                    try:
                        chunk = conn.recv(4096).decode("utf-8")
                    except ConnectionResetError:
                        break
                    if not chunk:
                        # Terminal disconnected — shut backend down too
                        print("[backend] Terminal disconnected. Shutting down.")
                        return

                    buf += chunk
                    while "\n" in buf:
                        line, buf = buf.split("\n", 1)
                        line = line.strip()
                        if not line:
                            continue

                        print(f"[backend] ← received: {line!r}")

                        try:
                            response, human = process_line(line)
                            if response is None:
                                continue
                            print(f"[backend]   {human}")
                            print(f"[backend] → sending:  {response!r}\n")
                            conn.sendall((response + "\n").encode("utf-8"))
                        except Exception as e:
                            err_msg = f"ERROR: {e}"
                            print(f"[backend]   {err_msg}\n")
                            conn.sendall((err_msg + "\n").encode("utf-8"))


if __name__ == "__main__":
    run_server()