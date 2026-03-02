#import serial
import time
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn import metrics
import seaborn as sns
import matplotlib.pyplot as plt
#import joblib
from eutrocalibration import PhosphateCalibrator, NitrateCalibrator


p_data = PhosphateCalibrator(0.2)
p_data.add_calibration(114.85, 120.24) #Add data points
p_data.add_calibration(105.00, 110.00)
p_data.add_calibration(121.03, 123.48)

p_data.compile_data()

p_data.plot()

'''
X_p = p_data.x
y_p = p_data.y

phos_model =  LinearRegression()
phos_model.fit(X_p, y_p)

print(f'Phosphate R2: {metrics.r2_score(y_p, phos_model.predict(X_p))}')

#joblib.dump(phos_model, 'phosphate_model.pkl')
'''
