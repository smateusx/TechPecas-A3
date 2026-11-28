import mysql.connector
import streamlit as st

from utils.banco import abrir_pedido, consultar, guardar_aviso, mostrar_aviso

st.caption("O preço gravado no item é o do catálogo neste momento.")
mostrar_aviso()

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
    st.error(erro.msg, title="Não foi possível ler o catálogo")
    st.stop()

if not clientes:
    st.info("Cadastre um cliente antes de abrir um pedido.", title="Sem clientes")
    st.stop()

opcoes = {("%s — %s" % (c["id_Cliente"], c["nome_Cliente"])): c["id_Cliente"] for c in clientes}
rotulo = st.selectbox("Cliente", list(opcoes.keys()), key="pedido_cliente")
id_cliente = opcoes[rotulo]
try:
    enderecos = consultar(
        """
        SELECT id_Endereco, rua_Endereco, numero_Endereco, cidade_Endereco, estado_Endereco
        FROM Endereco
        WHERE Endereco_id_Cliente = %s
        ORDER BY id_Endereco
        """,
        (id_cliente,),
    )
except mysql.connector.Error as erro:
    st.error(erro.msg, title="Não foi possível ler os endereços")
    st.stop()

if not enderecos:
    st.info("Esse cliente não tem endereço.", title="Sem endereço")
    st.stop()

endereco_rotulo = {
    "%s — %s, %s, %s/%s" % (
        e["id_Endereco"], e["rua_Endereco"], e["numero_Endereco"],
        e["cidade_Endereco"], e["estado_Endereco"],
    ): e["id_Endereco"]
    for e in enderecos
}

with st.form("form_pedido"):
    endereco = st.selectbox(
        "Endereço de entrega",
        list(endereco_rotulo.keys()),
        key="pedido_endereco_%s" % id_cliente,
    )
    st.subheader("Produtos")
    quantidades = {}
    for produto in produtos:
        quantidades[produto["id_Produto"]] = st.number_input(
            "%s — R$ %.2f (%s livres)" % (
                produto["nome_Produto"], produto["preco_Produto"], produto["livre"]
            ),
            min_value=0,
            step=1,
            key="qtd_%s" % produto["id_Produto"],
        )
    with st.container(horizontal=True, vertical_alignment="bottom"):
        frete = st.number_input(
            "Frete", min_value=0.0, value=0.0, step=1.0, format="%.2f", key="pedido_frete"
        )
        observacao = st.text_input("Observação", key="pedido_observacao")
    enviar = st.form_submit_button(
        "Abrir pedido", icon=":material/shopping_cart:", width="stretch"
    )

if not enviar:
    st.stop()

try:
    id_pedido, valor = abrir_pedido(
        id_cliente,
        endereco_rotulo[endereco],
        [(p["id_Produto"], quantidades[p["id_Produto"]]) for p in produtos],
        frete,
        observacao.strip(),
    )
except ValueError as erro:
    st.error(str(erro), title="Pedido incompleto")
except mysql.connector.Error as erro:
    st.error(erro.msg, title="O banco recusou o pedido")
else:
    guardar_aviso("Pedido aberto", "Pedido %s. Total R$ %.2f." % (id_pedido, valor))
    st.rerun()
