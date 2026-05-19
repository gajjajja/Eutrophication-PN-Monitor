# Eutrodetector: A Eutrophication Phosphorus-Nitrogen Monitor

## Features: 
  - Precise curves that model photodiode-to-ppm amount for both phosphate and nitrate, based on API kits and utilizing the Beer-Lambert law
  - A python based regressor that creates curves for the most accurate predicitons
  - Support for an intuitive 2-button interface on the machine for precise and accurate navigation using C++ (arduino)
  - Optional version for field use without a connected PC- stores on EEPROM and calculates once connected to a PC

## Installation and Setup

Prerequisites: conda, python (3.8+ for usage, 3.10+ for dev), Arduino IDE

Clone the repository 
```
git clone https://github.com/gajjajja/Eutrophication-PN-Monitor
```

Create a blank folder to house all of the code (required for Arduino)
*Linux/MacOS*
```
mv Eutrophication-PN-Monitor eutrocode
mkdir Eutrophication-PN-Monitor
mv eutrocode Eutrophication-PN-Monitor/
cd Eutrophication-PN-Monitor
mv eutrocode Code
cd Code
```
*Windows CMD*
```
move Eutrophication-PN-Monitor eutrocode
mkdir Eutrophication-PN-Monitor
move eutrocode Eutrophication-PN-Monitor\
cd Eutrophication-PN-Monitor
move eutrocode Code
cd Code
```

Environment setup

```
#Create the environment
conda create -n Eutrophication-P-N

#Activate the environment
conda activate Eutrophication-P-N

#Install dependencies
pip install pandas numpy pyserial joblib scikit-learn
```

Calibrate the code

*Linux/MacOS*
```
nano mod.py
```

*Windows*
```
notepad mod
```

## Functions of different directories and files:
Root: This contains the files for actually measuring the ppm
  - **eutrocalibration.py**: Objects for nitrate and phosphate calibration for easy model training
  - **training.py**: Code for calibration and making the midpoint calculation model
  - **Code.ino**: Compule and push to the Arduino
  - **backend.py**: Run in terminal on PC ```python backend.py``` This code is for the simple python computer calculations
  - **backend_csv.py**: Run in terminal on PC ```python backend_csv.py``` This code has the same function as backend.py but also saves the data to a csv
  - **data.csv**: After measuring using backend_csv.py, the data saves to this file
  - **backend_field.py**: Run in terminal on PC ```python backend_field.py``` This is what is used when field testing without a computer. Paired with ```/Field_Testing/Field_Testing.ino```
  - **phosphate_model.pkl** and **nitrate_model.pkl**: Storing the calibration data for predicting the midpoint

  Developer tools:
  - **serial_sim.py**: Simulates an arduino serial through localhost. Run in terminal using ```python serial_sim.py``. Has special functions:
    * ```gen C```: Generates a random calibration message
    * ```gen N 100```: Generates a random nitrate scan with 100 as the zero
    * ```gen N 100```: Generates a random phosphate scan with 100 as the zero
    * ```help```: Shows the protocol reference
    * ```quit```: Closes the localhost
  - **backend_sim.py**: Allows for testing python code but using the serial simulation from ```serial_sim.py``` instead of a connected arduino serial. Run in terminal using ```python backend_sim.py``` _BEFORE_ `serial_sim.py`

/Calibration_Testing: This directory contains the code for testing the raw zero and corresponding raw midpoint samples for phosphate and nitrate. It is vital for calibration. 
  - **Calibration_Testing.ino**: Compile and push to the Arduino
  - **backend.py**: Run in terminal on PC ```python backend.py```

  * *Operation*: Use the select button to read the respective nitrate and phosphate sample, scroll button to choose phosphate or nitrate. It sends the raw photodiodes to the computer via serial then returns them to the machine to display on the LCD. These values are what will be inputted for calibration