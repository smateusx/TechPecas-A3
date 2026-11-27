-- =====================================================================
-- TechPeças Digital — carga de teste, um UPDATE e um DELETE
-- Rodar depois de sql/TechPecas_schema.sql
-- Os identificadores são fixos para as consultas de 03_dql.sql baterem.
-- =====================================================================

USE techpecas;

-- ---------------------------------------------------------------------
-- Catálogo: categoria raiz antes da filha (auto-relacionamento)
-- ---------------------------------------------------------------------
INSERT INTO Categoria (id_Categoria, nome_Categoria, id_Categoria_Pai) VALUES
    (1, 'Hardware', NULL),
    (2, 'Armazenamento', 1),
    (3, 'SSD', 2),
    (4, 'Memória', 1),
    (5, 'Placa de vídeo', 1),
    (6, 'Periféricos', NULL);

INSERT INTO Marca (id_Marca, nome_Marca) VALUES
    (1, 'Samsung'),
    (2, 'Kingston'),
    (3, 'ASUS'),
    (4, 'Logitech'),
    (5, 'Corsair');

-- senha_Cliente guarda um hash fictício, não a senha em texto puro (RN03)
INSERT INTO Cliente (
    id_Cliente, nome_Cliente, CPF_Cliente, dt_nascimento_Cliente,
    sexo_Cliente, email_Cliente, senha_Cliente
) VALUES
    (1, 'Ana Souza', '11111111111', '1994-03-12', 'Feminino', 'ana.souza@email.com', '$2b$12$hashficticioana'),
    (2, 'Bruno Lima', '22222222222', '1988-07-02', 'Masculino', 'bruno.lima@email.com', '$2b$12$hashficticiobruno'),
    (3, 'Carla Dias', '33333333333', '2001-11-30', 'Feminino', 'carla.dias@email.com', '$2b$12$hashficticiocarla'),
    (4, 'Diego Martins', '44444444444', '1990-01-19', 'Masculino', 'diego.martins@email.com', '$2b$12$hashficticiodiego'),
    (5, 'Elena Rocha', '55555555555', '1997-09-08', 'Feminino', 'elena.rocha@email.com', '$2b$12$hashficticioelena'),
    (6, 'Fabio Nunes', '66666666666', '1985-05-25', 'Masculino', 'fabio.nunes@email.com', '$2b$12$hashficticiofabio');

-- Ana começa com dois telefones. O comercial é removido no DELETE do final.
INSERT INTO Telefone (id_Telefone, numero_Telefone, tipo_Telefone, Telefone_id_Cliente) VALUES
    (1, '(71) 98888-1001', 'Celular', 1),
    (2, '(71) 3333-1001', 'Comercial', 1),
    (3, '(11) 97777-2002', 'Celular', 2),
    (4, '(71) 96666-3003', 'Celular', 3),
    (5, '(21) 95555-4004', 'Celular', 4),
    (6, '(71) 94444-5005', 'Celular', 5),
    (7, '(81) 93333-6006', 'Celular', 6);

-- Cada endereço pertence ao cliente indicado. O pedido só pode usar um endereço desse cliente.
INSERT INTO Endereco (
    id_Endereco, CEP_Endereco, numero_Endereco, rua_Endereco, complemento_Endereco,
    bairro_Endereco, cidade_Endereco, estado_Endereco, Endereco_id_Cliente
) VALUES
    (1, '40000-000', '120', 'Rua Chile', 'Apto 201', 'Comercio', 'Salvador', 'BA', 1),
    (2, '41800-000', '45', 'Avenida Paulo VI', NULL, 'Pituba', 'Salvador', 'BA', 1),
    (3, '01310-100', '800', 'Avenida Paulista', 'Sala 12', 'Bela Vista', 'Sao Paulo', 'SP', 2),
    (4, '40140-110', '90', 'Rua da Graca', NULL, 'Graca', 'Salvador', 'BA', 3),
    (5, '22041-080', '15', 'Rua Barata Ribeiro', 'Bloco B', 'Copacabana', 'Rio de Janeiro', 'RJ', 4),
    (6, '41720-200', '300', 'Rua Silveira Martins', NULL, 'Cabula', 'Salvador', 'BA', 5),
    (7, '50030-230', '70', 'Rua do Bom Jesus', NULL, 'Recife Antigo', 'Recife', 'PE', 6);

