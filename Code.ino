/*
Eutrodecector: Phosphorus-Nitrogen Monitor v94
Atish Anuramchand, Arjun Gajja, Shreehan Pawar

Contains serial monitor output for debugging
Contains PySerial 

Split into 6 functions:
    void setup(): Runs initially- for calibrating.

    void loop(): Runs after setup- contains the menus for selecting whether to scan nitrate or phosphate.

    void scanNO3(): Runs after the "Scan NO3" is selected in loop(). Contains the code to display the ppm on the display.

    void scanPO4(): Runs after the "Scan PO4" is selected in loop(). Contains the code to display the ppm on the display.

    float nitratePPM(x): Is run inside scanNO3. The parameter, float x, is the photodiode reading value. The function returns the ppm value.

    float phosphatePPM(x): Is run inside scanPO4. The parameter, float x, is the photodiode reading value. The function returns the ppm value.

    float readADC(pin): This function contains the code to take a photodiode reading with minimal noise. It first takes a few samples to warm up the photodiodes, then takes 50 samples, finds its median, normalizes  outliers, then returns the average of the photodiode readings. The parameter, int pin, is the pin number the photodiode is connected to.
*/

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x3F, 16, 2);

float p0;
float p10;

float n0;
float n160;

float ppm;

const int LED_PO4 = 10;  //DP 10
const int LED_NO3 = 9;   //DP 9

const int PHOTODIODE_PO4 = A1;  //AP 1
const int PHOTODIODE_NO3 = A0;  //AP 0

const int BUTTON_SCROLL = 2;  //DP 2
const int BUTTON_SELECT = 3;  //DP 3

bool mode = 1;  //0 = PO4, 1 = NO3

void setup() {
  //Debug (Serial Output)
  Serial.begin(9600);
  pinMode(LED_PO4, OUTPUT);              //Sets to output mode
  pinMode(BUTTON_SCROLL, INPUT_PULLUP);  //Sets to input mode but also internal resistor
  pinMode(BUTTON_SELECT, INPUT_PULLUP);

  lcd.init();
  lcd.backlight();

  lcd.clear();
  lcd.print(F("Empty"));
  lcd.setCursor(0, 1);
  lcd.print(F("Spectrometer"));

  while (digitalRead(BUTTON_SELECT))
    ;
  delay(400);

  //Phosphate 0

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(F("Ready to"));  //F() Uses flash memory (where code lives) instead of SRAM (where varibles live) to save memory
  lcd.setCursor(0, 1);
  lcd.print(F("Calibrate -> SEL"));

  while (digitalRead(BUTTON_SELECT))
    ;  //This waits while digitalRead(BUTTON_SELECT) is true. When the button is not pressed, it is high, or true, but when the button is pressed, it becomes low, which alloes it to continue
  delay(400);

  lcd.setCursor(0, 1);
  lcd.clear();
  lcd.print(F("Calibrating"));
  lcd.setCursor(0, 1);
  lcd.print(F("Phosphate..."));

  //Debug
  Serial.println("readADC debugger for PHOSPHATE 0ppm has been activated");

  delay(500);  //Waits 500 ms to account for button bounce
  digitalWrite(LED_PO4, HIGH);
  analogWrite(LED_PO4, 255);

  delay(1000);  //Waits 1 sec
  p0 = readADC(PHOTODIODE_PO4);
  digitalWrite(LED_PO4, LOW);

  //----------------

  //NITRATE 0

  lcd.clear();
  delay(500);
  lcd.print(F("Calibrating"));
  lcd.setCursor(0, 1);
  lcd.print(F("Nitrate..."));

  //while(digitalRead(BUTTON_SELECT));
  delay(400);

  Serial.println("readADC debugger for NITRATE 0ppm has been activated");

  delay(500);
  digitalWrite(LED_NO3, HIGH);
  analogWrite(LED_NO3, 255);

  delay(1000);
  n0 = readADC(PHOTODIODE_NO3);
  digitalWrite(LED_NO3, LOW);

  p10 = 1023;
  n160 = 1023;

  delay(100);
  lcd.clear();
  lcd.print(F("READY FOR USE"));

  delay(1000);
  lcd.clear();
  lcd.print(mode ? F(">Scan NO3") : F(">Scan PO4"));
}

void loop() {
  //Reads scroll button, if off, then switch mode
  if (!digitalRead(BUTTON_SCROLL)) {
    mode = !mode;
    delay(300);

    lcd.clear();
    lcd.print(mode ? F(">Scan NO3") : F(">Scan PO4"));
  }

  //Run the testing
  if (!digitalRead(BUTTON_SELECT)) {
    lcd.clear();
    lcd.print(F("Reading..."));
    if (mode) {

      Serial.println("readADC Debugger for Nitrate activated");

      scanNO3();

    } else {

      //Debug
      Serial.println("readADC Debugger for Phosphate activated");

      scanPO4();
    }
    delay(3500);

    mode = !mode;

    lcd.clear();
    lcd.print(mode ? F(">Scan NO3") : F(">Scan PO4"));
  }

  delay(200);
}

