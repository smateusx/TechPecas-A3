from datetime import date

import mysql.connector
import streamlit as st

from utils.banco import SEXO, cadastrar_cliente, guardar_aviso, mostrar_aviso

st.caption("O cliente só é gravado com um telefone e um endereço.")
mostrar_aviso()

with st.form("form_cliente"):
    with st.container(horizontal=True):
        nome = st.text_input("Nome", key="cliente_nome")
        cpf = st.text_input("CPF", key="cliente_cpf")
    with st.container(horizontal=True):
        nascimento = st.date_input(
            "Data de nascimento",
            value=date(2000, 1, 1),
            min_value=date(1900, 1, 1),
            key="cliente_nascimento",
        )
        email = st.text_input("E-mail", key="cliente_email")
    sexo = st.segmented_control(
        "Sexo",
        SEXO,
        default="Masculino",
        required=True,
        width="stretch",
        key="cliente_sexo",
    )
    with st.container(horizontal=True):
        senha = st.text_input("Senha", type="password", key="cliente_senha")
        telefone = st.text_input("Telefone", key="cliente_telefone")
        tipo_telefone = st.text_input("Tipo do telefone", value="Celular", key="cliente_tipo_telefone")
    st.subheader("Endereço")
    with st.container(horizontal=True):
        rua = st.text_input("Rua", key="cliente_rua")
        numero = st.text_input("Número", key="cliente_numero")
        complemento = st.text_input("Complemento", key="cliente_complemento")
    with st.container(horizontal=True):
        bairro = st.text_input("Bairro", key="cliente_bairro")
        cidade = st.text_input("Cidade", key="cliente_cidade")
        uf = st.text_input("UF", max_chars=2, key="cliente_uf")
        cep = st.text_input("CEP", key="cliente_cep")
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
    st.error(str(erro), title="Cadastro incompleto")
except mysql.connector.Error as erro:
    if erro.errno == 1062:
        st.error("Já existe cliente com esse CPF ou e-mail.", title="Cadastro recusado")
    else:
        st.error(erro.msg, title="O banco recusou o cadastro")
else:
    guardar_aviso("Cliente cadastrado", "O código gerado foi %s." % id_cliente)
    st.rerun()
