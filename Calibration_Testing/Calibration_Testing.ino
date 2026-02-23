#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x3F, 16, 2);

bool mode = 1;  //0 = PO4, 1 = NO3

const int PD_PO4 = A1;
const int PD_NO3 = A0;

const int LED_PO4 = 10;
const int LED_NO3 = 9;

const int BUTTON_SCROLL = 2;
const int BUTTON_SELECT = 3;

void setup() {
  Serial.begin(9600);
  lcd.init();
  lcd.backlight();
  pinMode(BUTTON_SCROLL, INPUT_PULLUP);
  pinMode(BUTTON_SELECT, INPUT_PULLUP);
}
void loop() {
  if (!digitalRead(BUTTON_SCROLL)) {
    mode = !mode;
    delay(350);

    lcd.clear();
    lcd.print(mode ? F("Measure NO3") : F("Measure PO4"));
  }

  if (!digitalRead(BUTTON_SELECT)) {
    if (mode) {
      lcd.clear();
      lcd.print(F("Measuring"));

      Serial.print("N");

      readADC(PD_NO3);    

    } else {
      lcd.clear();
      lcd.print(F("Measuring"));

      Serial.print("P");
      
      readADC(PD_PO4);

    }
  }

  if (Serial.available() > 0) {
    String incoming = Serial.readStringUntil('\n');

    lcd.clear();
    lcd.print(incoming);

    while(digitalRead(BUTTON_SELECT) == HIGH);
    delay(350);
  }
}

void readADC(int pin){

  const int samples = 100;
  Serial.print(":");

  for (int i = 0; i < 15; i++){
    analogRead(pin);
    delay(10);
  }

  for (int i = 0; i < samples; i++){
    Serial.print(analogRead(pin));
    if (i < samples - 1) {Serial.print(",");}
  }

  Serial.print("\n");
}




