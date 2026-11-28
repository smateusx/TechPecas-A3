"""TechPeças Digital — cadastro, pedido e cancelamento.

Executar na pasta do repositório, com o banco já criado pelos scripts em sql/:

    pip install -r requirements.txt
    streamlit run app/app.py

Host, porta, usuário e senha são informados na barra lateral.
O banco usado é sempre techpecas. Nenhuma senha fica gravada neste arquivo.
"""

import hashlib
from datetime import date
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


def conectar():
    """Abre uma conexão com os dados digitados na barra lateral."""
    return mysql.connector.connect(
        host=st.session_state.host,
        port=int(st.session_state.porta),
        user=st.session_state.usuario,
        password=st.session_state.senha_banco,
        database="techpecas",
        charset="utf8mb4",
        autocommit=False,
    )


def consultar(sql, params=()):
    """SELECT. Devolve uma lista de dicionários."""
    conn = conectar()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        linhas = cursor.fetchall()
        cursor.close()
        return linhas
    finally:
        conn.close()


def transacao(operacoes):
    """Executa várias instruções e só grava se todas derem certo.

    operacoes é uma lista de (sql, params). O último INSERT de cada
    chamada pode ser lido por lastrowid dentro do próprio callback
    quando a função recebe um callable no lugar da lista.
    """
    conn = conectar()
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
        return resultado
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def barra_lateral():
    st.sidebar.header("Conexão com o MySQL")
    st.sidebar.text_input("Host", value="127.0.0.1", key="host")
    st.sidebar.number_input("Porta", value=3306, min_value=1, max_value=65535, step=1, key="porta")
    st.sidebar.text_input("Usuário", value="root", key="usuario")
    st.sidebar.text_input("Senha", type="password", key="senha_banco")
    st.sidebar.caption("Banco: techpecas. Quem usa a VM troca só o host.")
    if st.sidebar.button("Testar conexão"):
        try:
            linhas = consultar("SELECT DATABASE() AS banco")
            st.sidebar.success("Conectado em %s." % linhas[0]["banco"])
        except mysql.connector.Error as erro:
            st.sidebar.error("Não conectou: %s" % erro.msg)


def cadastrar_cliente(dados):
    """Cliente, um telefone e um endereço na mesma transação (RN03, RN04, RN05)."""
    cpf = "".join(ch for ch in dados["cpf"] if ch.isdigit())
    if len(cpf) != 11:
        raise ValueError("O CPF precisa ter 11 dígitos.")
    if not dados["senha"]:
        raise ValueError("Informe uma senha.")
    if not dados["telefone"]:
        raise ValueError("Informe ao menos um telefone.")
    obrigatorios = ("nome", "email", "rua", "numero", "bairro", "cidade", "uf", "cep")
    if any(not str(dados[campo]).strip() for campo in obrigatorios):
        raise ValueError("Preencha nome, e-mail e o endereço.")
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


def pagina_cliente():
    st.header("Cadastrar cliente")
    st.write("O cliente só é gravado com um telefone e um endereço. Se um INSERT falhar, nada fica pela metade.")
    with st.form("form_cliente"):
        nome = st.text_input("Nome")
        cpf = st.text_input("CPF")
        nascimento = st.date_input("Data de nascimento", value=date(2000, 1, 1), min_value=date(1900, 1, 1))
        sexo = st.selectbox("Sexo", SEXO)
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")
        telefone = st.text_input("Telefone")
        tipo_telefone = st.text_input("Tipo do telefone", value="Celular")
        st.subheader("Endereço")
        rua = st.text_input("Rua")
        numero = st.text_input("Número")
        complemento = st.text_input("Complemento")
        bairro = st.text_input("Bairro")
        cidade = st.text_input("Cidade")
        uf = st.text_input("UF", max_chars=2)
        cep = st.text_input("CEP")
        enviar = st.form_submit_button("Cadastrar")
    if not enviar:
        return
    try:
        id_cliente = cadastrar_cliente({
            "nome": nome,
            "cpf": cpf,
            "nascimento": nascimento,
            "sexo": sexo,
            "email": email,
            "senha": senha,
            "telefone": telefone,
            "tipo_telefone": tipo_telefone,
            "rua": rua,
            "numero": numero,
            "complemento": complemento,
            "bairro": bairro,
            "cidade": cidade,
            "uf": uf,
            "cep": cep,
        })
        st.success("Cliente %s cadastrado." % id_cliente)
    except ValueError as erro:
        st.error(str(erro))
    except mysql.connector.Error as erro:
        if erro.errno == 1062:
            st.error("Já existe cliente com esse CPF ou e-mail.")
        else:
            st.error("O banco recusou o cadastro: %s" % erro.msg)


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