INSERT INTO Produto (
    id_Produto, nome_Produto, descricao_Produto, preco_Produto,
    produto_id_Categoria, produto_id_Marca
) VALUES
    (1, 'SSD 1TB Samsung 980', 'NVMe para notebooks e desktops', 449.90, 3, 1),
    (2, 'Memoria Kingston Fury 16GB', 'DDR4 3200 MHz', 279.90, 4, 2),
    (3, 'Placa de video ASUS RTX 4060', '8 GB GDDR6', 2199.00, 5, 3),
    (4, 'Mouse Logitech G203', 'Mouse com fio para uso diario', 149.90, 6, 4),
    (5, 'SSD 512GB Kingston NV2', 'NVMe de entrada', 249.90, 3, 2),
    (6, 'Fonte Corsair 650W', 'Fonte 80 Plus Bronze. Ainda sem venda.', 499.90, 1, 5);

-- Saldo atual. Memória e o SSD de 512 GB ficam abaixo do mínimo de propósito.
INSERT INTO Estoque (
    estoque_id_Produto, quantidade_disponivel_Estoque, quantidade_reservada_Estoque,
    Estoque_minimo, data_atualizacao
) VALUES
    (1, 12, 0, 4, '2026-09-20 10:00:00'),
    (2, 3, 2, 8, '2026-10-05 14:40:00'),
    (3, 2, 0, 2, '2026-11-02 16:10:00'),
    (4, 20, 0, 5, '2026-09-28 13:50:00'),
    (5, 0, 0, 4, '2026-11-18 11:10:00'),
    (6, 7, 0, 3, '2026-09-20 10:00:00');

INSERT INTO Fornecedor (
    id_Fornecedor, razao_social_Fornecedor, nome_fantasia_Fornecedor,
    CNPJ_Fornecedor, telefone_Fornecedor, email_Fornecedor, ativo_Fornecedor
) VALUES
    (1, 'Alpha Componentes LTDA', 'Alpha Componentes', '11222333000181', '(71) 3200-1000', 'contato@alpha.example', 1),
    (2, 'Bahia Parts Comercio LTDA', 'Bahia Parts', '22333444000190', '(71) 3200-2000', 'vendas@bahiaparts.example', 1),
    (3, 'Oficina do Chip LTDA', 'Oficina do Chip', '33444555000172', '(71) 3200-3000', 'contato@oficinachip.example', 0);

INSERT INTO Compra (
    id_Compra, data_Compra, data_recebimento_Compra, numero_Nota_Fiscal_Compra,
    status_Compra, compra_id_Fornecedor
) VALUES
    (1, '2026-09-15 09:00:00', '2026-09-20 15:30:00', '35260611222333000181550010000012341000012345', 'Recebida', 1),
    (2, '2026-11-10 08:30:00', NULL, NULL, 'Solicitada', 2);

INSERT INTO ItemCompra (
    id_ItemCompra, quantidade_Comprada, custo_unitario,
    itemcompra_id_Compra, itemcompra_id_Produto
) VALUES
    (1, 20, 300.00, 1, 1),
    (2, 15, 180.00, 1, 2),
    (3, 10, 160.00, 2, 5);

INSERT INTO Transportadora (
    id_Transportadora, nome_Transportadora, CNPJ_Transportadora,
    telefone_Transportadora, email_Transportadora, site_de_rastreio_Transportadora
) VALUES
    (1, 'Nordeste Express', '44555666000181', '(71) 3400-1000', 'rastreio@nordesteexpress.example', 'https://rastreio.nordesteexpress.example'),
    (2, 'Rota Bahia Log', '55666777000190', '(71) 3400-2000', 'contato@rotabahia.example', 'https://rastreio.rotabahia.example');

