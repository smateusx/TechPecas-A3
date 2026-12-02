from decimal import Decimal

import mysql.connector
import streamlit as st

from utils.banco import abrir_pedido, consultar, guardar_aviso, mostrar_aviso
from utils.mensagens import explicar_erro_banco

st.caption("Quantidade zero fica de fora. O total abaixo usa o preço de agora e o frete.")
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
    st.error(explicar_erro_banco(erro), title="Não foi possível ler o catálogo", icon=":material/error:")
    st.stop()

if not clientes:
    st.info(
        "Ainda não há clientes. Abra a tela Cadastrar cliente, grave um e volte aqui.",
        title="Sem clientes",
        icon=":material/person_add:",
    )
    st.stop()

opcoes = {("%s — %s" % (c["id_Cliente"], c["nome_Cliente"])): c["id_Cliente"] for c in clientes}
rotulo = st.selectbox(
    "Cliente",
    list(opcoes.keys()),
    help="O código e o nome aparecem juntos para não confundir homônimos.",
    key="pedido_cliente",
)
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
    st.error(explicar_erro_banco(erro), title="Não foi possível ler os endereços", icon=":material/error:")
    st.stop()

if not enderecos:
    st.info(
        "Esse cliente não tem endereço. O cadastro grava um endereço junto com o cliente.",
        title="Sem endereço",
        icon=":material/home:",
    )
    st.stop()

endereco_rotulo = {
    "%s — %s, %s, %s/%s" % (
        e["id_Endereco"], e["rua_Endereco"], e["numero_Endereco"],
        e["cidade_Endereco"], e["estado_Endereco"],
    ): e["id_Endereco"]
    for e in enderecos
}
endereco = st.selectbox(
    "Endereço de entrega",
    list(endereco_rotulo.keys()),
    help="Só entram endereços deste cliente.",
    key="pedido_endereco_%s" % id_cliente,
)

st.subheader("Produtos", icon=":material/inventory_2:")
quantidades = {}
for produto in produtos:
    livre = int(produto["livre"])
    quantidades[produto["id_Produto"]] = st.number_input(
        "%s — R$ %.2f" % (produto["nome_Produto"], produto["preco_Produto"]),
        min_value=0,
        max_value=max(livre, 0),
        step=1,
        help="Disponíveis agora: %s. O máximo do campo é esse saldo." % livre,
        key="qtd_%s" % produto["id_Produto"],
    )

with st.container(horizontal=True, vertical_alignment="bottom"):
    frete = st.number_input(
        "Frete",
        min_value=0.0,
        value=0.0,
        step=1.0,
        format="%.2f",
        help="Valor em reais, somado ao total dos itens.",
        key="pedido_frete",
    )
    observacao = st.text_input(
        "Observação",
        placeholder="Opcional",
        help="Fica no pedido. Pode deixar em branco.",
        key="pedido_observacao",
    )

escolhidos = [p for p in produtos if quantidades[p["id_Produto"]] > 0]
total_itens = sum(
    (Decimal(str(p["preco_Produto"])) * quantidades[p["id_Produto"]] for p in escolhidos),
    Decimal("0"),
)
total = total_itens + Decimal(str(frete))
if escolhidos:
    nomes = ", ".join(
        "%s × %s" % (quantidades[p["id_Produto"]], p["nome_Produto"]) for p in escolhidos
    )
    st.caption("%s. Total previsto: R$ %.2f." % (nomes, total))
else:
    st.caption("Nenhum produto com quantidade. O pedido não abre enquanto todos estiverem em zero.")

if st.button("Abrir pedido", icon=":material/shopping_cart:", type="primary", disabled=not escolhidos):
    try:
        id_pedido, valor = abrir_pedido(
            id_cliente,
            endereco_rotulo[endereco],
            [(p["id_Produto"], quantidades[p["id_Produto"]]) for p in produtos],
            frete,
            observacao.strip(),
        )
    except ValueError as erro:
        st.error(str(erro), title="Pedido incompleto", icon=":material/error:")
    except mysql.connector.Error as erro:
        st.error(explicar_erro_banco(erro), title="O banco recusou o pedido", icon=":material/error:")
    else:
        guardar_aviso("Pedido aberto", "Pedido %s. Total R$ %.2f. O status inicial é Aguardando pagamento." % (id_pedido, valor))
        st.rerun()
