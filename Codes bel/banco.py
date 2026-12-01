import mysql.connector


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