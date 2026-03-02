import serial
import pandas as pd
from joblib import load
from sklearn.linear_model import LinearRegression
from datetime import date
import csv
import numpy as np

#initialization code stuff

phos_mod = load('phosphate_model.pkl')

def predict_phosphate(photodiode_value, p0, p10 = 1023):
    mppm = 3
    predicted_mppm = np.exp(
        phos_mod.predict([[p0, p10]])[0]
    )

    ppm_for_model = [0, mppm, 10]

    raw_data = {
        "Raw": [p0, predicted_mppm, p10],
        "PPM": [np.log(i + 1) for i in ppm_for_model]
    }
    raw_ds = pd.DataFrame(raw_data)
    X = raw_ds[['Raw']]
    y = raw_ds[['PPM']]
    prediction_mod = LinearRegression()
    prediction_mod.fit(X, y)
    
    predicted_ppm = round(
        np.exp(
            prediction_mod.predict(
                [[photodiode_value]]
            ) [0][0]
        ) - 1,
        2
    )

    return predicted_ppm

print(predict_phosphate(81.93, 853.31))