-- Pedido 1: pago com duas formas. Pedido 2: boleto ainda pendente.
-- Pedido 3: cancelado. Pedido 4: nasce em separação e o UPDATE abaixo envia.
-- Pedido 5: já entregue, fora de novembro, para o filtro de período.
INSERT INTO Pedido (
    id_Pedido, data_Pedido, status_Pedido, valor_do_frete_Pedido, valor_Pedido,
    observacao_Pedido, pedido_id_Cliente, pedido_id_Endereco
) VALUES
    (1, '2026-10-05 14:30:00', 'Pago', 35.00, 1044.70, NULL, 1, 1),
    (2, '2026-11-20 09:15:00', 'Aguardando pagamento', 22.00, 171.90, 'Entregar no horario comercial', 1, 2),
    (3, '2026-11-02 16:00:00', 'Cancelado', 49.90, 2248.90, 'Cliente desistiu antes do pagamento', 2, 3),
    (4, '2026-11-18 11:00:00', 'Em separação', 28.00, 277.90, NULL, 3, 4),
    (5, '2026-09-28 13:40:00', 'Entregue', 18.00, 317.80, NULL, 4, 5);

-- preco_unitario_Item congela o preço da venda (RN18), separado de Produto.preco_Produto
INSERT INTO Itempedido (preco_unitario_Item, quantidade_Item, Pedido_id_Pedido, Produto_id_Produto) VALUES
    (449.90, 1, 1, 1),
    (279.90, 2, 1, 2),
    (149.90, 1, 2, 4),
    (2199.00, 1, 3, 3),
    (249.90, 1, 4, 5),
    (149.90, 2, 5, 4);

INSERT INTO Pagamento (
    id_Pagamentos, forma_de_Pagamento, numero_parcela_Pagamento, status_Pagamento,
    data_Pagamento, data_vencimento_Pagamento, valor_Pagamento, pagamento_id_Pedido
) VALUES
    (1, 'Pix', NULL, 'Aprovado', '2026-10-05 14:32:00', NULL, 500.00, 1),
    (2, 'Cartão de crédito', 1, 'Aprovado', '2026-10-05 14:33:00', NULL, 544.70, 1),
    (3, 'Boleto', NULL, 'Pendente', NULL, '2026-11-27', 171.90, 2),
    (4, 'Cartão de crédito', 1, 'Recusado', '2026-11-02 16:05:00', NULL, 2248.90, 3),
    (5, 'Pix', NULL, 'Aprovado', '2026-11-18 11:05:00', NULL, 277.90, 4),
    (6, 'Cartão de crédito', 1, 'Aprovado', '2026-09-28 13:42:00', NULL, 317.80, 5);

INSERT INTO Entrega (
    id_Entrega, previsao_Entrega, codigo_rastreio_Entrega, data_envio_Entrega,
    data_Entrega, status_Entrega, entrega_id_Pedido, entrega_id_Transportadora
) VALUES
    (1, '2026-11-25', 'BR123456789TL', '2026-11-19 08:00:00', NULL, 'Em trânsito', 4, 1),
    (2, '2026-10-03', 'QD987654321BR', '2026-09-29 09:30:00', '2026-10-02 17:10:00', 'Entregue', 5, 2);

-- O pedido 4 sai da separação e passa a constar como enviado.
UPDATE Pedido
SET status_Pedido = 'Enviado'
WHERE id_Pedido = 4;

-- A reserva do mouse muda o saldo. data_atualizacao é preenchida pelo ON UPDATE.
UPDATE Estoque
SET quantidade_reservada_Estoque = 1
WHERE estoque_id_Produto = 4;

-- Ana continua com o celular. O telefone comercial sai do cadastro.
DELETE FROM Telefone
WHERE id_Telefone = 2;

-- Este DELETE não deve ser executado: a FK impede apagar cliente que já tem pedido.
-- DELETE FROM Cliente WHERE id_Cliente = 1;
