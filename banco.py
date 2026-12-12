import mysql.connector
import hashlib
import os


class Banco:
    def conectar(self):
        return mysql.connector.connect(
            host='paparella.com.br',
            user='paparell_prof',
            password='@Senai2026',
            database='paparell_iot'
        )

    def criar_tabela(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = """
            CREATE TABLE IF NOT EXISTS leds(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(255) NOT NULL,
                pino INT NULL,
                estado TINYINT(1) NOT NULL DEFAULT 0
            )
        """
        cursor.execute(query)

        query = """
            CREATE TABLE IF NOT EXISTS ultrassom(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                distancia VARCHAR(100) NOT NULL
            )
        """
        cursor.execute(query)

        query = """
            CREATE TABLE IF NOT EXISTS ldr(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                luminosidade VARCHAR(100) NOT NULL
            )
        """
        cursor.execute(query)

        conexao.commit()
        cursor.close()
        conexao.close()

    def set_campo(self, tabela):
        campo = ""

        if tabela == "leds":
            campo = "estado"
        elif tabela == "ultrassom":
            campo = "distancia"
        elif tabela == "ldr":
            campo = "luminosidade"
        elif tabela == "potenciometro":
            campo = "valor"

        return campo

    def inserir_atualizar(self, aluno, valor, tabela):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = f"SELECT id FROM {tabela} WHERE nome = %s"
        cursor.execute(query, (aluno,))
        id = cursor.fetchone()

        campo = self.set_campo(tabela)

        if id:
            query = f"UPDATE {tabela} SET {campo} = %s WHERE id = %s"
            cursor.execute(query, (valor, id[0]))
        else:
            query = f"INSERT INTO {tabela}(nome, {campo}) VALUES(%s, %s)"
            cursor.execute(query, (aluno, str(valor)))

        conexao.commit()
        cursor.close()
        conexao.close()

    def listar(self, aluno, tabela):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = f"SELECT * FROM {tabela} WHERE nome = %s"
        cursor.execute(query, (aluno,))

        dados = cursor.fetchall()
        resultado = None

        for d in dados:
            resultado = d[2]
            break

        cursor.close()
        conexao.close()

        return resultado

    def listar_todos(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = "SELECT nome, pino, estado FROM leds ORDER BY id"
        cursor.execute(query)

        dados = cursor.fetchall()

        cursor.close()
        conexao.close()

        return dados

    def ligar_todos(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("UPDATE leds SET estado = 1")

        conexao.commit()
        cursor.close()
        conexao.close()

    def desligar_todos(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("UPDATE leds SET estado = 0")

        conexao.commit()
        cursor.close()
        conexao.close()

    def criar_tabela_mensagens(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = """
            CREATE TABLE IF NOT EXISTS mensagens(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                mensagem TEXT NOT NULL,
                exibida TINYINT(1) NOT NULL DEFAULT 0,
                data_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """

        cursor.execute(query)

        conexao.commit()
        cursor.close()
        conexao.close()

    def buscar_mensagem_pendente(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = """
            SELECT id, nome, mensagem
            FROM mensagens
            WHERE exibida = 0
            ORDER BY id ASC
            LIMIT 1
        """

        cursor.execute(query)
        resultado = cursor.fetchone()

        cursor.close()
        conexao.close()

        return resultado

    def marcar_mensagem_exibida(self, id):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = "UPDATE mensagens SET exibida = 1 WHERE id = %s"

        cursor.execute(query, (id,))

        conexao.commit()
        cursor.close()
        conexao.close()
        

    def criar_tabelas_rfid(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cartoes(
                id INT AUTO_INCREMENT PRIMARY KEY,
                uid VARCHAR(20) NOT NULL UNIQUE,
                nome VARCHAR(100) NOT NULL,
                senha_hash CHAR(64) NOT NULL,
                salt CHAR(32) NOT NULL,
                ativo TINYINT(1) NOT NULL DEFAULT 1
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS acessos(
                id INT AUTO_INCREMENT PRIMARY KEY,
                uid VARCHAR(20) NOT NULL,
                nome VARCHAR(100) NULL,
                sucesso TINYINT(1) NOT NULL,
                data_acesso TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conexao.commit()
        cursor.close()
        conexao.close()

    def gerar_hash(self, senha, salt):
        return hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode(),
            bytes.fromhex(salt),
            100_000
        ).hex()

    def contar_cartoes(self):
        conexao = self.conectar()
        cursor = conexao.cursor()

        cursor.execute("SELECT COUNT(*) FROM cartoes")
        total = cursor.fetchone()[0]

        cursor.close()
        conexao.close()

        return total

    def cadastrar_cartao(self, uid, nome, senha):
        salt = os.urandom(16).hex()
        senha_hash = self.gerar_hash(senha, salt)

        conexao = self.conectar()
        cursor = conexao.cursor()

        query = """
            INSERT INTO cartoes(uid, nome, senha_hash, salt)
            VALUES(%s, %s, %s, %s)
        """
        cursor.execute(query, (uid, nome, senha_hash, salt))

        conexao.commit()
        cursor.close()
        conexao.close()

    def buscar_cartao(self, uid):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = """
            SELECT nome, senha_hash, salt, ativo
            FROM cartoes
            WHERE uid = %s
        """
        cursor.execute(query, (uid,))
        resultado = cursor.fetchone()

        cursor.close()
        conexao.close()

        return resultado

    def validar_senha(self, uid, senha):
        cartao = self.buscar_cartao(uid)

        if not cartao:
            return False

        nome, senha_hash, salt, ativo = cartao

        if not ativo:
            return False

        return self.gerar_hash(senha, salt) == senha_hash

    def registrar_acesso(self, uid, nome, sucesso):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = "INSERT INTO acessos(uid, nome, sucesso) VALUES(%s, %s, %s)"
        cursor.execute(query, (uid, nome, int(sucesso)))

        conexao.commit()
        cursor.close()
        conexao.close()

    def listar_acessos(self, limite=20):
        conexao = self.conectar()
        cursor = conexao.cursor()

        query = """
            SELECT data_acesso, uid, nome, sucesso
            FROM acessos
            ORDER BY id DESC
            LIMIT %s
        """
        cursor.execute(query, (limite,))
        dados = cursor.fetchall()

        cursor.close()
        conexao.close()

        return dados