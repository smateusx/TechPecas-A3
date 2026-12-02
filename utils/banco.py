"""SQL do TechPeças. A interface fica em streamlit_app.py e app_pages/."""

import hashlib
from decimal import Decimal

import mysql.connector
import streamlit as st

STATUS_PEDIDO = (
    "Aguardando pagamento",
    "Pago",
    "Em separação",
    "Enviado",
    "Entregue",
    "Cancelado",
)
SEXO = ("Masculino", "Feminino", "Outro", "Prefiro não informar")


def hash_senha(senha):
    """Guarda só o hash. A coluna senha_Cliente não recebe a senha em texto."""
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def guardar_aviso(titulo, corpo):
    st.session_state.aviso = {"titulo": titulo, "corpo": corpo}


def mostrar_aviso():
    aviso = st.session_state.pop("aviso", None)
    if aviso:
        st.success(aviso["corpo"], title=aviso["titulo"])


def _conectar(host, porta, usuario, senha):
    return mysql.connector.connect(
        host=host,
        port=int(porta),
        user=usuario,
        password=senha,
        database="techpecas",
        charset="utf8mb4",
        autocommit=False,
    )


def _credenciais():
    return (
        st.session_state.host,
        int(st.session_state.porta),
        st.session_state.usuario,
        st.session_state.senha_banco,
    )


def _executar_select(host, porta, usuario, senha, sql, params):
    conn = _conectar(host, porta, usuario, senha)
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        linhas = cursor.fetchall()
        cursor.close()
        return linhas
    finally:
        conn.close()


@st.cache_data(ttl="1m", max_entries=64, show_spinner=False)
def _consultar_em_cache(host, porta, usuario, senha, sql, params):
    """Cache da leitura. A escrita chama clear() para o próximo SELECT ver o banco."""
    return _executar_select(host, porta, usuario, senha, sql, params)


def consultar(sql, params=()):
    """SELECT. Devolve uma lista de dicionários."""
    host, porta, usuario, senha = _credenciais()
    return _consultar_em_cache(host, porta, usuario, senha, sql, tuple(params))


def transacao(operacoes):
    """Executa várias instruções e só grava se todas derem certo.

    operacoes é uma lista de (sql, params), ou um callable que recebe o cursor
    e pode usar lastrowid.
    """
    host, porta, usuario, senha = _credenciais()
    conn = _conectar(host, porta, usuario, senha)
    try:
        cursor = conn.cursor()
        if callable(operacoes):
            resultado = operacoes(cursor)
        else:
            resultado = None
            for sql, params in operacoes:
                cursor.execute(sql, params)
        conn.commit()
        cursor.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    _consultar_em_cache.clear()
    return resultado


def cadastrar_cliente(dados):
    """Cliente, um telefone e um endereço na mesma transação (RN03, RN04, RN05)."""
    cpf = "".join(ch for ch in dados["cpf"] if ch.isdigit())
    if len(cpf) != 11:
        raise ValueError("O CPF precisa ter 11 dígitos.")
    if not dados["senha"]:
        raise ValueError("Informe uma senha.")
    if not dados["telefone"]:
        raise ValueError("Informe ao menos um telefone.")
    rotulos = {
        "nome": "nome",
        "email": "e-mail",
        "rua": "rua",
        "numero": "número",
        "bairro": "bairro",
        "cidade": "cidade",
        "uf": "UF",
        "cep": "CEP",
    }
    faltando = [
        rotulo
        for campo, rotulo in rotulos.items()
        if not str(dados[campo] or "").strip()
    ]
    if faltando:
        raise ValueError("Preencha %s." % ", ".join(faltando))
    if dados["sexo"] is None:
        raise ValueError("Informe o sexo.")
    if len(dados["uf"].strip()) != 2:
        raise ValueError("A UF precisa ter 2 letras.")

    def gravar(cursor):
        cursor.execute(
            """
            INSERT INTO Cliente (
                nome_Cliente, CPF_Cliente, dt_nascimento_Cliente,
                sexo_Cliente, email_Cliente, senha_Cliente
            ) VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                dados["nome"].strip(),
                cpf,
                dados["nascimento"],
                dados["sexo"],
                dados["email"].strip(),
                hash_senha(dados["senha"]),
            ),
        )
        id_cliente = cursor.lastrowid
        cursor.execute(
            """
            INSERT INTO Telefone (numero_Telefone, tipo_Telefone, Telefone_id_Cliente)
            VALUES (%s, %s, %s)
            """,
            (dados["telefone"].strip(), dados["tipo_telefone"].strip(), id_cliente),
        )
        cursor.execute(
            """
            INSERT INTO Endereco (
                CEP_Endereco, numero_Endereco, rua_Endereco, complemento_Endereco,
                bairro_Endereco, cidade_Endereco, estado_Endereco, Endereco_id_Cliente
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                dados["cep"].strip(),
                dados["numero"].strip(),
                dados["rua"].strip(),
                dados["complemento"].strip() or None,
                dados["bairro"].strip(),
                dados["cidade"].strip(),
                dados["uf"].strip().upper(),
                id_cliente,
            ),
        )
        return id_cliente

    return transacao(gravar)


