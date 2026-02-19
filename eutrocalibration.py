import pandas as pd

class Calibration:
    max_ppm = None

    def __init__(self):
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
