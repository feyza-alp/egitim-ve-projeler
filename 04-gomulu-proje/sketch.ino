
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

#define I2C_ADDR    0x27
#define LCD_COLUMNS 16
#define LCD_LINES   2

LiquidCrystal_I2C lcd(I2C_ADDR, LCD_COLUMNS, LCD_LINES);

const int POT_PIN   = A0;
const int SERVO_PIN = D9;
int lastAngle = -1;

void writeServoAngle(int angle) {
  angle = constrain(angle, 0, 180);
  int pulseUs = map(angle, 0, 180, 500, 2400);
  digitalWrite(SERVO_PIN, HIGH);
  delayMicroseconds(pulseUs);
  digitalWrite(SERVO_PIN, LOW);
  delay(20 - (pulseUs / 1000));
}

void setup() {
  pinMode(SERVO_PIN, OUTPUT);
  pinMode(POT_PIN, INPUT);

  Serial.begin(9600);
  delay(200);
  Serial.println("Program basladi");

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Servo Kontrol");
}

void loop() {
  int raw = analogRead(POT_PIN);
  int angle = map(raw, 0, 1023, 0, 180);

  writeServoAngle(angle);

  if (angle != lastAngle) {
    lastAngle = angle;
    lcd.setCursor(0, 1);
    lcd.print("Aci: ");
    lcd.print(angle);
    lcd.print((char)223);
    lcd.print("   ");
  }
}
