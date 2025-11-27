import json
import streamlit as st
import plotly.graph_objects as go

# ------------------------
# Load Data
# ------------------------
st.set_page_config(page_title="Bioré Mind Map", layout="wide")
st.title("🧴 Bioré Skincare Products & Brand Mind Map")

with open("autocrawled_products.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# ------------------------
# Build hierarchical structure
# ------------------------
root_name = "Bioré Skincare Products"

labels = [root_name]
parents = [""]
values = [0]

for collection, items in data.items():
    # Collection node
    collection_name = collection.replace("Collection:", "").strip()
    labels.append(collection_name)
    parents.append(root_name)
    values.append(len(items))
    
    # Each product under collection
    for product in items:
        product_name = product.get("name", "Unnamed Product")
        labels.append(product_name)
        parents.append(collection_name)
        values.append(1)

# ------------------------
# Plot Sunburst (Mindmap-like)
# ------------------------
fig = go.Figure(go.Sunburst(
    labels=labels,
    parents=parents,
    values=values,
    branchvalues="total",
    hovertemplate="<b>%{label}</b><extra></extra>",
    maxdepth=3,
))

fig.update_layout(
    title="🧴 Bioré Skincare Product Hierarchy",
    margin=dict(t=40, l=0, r=0, b=0),
    uniformtext=dict(minsize=12, mode='hide'),
    template="plotly_white"
)

st.plotly_chart(fig, use_container_width=True)

# ------------------------
# Sidebar Information
# ------------------------
st.sidebar.header("📊 Dataset Overview")
st.sidebar.write(f"**Total Collections:** {len(data)}")

total_products = sum(len(v) for v in data.values())
st.sidebar.write(f"**Total Products:** {total_products}")

st.sidebar.info("💡 Tip: Click on any section in the mindmap to zoom in or out!")

# Option to view raw data
if st.sidebar.checkbox("Show Raw JSON Data"):
    st.json(data)
