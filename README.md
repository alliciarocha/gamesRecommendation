# Sistema de Recomendação de Jogos com Neo4j 🎮

Este projeto é um sistema simples de recomendação de jogos baseado em grafos. A ideia central é utilizar o Neo4j para encontrar jogos similares com base no histórico de jogadores ("quem jogou isso, também jogou aquilo").

## 1. Contexto do Problema e Escolha do Neo4j

Sistemas de recomendação tradicionais baseados em bancos de dados relacionais (SQL) costumam sofrer problemas de performance quando precisam fazer múltiplos JOINs (ex: buscar usuário -> buscar todos os jogos do usuário -> buscar todos os usuários que jogaram esses jogos -> buscar outros jogos que esses usuários jogaram).

**Por que grafos?**
Os grafos resolvem isso de forma nativa e muito rápida, navegando pelos relacionamentos diretamente. O Neo4j foi escolhido porque a relação `(Usuário) -> (Jogou) -> (Jogo)` mapeia perfeitamente o domínio do problema de recomendação.

## 2. Modelo do Grafo

O modelo de dados é simples e poderoso, contendo:

- **Labels (Nós):** `User` (Usuários/Jogadores) e `Game` (Jogos).
- **Relacionamentos:** `PLAYED` (Jogou), conectando um `User` a um `Game`.
- **Propriedades:** `name` no nó de User e `title` no nó de Game.

![Esquema do Banco](img/schema.jpg)

## 3. Dataset e Scripts de Carga

Para este projeto, usamos um Mock Dataset inserido via script Python (`seed_games.py`). O Cypher utilizado para gerar nossa carga inicial foi:

```cypher
// Criando os Jogos
CREATE (g1:Game {title: "The Witcher 3"})
CREATE (g2:Game {title: "Cyberpunk 2077"})
CREATE (g3:Game {title: "Elden Ring"})
CREATE (g4:Game {title: "Dark Souls"})

// Criando os Usuários
MERGE (u1:User {name: "Alice"})
MERGE (u2:User {name: "Bob"})
MERGE (u3:User {name: "Charlie"})

// Criando os relacionamentos PLAYED (Quem jogou o quê)
CREATE (u1)-[:PLAYED]->(g1), (u1)-[:PLAYED]->(g2)
CREATE (u2)-[:PLAYED]->(g1), (u2)-[:PLAYED]->(g3)
CREATE (u3)-[:PLAYED]->(g2), (u3)-[:PLAYED]->(g4)
```

## 4. Queries de Negócio e Evidências

**Pergunta de Negócio:** Quais outros jogos nós podemos recomendar para um usuário que jogou "The Witcher 3"?

**Query Cypher utilizada (`games_example.py`):**

```cypher
MATCH (g:Game {title:"The Witcher 3"})<-[:PLAYED]-(u:User)-[:PLAYED]->(rec:Game)
RETURN distinct rec.title AS recommendation LIMIT 20
```

_(Lógica: Ache o jogo 'The Witcher 3' (g). Ache todos os usuários (u) que jogaram (g). A partir desses usuários, ache quais outros jogos (rec) eles também jogaram.)_

> 📷 **[SUBSTITUA POR SUA IMAGEM]**
> Vá no Neo4j Browser da sua instância Aura, rode a query acima e tire um print do resultado visual, mostrando os nós dos usuários ligados ao The Witcher 3 e aos jogos recomendados.

## 5. Dificuldades Encontradas (Troubleshooting)

Durante o desenvolvimento real deste projeto, algumas dificuldades interessantes foram superadas:

1. **Atualização da API do Driver Python:** Originalmente, o código tentou usar o método `session.read_transaction()`. Porém, ao rodar, houve um `AttributeError`. A solução foi pesquisar a nova documentação do Neo4j Python Driver, descobrindo que o método foi substituído por `session.execute_read()`.
2. **Erro de DNS e Conexão Inicial:** Ao rodar sem preencher a URI, houve um erro `[Errno 10109] getaddrinfo failed`. A solução foi substituir `<HOST>:<BOLTPORT>` pela `Connection URI` exata fornecida pelo Neo4j Aura (`neo4j+s://...`).
3. **Múltiplos Statements no Driver:** Ao tentar enviar múltiplas queries separadas por ponto e vírgula (`;`) numa única execução do Driver, recebemos um erro `Expected exactly one statement per query but got: 2`. A solução foi dividir a limpeza do banco (`DETACH DELETE`) e a inserção dos dados em duas execuções sequenciais do Cypher.
4. **"Warn: label does not exist":** Esse alerta aconteceu ao testar a query de recomendação num banco que ainda não tinha recebido os dados de carga. O Neo4j apenas avisa de forma amigável que as labels de `User` e `Game` ainda não estão no banco de dados. Resolvido rodando o `seed_games.py`.

## 6. Como Executar o Projeto

1. Clone este repositório.
2. Instale o driver do Neo4j rodando: `pip install neo4j` (preferencialmente num ambiente virtual).
3. Crie uma conta no Neo4j Aura (AuraDB Free) e pegue a sua `Connection URI` e a senha gerada (Password).
4. Abra os arquivos `seed_games.py` e `games_example.py` e substitua as informações da conexão na linha `GraphDatabase.driver("Sua_URI", auth=basic_auth("neo4j", "Sua_Senha"))`.
5. Execute o script de carga no terminal: `python seed_games.py`
6. Execute o script de testes: `python games_example.py`
