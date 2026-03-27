import serial
import pandas as pd
from joblib import load
from datetime import datetime
from time import sleep
import csv
import numpy as np
from scipy.optimize import curve_fit

ser = serial.Serial()
ser.port = "/dev/tty.usbserial-1140"
ser.baudrate = 9600
ser.timeout = 1
ser.dtr = False
ser.rts = False

ser.open()
print("[backend] Serial connection opened ✓")

sleep(2)

phos_mod = load('phosphate_model.pkl')
nitr_mod = load('nitrate_model.pkl')

print("[backend] ML models loaded ✓")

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
            info[i] = median
    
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
    
    def curve(x, a, b, c):
        return a * np.exp(b * x) + c
    
    raw_points = np.array([zero, predicted_mppm, saturated])    
    ppm_points = np.array([0, mppm, limit])

    parameters, _ = curve_fit(
        curve,
        raw_points,
        ppm_points,
        p0 = [1, 0.0001, 0],
        maxfev = 10000
    )

    a, b, c = parameters

    predicted_ppm = round(
        float(curve(info, a, b, c)), 3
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

    with open("data.csv", mode="a", newline="\n") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writerow(log_entry)
    
    return predicted_ppm

def main():
    line = ser.readline().decode('utf-8').strip()
    #print(line)

    if line:
        line = line.split(":")
        nutrient = list(line[0])
        n = nutrient[0]
        is_measuring = False if nutrient[0] == "C" else True

        info = sorted(
            [float(i) for i in line[1].split(",") if i]
        )
        info = readADC(info)

        if is_measuring:
            zero = float(''.join(nutrient[1:]))
            ppm = predict(n, zero, 1023, info)

            #print(ppm)
            return ppm
        else:
            print(info)
            return info
    return None


try:
    while True:
        serial_on = ser.in_waiting > 0
        if serial_on:
            reading = main()
            if reading is not None:
                ser.write(f"{reading:.3f}\n".encode())

except KeyboardInterrupt:
    pass

finally:
    ser.close()