def ajustar_estoque(id_produto, quantidade, entrada):
    """Entrada ou saída no disponível. A saída não pode passar do saldo livre."""
    quantidade = int(quantidade)
    if quantidade <= 0:
        raise ValueError("Informe uma quantidade maior que zero.")

    def gravar(cursor):
        cursor.execute(
            """
            SELECT quantidade_disponivel_Estoque, quantidade_reservada_Estoque
            FROM Estoque
            WHERE estoque_id_Produto = %s
            FOR UPDATE
            """,
            (id_produto,),
        )
        linha = cursor.fetchone()
        if not linha:
            raise ValueError("Esse produto não tem registro de estoque.")
        disponivel, reservada = linha
        if entrada:
            cursor.execute(
                """
                UPDATE Estoque
                SET quantidade_disponivel_Estoque = quantidade_disponivel_Estoque + %s
                WHERE estoque_id_Produto = %s
                """,
                (quantidade, id_produto),
            )
            return disponivel + quantidade
        livre = disponivel - reservada
        if quantidade > livre:
            raise ValueError(
                "Só dá para retirar até o saldo livre (%s un.)." % livre
            )
        cursor.execute(
            """
            UPDATE Estoque
            SET quantidade_disponivel_Estoque = quantidade_disponivel_Estoque - %s
            WHERE estoque_id_Produto = %s
            """,
            (quantidade, id_produto),
        )
        return disponivel - quantidade

    return transacao(gravar)


def abrir_pedido(id_cliente, id_endereco, itens, frete, observacao):
    """Grava pedido, itens com o preço de hoje e reserva o estoque.

    O endereço precisa ser do próprio cliente. O preço copiado para
    Itempedido não muda se o catálogo for reajustado depois (RN18).
    """
    frete = Decimal(str(frete))
    if frete < 0:
        raise ValueError("O frete não pode ser negativo.")
    escolhidos = [(produto, qtd) for produto, qtd in itens if qtd > 0]
    if not escolhidos:
        raise ValueError("Escolha ao menos um produto.")

    def gravar(cursor):
        cursor.execute(
            """
            SELECT id_Endereco
            FROM Endereco
            WHERE id_Endereco = %s AND Endereco_id_Cliente = %s
            """,
            (id_endereco, id_cliente),
        )
        if cursor.fetchone() is None:
            raise ValueError("Esse endereço não pertence ao cliente do pedido.")

        total_itens = Decimal("0")
        linhas = []
        for id_produto, quantidade in escolhidos:
            cursor.execute(
                """
                SELECT quantidade_disponivel_Estoque, quantidade_reservada_Estoque, preco.preco_Produto
                FROM Estoque
                INNER JOIN Produto preco ON preco.id_Produto = Estoque.estoque_id_Produto
                WHERE estoque_id_Produto = %s
                FOR UPDATE
                """,
                (id_produto,),
            )
            saldo = cursor.fetchone()
            if saldo is None:
                raise ValueError("O produto %s não tem registro de estoque." % id_produto)
            disponivel, reservada, preco = saldo
            livre = disponivel - reservada
            if quantidade > livre:
                raise ValueError("Estoque insuficiente para o produto %s." % id_produto)
            linhas.append((id_produto, quantidade, preco))
            total_itens += quantidade * preco

        valor_pedido = total_itens + frete
        cursor.execute(
            """
            INSERT INTO Pedido (
                status_Pedido, valor_do_frete_Pedido, valor_Pedido,
                observacao_Pedido, pedido_id_Cliente, pedido_id_Endereco
            ) VALUES ('Aguardando pagamento', %s, %s, %s, %s, %s)
            """,
            (frete, valor_pedido, observacao or None, id_cliente, id_endereco),
        )
        id_pedido = cursor.lastrowid
        for id_produto, quantidade, preco in linhas:
            cursor.execute(
                """
                INSERT INTO Itempedido (
                    preco_unitario_Item, quantidade_Item, Pedido_id_Pedido, Produto_id_Produto
                ) VALUES (%s, %s, %s, %s)
                """,
                (preco, quantidade, id_pedido, id_produto),
            )
            cursor.execute(
                """
                UPDATE Estoque
                SET quantidade_reservada_Estoque = quantidade_reservada_Estoque + %s
                WHERE estoque_id_Produto = %s
                """,
                (quantidade, id_produto),
            )
        return id_pedido, valor_pedido

    return transacao(gravar)


def cancelar_pedido(id_pedido):
    """Cancelamento lógico. A reserva de estoque volta. O pedido não é apagado."""

    def gravar(cursor):
        cursor.execute(
            "SELECT status_Pedido FROM Pedido WHERE id_Pedido = %s FOR UPDATE",
            (id_pedido,),
        )
        linha = cursor.fetchone()
        if linha is None:
            raise ValueError("Pedido não encontrado.")
        if linha[0] == "Cancelado":
            raise ValueError("Esse pedido já está cancelado.")
        if linha[0] == "Entregue":
            raise ValueError("Pedido entregue não é cancelado por esta tela.")
        cursor.execute(
            """
            UPDATE Estoque e
            INNER JOIN Itempedido ip ON ip.Produto_id_Produto = e.estoque_id_Produto
            SET e.quantidade_reservada_Estoque = GREATEST(
                e.quantidade_reservada_Estoque - ip.quantidade_Item, 0
            )
            WHERE ip.Pedido_id_Pedido = %s
            """,
            (id_pedido,),
        )
        cursor.execute(
            "UPDATE Pedido SET status_Pedido = 'Cancelado' WHERE id_Pedido = %s",
            (id_pedido,),
        )

    transacao(gravar)
