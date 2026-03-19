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


p_model = PhosphateCalibrator(3)
p_model.add_calibration(95.02, 828.48)
p_model.add_calibration(92, 934.67)
p_model.add_calibration(99, 476.85)
p_model.add_calibration(72.9, 369.49)
p_model.add_calibration(120.17, 807.31)
p_model.add_calibration(111.8, 791.68)
p_model.add_calibration(106.5, 768.25)
p_model.add_calibration(90.5, 678.25)
p_model.add_calibration(120.38, 808.45)
p_model.add_calibration(83.88, 800.94)
p_model.add_calibration(57.89, 793.96)
p_model.add_calibration(81.93, 853.31) 

p_model.compile_data()

p_model.train()

print(f'Phosphate R2: {p_model.accuracy()}')

print(f'Phosphate Prediction: {p_model.predict(99.03)}')

joblib.dump(p_model.model, 'phosphate_model.pkl')


n_model = NitrateCalibrator(70)
'''n_model.add_calibration(68.01, 753.99)
n_model.add_calibration(66.94, 702.09)
n_model.add_calibration(65.03, 693.34)
n_model.add_calibration(82.0, 714.58)
n_model.add_calibration(80.0, 751.77)
n_model.add_calibration(76.00, 718.29)
n_model.add_calibration(68.85, 705.29)
n_model.add_calibration(68.99, 761.41)
n_model.add_calibration(93.00, 748.66)
n_model.add_calibration(89.00, 666.78)
n_model.add_calibration(98.08, 726.13)
n_model.add_calibration(98.85, 635.53)
n_model.add_calibration(99.36, 646.65)'''

n_model.add_calibration(129, 549.44)
n_model.add_calibration(145.31, 573.69)
n_model.add_calibration(143.85, 572.40)
n_model.add_calibration(139.97, 523.79)
n_model.add_calibration(132.83, 541.06)
n_model.add_calibration(131.06, 481.20)
n_model.add_calibration(136.54, 438.70)
n_model.add_calibration(138.25, 490.17)
n_model.add_calibration(127.89, 473.29)
n_model.add_calibration(123.00, 476.20)


n_model.compile_data()

n_model.train()

print(f'Nitrate R2: {n_model.accuracy()}')

print(f'Nitrate Prediction: {n_model.predict(99.03)}')

joblib.dump(n_model.model, 'nitrate_model.pkl')