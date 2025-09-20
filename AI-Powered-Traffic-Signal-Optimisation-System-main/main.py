import tkinter as tk
import cv2
import time
from neo4j import GraphDatabase
import torch
import time, logging
# … existing imports …

ACK_POLL_SEC = 1            # how often we check Neo4j
MAX_WAIT_SEC = 600          # hard cap so we never hang forever

def set_awaiting_ack(tx, value: bool):
    """Flip the Neo4j flag that tells the front‑end we’re waiting/finished."""
    tx.run("MATCH (n:Junction {name:'a'}) SET n.awaiting_ack = $v", v=value)

def is_ack_pending(tx) -> bool:
    """Return True if awaiting_ack is still True (front‑end not finished)."""
    rec = tx.run("MATCH (n:Junction {name:'a'}) RETURN n.awaiting_ack AS v").single()
    return rec and rec["v"]


# Load the YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s', source='github')

# Function to detect vehicles in an image
def detect_vehicles(image):
    results = model(image)
    detected_objects = results.pred[0]
    labels = detected_objects[:, -1].cpu().numpy()
    vehicle_count = 0
    for label in labels:
        if int(label) in [2, 3, 7]:  # 2: car, 3: motorcycle, 7: truck
            vehicle_count += 1
    return vehicle_count

# Function to update Neo4j database
def update_neo4j(uri, user, password, incoming_static, outgoing):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    with driver.session() as session:
        session.run("MATCH (n:Junction {name: 'a'}) SET n.incoming_static = $incoming_static, n.outgoing = $outgoing", 
                    incoming_static=incoming_static, outgoing=outgoing)
    driver.close()

# Function to retrieve result array from Neo4j
def retrieve_results(uri, user, password):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    results = []
    with driver.session() as session:
        result = session.run("MATCH (n:Junction {name: 'a'}) RETURN n.result AS result")
        results = result.single()["result"]
    driver.close()
    return results

def run_additional_queries(uri, user, password):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    with driver.session() as session:
        # Replace these queries with your own
        # Query 1
        session.run("""// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'a'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'a'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'a'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'a'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'b'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'b'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'b'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'b'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'c'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'c'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'c'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'c'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'd'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'd'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'd'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'd'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'e'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'e'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'e'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'e'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'f'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'f'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'f'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'f'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'g'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'g'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'g'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'g'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y
UNION

// Handle :CONNECTED_TO0
MATCH (x:Junction {name: 'h'})-[:CONNECTED_TO0]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[0]) AS index, x.outgoing[0] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO1
MATCH (x:Junction {name: 'h'})-[:CONNECTED_TO1]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[1]) AS index, x.outgoing[1] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO2
MATCH (x:Junction {name: 'h'})-[:CONNECTED_TO2]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[2]) AS index, x.outgoing[2] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y

UNION

// Handle :CONNECTED_TO3
MATCH (x:Junction {name: 'h'})-[:CONNECTED_TO3]->(y:Junction)
WITH x, y, toInteger(x.node_edge_determiner[3]) AS index, x.outgoing[3] AS value
WITH x, y, index, value, COALESCE(y.incoming_dynamic, []) AS incoming_dynamic
WITH x, y, index, value, 
     CASE
         WHEN index < size(incoming_dynamic) THEN
             [i IN range(0, size(incoming_dynamic) - 1) |
                 CASE WHEN i = index THEN value ELSE incoming_dynamic[i] END]
         ELSE
             incoming_dynamic + [value]
     END AS updatedArray
SET y.incoming_dynamic = updatedArray
RETURN y""")
        # Query 2
        session.run("""MATCH (j:Junction)
SET j.current_vehicles = [x IN range(0, size(j.incoming_static)-1) | j.incoming_static[x] + j.incoming_dynamic[x]]
RETURN j""")
        # Query 3
        session.run("""// Code for node 'b'
MATCH (a:Junction{name:'a'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

UNION

// Code for node 'a'
MATCH (a:Junction{name:'b'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

UNION

// Code for node 'c'
MATCH (a:Junction{name:'c'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

UNION

// Code for node 'd'
MATCH (a:Junction{name:'d'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

UNION

// Code for node 'e'
MATCH (a:Junction{name:'e'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

union

// Code for node 'f'
MATCH (a:Junction{name:'f'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

UNION

// Code for node 'g'
MATCH (a:Junction{name:'g'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a

UNION

// Code for node 'h'
MATCH (a:Junction{name:'h'})
SET a.result  = coalesce(a.result, []),
    a.visited = CASE
                  WHEN a.visited IS NULL OR size(a.visited) <> size(a.current_vehicles)
                  THEN [x IN range(0, size(a.current_vehicles)-1) | 0]
                  ELSE a.visited
                END
WITH a, [i IN range(0, size(a.current_vehicles) - 1) WHERE coalesce(a.visited[i], 0) = 0 | a.current_vehicles[i]] AS unvisited_vehicles
WITH a, unvisited_vehicles, apoc.coll.max(unvisited_vehicles) AS max_value, apoc.coll.sum(unvisited_vehicles) AS total_value
WITH a, unvisited_vehicles, max_value, total_value, toInteger(a.time * max_value / total_value) AS computed_value, apoc.coll.indexOf(a.current_vehicles, max_value) AS max_index
SET a.result = apoc.coll.set(a.result, 1, computed_value)
SET a.result = apoc.coll.set(a.result, 0, max_index)
SET a.visited = apoc.coll.set(a.visited, max_index, 1)
WITH a, computed_value, a.time - computed_value AS new_time
SET a.time = new_time
WITH a, size([i IN range(0, size(a.visited) - 1) WHERE a.visited[i] = 1]) AS visited_count
SET a.visited = CASE WHEN visited_count = size(a.current_vehicles) THEN [i IN range(0, size(a.current_vehicles) - 1) | 0] ELSE a.visited END
WITH a, CASE WHEN a.time < 4 THEN a.default_time ELSE a.time END AS updated_time
SET a.time = updated_time
RETURN a""")
    driver.close()


