import serial
import pandas as pd
from joblib import load
from sklearn.linear_model import LinearRegression
from datetime import date
import csv
import math

#initialization code stuff

#phos_mod = load('phosphate_model.pkl')

def predict_phosphate(photodiode_value):
    mppm = 0.2
    predicted_mppm = phos_mod.predict([[p0, p10]])[0]

    ppm_for_model = [0, mppm, 10]

    raw_data = {
        "Raw": [p0, predicted_mppm, p10],
        "PPM": [math.log(i + 1) for i in ppm_for_model]
    }
    raw_ds = pd.DataFrame(raw_data)
    prediction_mod = LinearRegression()
    prediction_mod.fit(raw_ds[['Raw']], raw_ds[['PPM']])

    predicted_ppm = round(
        math.exp(
            prediction_mod.predict(
                [[photodiode_value]]
            ) [0][0]
        ) - 1,
        2
    )

    csv_row = [date.today(), "PO4", predicted_ppm]
    
    with open('data.csv', mode='a', newline='') as d:
        writer = csv.writer(d)
        writer.writerow(csv_row)

    return predicted_ppm