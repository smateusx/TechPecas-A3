from datetime import date

import mysql.connector
import streamlit as st

from utils.banco import SEXO, cadastrar_cliente, guardar_aviso, mostrar_aviso
from utils.mensagens import explicar_erro_banco

st.caption("Nada é gravado até o cadastro completo: nome, CPF, e-mail, senha, telefone e endereço.")
mostrar_aviso()

with st.form("form_cliente"):
    with st.container(horizontal=True):
        nome = st.text_input(
            "Nome",
            placeholder="Nome completo",
            autocomplete="off",
            help="Como o cliente deve aparecer nos pedidos.",
            key="cliente_nome",
        )
        cpf = st.text_input(
            "CPF",
            placeholder="11 números",
            max_chars=14,
            autocomplete="off",
            help="Informe 11 dígitos. Pontos e traço são ignorados.",
            key="cliente_cpf",
        )
    with st.container(horizontal=True):
        nascimento = st.date_input(
            "Data de nascimento",
            value=date(2000, 1, 1),
            min_value=date(1900, 1, 1),
            max_value=date.today(),
            help="Não aceita data futura.",
            key="cliente_nascimento",
        )
        email = st.text_input(
            "E-mail",
            placeholder="nome@email.com",
            autocomplete="off",
            help="Não pode repetir o e-mail de outro cliente.",
            key="cliente_email",
        )
    sexo = st.segmented_control(
        "Sexo",
        SEXO,
        default="Masculino",
        required=True,
        width="stretch",
        help="Escolha uma opção. Ela fica visível, sem abrir uma lista.",
        key="cliente_sexo",
    )
    with st.container(horizontal=True):
        senha = st.text_input(
            "Senha",
            type="password",
            autocomplete="off",
            help="Fica guardada só como hash. A tela não mostra a senha de novo.",
            key="cliente_senha",
        )
        telefone = st.text_input(
            "Telefone",
            placeholder="71999999999",
            autocomplete="off",
            help="Pelo menos um telefone. Pode incluir DDD.",
            key="cliente_telefone",
        )
        tipo_telefone = st.text_input(
            "Tipo do telefone",
            value="Celular",
            autocomplete="off",
            help="Por exemplo: Celular, Residencial ou Comercial.",
            key="cliente_tipo_telefone",
        )
    st.subheader("Endereço", icon=":material/home:")
    with st.container(horizontal=True):
        rua = st.text_input("Rua", autocomplete="off", key="cliente_rua")
        numero = st.text_input("Número", autocomplete="off", key="cliente_numero")
        complemento = st.text_input(
            "Complemento",
            autocomplete="off",
            help="Opcional. Apartamento, bloco ou ponto de referência.",
            key="cliente_complemento",
        )
    with st.container(horizontal=True):
        bairro = st.text_input("Bairro", autocomplete="off", key="cliente_bairro")
        cidade = st.text_input("Cidade", autocomplete="off", key="cliente_cidade")
        uf = st.text_input(
            "UF",
            max_chars=2,
            placeholder="BA",
            autocomplete="off",
            help="Duas letras, como BA.",
            key="cliente_uf",
        )
        cep = st.text_input(
            "CEP",
            placeholder="40000000",
            autocomplete="off",
            help="O CEP do endereço de entrega.",
            key="cliente_cep",
        )
    enviar = st.form_submit_button("Cadastrar", icon=":material/person_add:", width="stretch")

if not enviar:
    st.stop()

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
except ValueError as erro:
    st.error(
        "%s Os campos continuam preenchidos para você corrigir." % erro,
        title="Cadastro incompleto",
        icon=":material/error:",
    )
except mysql.connector.Error as erro:
    st.error(explicar_erro_banco(erro), title="Cadastro recusado", icon=":material/error:")
else:
    guardar_aviso("Cliente cadastrado", "O código gerado foi %s. Já dá para abrir um pedido." % id_cliente)
    st.rerun()
