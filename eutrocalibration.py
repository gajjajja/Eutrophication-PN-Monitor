import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline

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
    
    def plot(self):
        data_long = self.plot_ds
        plt.figure(figsize=(8, 5))

        for label, grp in data_long.groupby('row_id'):
            grp = grp.sort_values('x_value')
            
            x = grp['x_value'].values
            y = grp['y_value'].values
            
            x_smooth = np.linspace(x.min(), x.max(), 200)
            
            spline = make_interp_spline(x, y, k=2) # k=2 for quadratic curve
            y_smooth = spline(x_smooth)
            
            plt.plot(x_smooth, y_smooth, label=f'Row {label}')

            plt.scatter(x, y, s=40)

        plt.xlabel('Concentration (ppm)')
        plt.ylabel(f'Raw Value')
        plt.title(f'Calibration Curves')
        plt.legend()
        plt.grid()
        plt.show()
    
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
    

class PhosphateCalibrator(Calibration):
    max_ppm = 10

class NitrateCalibrator(Calibration):
    max_ppm = 160
