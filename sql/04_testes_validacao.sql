-- =====================================================================
-- TechPeças Digital — 24 testes de integridade do modelo
-- Executar APÓS TechPecas_schema.sql e 02_dml.sql
--
-- Uso:
--   SOURCE sql/04_testes_validacao.sql;   (ou executar o arquivo no DBeaver)
--   CALL sp_testes_integridade();
--
-- Tudo roda em transação com ROLLBACK: a carga de demonstração não muda.
-- Os INSERT em tmp_testes_validacao ficam depois do ROLLBACK (senão o resumo zera).
--
-- MariaDB 11.x: DECLARE … FOR SQLEXCEPTION não captura errno 1265 (ENUM inválido);
-- os blocos usam lista explícita de códigos de erro esperados nos testes.
-- =====================================================================

USE techpecas;

DROP PROCEDURE IF EXISTS sp_testes_integridade;

DELIMITER $$

CREATE PROCEDURE sp_testes_integridade()
BEGIN
    DROP TEMPORARY TABLE IF EXISTS tmp_testes_validacao;
    CREATE TEMPORARY TABLE tmp_testes_validacao (
        id_teste INT NOT NULL PRIMARY KEY,
        bloco VARCHAR(40) NOT NULL,
        cenario VARCHAR(160) NOT NULL,
        resultado VARCHAR(10) NOT NULL,
        observacao VARCHAR(255) NULL
    );

    START TRANSACTION;

    -- -----------------------------------------------------------------
    -- Bloco 1: UNIQUE (4 testes)
    -- -----------------------------------------------------------------

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Cliente (
            nome_Cliente, CPF_Cliente, dt_nascimento_Cliente,
            sexo_Cliente, email_Cliente, senha_Cliente
        ) VALUES (
            'Teste UNIQUE CPF', '11111111111', '2000-01-01',
            'Masculino', 'unico.cpf@teste.local', 'hash'
        );
    END;
    SET @r1_c := @capturou, @r1_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Cliente (
            nome_Cliente, CPF_Cliente, dt_nascimento_Cliente,
            sexo_Cliente, email_Cliente, senha_Cliente
        ) VALUES (
            'Teste UNIQUE email', '99999999991', '2000-01-01',
            'Masculino', 'ana.souza@email.com', 'hash'
        );
    END;
    SET @r2_c := @capturou, @r2_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Marca (nome_Marca) VALUES ('Samsung');
    END;
    SET @r3_c := @capturou, @r3_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Fornecedor (
            razao_social_Fornecedor, nome_fantasia_Fornecedor, CNPJ_Fornecedor,
            telefone_Fornecedor, email_Fornecedor
        ) VALUES (
            'Duplicata LTDA', 'Duplicata', '11222333000181',
            '(71) 3000-0000', 'dup@example.com'
        );
    END;
    -- -----------------------------------------------------------------
    -- Bloco 2: ENUM / domínio inválido (5 testes)
    -- -----------------------------------------------------------------
    SET @r4_c := @capturou, @r4_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Cliente (
            nome_Cliente, CPF_Cliente, dt_nascimento_Cliente,
            sexo_Cliente, email_Cliente, senha_Cliente
        ) VALUES (
            'Teste ENUM sexo', '99999999992', '2000-01-01',
            'Indefinido', 'enum.sexo@teste.local', 'hash'
        );
    END;
    SET @r5_c := @capturou, @r5_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Pedido (
            status_Pedido, valor_do_frete_Pedido, valor_Pedido,
            pedido_id_Cliente, pedido_id_Endereco
        ) VALUES (
            'Faturado', 0, 10, 1, 1
        );
    END;
    SET @r6_c := @capturou, @r6_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Pagamento (
            forma_de_Pagamento, valor_Pagamento, pagamento_id_Pedido
        ) VALUES (
            'Dinheiro vivo', 10, 1
        );
    END;
    SET @r7_c := @capturou, @r7_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Compra (status_Compra, compra_id_Fornecedor)
        VALUES ('Em análise', 1);
    END;
    SET @r8_c := @capturou, @r8_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        UPDATE Entrega SET status_Entrega = 'Perdido no correio' WHERE id_Entrega = 1;
    END;
    -- -----------------------------------------------------------------
    -- Bloco 3: CHECK quantidade > 0 (3 testes)
    -- -----------------------------------------------------------------
    SET @r9_c := @capturou, @r9_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Itempedido (
            preco_unitario_Item, quantidade_Item, Pedido_id_Pedido, Produto_id_Produto
        ) VALUES (10.00, 0, 1, 1);
    END;
    SET @r10_c := @capturou, @r10_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Itempedido (
            preco_unitario_Item, quantidade_Item, Pedido_id_Pedido, Produto_id_Produto
        ) VALUES (10.00, -1, 1, 2);
    END;
    SET @r11_c := @capturou, @r11_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO ItemCompra (
            quantidade_Comprada, custo_unitario, itemcompra_id_Compra, itemcompra_id_Produto
        ) VALUES (0, 5.00, 1, 1);
    END;
    -- -----------------------------------------------------------------
    -- Bloco 4: FK — referência inexistente (3 testes)
    -- -----------------------------------------------------------------
    SET @r12_c := @capturou, @r12_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Telefone (numero_Telefone, tipo_Telefone, Telefone_id_Cliente)
        VALUES ('(71) 90000-0000', 'Celular', 99999);
    END;
    SET @r13_c := @capturou, @r13_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Pedido (
            valor_do_frete_Pedido, valor_Pedido, pedido_id_Cliente, pedido_id_Endereco
        ) VALUES (0, 10, 99999, 1);
    END;
    SET @r14_c := @capturou, @r14_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Produto (
            nome_Produto, preco_Produto, produto_id_Categoria, produto_id_Marca
        ) VALUES ('Produto FK', 1.00, 99999, 1);
    END;
    -- -----------------------------------------------------------------
    -- Bloco 5: FK ON DELETE NO ACTION (4 testes)
    -- -----------------------------------------------------------------
    SET @r15_c := @capturou, @r15_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        DELETE FROM Cliente WHERE id_Cliente = 1;
    END;
    SET @r16_c := @capturou, @r16_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        DELETE FROM Produto WHERE id_Produto = 1;
    END;
    SET @r17_c := @capturou, @r17_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        DELETE FROM Pedido WHERE id_Pedido = 1;
    END;
    SET @r18_c := @capturou, @r18_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        DELETE FROM Fornecedor WHERE id_Fornecedor = 1;
    END;
    -- -----------------------------------------------------------------
    -- Bloco 6: NOT NULL (1 teste)
    -- -----------------------------------------------------------------
    SET @r19_c := @capturou, @r19_e := @errno;

    SET @capturou := 0;
    SET @errno := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Cliente (
            nome_Cliente, CPF_Cliente, dt_nascimento_Cliente,
            sexo_Cliente, email_Cliente, senha_Cliente
        ) VALUES (
            NULL, '99999999993', '2000-01-01',
            'Masculino', 'null.nome@teste.local', 'hash'
        );
    END;
    -- -----------------------------------------------------------------
    -- Bloco 7: DEFAULT e valores automáticos (4 testes)
    -- -----------------------------------------------------------------
    SET @r20_c := @capturou, @r20_e := @errno;

    SET @capturou := 0;
    SET @st := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Pedido (
            valor_do_frete_Pedido, valor_Pedido, pedido_id_Cliente, pedido_id_Endereco
        ) VALUES (5.00, 55.00, 2, 2);
        SET @id_tmp := LAST_INSERT_ID();
        SELECT status_Pedido INTO @st FROM Pedido WHERE id_Pedido = @id_tmp;
    END;
    SET @r21_c := @capturou, @r21_e := @errno;
    SET @r21_st := @st;

    SET @capturou := 0;
    SET @disp := NULL;
    SET @res := NULL;
    SET @min := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Produto (
            nome_Produto, preco_Produto, produto_id_Categoria, produto_id_Marca
        ) VALUES ('Produto teste estoque', 9.99, 6, 4);
        SET @pid := LAST_INSERT_ID();
        INSERT INTO Estoque (estoque_id_Produto) VALUES (@pid);
        SELECT quantidade_disponivel_Estoque, quantidade_reservada_Estoque, Estoque_minimo
        INTO @disp, @res, @min
        FROM Estoque WHERE estoque_id_Produto = @pid;
    END;
    SET @r22_c := @capturou, @r22_e := @errno;
    SET @r22_d := @disp, @r22_r := @res, @r22_m := @min;

    SET @capturou := 0;
    SET @stc := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Compra (compra_id_Fornecedor) VALUES (2);
        SET @cid := LAST_INSERT_ID();
        SELECT status_Compra INTO @stc FROM Compra WHERE id_Compra = @cid;
    END;
    SET @r23_c := @capturou, @r23_e := @errno;
    SET @r23_stc := @stc;

    SET @capturou := 0;
    SET @ativo := NULL;
    BEGIN
        DECLARE EXIT HANDLER FOR 1062, 1048, 1265, 1366, 1451, 1452, 1216, 3819, 4025
        BEGIN
            SET @capturou := 1;
            GET DIAGNOSTICS CONDITION 1 @errno = MYSQL_ERRNO;
        END;
        INSERT INTO Fornecedor (
            razao_social_Fornecedor, nome_fantasia_Fornecedor, CNPJ_Fornecedor,
            telefone_Fornecedor, email_Fornecedor
        ) VALUES (
            'Fornecedor Teste LTDA', 'Fornecedor Teste', '55444333222110',
            '(71) 3100-0000', 'fornecedor.teste@example.com'
        );
        SET @fid := LAST_INSERT_ID();
        SELECT ativo_Fornecedor INTO @ativo FROM Fornecedor WHERE id_Fornecedor = @fid;
    END;
    SET @r24_c := @capturou, @r24_e := @errno;
    SET @r24_at := @ativo;
  ROLLBACK;

  -- Resultados gravados apos ROLLBACK (temporaria participa da transacao no MariaDB).

    INSERT INTO tmp_testes_validacao VALUES (
        1, 'UNIQUE', 'CPF duplicado (Cliente 1)',
        IF(@r1_c = 1 AND @r1_e = 1062, 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r1_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        2, 'UNIQUE', 'E-mail duplicado (Cliente 1)',
        IF(@r2_c = 1 AND @r2_e = 1062, 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r2_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        3, 'UNIQUE', 'Nome de marca duplicado',
        IF(@r3_c = 1 AND @r3_e = 1062, 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r3_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        4, 'UNIQUE', 'CNPJ de fornecedor duplicado',
        IF(@r4_c = 1 AND @r4_e = 1062, 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r4_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        5, 'ENUM', 'Sexo fora do ENUM Cliente',
        IF(@r5_c = 1 AND @r5_e IN (1265, 1366, 4025), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r5_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        6, 'ENUM', 'Status de pedido inválido',
        IF(@r6_c = 1 AND @r6_e IN (1265, 1366, 4025), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r6_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        7, 'ENUM', 'Forma de pagamento inválida',
        IF(@r7_c = 1 AND @r7_e IN (1265, 1366, 4025), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r7_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        8, 'ENUM', 'Status de compra inválido',
        IF(@r8_c = 1 AND @r8_e IN (1265, 1366, 4025), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r8_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        9, 'ENUM', 'Status de entrega inválido',
        IF(@r9_c = 1 AND @r9_e IN (1265, 1366, 4025), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r9_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        10, 'CHECK', 'Quantidade zero em Itempedido',
        IF(@r10_c = 1 AND @r10_e IN (4025, 3819, 1048), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r10_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        11, 'CHECK', 'Quantidade negativa em Itempedido',
        IF(@r11_c = 1 AND @r11_e IN (4025, 3819, 1048), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r11_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        12, 'CHECK', 'Quantidade zero em ItemCompra',
        IF(@r12_c = 1 AND @r12_e IN (4025, 3819, 1048), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r12_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        13, 'FK', 'Telefone com cliente inexistente',
        IF(@r13_c = 1 AND @r13_e IN (1452, 1216), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r13_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        14, 'FK', 'Pedido com cliente inexistente',
        IF(@r14_c = 1 AND @r14_e IN (1452, 1216), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r14_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        15, 'FK', 'Produto com categoria inexistente',
        IF(@r15_c = 1 AND @r15_e IN (1452, 1216), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r15_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        16, 'FK NO ACTION', 'Excluir cliente com pedidos',
        IF(@r16_c = 1 AND @r16_e IN (1451, 1217), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r16_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        17, 'FK NO ACTION', 'Excluir produto vendido em pedido',
        IF(@r17_c = 1 AND @r17_e IN (1451, 1217), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r17_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        18, 'FK NO ACTION', 'Excluir pedido com itens',
        IF(@r18_c = 1 AND @r18_e IN (1451, 1217), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r18_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        19, 'FK NO ACTION', 'Excluir fornecedor com compras',
        IF(@r19_c = 1 AND @r19_e IN (1451, 1217), 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r19_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        20, 'NOT NULL', 'Nome de cliente obrigatório',
        IF(@r20_c = 1 AND @r20_e = 1048, 'PASSOU', 'FALHOU'),
        CONCAT('errno=', IFNULL(@r20_e, 'nenhum'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        21, 'DEFAULT', 'Status inicial do pedido',
        IF(@r21_c = 0 AND @r21_st = 'Aguardando pagamento', 'PASSOU', 'FALHOU'),
        CONCAT('status=', IFNULL(@r21_st, 'erro'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        22, 'DEFAULT', 'Zeragem padrão do estoque',
        IF(@r22_c = 0 AND @r22_d = 0 AND @r22_r = 0 AND @r22_m = 0, 'PASSOU', 'FALHOU'),
        CONCAT('disp=', IFNULL(@r22_d, '?'), ' res=', IFNULL(@r22_r, '?'), ' min=', IFNULL(@r22_m, '?'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        23, 'DEFAULT', 'Status inicial da compra',
        IF(@r23_c = 0 AND @r23_stc = 'Solicitada', 'PASSOU', 'FALHOU'),
        CONCAT('status=', IFNULL(@r23_stc, 'erro'))
    );

    INSERT INTO tmp_testes_validacao VALUES (
        24, 'DEFAULT', 'Fornecedor ativo por padrão',
        IF(@r24_c = 0 AND @r24_at = 1, 'PASSOU', 'FALHOU'),
        CONCAT('ativo=', IFNULL(@r24_at, 'erro'))
    );

  SELECT id_teste, bloco, cenario, resultado, observacao
  FROM tmp_testes_validacao
  ORDER BY id_teste;

  SELECT
      COUNT(*) AS total_testes,
      SUM(resultado = 'PASSOU') AS passou,
      SUM(resultado = 'FALHOU') AS falhou
  FROM tmp_testes_validacao;

END$$

DELIMITER ;