def pagina_pedido():
    st.header("Novo pedido")
    try:
        clientes = consultar(
            "SELECT id_Cliente, nome_Cliente FROM Cliente ORDER BY nome_Cliente"
        )
        produtos = consultar(
            """
            SELECT pr.id_Produto, pr.nome_Produto, pr.preco_Produto,
                   e.quantidade_disponivel_Estoque - e.quantidade_reservada_Estoque AS livre
            FROM Produto pr
            INNER JOIN Estoque e ON e.estoque_id_Produto = pr.id_Produto
            ORDER BY pr.nome_Produto
            """
        )
    except mysql.connector.Error as erro:
        st.error("Não foi possível ler o catálogo: %s" % erro.msg)
        return
    if not clientes:
        st.info("Cadastre um cliente antes de abrir um pedido.")
        return

    opcoes = {("%s — %s" % (c["id_Cliente"], c["nome_Cliente"])): c["id_Cliente"] for c in clientes}
    rotulo = st.selectbox("Cliente", list(opcoes.keys()))
    id_cliente = opcoes[rotulo]
    enderecos = consultar(
        """
        SELECT id_Endereco, rua_Endereco, numero_Endereco, cidade_Endereco, estado_Endereco
        FROM Endereco
        WHERE Endereco_id_Cliente = %s
        ORDER BY id_Endereco
        """,
        (id_cliente,),
    )
    if not enderecos:
        st.info("Esse cliente não tem endereço.")
        return
    endereco_rotulo = {
        "%s — %s, %s, %s/%s" % (
            e["id_Endereco"], e["rua_Endereco"], e["numero_Endereco"],
            e["cidade_Endereco"], e["estado_Endereco"],
        ): e["id_Endereco"]
        for e in enderecos
    }
    with st.form("form_pedido"):
        endereco = st.selectbox("Endereço de entrega", list(endereco_rotulo.keys()))
        quantidades = {}
        st.subheader("Produtos")
        for produto in produtos:
            quantidades[produto["id_Produto"]] = st.number_input(
                "%s — R$ %.2f (%s livres)" % (
                    produto["nome_Produto"], produto["preco_Produto"], produto["livre"]
                ),
                min_value=0,
                step=1,
                key="qtd_%s_%s" % (id_cliente, produto["id_Produto"]),
            )
        frete = st.number_input("Frete", min_value=0.0, value=0.0, step=1.0, format="%.2f")
        observacao = st.text_input("Observação")
        enviar = st.form_submit_button("Abrir pedido")
    if not enviar:
        return
    try:
        id_pedido, valor = abrir_pedido(
            id_cliente,
            endereco_rotulo[endereco],
            [(p["id_Produto"], quantidades[p["id_Produto"]]) for p in produtos],
            frete,
            observacao.strip(),
        )
        st.success("Pedido %s aberto. Total R$ %.2f." % (id_pedido, valor))
    except ValueError as erro:
        st.error(str(erro))
    except mysql.connector.Error as erro:
        st.error("O banco recusou o pedido: %s" % erro.msg)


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


def pagina_consulta():
    st.header("Pedidos")
    status = st.multiselect("Status", STATUS_PEDIDO, default=list(STATUS_PEDIDO))
    inicio = st.date_input("De", value=date(2026, 1, 1))
    fim = st.date_input("Até", value=date(2026, 12, 31))
    if not status:
        st.info("Escolha ao menos um status.")
        return
    marcas = ", ".join(["%s"] * len(status))
    try:
        pedidos = consultar(
            """
            SELECT p.id_Pedido, p.data_Pedido, c.nome_Cliente, p.status_Pedido,
                   p.valor_Pedido, p.valor_do_frete_Pedido
            FROM Pedido p
            INNER JOIN Cliente c ON c.id_Cliente = p.pedido_id_Cliente
            WHERE p.status_Pedido IN (%s)
              AND p.data_Pedido >= %%s
              AND p.data_Pedido < DATE_ADD(%%s, INTERVAL 1 DAY)
            ORDER BY p.data_Pedido DESC
            """ % marcas,
            tuple(status) + (inicio, fim),
        )
    except mysql.connector.Error as erro:
        st.error("Não foi possível consultar: %s" % erro.msg)
        return
    if not pedidos:
        st.info("Nenhum pedido nesse filtro.")
        return
    st.dataframe(pedidos, use_container_width=True, hide_index=True)
    opcoes = {
        "%s — %s — %s" % (p["id_Pedido"], p["nome_Cliente"], p["status_Pedido"]): p["id_Pedido"]
        for p in pedidos
    }
    escolhido = st.selectbox("Pedido para cancelar", list(opcoes.keys()))
    if st.button("Cancelar pedido"):
        try:
            cancelar_pedido(opcoes[escolhido])
            st.success("Pedido cancelado. A reserva de estoque foi desfeita.")
            st.rerun()
        except ValueError as erro:
            st.error(str(erro))
        except mysql.connector.Error as erro:
            st.error("O banco recusou o cancelamento: %s" % erro.msg)


def pagina_estoque():
    st.header("Produtos e estoque")
    try:
        linhas = consultar(
            """
            SELECT pr.nome_Produto, m.nome_Marca, c.nome_Categoria, pr.preco_Produto,
                   e.quantidade_disponivel_Estoque, e.quantidade_reservada_Estoque,
                   e.Estoque_minimo
            FROM Produto pr
            INNER JOIN Marca m ON m.id_Marca = pr.produto_id_Marca
            INNER JOIN Categoria c ON c.id_Categoria = pr.produto_id_Categoria
            INNER JOIN Estoque e ON e.estoque_id_Produto = pr.id_Produto
            ORDER BY pr.nome_Produto
            """
        )
    except mysql.connector.Error as erro:
        st.error("Não foi possível consultar: %s" % erro.msg)
        return
    st.dataframe(linhas, use_container_width=True, hide_index=True)


def main():
    st.set_page_config(page_title="TechPeças Digital", layout="wide")
    st.title("TechPeças Digital")
    if "senha_banco" not in st.session_state:
        st.session_state.senha_banco = ""
    barra_lateral()
    pagina = st.sidebar.radio(
        "Tela",
        ("Pedidos", "Cadastrar cliente", "Novo pedido", "Produtos e estoque"),
    )
    if pagina == "Pedidos":
        pagina_consulta()
    elif pagina == "Cadastrar cliente":
        pagina_cliente()
    elif pagina == "Novo pedido":
        pagina_pedido()
    else:
        pagina_estoque()


if __name__ == "__main__":
    main()
