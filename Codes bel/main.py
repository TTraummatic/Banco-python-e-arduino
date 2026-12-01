import serial
import time
from banco import Banco
import threading

porta = "COM4"
velocidade = 9600
intervalo = 1

bd = Banco()
parar = threading.Event()
trava_serial = threading.Lock()


def enviar_arduino(arduino, comando):
    with trava_serial:
        arduino.write((comando + "\n").encode())


def sincronizar(arduino):
    dados = bd.listar_todos()

    for nome, pino, estado in dados:
        if pino is not None:
            enviar_arduino(
                arduino,
                f"LED;{pino};{int(estado)}"
            )


def verificar_mensagens(arduino):
    while not parar.is_set():
        try:
            dados = bd.buscar_mensagem_pendente()

            if dados:
                id_mensagem, nome, mensagem = dados

                texto = f"{nome}: {mensagem}"

                print(f"\nNova mensagem de {nome}:")
                print(mensagem)

                enviar_arduino(
                    arduino,
                    f"MSG;{texto}"
                )

                bd.marcar_mensagem_exibida(id_mensagem)

                tempo = max(8, min(60, len(texto) * 0.35))

                parar.wait(tempo)

            else:
                parar.wait(intervalo)

        except Exception as error:
            print(f"Erro ao verificar mensagens: {error}")
            parar.wait(3)


def menu():
    print("\n========== MENU ==========")
    print("1 - Ligar todos os LEDs")
    print("2 - Desligar todos os LEDs")
    print("3 - Consultar usuários")
    print("4 - Sair")

    return input("Escolha uma opção: ")


def principal():
    bd.criar_tabela()
    bd.criar_tabela_mensagens()

    arduino = serial.Serial(
        porta,
        velocidade,
        timeout=1
    )

    time.sleep(2)

    sincronizar(arduino)

    thread_mensagens = threading.Thread(
        target=verificar_mensagens,
        args=(arduino,)
    )

    thread_mensagens.start()

    try:
        while True:
            opcao = menu()

            match opcao:
                case "1":
                    bd.ligar_todos()
                    sincronizar(arduino)

                    print("Todos os LEDs ligados!")

                case "2":
                    bd.desligar_todos()
                    sincronizar(arduino)

                    print("Todos os LEDs desligados!")

                case "3":
                    dados = bd.listar_todos()

                    for nome, pino, estado in dados:
                        print(
                            f"Nome: {nome} | "
                            f"Pino: {pino} | "
                            f"Estado: {estado}"
                        )

                case "4":
                    break

                case _:
                    print("Opção inválida!")

    finally:
        parar.set()
        thread_mensagens.join()
        arduino.close()

        print("Encerrando programa")


if __name__ == "__main__":
    principal()