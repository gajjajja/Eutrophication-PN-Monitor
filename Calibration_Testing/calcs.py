import serial
import time
from tkinter import *

serial.Serial("/dev/cu.usbserial-1140", 9600, timeout=1).close()
ser = serial.Serial("/dev/cu.usbserial-1140", 9600, timeout=1)
time.sleep(2)

def read():
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8').strip()

        if line:

            try:
                print(line)
                line = line.split(':')
                nutrient = line[0]
                info = sorted([float(i) for i in line[1].split(",") if i])

                sample_amount = len(info)

                median = info[sample_amount//2] if sample_amount%2 == 1 else (info[sample_amount//2]+info[(sample_amount//2)-1])/2

                bound = 15 # %
                upper_bound = (100+bound)/100
                lower_bound = (100-bound)/100

                max_upper = upper_bound*median
                min_lower = lower_bound*median

                index = 0
                for i in info:
                    if i > max_upper or i < min_lower:
                        info[index] = median
                    index+=1
                
                final_reading = sum(info)/sample_amount

                if nutrient == "N":
                    nutrient = "NO3"
                elif nutrient == "P":
                    nutrient = "PO4"

                return nutrient, final_reading
            
            except (IndexError, ValueError):
                pass
    return None, None

try:
    while True:
        nutrient, reading = read()
        if reading is not None:
            ser.write(f"{nutrient}: {reading:.2f}\n".encode())
except KeyboardInterrupt:
    pass
finally:
    ser.close()

