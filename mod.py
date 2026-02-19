import serial
import time
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn import metrics
import seaborn as sns
import matplotlib.pyplot as plt
import joblib
from eutrocalibration import PhosphateCalibrator, NitrateCalibrator


p_data = PhosphateCalibrator()
p_data.add_calibration() #Add data points

p_data.compile_data()

X_p = p_data.x
y_p = p_data.y

phos_model =  LinearRegression()
phos_model.fit(X_p, y_p)

print(f'Phosphate R2: {metrics.r2_score(y_p, phos_model.predict(X_p))}')

joblib.dump(phos_model, 'phosphate_model.pkl')



'''
n_data = {
    '0ppm': [],
    'mppm': [],
    '160ppm': [1023, 1023, 1023, 1023]
}

nitr_ds = pd.DataFrame(n_data)

X_n = nitr_ds[['0ppm', '160ppm']]

y_n = nitr_ds.drop(
    ['0ppm', '160ppm'],
    axis = 1
)

nitr_model = LinearRegression()

nitr_model.fit(X_n, y_n)
'''