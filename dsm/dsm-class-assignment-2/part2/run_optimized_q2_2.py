from neo4j import GraphDatabase
import pandas as pd
import time

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "testpassword")

def run_fast_analysis():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    
    # 1. Project and Write are usually fast, the Analysis is the bottleneck
    setup_queries = [
        "CALL gds.graph.drop('part2_q2_social', false)",
        "CALL gds.graph.project('part2_q2_social', 'User', {KNOWS: {orientation: 'UNDIRECTED'}})",
        "CALL gds.louvain.write('part2_q2_social', {writeProperty: 'part2_q2_community'})"
    ]

    # 2. Optimized Analysis Query (using LIMITs inside subqueries for speed)
    analysis_query = """
    MATCH (u:User)
    WITH u.part2_q2_community AS community_id, count(*) AS community_size
    WHERE community_id IS NOT NULL AND community_size >= 1000
    
    CALL {
      WITH community_id
      MATCH (u:User {part2_q2_community: community_id})-[:RATED]->(b:Business)
      WITH b.state AS state, count(*) AS review_count
      ORDER BY review_count DESC
      LIMIT 100  // Optimization: only consider top 100 states/counts for GCI
      WITH collect({state: state, review_count: review_count}) AS rows
      RETURN
        rows[0..3] AS top_states,
        reduce(total = 0, row IN rows | total + row.review_count) AS total_reviews,
        CASE
          WHEN size(rows) = 0 THEN 0.0
          ELSE toFloat(rows[0].review_count) / toFloat(reduce(total = 0, row IN rows | total + row.review_count))
        END AS geographic_concentration
    }
    
    CALL {
      WITH community_id
      MATCH (u:User {part2_q2_community: community_id})-[:RATED]->(b:Business)-[:IN_CATEGORY]->(c:Category)
      WITH c.name AS category, count(*) AS review_count
      ORDER BY review_count DESC
      LIMIT 3 // Optimization: only fetch the top 3 immediately
      RETURN collect(category) AS top_categories
    }
    
    RETURN
      community_id, community_size, top_states, top_categories, geographic_concentration
    ORDER BY geographic_concentration DESC, community_size DESC
    LIMIT 20
    """

    try:
        with driver.session() as session:
            for i, q in enumerate(setup_queries):
                start = time.time()
                print(f"Executing Setup Step {i+1}...")
                session.run(q).consume()
                print(f"   Done in {time.time()-start:.2f}s")

            print("Executing Optimized Analysis (with sampling)...")
            start = time.time()
            result = session.run(analysis_query)
            df = pd.DataFrame([dict(r) for r in result])
            print(f"   Analysis done in {time.time()-start:.2f}s")
            
            print("\n--- Top 20 Concentrated Communities (Size >= 1000) ---")
            print(df.to_string())

            session.run("CALL gds.graph.drop('part2_q2_social', false)").consume()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    run_fast_analysis()
