import streamlit as st
import networkx as nx
from pyvis.network import Network
from rdflib import Graph, URIRef, RDF, RDFS, Namespace, Literal
import tempfile
import os

st.set_page_config(page_title="Semantic E-Learning App with Reasoning & Descriptions", layout="wide")
st.title("Semantic Web E-Learning Generator with Reasoning & Edge Descriptions 🚀")

# Sidebar inputs
st.sidebar.header("Define Your Topic")
topic = st.sidebar.text_input("Enter main topic", "Electronics")
num_subtopics = st.sidebar.slider("Number of subtopics", 2, 5, 3)
num_subsub = st.sidebar.slider("Number of sub-subtopics per subtopic", 1, 4, 2)
generate_btn = st.sidebar.button("Generate Ontology & Learning Path")

# -------------------------------
# Ontology generation with labels & comments
# -------------------------------
def generate_ontology(topic, n, m):
    g = Graph()
    ns = Namespace(f"http://example.org/")
    topic_uri = ns[topic.replace(' ', '_')]
    g.add((topic_uri, RDF.type, RDFS.Class))
    g.add((topic_uri, RDFS.label, Literal(topic)))
    g.add((topic_uri, RDFS.comment, Literal(f"Main topic: {topic}")))

    subtopics = [f"{topic}_Subtopic_{i+1}" for i in range(n)]
    sub_subtopics_dict = {}

    for sub in subtopics:
        sub_uri = ns[sub]
        g.add((sub_uri, RDF.type, RDFS.Class))
        g.add((sub_uri, RDFS.subClassOf, topic_uri))
        g.add((sub_uri, RDFS.label, Literal(sub)))
        g.add((sub_uri, RDFS.comment, Literal(f"Subtopic of {topic}: {sub}")))

        sub_subtopics = [f"{sub}_Sub_{j+1}" for j in range(m)]
        sub_subtopics_dict[sub] = sub_subtopics
        for subsub in sub_subtopics:
            subsub_uri = ns[subsub]
            g.add((subsub_uri, RDF.type, RDFS.Class))
            g.add((subsub_uri, RDFS.subClassOf, sub_uri))
            g.add((subsub_uri, RDFS.label, Literal(subsub)))
            g.add((subsub_uri, RDFS.comment, Literal(f"Sub-subtopic of {sub}: {subsub}")))
    return g, subtopics, sub_subtopics_dict, ns

# -------------------------------
# Graph creation with reasoning
# -------------------------------
def create_graph_with_reasoning(sub_subtopics_dict):
    nodes_sub = {}
    edges_sub = []
    for sub, sub_subs in sub_subtopics_dict.items():
        nodes_sub[sub] = {"color":"orange","size":25}
        for subsub in sub_subs:
            nodes_sub[subsub] = {"color":"yellow","size":20}
            edges_sub.append((sub, subsub, None))
        # Add reasoning edges (related-to)
        for i, s1 in enumerate(sub_subs):
            for s2 in sub_subs[i+1:]:
                name1, name2 = s1.lower(), s2.lower()
                if set(name1.split("_")) & set(name2.split("_")):
                    edges_sub.append((s1, s2, "related-to"))
    return nodes_sub, edges_sub

# -------------------------------
# PyVis visualization
# -------------------------------
def visualize_graph(G, height="500px"):
    net = Network(height=height, width="100%", directed=True, notebook=False)
    for node, data in G.nodes(data=True):
        net.add_node(node, label=node, color=data.get('color','blue'), size=data.get('size',15))
    for src, dst, data in G.edges(data=True):
        label = data.get('relation','')
        color = data.get('color','blue')
        net.add_edge(src, dst, label=label, color=color)
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
    net.write_html(tmp_file.name)
    return tmp_file.name

# -------------------------------
# Generate and display
# -------------------------------
if generate_btn:
    g, subtopics, sub_subtopics_dict, ns = generate_ontology(topic, num_subtopics, num_subsub)

    # Top-level visualization
    nodes_top = {topic: {"color":"red","size":25}}
    edges_top = []
    for sub in subtopics:
        nodes_top[sub] = {"color":"orange","size":20}
        edges_top.append((topic, sub, None))
    G_top = nx.DiGraph()
    for node, data in nodes_top.items():
        G_top.add_node(node, **data)
    for src,dst,relation in edges_top:
        G_top.add_edge(src,dst, relation=relation, color='blue')
    html_file_top = visualize_graph(G_top)
    st.subheader("Ontology Graph (Top Level)")
    st.components.v1.html(open(html_file_top, 'r').read(), height=500)
    os.unlink(html_file_top)

    # Collapsible subtopics with reasoning
    for sub in subtopics:
        with st.expander(f"Expand {sub}"):
            nodes_sub, edges_sub = create_graph_with_reasoning({sub: sub_subtopics_dict[sub]})
            G_sub = nx.DiGraph()
            for node, data in nodes_sub.items():
                G_sub.add_node(node, **data)
            for src, dst, relation in edges_sub:
                color = 'red' if relation=='related-to' else 'blue'
                G_sub.add_edge(src, dst, relation=relation, color=color)
                # Add reasoning edges to RDF with description
                if relation=='related-to':
                    g.add((ns[src], ns[relation.replace('-','_')], ns[dst]))
                    g.add((ns[src], RDFS.comment, Literal(f"{src} is related to {dst} based on shared keywords")))
            html_file_sub = visualize_graph(G_sub, height="400px")
            st.components.v1.html(open(html_file_sub, 'r').read(), height=400)
            os.unlink(html_file_sub)

    # RDF Triples with labels, comments, and reasoning descriptions
    st.subheader("Generated RDF Triples (Turtle Format)")
    rdf_text = g.serialize(format='turtle').decode("utf-8") if isinstance(g.serialize(format='turtle'), bytes) else g.serialize(format='turtle')
    st.code(rdf_text)
    st.download_button("Download Enriched RDF with Reasoning Descriptions", rdf_text, file_name=f"{topic}_ontology_full.ttl", mime="text/turtle")

    # Suggested learning path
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