void scanNO3() {
  digitalWrite(LED_NO3, HIGH);
  analogWrite(LED_NO3, 255);
  delay(3000);
  const float rr = readADC(PHOTODIODE_NO3);
  float ppm = nitratePPM(rr);

  delay(500);
  digitalWrite(LED_NO3, LOW);

  lcd.clear();
  lcd.print(F("ppm:"));
  lcd.print(ppm, 1);
  const float AU = (rr > 1 && n0 > 1) ? fabs(log10(n0 / rr)) * 100 : 0;
  lcd.print(" AU ");
  lcd.print(AU, 2);
  lcd.setCursor(0, 1);

  if (ppm >= 1) {
    lcd.print(F("Eutrophic"));
  } else if (ppm >= 0.3) {
    lcd.print(F("Mesotrophic"));
  } else {
    lcd.print(F("Oligotrophic"));
  }
}

void scanPO4() {
  digitalWrite(LED_PO4, HIGH);
  analogWrite(LED_PO4, 255);
  delay(3000);
  const float rr = readADC(PHOTODIODE_PO4);
  const float ppm = phosphatePPM(rr);  //phosphatePPM(rr);

  delay(500);
  digitalWrite(LED_PO4, LOW);

  lcd.clear();
  lcd.print(F("ppm:"));
  lcd.print(ppm, 1);
  const float AU = (rr > 1 && p0 > 1) ? fabs(log10(p0 / rr)) * 100 : 0;
  lcd.print(" AU:");
  lcd.print(AU, 2);
  lcd.setCursor(0, 1);
  if (ppm >= 0.03) {
    lcd.print(F("Eutrophic"));
  } else if (ppm >= 0.01) {
    lcd.print(F("Mesotrophic"));
  } else {
    lcd.print(F("Oligotropic"));
  }
}

float nitratePPM(float x) {
  //Debug output
  Serial.print("\nThe final readADC value for nitrate was: ");
  Serial.println(x);

  Serial.print("N0 (0ppm): ");
  Serial.println(n0);
  Serial.print("N160 (160ppm): ");
  Serial.println(n160);

  //Calculate expected n40 based on observation: 40ppm is ~450 higher than n0
  const float n40 = n0 + 450.0;

  Serial.print("Expected N40 (40ppm): ");
  Serial.println(n40);

  //Piecewise linear interpolation
  float ppm;

  if (x <= n40) {
    // Between 0ppm and 40ppm
    ppm = 40.0 * (x - n0) / (n40 - n0);
  } else {
    // Between 40ppm and 160ppm
    ppm = 40.0 + 120.0 * (x - n40) / (n160 - n40);
  }

  Serial.print("Calculated ppm: ");
  Serial.println(ppm);

  return constrain(ppm, 0.0, 160.0);
}

float phosphatePPM(float x) {
  //Debug output
  Serial.print("\nThe final readADC value for phosphate was: ");
  Serial.println(x);

  Serial.print("P0 (0ppm): ");
  Serial.println(p0);
  Serial.print("P10 (10ppm): ");
  Serial.println(p10);

  //Calculate expected p0.3 based on observation: 0.3ppm is ~10x higher than p0
  const float mpValue = 0.3;
  const float midpoint = p0 * 10;

  Serial.print("Expected P");
  Serial.print(mpValue);
  Serial.print(" (");
  Serial.print(mpValue);
  Serial.print(" ppm): ");
  Serial.println(midpoint);

  //Piecewise linear interpolation
  float ppm;

  if (x <= midpoint) {
    //Between 0ppm and 0.1ppm
    ppm = mpValue * (x - p0) / (midpoint - p0);
  } else {
    //Between 0.1ppm and 10ppm
    ppm = mpValue + 9.75 * (x - midpoint) / (p10 - midpoint);
  }

  Serial.print("Calculated ppm: ");
  Serial.println(ppm);

  return constrain(ppm, 0.0, 10.0);
}

//--------------------------
float readADC(int pin) {
  //Serial Debugging
  Serial.println("\nreadADC Debugging");
  Serial.println("the raw photodiode values will now be displayed: ");

  long sum = 0;  //long integer is larger than normal integer, useful for the sum
  const int samples = 50;
  int readings[samples];

  //Photodiode Warmup
  for (int i = 0; i < 15; i++) {
    analogRead(pin);
    delay(1);
  }

  //Store it in a list
  for (int i = 0; i < samples; i++) {
    readings[i] = analogRead(pin);

    //Debug by displaying the raw photodiode values to diagnose the issue
    Serial.println(readings[i]);
  }


  //Bubble sort the list
  for (int i = 0; i < samples - 1; i++) {
    for (int j = 0; j < samples - i - 1; j++) {
      if (readings[j] > readings[j + 1]) {
        int temp = readings[j];
        readings[j] = readings[j + 1];
        readings[j + 1] = temp;
      }
    }
  }

  //Median and bounds
  const float median = readings[samples / 2];

  //Diagnose by displaying the median value to check if bubble sort worked
  Serial.print("Median for the reading:");
  Serial.print(median);
  Serial.print("\n");

  const float BOUND = 0.15;
  const float UPPER_BOUND = (1.0 + BOUND) * median;
  const float LOWER_BOUND = (1.0 - BOUND) * median;

  //Normalize and sum
  for (int i = 0; i < samples; i++) {
    if (readings[i] < LOWER_BOUND || readings[i] > UPPER_BOUND) {
      readings[i] = median;
    }

    sum += readings[i];
  }

  return (float)sum / samples;
}