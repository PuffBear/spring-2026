from neo4j import GraphDatabase
import pandas as pd

# Connection Settings (Matching your Part 2 config)
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "testpassword")

def run_optimized_analysis():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    
    queries = [
        # 1. Cleanup and Project
        "CALL gds.graph.drop('part2_q2_social', false)",
        
        """
        CALL gds.graph.project(
          'part2_q2_social',
          'User',
          { KNOWS: { orientation: 'UNDIRECTED' } }
        )
        """,
        
        # 2. Run Louvain
        """
        CALL gds.louvain.write(
          'part2_q2_social',
          { writeProperty: 'part2_q2_community' }
        )
        YIELD communityCount, modularity
        """,
        
        # 3. Community Analysis
        """
        MATCH (u:User)
        WITH u.part2_q2_community AS community_id, count(*) AS community_size
        WHERE community_id IS NOT NULL AND community_size >= 1000
        CALL {
          WITH community_id
          MATCH (u:User)-[:RATED]->(b:Business)
          WHERE u.part2_q2_community = community_id
          WITH b.state AS state, count(*) AS review_count
          ORDER BY review_count DESC, state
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
          MATCH (u:User)-[:RATED]->(b:Business)-[:IN_CATEGORY]->(c:Category)
          WHERE u.part2_q2_community = community_id
          WITH c.name AS category, count(*) AS review_count
          ORDER BY review_count DESC, category
          WITH collect({category: category, review_count: review_count}) AS rows
          RETURN rows[0..3] AS top_categories
        }
        RETURN
          community_id, community_size, top_states, top_categories, geographic_concentration
        ORDER BY geographic_concentration DESC, community_size DESC
        """,
        
        # 4. Aggregated Stats
        """
        MATCH (u:User)
        WITH u.part2_q2_community AS community_id, count(*) AS community_size
        WHERE community_id IS NOT NULL AND community_size >= 1000
        RETURN
          count(*) AS listed_community_count,
          avg(toFloat(community_size)) AS avg_listed_community_size,
          min(community_size) AS min_listed_community_size,
          max(community_size) AS max_listed_community_size,
          sum(community_size) AS total_users_in_listed_communities
        """,
        
        # 5. Final Cleanup
        "CALL gds.graph.drop('part2_q2_social', false)"
    ]

    try:
        with driver.session() as session:
            print("Starting optimized analysis...")
            for i, q in enumerate(queries):
                print(f"Executing step {i+1}/6...")
                result = session.run(q)
                
                # If it's Step 4 (Main Analysis) or Step 5 (Stats), print the results
                if i == 3:
                    df = pd.DataFrame([dict(r) for r in result])
                    print("\n--- Community Analysis Results ---")
                    print(df.to_string())
                elif i == 4:
                    stats = result.single()
                    print("\n--- Aggregated Stats ---")
                    for key, val in stats.items():
                        print(f"{key}: {val}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    run_optimized_analysis()
