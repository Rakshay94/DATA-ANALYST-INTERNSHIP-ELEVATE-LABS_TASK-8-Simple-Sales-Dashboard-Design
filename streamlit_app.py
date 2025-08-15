import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Simple Sales Dashboard", layout="wide")
st.title("Simple Sales Dashboard")

@st.cache_data
def load_data():
    df = pd.read_csv("/mnt/data/Simple_Sales_Dashboard/dataset/Superstore_Sales.csv")
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Month'] = df['Order Date'].dt.to_period('M').dt.to_timestamp()
    return df

df = load_data()

# Sidebar filters
regions = st.sidebar.multiselect("Select Regions", sorted(df['Region'].unique()), default=list(sorted(df['Region'].unique())))
categories = st.sidebar.multiselect("Select Categories", sorted(df['Category'].unique()), default=list(sorted(df['Category'].unique())))

fdf = df[df['Region'].isin(regions) & df['Category'].isin(categories)]
monthly = fdf.groupby('Month', as_index=False).agg(Sales=('Sales','sum'), Profit=('Profit','sum'))
by_region = fdf.groupby('Region', as_index=False)['Sales'].sum().sort_values('Sales', ascending=False)
by_category = fdf.groupby('Category', as_index=False)['Sales'].sum().sort_values('Sales', ascending=False)

# KPIs
total_sales = monthly['Sales'].sum()
total_profit = monthly['Profit'].sum()
margin = (total_profit / total_sales) if total_sales else 0.0
k1,k2,k3 = st.columns(3)
k1.metric("Total Sales", f"${total_sales:,.0f}")
k2.metric("Total Profit", f"${total_profit:,.0f}")
k3.metric("Profit Margin", f"{margin*100:.1f}%")

# Line chart
fig1 = plt.figure(figsize=(8,4))
plt.plot(monthly['Month'], monthly['Sales'], marker='o')
plt.title('Sales over Months'); plt.xlabel('Month'); plt.ylabel('Sales (USD)'); plt.xticks(rotation=45)
st.pyplot(fig1)

# Bar chart
fig2 = plt.figure(figsize=(6,4))
plt.bar(by_region['Region'], by_region['Sales'])
plt.title('Sales by Region'); plt.xlabel('Region'); plt.ylabel('Sales (USD)')
st.pyplot(fig2)

# Donut chart
fig3 = plt.figure(figsize=(6,4))
vals = by_category['Sales'].values; labels = by_category['Category'].values
wedges, texts = plt.pie(vals, labels=labels, startangle=90, wedgeprops=dict(width=0.4))
centre_circle = plt.Circle((0,0),0.6, fc='white'); fig = plt.gcf(); fig.gca().add_artist(centre_circle)
plt.title('Sales by Category')
st.pyplot(fig3)

st.caption("Filters: use sidebar to slice by Region/Category • Time aggregation: Month-Year")
