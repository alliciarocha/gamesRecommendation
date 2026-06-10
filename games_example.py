from neo4j import GraphDatabase, basic_auth

# Conexão com o banco de dados
driver = GraphDatabase.driver(
  "neo4j+s://1bd6a9c2.databases.neo4j.io",
  auth=basic_auth("1bd6a9c2", "x2g57rsUfOsucqfyh_TCGhvS2nwDz2hxt-zSjQtoaE0"))

# Query Cypher adaptada para Jogos
# Lógica: Encontra um jogo (g:Game), vê quais usuários (u:User) jogaram (:PLAYED) esse jogo,
# e então retorna quais outros jogos (rec:Game) esses mesmos usuários jogaram.
cypher_query = '''
MATCH (g:Game {title:$game})<-[:PLAYED]-(u:User)-[:PLAYED]->(rec:Game)
RETURN distinct rec.title AS recommendation LIMIT 20
'''

with driver.session(database="1bd6a9c2") as session:
  print("Procurando recomendações para quem jogou 'The Witcher 3'...\n")
  
  results = session.execute_read(
    lambda tx: tx.run(cypher_query,
                      game="The Witcher 3").data())
  
  for record in results:
    print(f"- {record['recommendation']}")

driver.close()
