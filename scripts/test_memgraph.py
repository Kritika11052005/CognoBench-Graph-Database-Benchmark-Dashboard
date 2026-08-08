import os
import sys
from dotenv import load_dotenv

load_dotenv()

host = os.environ.get("MEMGRAPH_HOST", "").strip().strip("'\"")
port = os.environ.get("MEMGRAPH_PORT", "").strip().strip("'\"")
user = os.environ.get("MEMGRAPH_USERNAME", "").strip().strip("'\"")
password = os.environ.get("MEMGRAPH_PASSWORD", "").strip().strip("'\"")

print(f"Testing Memgraph host={host}, port={port}, user={user}")

schemes = ["bolt+s", "bolt+ssc", "bolt", "neo4j+s", "neo4j+ssc", "neo4j"]
users_to_try = [user, "", "memgraph"]

from neo4j import GraphDatabase

success = False
for scheme in schemes:
    for u in users_to_try:
        uri = f"{scheme}://{host}:{port}"
        print(f"Trying URI: {uri} with user: '{u}'...")
        try:
            driver = GraphDatabase.driver(uri, auth=(u, password))
            with driver.session() as session:
                result = session.run("RETURN 1 AS val")
                rec = result.single()
                print(f"SUCCESS with URI: {uri}, user: '{u}' -> val={rec['val']}")
                driver.close()
                success = True
                break
        except Exception as e:
            print(f"  Failed ({scheme}, user='{u}'): {e}")
    if success:
        break

if not success:
    print("\nTrying GQLAlchemy...")
    try:
        from gqlalchemy import Memgraph
        memgraph = Memgraph(host=host, port=int(port), username=user, password=password, encrypted=True)
        results = memgraph.execute_and_fetch("RETURN 1 AS val")
        print(f"SUCCESS with GQLAlchemy! -> {next(results)}")
    except Exception as e:
        print(f"GQLAlchemy failed: {e}")
