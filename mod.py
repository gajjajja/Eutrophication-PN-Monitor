#import serial
#import time
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
from sklearn import metrics
import joblib
import matplotlib.pyplot as plt
from eutrocalibration import PhosphateCalibrator, NitrateCalibrator
from scipy.interpolate import interp1d



'''
p_data = PhosphateCalibrator(3)
p_data.add_calibration(95.02, 828.48) #Add data points
p_data.add_calibration(92, 934.67)
p_data.add_calibration(99, 476.85)
p_data.add_calibration(72.9, 369.49)
p_data.add_calibration(120.17, 807.31)
p_data.add_calibration(111.8, 791.68)
p_data.add_calibration(106.5, 768.25)
p_data.add_calibration(90.5, 678.25)
p_data.add_calibration(120.38, 808.45)
p_data.add_calibration(83.88, 800.94)
p_data.add_calibration(57.89, 793.96)
p_data.add_calibration(81.93, 853.31) 

p_data.compile_data()

p_data.plot()


X_p = p_data.x
y_p = p_data.y

phos_model =  LinearRegression()
phos_model.fit(X_p, np.log(y_p))

print(f'Phosphate R2: {metrics.r2_score(np.log(y_p), phos_model.predict(X_p))}')

joblib.dump(phos_model, 'phosphate_model.pkl')
'''

n_data = NitrateCalibrator(70)
n_data.add_calibration(68.01, 753.99)
n_data.add_calibration(66.94, 702.09)
n_data.add_calibration(65.03, 693.34)
n_data.add_calibration(82.0, 714.58)
n_data.add_calibration(80.0, 751.77)
n_data.add_calibration(76.00, 718.29)
n_data.add_calibration(68.85, 705.29)
n_data.add_calibration(68.99, 761.41)
n_data.add_calibration(93.00, 748.66)
n_data.add_calibration(89.00, 666.78)
n_data.add_calibration(98.08, 726.13)

n_data.compile_data()

n_data.plot()

X_n = n_data.x
y_n = n_data.y

nitr_model =  LinearRegression()
nitr_model.fit(X_n, np.log(y_n)) 

print(f'Nitrate R2: {metrics.r2_score(np.log(y_n), nitr_model.predict(X_n))}')

print(np.exp(nitr_model.predict([[90.65, 1023]])[0])-1)


#joblib.dump(nitr_model, 'nitrate_model.pkl')