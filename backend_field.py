#Backend script for field use 
import serial
import pandas as pd
import numpy as np
from joblib import load
from sklearn.linear_model import LinearRegression
from time import sleep

#Load models
phos_mod = load('phosphate_model.pkl')
nitr_mod = load('nitrate_model.pkl')

def predict(nutrient, zero, saturated, info):
    if nutrient == "N":
        limit, mppm = 160, 70
        predicted_mppm = np.exp(nitr_mod.predict([[zero, saturated]])[0])
    else:
        limit, mppm = 10, 1
        predicted_mppm = np.exp(phos_mod.predict([[zero, saturated]])[0])
   
    raw_ds = pd.DataFrame({
        "Raw": [zero, predicted_mppm, saturated],
        "PPM": [np.log(i+1) for i in [0, mppm, limit]]
    })
   
    prediction_mod = LinearRegression().fit(raw_ds[["Raw"]], raw_ds["PPM"])
    predicted_ppm = np.exp(prediction_mod.predict([[info]])[0]) - 1
    return max(0, min(round(predicted_ppm, 2), limit))

def main():
    ser = serial.Serial("/dev/tty.usbserial-1140", 9600, timeout=2)
    sleep(2)
   
    # Prompt Arduino for data
    ser.write(b"SYNC\n")
   
    try:
        line = ser.readline().decode('utf-8').strip()
        if line:
            #Expected: p0, n0, p_raw, n_raw
            vals = [float(x) for x in line.split(",")]
            p0, n0, p_raw, n_raw = vals
           
            p_ppm = predict("P", p0, 1023, p_raw)
            n_ppm = predict("N", n0, 1023, n_raw)
           
            #Return to Arduino
            response = f"{p_ppm},{n_ppm}\n"
            ser.write(response.encode())
            print(f"Calculated - PO4: {p_ppm}, NO3: {n_ppm}")
           
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ser.close()

if __name__ == "__main__":
        main()