import streamlit as st
import networkx as nx
from pyvis.network import Network
from rdflib import Graph, URIRef, Literal, RDF, RDFS
import tempfile
import os
import random

st.set_page_config(page_title="Advanced Semantic E-Learning App", layout="wide")
st.title("Dynamic Multi-Level Semantic E-Learning Generator 🚀")

# Sidebar inputs
st.sidebar.header("Define Your Topic")
topic = st.sidebar.text_input("Enter main topic", "Electronics")
num_subtopics = st.sidebar.slider("Number of subtopics", 2, 5, 3)
num_subsub = st.sidebar.slider("Number of sub-subtopics per subtopic", 1, 4, 2)
generate_btn = st.sidebar.button("Generate Multi-Level Ontology & Learning Path")

def generate_ontology(topic, n, m):
    g = Graph()
    ns = URIRef(f"http://example.org/{topic.replace(' ','_')}")
    g.add((ns, RDF.type, RDFS.Class))
    subtopics = [f"{topic}_Subtopic_{i+1}" for i in range(n)]
    sub_subtopics_dict = {}
    
    for sub in subtopics:
        sub_uri = URIRef(f"http://example.org/{sub}")
        g.add((sub_uri, RDF.type, RDFS.Class))
        g.add((sub_uri, RDFS.subClassOf, ns))
        sub_subtopics = [f"{sub}_Sub_{j+1}" for j in range(m)]
        sub_subtopics_dict[sub] = sub_subtopics
        for subsub in sub_subtopics:
            subsub_uri = URIRef(f"http://example.org/{subsub}")
            g.add((subsub_uri, RDF.type, RDFS.Class))
            g.add((subsub_uri, RDFS.subClassOf, sub_uri))
    return g, subtopics, sub_subtopics_dict

def create_graph(topic, subtopics, sub_subtopics_dict):
    G = nx.DiGraph()
    G.add_node(topic, color='red', size=25)
    for sub in subtopics:
        G.add_node(sub, color='orange', size=20)
        G.add_edge(topic, sub)
        for subsub in sub_subtopics_dict[sub]:
            G.add_node(subsub, color='yellow', size=15)
            G.add_edge(sub, subsub)
        # Random semantic links between subtopics
        related = random.choice([s for s in subtopics if s != sub])
        G.add_edge(sub, related, relation="related-to")
    return G

def visualize_graph(G):
    net = Network(height="600px", width="100%", directed=True)
    for node, data in G.nodes(data=True):
        net.add_node(node, label=node, color=data.get('color', 'blue'), size=data.get('size', 15))
    for src, dst, data in G.edges(data=True):
        label = data.get('relation', '')
        net.add_edge(src, dst, label=label)
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
    net.show(tmp_file.name)
    return tmp_file.name

if generate_btn:
    g, subtopics, sub_subtopics_dict = generate_ontology(topic, num_subtopics, num_subsub)
    G = create_graph(topic, subtopics, sub_subtopics_dict)
    html_file = visualize_graph(G)
    
    st.subheader("Ontology Graph")
    st.components.v1.html(open(html_file, 'r').read(), height=650)
    
    st.subheader("Generated RDF Triples")
    rdf_text = ""
    for s, p, o in g:
        triple = f"{s} -- {p} --> {o}"
        st.write(triple)
        rdf_text += triple + "\n"
    
    st.download_button("Download RDF Triples", rdf_text, file_name=f"{topic}_ontology.rdf", mime="text/plain")
    
    st.subheader("Suggested Learning Path")
    path_num = 1
    st.write(f"Step {path_num}: {topic}")
    path_num += 1
    for sub in subtopics:
        st.write(f"Step {path_num}: {sub}")
        path_num += 1
        for subsub in sub_subtopics_dict[sub]:
            st.write(f"Step {path_num}: {subsub}")
            path_num += 1
    
    os.unlink(html_file)