# Function to process images
def process_images(image_paths, is_incoming):
    vehicle_counts = [detect_vehicles(cv2.imread(image)) for image in image_paths]
    if is_incoming:
        global incoming_static
        incoming_static = vehicle_counts
    else:
        global outgoing
        outgoing = vehicle_counts
    print("Images processed and database updated.")
    
    if not is_incoming:
        update_neo4j(uri, user, password, incoming_static, outgoing)
        print("Incoming Static:", incoming_static)
        print("Outgoing:", outgoing)
        
        # Run additional queries
        run_additional_queries(uri, user, password)
        
        # Retrieve result array from Neo4j
        # Retrieve result array from Neo4j
        results = retrieve_results(uri, user, password)
        print("Results:", results)

        # ── Signal the front‑end and wait for its ACK ──────────────────
        with GraphDatabase.driver(uri, auth=(user, password)) as drv:
            with drv.session() as s:
                s.write_transaction(set_awaiting_ack, True)  # flag = True

                waited = 0
                while s.read_transaction(is_ack_pending):
                    time.sleep(ACK_POLL_SEC)
                    waited += ACK_POLL_SEC
                    if waited >= MAX_WAIT_SEC:
                        logging.warning("No ACK within %s s – continuing.", MAX_WAIT_SEC)
                        break
        # ───────────────────────────────────────────────────────────────

        # Start the next cycle
        start_process()

# Modify to take image paths directly without user interaction
def run_forever():
    """
    One endless while‑loop that:
      1. Captures incoming    → incoming_static
      2. Captures outgoing    → outgoing
      3. Writes both arrays   → Neo4j
      4. Runs extra queries   (updates result + visited)
      5. Signals awaiting_ack and waits for ACK
    NO recursion – the call‑stack depth stays constant.
    """
    incoming_paths = ["c1.jpg","c2.jpg","c3.jpg","c4.jpg"]
    outgoing_paths = ["c5.jpg","c6.jpg","c7.jpg","c8.jpg"]

    while True:
        # ── 1.  detect incoming  ────────────────────────────────────
        incoming_static[:] = [detect_vehicles(cv2.imread(p)) for p in incoming_paths]

        # ── 2.  detect outgoing  ────────────────────────────────────
        outgoing[:] = [detect_vehicles(cv2.imread(p)) for p in outgoing_paths]

        logging.info("incoming=%s  outgoing=%s", incoming_static, outgoing)

        # ── 3.  write to Neo4j  ─────────────────────────────────────
        update_neo4j(uri, user, password, incoming_static, outgoing)

        # ── 4.  heavy Cypher    ─────────────────────────────────────
        run_additional_queries(uri, user, password)

        #    (optional) peek at result for logging
        logging.info("new result => %s", retrieve_results(uri, user, password))

        # ── 5.  set awaiting_ack + wait  ────────────────────────────
        with GraphDatabase.driver(uri, auth=(user, password)) as drv:
            with drv.session() as s:
                s.write_transaction(set_awaiting_ack, True)
                waited = 0
                while s.read_transaction(is_ack_pending):
                    time.sleep(ACK_POLL_SEC)
                    waited += ACK_POLL_SEC
                    if waited >= MAX_WAIT_SEC:
                        logging.warning("no ACK in %s s – continuing", MAX_WAIT_SEC)
                        break


# GUI setup
root = tk.Tk()
root.title("Vehicle Detection")

# Localhost connection details
uri = "neo4j+s://67ba9bbb.databases.neo4j.io"
user = "neo4j"
password = "Mn2MQQc2twxI_jtFq6Gs41UP9iHLESOW6J9-uB-od9A"  # Replace with your Neo4j password

incoming_static = []
outgoing = []

# Start the process initially
run_forever()

root.mainloop()
