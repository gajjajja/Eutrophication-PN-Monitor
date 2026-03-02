#import serial
#import time
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
from sklearn import metrics
import joblib
from eutrocalibration import PhosphateCalibrator, NitrateCalibrator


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