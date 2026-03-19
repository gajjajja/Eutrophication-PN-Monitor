#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x3F, 16, 2);

// Global Variables
float p0 = 0, n0 = 0;       // Calibration zeros
float p_raw = 0, n_raw = 0; // Last measured raw values
float p_ppm = 0, n_ppm = 0; // Values returned from Python

const int LED_PO4 = 10;
const int LED_NO3 = 9;
const int PHOTODIODE_PO4 = A1;
const int PHOTODIODE_NO3 = A0;
const int BUTTON_SCROLL = 2;
const int BUTTON_SELECT = 3;

int menuMode = 1; // 0: Scan PO4, 1: Scan NO3, 2: Send to Computer

void setup()
{
    Serial.begin(9600);
    pinMode(LED_PO4, OUTPUT);
    pinMode(LED_NO3, OUTPUT);
    pinMode(BUTTON_SCROLL, INPUT_PULLUP);
    pinMode(BUTTON_SELECT, INPUT_PULLUP);

    lcd.init();
    lcd.backlight();

    lcd.print(F("Ready to"));
    lcd.setCursor(0, 1);
    lcd.print(F("Calibrate -> SEL"));

    while (digitalRead(BUTTON_SELECT))
        ;
    delay(400);

    // Initial Calibration
    lcd.clear();
    lcd.print(F("Calib Phos..."));
    p0 = captureRaw(LED_PO4, PHOTODIODE_PO4);

    lcd.clear();
    lcd.print(F("Calib Nitr..."));
    n0 = captureRaw(LED_NO3, PHOTODIODE_NO3);

    lcd.clear();
    lcd.print(F("READY"));
    delay(1000);
    updateLCD();
}

void loop()
{
    // Check for Python handshake if computer is connected
    if (Serial.available() > 0)
    {
        String req = Serial.readStringUntil('\n');
        if (req == "SYNC")
        {
            sendDataToPC();
        }
    }

    if (!digitalRead(BUTTON_SCROLL))
    {
        menuMode = (menuMode + 1) % 3;
        updateLCD();
        delay(400);
    }

    if (!digitalRead(BUTTON_SELECT))
    {
        delay(400);
        executeMenu();
    }
}

void updateLCD()
{
    lcd.clear();
    if (menuMode == 0)
        lcd.print(F("Scan PO4"));
    else if (menuMode == 1)
        lcd.print(F("Scan NO3"));
    else if (menuMode == 2)
        lcd.print(F("Send to Computer"));
}

void executeMenu()
{
    if (menuMode == 0)
    {
        lcd.clear();
        lcd.print(F("Scanning PO4..."));
        p_raw = captureRaw(LED_PO4, PHOTODIODE_PO4);
        lcd.setCursor(0, 1);
        lcd.print(F("Saved Raw."));
    }
    else if (menuMode == 1)
    {
        lcd.clear();
        lcd.print(F("Scanning NO3..."));
        n_raw = captureRaw(LED_NO3, PHOTODIODE_NO3);
        lcd.setCursor(0, 1);
        lcd.print(F("Saved Raw."));
    }
    else if (menuMode == 2)
    {
        lcd.clear();
        lcd.print(F("Connecting..."));
        sendDataToPC();
    }
}

float captureRaw(int led, int pd)
{
    analogWrite(led, 255);
    delay(200);

    const int numSamples = 50;
    float samples[numSamples];

    // Warmup
    for (int i = 0; i < 20; i++)
    {
        analogRead(pd);
        delay(5);
    }

    // Collect
    float sum = 0;
    for (int i = 0; i < numSamples; i++)
    {
        samples[i] = analogRead(pd);
        sum += samples[i];
        delay(10);
    }
    float avg = sum / numSamples;

    // Basic Outlier Filter (Normalizing to average if > 15% dev)
    sum = 0;
    for (int i = 0; i < numSamples; i++)
    {
        if (samples[i] > avg * 1.15 || samples[i] < avg * 0.85)
        {
            samples[i] = avg;
        }
        sum += samples[i];
    }

    digitalWrite(led, LOW);
    return sum / numSamples;
}

void sendDataToPC()
{
    // Format: P0,N0,PRAW,NRAW
    Serial.print(p0);
    Serial.print(",");
    Serial.print(n0);
    Serial.print(",");
    Serial.print(p_raw);
    Serial.print(",");
    Serial.println(n_raw);

    // Wait for response: PO4_PPM,NO3_PPM
    while (Serial.available() == 0)
        ;
    String results = Serial.readStringUntil('\n');

    int commaIndex = results.indexOf(',');
    if (commaIndex != -1)
    {
        p_ppm = results.substring(0, commaIndex).toFloat();
        n_ppm = results.substring(commaIndex + 1).toFloat();
        displayResults();
    }
}

void displayResults()
{
    bool toggle = true;
    lcd.clear();
    lcd.print(F("Push SEL to Exit"));
    delay(1000);

    while (digitalRead(BUTTON_SELECT))
    {
        lcd.clear();
        if (toggle)
        {
            lcd.print(F("PO4: "));
            lcd.print(p_ppm);
            lcd.setCursor(0, 1);
            if (p_ppm >= 0.03)
                lcd.print(F("Eutrophic"));
            else
                lcd.print(F("Oligotrophic"));
        }
        else
        {
            lcd.print(F("NO3: "));
            lcd.print(n_ppm);
            lcd.setCursor(0, 1);
            if (n_ppm >= 1.0)
                lcd.print(F("Eutrophic"));
            else
                lcd.print(F("Oligotrophic"));
        }
        toggle = !toggle;
        delay(2000);
    }
    updateLCD();
}
