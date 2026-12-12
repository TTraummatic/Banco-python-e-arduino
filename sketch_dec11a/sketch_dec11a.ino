#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <SPI.h>
#include <MFRC522.h>

#define SS_PIN 10
#define RST_PIN 9

LiquidCrystal_I2C lcd(0x27, 16, 2);
MFRC522 rfid(SS_PIN, RST_PIN);

String mensagem = "";
String comando = "";

unsigned long tempoAnterior = 0;
unsigned long ultimaLeitura = 0;
int posicao = 0;

void mostrarMensagem() {
  lcd.clear();

  String texto = mensagem;

  while (texto.length() < 32) {
    texto += " ";
  }

  if (texto.length() <= 32) {
    lcd.setCursor(0, 0);
    lcd.print(texto.substring(0, 16));

    lcd.setCursor(0, 1);
    lcd.print(texto.substring(16, 32));
  }

  posicao = 0;
  tempoAnterior = millis();
}

void rolarMensagem() {
  if (mensagem.length() <= 32) {
    return;
  }

  if (millis() - tempoAnterior >= 350) {
    tempoAnterior = millis();

    String texto = mensagem + "                ";

    lcd.setCursor(0, 0);
    lcd.print(texto.substring(posicao, posicao + 16));

    lcd.setCursor(0, 1);
    lcd.print(texto.substring(posicao + 16, posicao + 32));

    posicao++;

    if (posicao >= mensagem.length()) {
      posicao = 0;
    }
  }
}

void receberComando(String dado) {
  dado.trim();

  if (dado.startsWith("LED;")) {
    int separador = dado.indexOf(';', 4);

    if (separador != -1) {
      int pino = dado.substring(4, separador).toInt();
      int estado = dado.substring(separador + 1).toInt();

      // pinos 9 a 13 reservados para o RFID
      if (pino >= 2 && pino <= 8) {
        pinMode(pino, OUTPUT);
        digitalWrite(pino, estado == 1 ? HIGH : LOW);
      }
    }
  }

  else if (dado.startsWith("MSG;")) {
    mensagem = dado.substring(4);

    if (mensagem.length() > 0) {
      mostrarMensagem();
    }
  }
}

void lerRFID() {
  if (millis() - ultimaLeitura < 1500) {
    return;
  }

  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) {
    return;
  }

  String uid = "";

  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 0x10) {
      uid += "0";
    }
    uid += String(rfid.uid.uidByte[i], HEX);
  }

  uid.toUpperCase();

  Serial.println("RFID;" + uid);

  rfid.PICC_HaltA();
  rfid.PCD_StopCrypto1();

  ultimaLeitura = millis();
}

void setup() {
  Serial.begin(9600);

  SPI.begin();
  rfid.PCD_Init();

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0, 0);
  lcd.print("Sistema iniciado");

  lcd.setCursor(0, 1);
  lcd.print("Aguardando...");
}

void loop() {
  if (Serial.available() > 0) {
    comando = Serial.readStringUntil('\n');
    receberComando(comando);
  }

  lerRFID();
  rolarMensagem();
}