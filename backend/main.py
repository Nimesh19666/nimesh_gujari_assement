from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

# Allow CORS so the frontend can talk to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

# We change this to POST because we are sending data
@app.post('/pipelines/parse')
def parse_pipeline(pipeline: str = Form(...)):
    # 1. Parse the JSON string sent from the frontend
    data = json.loads(pipeline)
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    
    # 2. Calculate basic stats
    num_nodes = len(nodes)
    num_edges = len(edges)
    
    # 3. Build an "Adjacency List" (Map of who connects to whom)
    # Example: { 'node1': ['node2'], 'node2': ['node3'] }
    adj_list = {}
    for edge in edges:
        source = edge['source']
        target = edge['target']
        
        if source not in adj_list:
            adj_list[source] = []
        adj_list[source].append(target)
    
    # 4. Cycle Detection Algorithm (DFS)
    def has_cycle(node, visited, recursion_stack):
        visited.add(node)
        recursion_stack.add(node)
        
        # Check all neighbors
        if node in adj_list:
            for neighbor in adj_list[node]:
                if neighbor not in visited:
                    # If neighbor has a cycle, then we have a cycle
                    if has_cycle(neighbor, visited, recursion_stack):
                        return True
                elif neighbor in recursion_stack:
                    # If neighbor is in the current stack, we found a loop!
                    return True
        
        recursion_stack.remove(node)
        return False

    is_dag = True
    visited = set()
    recursion_stack = set()
    
    # Check every node (in case there are disconnected parts)
    for node in nodes:
        node_id = node['id']
        if node_id not in visited:
            if has_cycle(node_id, visited, recursion_stack):
                is_dag = False # Found a cycle!
                break

    # 5. Return the results
    return {
        'num_nodes': num_nodes, 
        'num_edges': num_edges, 
        'is_dag': is_dag
    }