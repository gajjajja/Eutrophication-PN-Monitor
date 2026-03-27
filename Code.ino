/*
Eutrodecector: Phosphorus-Nitrogen Monitor v94
Atish Anuramchand, Arjun Gajja, Shreehan Pawar
*/

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x3F, 16, 2);

// Define global variables

float p0;
float p10 = 1023.00;

float n0;
float n160 = 1023.00;

const int LED_PO4 = 10;
const int LED_NO3 = 9;

const int PHOTODIODE_PO4 = A1;
const int PHOTODIODE_NO3 = A0;

const int BUTTON_SCROLL = 2;
const int BUTTON_SELECT = 3;

bool mode = 1; // 0 = PO4, 1 = NO3

void setup()
{
    // Begin serial monnitor
    Serial.begin(9600);

    // Initialize LEDs and Buttons
    pinMode(LED_PO4, OUTPUT);
    pinMode(LED_NO3, OUTPUT);
    pinMode(BUTTON_SCROLL, INPUT_PULLUP);
    pinMode(BUTTON_SELECT, INPUT_PULLUP);

    // Initialize LCD
    lcd.init();
    lcd.backlight();
    lcd.clear();

    // Start Calibtation:
    lcd.print(F("Empty"));
    lcd.setCursor(0, 1);
    lcd.print(F("Spectrometer"));

    while (digitalRead(BUTTON_SELECT))
        ;
    delay(400);

    lcd.clear();
    lcd.print(F("Ready to"));
    lcd.setCursor(0, 1);
    lcd.print(F("Calibrate -> SEL"));

    while (digitalRead(BUTTON_SELECT))
        ;
    delay(400);

    // Calibrate PO4
    lcd.clear();
    lcd.print(F("Calibrating"));
    lcd.setCursor(0, 1);
    lcd.print(F("Phosphate..."));

    p0 = readADC(LED_PO4, PHOTODIODE_PO4, 2);
    delay(100);

    // Calibrate NO3
    lcd.clear();
    lcd.print(F("Calibrating"));
    lcd.setCursor(0, 1);
    lcd.print(F("Nitrate..."));

    n0 = readADC(LED_NO3, PHOTODIODE_NO3, 2);
    delay(100);

    // Ready for Use
    lcd.clear();
    lcd.print(F("READY FOR USE"));

    delay(1250);

    // Display Scan Options
    lcd.clear();
    lcd.print(mode ? F("Scan NO3") : F("Scan PO4"));
}

void loop()
{
    if (!digitalRead(BUTTON_SCROLL))
    {
        delay(400);
        lcd.clear();
        mode = !mode;
        lcd.print(mode ? F("Scan NO3") : F("Scan PO4"));
    }

    if (!digitalRead(BUTTON_SELECT))
    {
        delay(400);
        if (mode)
        {
            scanNO3();
        }
        else
        {
            scanPO4();
        }

        while (digitalRead(BUTTON_SELECT))
            ;
        delay(400);
        lcd.clear();

        mode = !mode;
        lcd.print(mode ? F("Scan NO3") : F("Scan PO4"));
    }

    delay(200);
}

void scanNO3()
{
    lcd.clear();
    lcd.print(F("Scanning..."));

    readADC(LED_NO3, PHOTODIODE_NO3, 1);
}

void scanPO4()
{
    lcd.clear();
    lcd.print(F("Scanning..."));

    readADC(LED_PO4, PHOTODIODE_PO4, 0);
}

float readADC(int led, int photodiode, int type)
{ // type: 0 = PO4, 1 = NO3, 2 = Calibration
    analogWrite(led, 255);
    delay(100);

    const int samples = 100;
    if (type == 0)
    {
        Serial.print("P");
        Serial.print(p0);
    }
    else if (type == 1)
    {
        Serial.print("N");
        Serial.print(n0);
    }
    else
    {
        Serial.print("C");
    }

    Serial.print(":");

    // Photodiode warmup
    for (int i = 0; i < 20; i++)
    {
        analogRead(photodiode);
        delay(10);
    }

    // Measure and send to serial monitor for python code

    for (int i = 0; i < samples; i++)
    {
        Serial.print(analogRead(photodiode));
        if (i != samples - 1)
        {
            Serial.print(",");
        }
        delay(10);
    }

    Serial.print("\n");

    digitalWrite(led, LOW);

    // Wait for python code to process data and send back the data
    while (Serial.available() == 0)
        ;

    String incoming = Serial.readStringUntil('\n');

    if (type == 2)
    {
        return incoming.toFloat();
    }
    else
    {
        float ppm = incoming.toFloat();

        lcd.clear();

        lcd.print(F("ppm: "));
        lcd.print(incoming);

        lcd.setCursor(0, 1);

        if (type == 0)
        {
            if (ppm >= 0.03)
            {
                lcd.print(F("Eutrophic"));
            }
            else if (ppm >= 0.01)
            {
                lcd.print(F("Mesotrophic"));
            }
            else
            {
                lcd.print(F("Oligotrophic"));
            }
        }
        else if (type == 1)
        {
            if (ppm >= 1.0)
            {
                lcd.print(F("Eutrophic"));
            }
            else if (ppm >= 0.3)
            {
                lcd.print(F("Mesotrophic"));
            }
            else
            {
                lcd.print(F("Oligotrophic"));
            }
        }
        return 0.0;
    }
}