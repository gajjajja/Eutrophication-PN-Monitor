# Eutrodetector: A Eutrophication Phosphorus-Nitrogen Monitor

## Features: 
  - Precise curves that model photodiode-to-ppm amount for both phosphate and nitrate, based on API kits
  - A python based regressor that creates curves for the most accurate predicitons
  - Support for an intuitive 2-button interface on the machine for precise and accurate navigation using C++ (arduino)
  - Optional C++-only version of the code when you do not have your computer

## Creation
*Add steps for building the machine here*

## Installation and Setup

Prerequisites: conda, python (3.8+), Arduino IDE

Clone the repository 
```
git clone https://github.com/gajjajja/Eutrophication-PN-Monitor
cd Eutrophication-PN-Monitor
```

Create python environment

```
conda create -n Eutrophication-P-N
conda activate
```

Install requirements

```
pip install pandas numpy pyserial joblib scikit-learn
```

Calibrate the code

*Bash/Zsh*
```
nano mod.py
```

*MS_DOS*
```
edit mod.py
```
