from neo4j import GraphDatabase, basic_auth

driver = GraphDatabase.driver(
  "neo4j+s://1bd6a9c2.databases.neo4j.io",
  auth=basic_auth("1bd6a9c2", "x2g57rsUfOsucqfyh_TCGhvS2nwDz2hxt-zSjQtoaE0"))

# Query Cypher para criar dados de exemplo para Jogos
delete_query = '''
MATCH (n:Game) DETACH DELETE n
'''

create_query = '''
CREATE (g1:Game {title: "The Witcher 3"})
CREATE (g2:Game {title: "Cyberpunk 2077"})
CREATE (g3:Game {title: "Elden Ring"})
CREATE (g4:Game {title: "Dark Souls"})

// Usando os mesmos usuários que já existem ou criando se não existirem
MERGE (u1:User {name: "Alice"})
MERGE (u2:User {name: "Bob"})
MERGE (u3:User {name: "Charlie"})

// Relacionamentos PLAYED (Jogou)
// Alice jogou The Witcher 3 e Cyberpunk 2077
CREATE (u1)-[:PLAYED]->(g1)
CREATE (u1)-[:PLAYED]->(g2)

// Bob jogou The Witcher 3 e Elden Ring
CREATE (u2)-[:PLAYED]->(g1)
CREATE (u2)-[:PLAYED]->(g3)

// Charlie jogou Cyberpunk 2077 e Dark Souls
CREATE (u3)-[:PLAYED]->(g2)
CREATE (u3)-[:PLAYED]->(g4)
'''

def seed_database():
    with driver.session(database="1bd6a9c2") as session:
        print("Limpando jogos antigos...")
        session.execute_write(lambda tx: tx.run(delete_query))
        print("Inserindo novos jogos...")
        session.execute_write(lambda tx: tx.run(create_query))
        print("Jogos inseridos com sucesso!")

if __name__ == "__main__":
    seed_database()
    driver.close()
