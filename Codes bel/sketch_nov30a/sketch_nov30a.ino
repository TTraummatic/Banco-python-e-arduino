#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

String mensagem = "";
String comando = "";

unsigned long tempoAnterior = 0;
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

      if (pino >= 2 && pino <= 13) {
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

void setup() {
  Serial.begin(9600);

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

  rolarMensagem();
}
