import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
from sklearn.linear_model import LinearRegression
from sklearn import metrics

import warnings

warnings.filterwarnings("ignore", category=UserWarning)

class Calibration:
    max_ppm = None

    def __init__(self, mpa):
        self.mpa = mpa
        self.cals = []
        self.ds = None
        self.x_val = None
        self.y_val = None
    

    @property
    def column_max(self):
        return f'{self.max_ppm}ppm'
    
    def add_calibration(self, p0, mp, pmax = 1023):
        self.cals.append([p0, mp, pmax])
    
    def compile_data(self):
        columns = ['0ppm', 'mp', self.column_max]
        self.ds = pd.DataFrame(self.cals, columns= columns)
        self.x_val = None
        self.y_val = None
    
    @property
    def x(self):
        if self.x_val is None and self.ds is not None:
            self.x_val = self.ds[['0ppm', self.column_max]]
        
        elif self.ds is None:
            raise ValueError("Data not compiled. Call compile_data() first.")
        
        return self.x_val
    
    @property
    def y(self):
        if self.y_val is None and self.ds is not None:
            self.y_val = self.ds['mp']

        elif self.ds is None:
            raise ValueError("Data not compiled. Call compile_data() first.")
        
        return self.y_val
    
    @property
    def plot_ds(self):
        if self.ds is None:
            raise ValueError("Data not compiled. Call compile_data() first.")
        
        data = self.ds.rename(columns={'mp': self.mpa, '0ppm': 0, self.column_max: self.max_ppm})
        data = data.reset_index().rename(columns={'index': 'row_id'})
        data_long = data.melt(id_vars='row_id', 
                  value_vars=[0, self.mpa, self.max_ppm], 
                  var_name='x_value', 
                  value_name='y_value')
        return data_long
    
    def __str__(self):
        format = str()
        num = 0
        for i in self.cals:
            num+=1
            format = format+f"Data Entry {num}: 0ppm = {i[0]}, {self.column_max} = {i[2]}, mp = {i[1]}\n"
        if self.ds is None: 
            format = format+"\nHas not been compiled"
        
        if self.x_val is None or self.y_val is None:
            format = format+"The "
            if self.x_val is None: 
                format = format + "x "
            if self.x_val is None and self.y_val is None: 
                format = format + "and "
            if self.y_val is None: 
                format = format + "y "
            format = format + "value have not been split for training."

        return format
    
    def plot(self):
        data_long = self.plot_ds
        plt.figure(figsize=(8, 5))

        for label, grp in data_long.groupby('row_id'):
            grp = grp.sort_values('x_value')
            
            # Force the values to floats to ensure np.log works correctly
            x = grp['x_value'].values.astype(float)
            y = grp['y_value'].values.astype(float)
            
            # Ensure no zeros or negatives are passed to the log function
            # You can filter them or add a tiny offset
            # 1. Transform x to log-space (handling zeros)
            # 1e-9 is a safe offset for ppm data
            x_safe = np.where(x <= 0, 1e-9, x)
            log_x = np.log(x_safe)
            
            # 2. Use 'quadratic' interpolation in log-space for smoothness
            # This creates a curved line that hits every point exactly
            interp_func = interp1d(log_x, y, kind='linear', fill_value="extrapolate")
            
            # 3. Create a smooth range for plotting
            x_smooth = np.linspace(x_safe.min(), x_safe.max(), 500)
            log_x_smooth = np.log(x_smooth)
            
            y_smooth = interp_func(log_x_smooth)
            
            plt.plot(x_smooth, y_smooth, label=f'Row {label}')
            plt.scatter(x, y, s=40)

        plt.xlabel('Concentration (ppm)')
        plt.ylabel('Raw Value')
        plt.title('Log-Interpolated Calibration Curves')
        plt.legend()
        plt.grid(True)
        plt.show()

    def train(self):
        if self.ds is None:
            raise ValueError("Data not compiled. Call compile_data() first.")
        
        X = self.x
        y = self.y

        model = LinearRegression()
        model.fit(X, np.log(y))

        self.model = model
        return model
    
    def accuracy(self):
        if not hasattr(self, 'model'):
            raise ValueError("Model not trained. Call train() first.")
        
        return metrics.r2_score(np.log(self.y), self.model.predict(self.x))
        
        return abs(self.mpa - self.last_prediction)
    
    def predict(self, zero, full = 1023):
        if not hasattr(self, 'model'):
            raise ValueError("Model not trained. Call train() first.")
        
        self.last_prediction = np.exp(self.model.predict([[zero, full]]))[0]
        return self.last_prediction

class PhosphateCalibrator(Calibration):
    max_ppm = 10

    def plot(self):
        data_long = self.plot_ds
        plt.figure(figsize=(8, 5))

        for label, grp in data_long.groupby('row_id'):
            grp = grp.sort_values('x_value')
            
            # Force the values to floats to ensure np.log works correctly
            x = grp['x_value'].values.astype(float)
            y = grp['y_value'].values.astype(float)
            
            # Ensure no zeros or negatives are passed to the log function
            # You can filter them or add a tiny offset
            # 1. Transform x to log-space (handling zeros)
            # 1e-9 is a safe offset for ppm data
            x_safe = np.where(x <= 0, 1e-9, x)
            log_x = np.log(x_safe)
            
            # 2. Use 'quadratic' interpolation in log-space for smoothness
            # This creates a curved line that hits every point exactly
            interp_func = interp1d(log_x, y, kind='quadratic', fill_value="extrapolate")
            
            # 3. Create a smooth range for plotting
            x_smooth = np.linspace(x_safe.min(), x_safe.max(), 500)
            log_x_smooth = np.log(x_smooth)
            
            y_smooth = interp_func(log_x_smooth)
            
            plt.plot(x_smooth, y_smooth, label=f'Row {label}')
            plt.scatter(x, y, s=40)

        plt.xlabel('Concentration (ppm)')
        plt.ylabel('Raw Value')
        plt.title('Log-Interpolated Calibration Curves')
        plt.legend()
        plt.grid(True)
        plt.show()

class NitrateCalibrator(Calibration):
    max_ppm = 160