import os
from neo4j import GraphDatabase

host = "54.81.34.122"
port = 7687
password = "Kritika111"

usernames = ["memgraph", "", "root", "admin", "ananya.benjwal@gmail.com", "ananya", "default", "neo4j", "user"]

for u in usernames:
    uri = f"bolt+ssc://{host}:{port}"
    print(f"Testing user '{u}'...")
    try:
        driver = GraphDatabase.driver(uri, auth=(u, password))
        with driver.session() as session:
            result = session.run("RETURN 1 AS val")
            rec = result.single()
            print(f"-> SUCCESS with user: '{u}'! val={rec['val']}")
            driver.close()
            break
    except Exception as e:
        print(f"   Failed user '{u}': {e}")
