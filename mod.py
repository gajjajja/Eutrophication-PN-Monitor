#import serial
import time
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn import metrics
import seaborn as sns
import matplotlib.pyplot as plt
#import joblib
from eutrocalibration import PhosphateCalibrator, NitrateCalibrator
import math


p_data = PhosphateCalibrator(3)
p_data.add_calibration(95.02, 828.48) #Add data points
p_data.add_calibration(73.96, 781.75)
p_data.add_calibration(92, 934.67)


p_data.compile_data()

#p_data.plot()


X_p = p_data.x
y_p = p_data.y

phos_model =  LinearRegression()
phos_model.fit(X_p, y_p)

print(f'Phosphate R2: {metrics.r2_score(y_p, phos_model.predict(X_p))}')
#print(phos_model.predict([[101.00, 1023]]))

def predict_phosphate(photodiode_value, p0, p10 = 1023):
    mppm = 3
    predicted_mppm = phos_model.predict([[p0, p10]])[0]

    ppm_for_model = [0, mppm, 10]

    raw_data = {
        "Raw": [p0, predicted_mppm, p10],
        "PPM": [math.log(i + 1) for i in ppm_for_model]
    }
    raw_ds = pd.DataFrame(raw_data)
    X = raw_ds[['Raw']]
    y = raw_ds[['PPM']]
    prediction_mod = LinearRegression()
    prediction_mod.fit(X, y)
    
    predicted_ppm = round(
        math.exp(
            prediction_mod.predict(
                [[photodiode_value]]
            ) [0][0]
        ) - 1,
        2
    )

    return predicted_ppm

print(predict_phosphate(92, 934.67, 1023))

#joblib.dump(phos_model, 'phosphate_model.pkl')