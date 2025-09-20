from flask import Flask, render_template, jsonify
from neo4j import GraphDatabase

app = Flask(__name__)

# Neo4j connection details
uri = "neo4j+s://67ba9bbb.databases.neo4j.io"
username = "neo4j"
password = "Mn2MQQc2twxI_jtFq6Gs41UP9iHLESOW6J9-uB-od9A"
driver = GraphDatabase.driver(uri, auth=(username, password))

def get_result():
    with driver.session() as session:
        result = session.run("MATCH (n:Junction {name: 'a'}) RETURN n.result AS result")
        result_array = result.single()["result"]
        return result_array

@app.route('/')
def index():
    result_array = get_result()
    return render_template('index.html', result_array=result_array)

@app.route('/check-connection', methods=['GET'])
def check_connection():
    result_array = get_result()
    return jsonify({
        'status': 'connected',
        'result_array': result_array
    })
@app.route("/ack", methods=["POST"])
def ack():
    """Front‑end tells us the green count‑down finished."""
    with driver.session() as s:
        s.run("MATCH (n:Junction {name:'a'}) SET n.awaiting_ack = false")
    return jsonify(status="ok")
if __name__ == '__main__':
    app.run(debug=True)