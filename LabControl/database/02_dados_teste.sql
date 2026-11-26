INSERT INTO usuarios(nome,email,senha_hash,tipo_usuario) VALUES
('Administrador LabControl','admin@labcontrol.local','demo-sem-login','ADMIN'),
('Ana Souza','ana@aluno.local','demo-sem-login','ALUNO'),
('Bruno Lima','bruno@aluno.local','demo-sem-login','ALUNO'),
('Professora Carla','carla@labcontrol.local','demo-sem-login','PROFESSOR')
ON CONFLICT(email) DO NOTHING;
INSERT INTO categorias(nome,descricao) VALUES
('Microcontroladores','Placas e kits de desenvolvimento'),
('Instrumentos de medição','Instrumentos elétricos'),
('Informática','Computadores e periféricos'),
('Prototipagem','Materiais para circuitos')
ON CONFLICT(nome) DO NOTHING;

INSERT INTO equipamentos(id_categoria,nome,descricao,tipo_controle,quantidade_total,quantidade_disponivel)
SELECT c.id_categoria,v.nome,v.descricao,'QUANTIDADE',v.qtd,v.qtd
FROM (VALUES
('Microcontroladores','Kit Arduino Uno','Kit didático',12),
('Instrumentos de medição','Multímetro digital','Multímetro de bancada',10),
('Prototipagem','Protoboard','Matriz de contatos',20)
) v(categoria,nome,descricao,qtd) JOIN categorias c ON c.nome=v.categoria
WHERE NOT EXISTS(SELECT 1 FROM equipamentos e WHERE e.nome=v.nome);

WITH ins AS (
 INSERT INTO equipamentos(id_categoria,nome,descricao,tipo_controle,quantidade_total,quantidade_disponivel)
 SELECT id_categoria,'Notebook de laboratório','Unidade identificada por patrimônio','INDIVIDUAL',3,3
 FROM categorias WHERE nome='Informática'
 AND NOT EXISTS(SELECT 1 FROM equipamentos WHERE nome='Notebook de laboratório')
 RETURNING id_equipamento
), alvo AS (SELECT id_equipamento FROM ins UNION ALL
 SELECT id_equipamento FROM equipamentos WHERE nome='Notebook de laboratório')
INSERT INTO unidades_equipamento(id_equipamento,numero_patrimonio)
SELECT id_equipamento,p FROM alvo CROSS JOIN (VALUES('NOTE-001'),('NOTE-002'),('NOTE-003')) x(p)
ON CONFLICT(numero_patrimonio) DO NOTHING;
