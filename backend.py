import serial
import pandas as pd
from joblib import load
from sklearn.linear_model import LinearRegression
from datetime import date
from time import sleep
import csv
import numpy as np

ser = serial.Serial()
ser.port = "/dev/tty.usbserial-1140"
ser.baudrate = 9600
ser.timeout = 1
ser.dtr = False
ser.rts = False

ser.open()

sleep(2)

phos_mod = load('phosphate_model.pkl')
nitr_mod = load('nitrate_model.pkl')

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
    return predicted_ppm

def main():
    line = ser.readline().decode('utf-8').strip()
    print(line)

    if line:
        #try:
        print(line)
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

            print(ppm)
            return ppm
        else:
            print(info)
            return info
        #except IndexError, ValueError:
            #print("Invalid format. Expected format: 'Nzero:reading1,reading2,...' or 'Pzero:reading1,reading2,...' for measurements, and 'C:reading1,reading2,...' for calibration.")
            #return None
    return None


try:
    while True:
        serial_on = ser.in_waiting > 0
        if serial_on:
            reading = main()
            if reading is not None:
                ser.write(f"{reading:.2f}\n".encode())

except KeyboardInterrupt:
    pass

finally:
    ser.close()
