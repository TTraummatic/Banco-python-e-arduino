import serial
import time
import getpass
from banco import Banco
import threading

porta = "COM4"
velocidade = 9600
intervalo = 1
max_tentativas = 3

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


# ---------- RFID ----------

def ler_cartao(arduino, timeout=30):
    """Espera o Arduino enviar 'RFID;UID'. Só a thread principal lê a serial."""
    arduino.reset_input_buffer()
    limite = time.time() + timeout

    while time.time() < limite:
        linha = arduino.readline().decode(errors="ignore").strip()

        if linha.startswith("RFID;"):
            return linha[5:]

    return None


def cadastrar_novo_cartao(arduino):
    print("\nAproxime o cartão que deseja cadastrar...")
    enviar_arduino(arduino, "MSG;Aproxime o novo cartao")

    uid = ler_cartao(arduino)

    if not uid:
        print("Tempo esgotado, nenhum cartão lido.")
        return

    if bd.buscar_cartao(uid):
        print("Esse cartão já está cadastrado!")
        return

    nome = input("Nome do usuário: ").strip()
    senha = getpass.getpass("Defina a senha: ")
    confirmar = getpass.getpass("Confirme a senha: ")

    if not nome or not senha:
        print("Nome e senha são obrigatórios.")
        return

    if senha != confirmar:
        print("As senhas não conferem.")
        return

    bd.cadastrar_cartao(uid, nome, senha)
    print(f"Cartão {uid} cadastrado para {nome}!")


def autenticar(arduino):
    """Retorna o nome do usuário autenticado ou None."""

    # primeiro uso: ainda não há nenhum cartão, cadastra o administrador
    if bd.contar_cartoes() == 0:
        print("Nenhum cartão cadastrado. Cadastre o primeiro (administrador).")
        cadastrar_novo_cartao(arduino)

        if bd.contar_cartoes() == 0:
            return None

    for tentativa in range(1, max_tentativas + 1):
        print("\nAproxime o cartão para entrar...")
        enviar_arduino(arduino, "MSG;Aproxime o cartao")

        uid = ler_cartao(arduino)

        if not uid:
            print("Tempo esgotado.")
            continue

        cartao = bd.buscar_cartao(uid)

        if not cartao or not cartao[3]:
            print("Cartão não cadastrado ou desativado!")
            bd.registrar_acesso(uid, None, False)
            enviar_arduino(arduino, "MSG;Acesso negado")
            continue

        nome = cartao[0]
        senha = getpass.getpass(f"Olá, {nome}. Digite a senha: ")

        if bd.validar_senha(uid, senha):
            bd.registrar_acesso(uid, nome, True)
            enviar_arduino(arduino, f"MSG;Bem-vindo {nome}")
            print(f"Acesso liberado! Bem-vindo, {nome}.")
            return nome

        bd.registrar_acesso(uid, nome, False)
        enviar_arduino(arduino, "MSG;Senha incorreta")
        print(f"Senha incorreta! Tentativa {tentativa}/{max_tentativas}")

    print("Acesso bloqueado.")
    enviar_arduino(arduino, "MSG;Acesso bloqueado")
    return None


def menu():
    print("\n========== MENU ==========")
    print("1 - Ligar todos os LEDs")
    print("2 - Desligar todos os LEDs")
    print("3 - Consultar usuários")
    print("4 - Cadastrar novo cartão")
    print("5 - Ver últimos acessos")
    print("6 - Sair")

    return input("Escolha uma opção: ")


def principal():
    bd.criar_tabela()
    bd.criar_tabela_mensagens()
    bd.criar_tabelas_rfid()

    arduino = serial.Serial(
        porta,
        velocidade,
        timeout=1
    )

    time.sleep(2)

    usuario = autenticar(arduino)

    if not usuario:
        arduino.close()
        return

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
                    cadastrar_novo_cartao(arduino)

                case "5":
                    for data, uid, nome, sucesso in bd.listar_acessos():
                        status = "OK" if sucesso else "NEGADO"
                        print(f"{data} | {uid} | {nome or '-'} | {status}")

                case "6":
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