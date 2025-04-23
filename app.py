import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from analysis import RetailAnalytics
import numpy as np

# Set page config with wider layout and custom icon
st.set_page_config(
    page_title="Retail Insight",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS
st.markdown("""
    <style>
    /* Main container styling */
    .main {
        padding: 0rem 1rem;
        background-color: #f8f9fa;
    }
    
    /* Card styling */
    .stPlotlyChart {
        background-color: white;
        border-radius: 0.8rem;
        padding: 1.2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 1.5rem;
        transition: transform 0.2s ease-in-out;
    }
    .stPlotlyChart:hover {
        transform: translateY(-2px);
    }
    
    /* Header styling */
    h1 {
        color: #1f77b4;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 2rem;
        padding-bottom: 1rem;
        border-bottom: 3px solid #1f77b4;
    }
    h2 {
        color: #2c3e50;
        font-size: 1.8rem;
        font-weight: 600;
        margin-top: 1.5rem;
    }
    h3 {
        color: #34495e;
        font-size: 1.3rem;
        font-weight: 500;
    }
    
    /* Metric card styling */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 0.8rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        text-align: center;
        transition: transform 0.2s ease-in-out;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 8px rgba(0,0,0,0.1);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        padding: 2rem 1rem;
    }
    .css-1d391kg .stSelectbox label {
        color: #2c3e50;
        font-weight: 500;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 4rem;
        white-space: pre-wrap;
        background-color: white;
        border-radius: 4px;
        color: #2c3e50;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        border-radius: 0.5rem;
        height: 3rem;
        background-color: #1f77b4;
        color: white;
        font-weight: 500;
        transition: all 0.2s ease-in-out;
    }
    .stButton > button:hover {
        background-color: #2c3e50;
        transform: translateY(-2px);
    }
    
    /* DataFrame styling */
    .dataframe {
        border: none;
        background-color: white;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .dataframe th {
        background-color: #f8f9fa;
        padding: 0.75rem !important;
        font-weight: 600;
    }
    .dataframe td {
        padding: 0.75rem !important;
    }
    
    /* Input fields styling */
    .stNumberInput > div > div > input {
        border-radius: 0.5rem;
    }
    .stSelectbox > div > div {
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize the RetailAnalytics class
@st.cache_resource
def load_analytics():
    return RetailAnalytics()

def format_number(num):
    """Format large numbers with K/M suffix"""
    if num >= 1e6:
        return f"{num/1e6:.1f}M"
    elif num >= 1e3:
        return f"{num/1e3:.1f}K"
    return f"{num:.0f}"

def format_currency(num):
    """Format currency in rupees with K/M suffix"""
    if num >= 1e6:
        return f"₹{num/1e6:.1f}M"
    elif num >= 1e3:
        return f"₹{num/1e3:.1f}K"
    return f"₹{num:.0f}"

def main():
    analytics = load_analytics()
    
    # Sidebar with improved navigation
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/shopping-cart--v2.png", width=80)
        st.title("Retail Insight")
        st.markdown("---")
        
        page = st.radio(
            "Select Analysis",
            ["📊 Sales Overview", 
             "📦 Product Analysis", 
             "📈 Inventory Analysis",
             "🔮 Sales Forecasting", 
             "🏷️ Stock Management", 
             "💡 Improvement Opportunities"]
        )
    
    # Main content area
    if page == "📊 Sales Overview":
        # Header with modern layout
        st.markdown("<div style='text-align: center; margin-bottom: 2rem;'>", unsafe_allow_html=True)
        st.title("Retail Analytics Dashboard")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Get sales trends
        trends = analytics.analyze_sales_trends()
        
        # Enhanced key metrics with animations and better formatting
        total_revenue = trends['category_performance']['total_revenue'].sum()
        avg_daily_sales = trends['weekly_sales']['weekly_revenue'].mean() / 7
        total_transactions = len(analytics.transactions_df['transaction_id'].unique())
        avg_transaction_value = total_revenue / total_transactions
        
        metrics_container = st.container()
        with metrics_container:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(
                    f"""<div class='metric-card' style='background: linear-gradient(135deg, #1f77b4, #2c3e50)'>
                        <h3 style='color: white; margin-bottom: 0.5rem;'>Total Revenue</h3>
                        <h2 style='color: white; font-size: 1.8rem;'>{format_currency(total_revenue)}</h2>
                        <p style='color: #e0e0e0; margin-top: 0.5rem;'>Overall Performance</p>
                    </div>""",
                    unsafe_allow_html=True
                )
            
            with col2:
                st.markdown(
                    f"""<div class='metric-card' style='background: linear-gradient(135deg, #2ecc71, #27ae60)'>
                        <h3 style='color: white; margin-bottom: 0.5rem;'>Avg Daily Sales</h3>
                        <h2 style='color: white; font-size: 1.8rem;'>{format_currency(avg_daily_sales)}</h2>
                        <p style='color: #e0e0e0; margin-top: 0.5rem;'>Daily Performance</p>
                    </div>""",
                    unsafe_allow_html=True
                )
            
            with col3:
                st.markdown(
                    f"""<div class='metric-card' style='background: linear-gradient(135deg, #e74c3c, #c0392b)'>
                        <h3 style='color: white; margin-bottom: 0.5rem;'>Total Transactions</h3>
                        <h2 style='color: white; font-size: 1.8rem;'>{format_number(total_transactions)}</h2>
                        <p style='color: #e0e0e0; margin-top: 0.5rem;'>Customer Activity</p>
                    </div>""",
                    unsafe_allow_html=True
                )
            
            with col4:
                st.markdown(
                    f"""<div class='metric-card' style='background: linear-gradient(135deg, #9b59b6, #8e44ad)'>
                        <h3 style='color: white; margin-bottom: 0.5rem;'>Avg Transaction</h3>
                        <h2 style='color: white; font-size: 1.8rem;'>{format_currency(avg_transaction_value)}</h2>
                        <p style='color: #e0e0e0; margin-top: 0.5rem;'>Customer Value</p>
                    </div>""",
                    unsafe_allow_html=True
                )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Create modern tabs with icons
        tabs = st.tabs([
            "📈  Sales Trends", 
            "📊  Category Analysis", 
            "⏰  Hourly Patterns", 
            "🎯  Performance Insights"
        ])
        
        with tabs[0]:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Enhanced weekly sales trend
                weekly_data = trends['weekly_sales'].copy()
                weekly_data['MA4'] = weekly_data['weekly_revenue'].rolling(4).mean()
                
                fig_weekly = go.Figure()
                fig_weekly.add_trace(go.Scatter(
                    x=weekly_data['week'],
                    y=weekly_data['weekly_revenue'],
                    name='Weekly Sales',
                    mode='lines+markers',
                    line=dict(color='#1f77b4', width=3),
                    marker=dict(size=8)
                ))
                fig_weekly.add_trace(go.Scatter(
                    x=weekly_data['week'],
                    y=weekly_data['MA4'],
                    name='4-Week Moving Average',
                    line=dict(color='#ff7f0e', width=3, dash='dash')
                ))
                fig_weekly.update_layout(
                    title={
                        'text': 'Weekly Sales Trend',
                        'y':0.95,
                        'x':0.5,
                        'xanchor': 'center',
                        'yanchor': 'top'
                    },
                    height=400,
                    template='plotly_white',
                    hovermode='x unified',
                    showlegend=True,
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1
                    )
                )
                st.plotly_chart(fig_weekly, use_container_width=True)
            
            with col2:
                # Enhanced growth indicator
                current_month_sales = weekly_data['weekly_revenue'].tail(4).mean()
                prev_month_sales = weekly_data['weekly_revenue'].tail(8).head(4).mean()
                yoy_growth = ((current_month_sales - prev_month_sales) / prev_month_sales) * 100
                
                st.markdown(
                    f"""<div class='metric-card' style='background: white; height: 400px;'>
                        <h3 style='color: #2c3e50; margin-bottom: 2rem;'>Month-over-Month Growth</h3>
                        <h1 style='color: {'#2ecc71' if yoy_growth >= 0 else '#e74c3c'}; 
                                font-size: 3rem; 
                                margin: 2rem 0;'>
                            {'+' if yoy_growth >= 0 else ''}{yoy_growth:.1f}%
                        </h1>
                        <p style='color: #7f8c8d; margin-top: 1rem;'>
                            Current Month: {format_currency(current_month_sales)}<br>
                            Previous Month: {format_currency(prev_month_sales)}
                        </p>
                    </div>""",
                    unsafe_allow_html=True
                )
        
        with tabs[1]:
            col1, col2 = st.columns(2)
            
            with col1:
                # Category performance
                fig_category = go.Figure(data=[
                    go.Bar(
                        x=trends['category_performance']['category'],
                        y=trends['category_performance']['total_revenue'],
                        marker_color='#1f77b4',
                        text=trends['category_performance']['total_revenue'].apply(lambda x: format_currency(x)),
                        textposition='auto',
                    )
                ])
                fig_category.update_layout(
                    title='Sales by Category',
                    height=500,
                    template='plotly_white',
                    xaxis_tickangle=-45
                )
                st.plotly_chart(fig_category, use_container_width=True)
            
            with col2:
                # Category share pie chart
                fig_pie = go.Figure(data=[
                    go.Pie(
                        labels=trends['category_performance']['category'],
                        values=trends['category_performance']['total_revenue'],
                        hole=0.4,
                        textinfo='label+percent',
                        marker=dict(colors=px.colors.qualitative.Set3)
                    )
                ])
                fig_pie.update_layout(
                    title='Revenue Share by Category',
                    height=500,
                    template='plotly_white'
                )
                st.plotly_chart(fig_pie, use_container_width=True)
        
        with tabs[2]:
            col1, col2 = st.columns(2)
            
            with col1:
                # Hourly sales pattern with annotations
                hourly_data = trends['hourly_sales']
                peak_hour = hourly_data.loc[hourly_data['hourly_revenue'].idxmax()]
                
                fig_hourly = go.Figure()
                fig_hourly.add_trace(go.Scatter(
                    x=hourly_data['hour'],
                    y=hourly_data['hourly_revenue'],
                    mode='lines+markers',
                    line=dict(color='#1f77b4', width=3),
                    fill='tozeroy',
                    fillcolor='rgba(31, 119, 180, 0.1)'
                ))
                fig_hourly.add_annotation(
                    x=peak_hour['hour'],
                    y=peak_hour['hourly_revenue'],
                    text=f"Peak Hour<br>{format_currency(peak_hour['hourly_revenue'])}",
                    showarrow=True,
                    arrowhead=1
                )
                fig_hourly.update_layout(
                    title='Hourly Sales Pattern',
                    height=400,
                    template='plotly_white'
                )
                st.plotly_chart(fig_hourly, use_container_width=True)
            
            with col2:
                # Transaction count by hour
                fig_trans = go.Figure()
                fig_trans.add_trace(go.Bar(
                    x=hourly_data['hour'],
                    y=hourly_data['transaction_count'],
                    marker_color='#2ecc71',
                    text=hourly_data['transaction_count'],
                    textposition='auto'
                ))
                fig_trans.update_layout(
                    title='Transaction Count by Hour',
                    height=400,
                    template='plotly_white'
                )
                st.plotly_chart(fig_trans, use_container_width=True)
        
        with tabs[3]:
            # Performance insights
            col1, col2 = st.columns(2)
            
            with col1:
                # Top performing products
                top_products = analytics.identify_top_products()['top_by_revenue'].head(5)
                fig_top = go.Figure(data=[
                    go.Bar(
                        x=top_products['total_revenue'],
                        y=top_products['product_id'].astype(str),
                        orientation='h',
                        marker_color='#3498db',
                        text=top_products['total_revenue'].apply(lambda x: format_currency(x)),
                        textposition='auto'
                    )
                ])
                fig_top.update_layout(
                    title='Top 5 Products by Revenue',
                    height=400,
                    template='plotly_white',
                    yaxis={'categoryorder': 'total ascending'}
                )
                st.plotly_chart(fig_top, use_container_width=True)
            
            with col2:
                # Wastage analysis
                wastage_data = analytics.identify_wastage_issues()
                top_wastage = wastage_data['category_wastage'].head(5)
                fig_wastage = go.Figure(data=[
                    go.Bar(
                        x=top_wastage['category'],
                        y=top_wastage['avg_wastage_rate'],
                        marker_color='#e74c3c',
                        text=top_wastage['avg_wastage_rate'].apply(lambda x: f'{x:.1f}%'),
                        textposition='auto'
                    )
                ])
                fig_wastage.update_layout(
                    title='Top 5 Categories by Wastage Rate',
                    height=400,
                    template='plotly_white',
                    xaxis_tickangle=-45
                )
                st.plotly_chart(fig_wastage, use_container_width=True)
                
            # Show category details in an expander
            with st.expander("View Detailed Category Performance"):
                st.dataframe(
                    trends['category_performance'].style.format({
                        'total_revenue': '₹{:,.2f}',
                        'total_units': '{:,.0f}'
                    })
                )
    
    elif page == "📦 Product Analysis":
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.title("Product Analysis")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Enhanced product selector with search
        products = analytics.products_df.copy()
        col1, col2 = st.columns([2, 1])
        with col1:
            selected_product = st.selectbox(
                "Select a Product",
                products['product_id'].tolist(),
                format_func=lambda x: f"Product {x} ({products[products['product_id']==x]['category'].iloc[0]})",
                help="Search and select a product to analyze"
            )
        
        # Get product insights
        insights = analytics.get_product_insights(selected_product)
        
        # Modern product info cards
        st.markdown("<br>", unsafe_allow_html=True)
        info_cols = st.columns(4)
        
        with info_cols[0]:
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Category</h3>
                    <h2 style='color: #1f77b4; font-size: 1.5rem;'>{insights['product_info']['category']}</h2>
                    <p style='color: #7f8c8d; margin-top: 0.5rem;'>Product Classification</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with info_cols[1]:
            profit_color = '#2ecc71' if insights['profitability']['profit_margin'] > 15 else '#e74c3c'
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Profit Margin</h3>
                    <h2 style='color: {profit_color}; font-size: 1.5rem;'>{insights['profitability']['profit_margin']:.1f}%</h2>
                    <p style='color: #7f8c8d; margin-top: 0.5rem;'>Product Profitability</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with info_cols[2]:
            turnover_color = '#2ecc71' if insights['inventory_metrics']['turnover_ratio'] > 2 else '#e74c3c'
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Turnover Ratio</h3>
                    <h2 style='color: {turnover_color}; font-size: 1.5rem;'>{insights['inventory_metrics']['turnover_ratio']:.2f}</h2>
                    <p style='color: #7f8c8d; margin-top: 0.5rem;'>Inventory Efficiency</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with info_cols[3]:
            stock_status = "In Stock" if insights['inventory_metrics']['avg_stock'] > insights['inventory_metrics']['turnover_ratio'] else "Low Stock"
            stock_color = '#2ecc71' if stock_status == "In Stock" else '#e74c3c'
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Stock Status</h3>
                    <h2 style='color: {stock_color}; font-size: 1.5rem;'>{stock_status}</h2>
                    <p style='color: #7f8c8d; margin-top: 0.5rem;'>Current Availability</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        # Create modern tabs for analysis
        st.markdown("<br>", unsafe_allow_html=True)
        product_tabs = st.tabs([
            "📈  Performance Trends",
            "💰  Profitability Analysis",
            "📊  Sales Distribution"
        ])
        
        with product_tabs[0]:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Enhanced sales trend visualization
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=insights['sales_trends']['date'],
                    y=insights['sales_trends']['daily_units'],
                    name='Daily Sales',
                    mode='lines',
                    line=dict(color='#1f77b4', width=2)
                ))
                fig.add_trace(go.Scatter(
                    x=insights['sales_trends']['date'],
                    y=insights['sales_trends']['7_day_ma'],
                    name='7-Day MA',
                    line=dict(color='#2ecc71', width=3)
                ))
                fig.update_layout(
                    title={
                        'text': 'Sales Performance Trend',
                        'y':0.95,
                        'x':0.5,
                        'xanchor': 'center',
                        'yanchor': 'top'
                    },
                    height=400,
                    template='plotly_white',
                    showlegend=True,
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1
                    )
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Monthly performance card
                monthly_avg = insights['sales_trends']['daily_units'].mean() * 30
                monthly_growth = ((insights['sales_trends']['daily_units'].tail(30).mean() / 
                                 insights['sales_trends']['daily_units'].head(30).mean()) - 1) * 100
                
                st.markdown(
                    f"""<div class='metric-card' style='height: 400px;'>
                        <h3 style='color: #2c3e50'>Monthly Performance</h3>
                        <div style='margin: 2rem 0;'>
                            <h2 style='color: #1f77b4; font-size: 2rem;'>{monthly_avg:.0f}</h2>
                            <p style='color: #7f8c8d;'>Avg. Monthly Units</p>
                        </div>
                        <div style='margin: 2rem 0;'>
                            <h2 style='color: {"#2ecc71" if monthly_growth >= 0 else "#e74c3c"}; font-size: 1.8rem;'>
                                {'+' if monthly_growth >= 0 else ''}{monthly_growth:.1f}%
                            </h2>
                            <p style='color: #7f8c8d;'>Monthly Growth</p>
                        </div>
                    </div>""",
                    unsafe_allow_html=True
                )
        
        with product_tabs[1]:
            # Profitability analysis
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=('Revenue vs Cost', 'Profit Breakdown'),
                specs=[[{"type": "bar"}, {"type": "pie"}]]  # Specify subplot types
            )
            
            # Revenue vs Cost
            fig.add_trace(
                go.Bar(
                    name='Revenue',
                    x=['Total'],
                    y=[insights['profitability']['total_revenue']],
                    marker_color='#2ecc71'
                ),
                row=1, col=1
            )
            fig.add_trace(
                go.Bar(
                    name='Cost',
                    x=['Total'],
                    y=[insights['profitability']['total_units'] * 
                       insights['profitability']['cost_price']],
                    marker_color='#e74c3c'
                ),
                row=1, col=1
            )
            
            # Profit Breakdown
            profit = insights['profitability']['gross_profit']
            cost = insights['profitability']['total_units'] * insights['profitability']['cost_price']
            
            fig.add_trace(
                go.Pie(
                    labels=['Profit', 'Cost'],
                    values=[profit, cost],
                    hole=0.4,
                    marker=dict(colors=['#2ecc71', '#e74c3c'])
                ),
                row=1, col=2
            )
            
            fig.update_layout(
                height=400,
                showlegend=True,
                template='plotly_white',
                title_text="Profitability Analysis"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Add profitability metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    "Gross Profit",
                    f"₹{profit:,.2f}",
                    f"{(profit / (profit + cost) * 100):.1f}% of Revenue"
                )
            with col2:
                st.metric(
                    "Total Cost",
                    f"₹{cost:,.2f}",
                    f"{(cost / (profit + cost) * 100):.1f}% of Revenue"
                )
            with col3:
                st.metric(
                    "Profit per Unit",
                    f"₹{profit / insights['profitability']['total_units']:,.2f}",
                    f"On {insights['profitability']['total_units']:,} units"
                )
        
        with product_tabs[2]:
            # Sales distribution by month
            monthly_sales = insights['monthly_sales']
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=monthly_sales.index,
                y=monthly_sales.values,
                marker_color='#1f77b4',
                text=monthly_sales.values.round(1),
                textposition='auto'
            ))
            fig.update_layout(
                title='Monthly Sales Distribution',
                xaxis_title='Month',
                yaxis_title='Average Daily Units',
                height=500,
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    elif page == "📈 Inventory Analysis":
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.title("Inventory Analysis")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Get wastage issues
        wastage_data = analytics.identify_wastage_issues()
        
        # Overview metrics
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        
        avg_wastage = wastage_data['category_wastage']['avg_wastage_rate'].mean()
        high_wastage_count = len(wastage_data['product_wastage'][wastage_data['product_wastage']['wastage_rate'] > 10])
        total_products = len(wastage_data['product_wastage'])
        
        with col1:
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Average Wastage</h3>
                    <h2 style='color: {"#e74c3c" if avg_wastage > 5 else "#2ecc71"}; font-size: 1.8rem;'>{avg_wastage:.1f}%</h2>
                    <p style='color: #7f8c8d'>Across All Categories</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with col2:
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>High Wastage Products</h3>
                    <h2 style='color: #e74c3c; font-size: 1.8rem;'>{high_wastage_count}</h2>
                    <p style='color: #7f8c8d'>Products > 10% Wastage</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with col3:
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>At Risk Percentage</h3>
                    <h2 style='color: #f39c12; font-size: 1.8rem;'>{(high_wastage_count/total_products*100):.1f}%</h2>
                    <p style='color: #7f8c8d'>Of Total Products</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with col4:
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Total Products</h3>
                    <h2 style='color: #1f77b4; font-size: 1.8rem;'>{total_products}</h2>
                    <p style='color: #7f8c8d'>Under Analysis</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        # Create tabs for detailed analysis
        st.markdown("<br>", unsafe_allow_html=True)
        inventory_tabs = st.tabs([
            "📊  Product Analysis",
            "🏷️  Category Analysis",
            "📈  Trend Analysis"
        ])
        
        with inventory_tabs[0]:
            # Enhanced product wastage visualization
            fig_wastage = go.Figure()
            fig_wastage.add_trace(go.Bar(
                x=wastage_data['product_wastage']['product_id'].astype(str),
                y=wastage_data['product_wastage']['wastage_rate'],
                marker_color=wastage_data['product_wastage']['wastage_rate'].apply(
                    lambda x: '#e74c3c' if x > 10 else '#f39c12' if x > 5 else '#2ecc71'
                ),
                text=wastage_data['product_wastage']['wastage_rate'].apply(lambda x: f'{x:.1f}%'),
                textposition='auto'
            ))
            fig_wastage.update_layout(
                title={
                    'text': 'Product Wastage Analysis',
                    'y': 0.95,
                    'x': 0.5,
                    'xanchor': 'center',
                    'yanchor': 'top'
                },
                height=500,
                template='plotly_white',
                showlegend=False,
                xaxis_title='Product ID',
                yaxis_title='Wastage Rate (%)',
                yaxis_range=[0, max(wastage_data['product_wastage']['wastage_rate']) * 1.1]
            )
            st.plotly_chart(fig_wastage, use_container_width=True)
            
            # Add a data table with sorting capability
            st.markdown("### Detailed Product Wastage Data")
            st.dataframe(
                wastage_data['product_wastage'].style.format({
                    'wastage_rate': '{:.1f}%',
                    'cost_impact': '₹{:,.2f}'
                }).background_gradient(
                    subset=['wastage_rate'],
                    cmap='RdYlGn_r'
                ),
                height=400
            )
        
        with inventory_tabs[1]:
            col1, col2 = st.columns(2)
            
            with col1:
                # Enhanced category wastage visualization
                fig_cat = go.Figure()
                fig_cat.add_trace(go.Bar(
                    x=wastage_data['category_wastage']['category'],
                    y=wastage_data['category_wastage']['avg_wastage_rate'],
                    marker_color=wastage_data['category_wastage']['avg_wastage_rate'].apply(
                        lambda x: '#e74c3c' if x > 10 else '#f39c12' if x > 5 else '#2ecc71'
                    ),
                    text=wastage_data['category_wastage']['avg_wastage_rate'].apply(lambda x: f'{x:.1f}%'),
                    textposition='auto'
                ))
                fig_cat.update_layout(
                    title='Category Wastage Analysis',
                    height=400,
                    template='plotly_white',
                    xaxis_title='Category',
                    yaxis_title='Average Wastage Rate (%)'
                )
                st.plotly_chart(fig_cat, use_container_width=True)
            
            with col2:
                # Category impact analysis
                fig_impact = go.Figure(data=[go.Pie(
                    labels=wastage_data['category_wastage']['category'],
                    values=wastage_data['category_wastage']['total_wastage'],
                    hole=0.4,
                    marker=dict(colors=px.colors.qualitative.Set3)
                )])
                fig_impact.update_layout(
                    title='Total Wastage Distribution by Category',
                    height=400,
                    template='plotly_white'
                )
                st.plotly_chart(fig_impact, use_container_width=True)
    
    elif page == "🔮 Sales Forecasting":
        st.header("Sales Forecasting")
        
        # Train the sales forecast model if not already trained
        if not analytics.sales_forecast_model:
            with st.spinner("Training sales forecast model..."):
                model_info = analytics.train_sales_forecast_model()
                st.success(f"Model trained! R² Score: {model_info['metrics']['r2']:.2f}")
        
        # Get sales forecast
        forecast = analytics.forecast_sales(days_ahead=7)
        
        # Show forecast
        st.subheader("7-Day Sales Forecast")
        fig_forecast = px.line(
            forecast,
            x='date',
            y='forecasted_units',
            color='category',
            title='Forecasted Sales Units by Category'
        )
        st.plotly_chart(fig_forecast)
        
    elif page == "🏷️ Stock Management":
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.title("Stock Management")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Get products data
        products = analytics.products_df
        
        # Create two columns for the layout
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(
                """<div style='background-color: white; padding: 1.5rem; border-radius: 0.8rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                    <h3 style='color: #2c3e50; margin-bottom: 1rem;'>Update Stock Levels</h3>
                """,
                unsafe_allow_html=True
            )
            
            # Enhanced product selector
            selected_product = st.selectbox(
                "Select Product",
                products['product_id'].tolist(),
                format_func=lambda x: f"Product {x} ({products[products['product_id']==x]['category'].iloc[0]})",
                help="Choose a product to update its stock level"
            )
            
            current_stock = analytics.get_stock_level(selected_product)
            new_stock = st.number_input(
                "New Stock Level",
                min_value=0,
                value=current_stock if current_stock is not None else 0,
                help="Enter the new stock level for the selected product"
            )
            
            reorder_point = st.number_input(
                "Reorder Point",
                min_value=0,
                value=products[products['product_id']==selected_product]['reorder_point'].iloc[0],
                help="Set the minimum stock level at which to reorder"
            )
            
            # Enhanced update button
            if st.button("Update Stock", help="Click to save the new stock level"):
                analytics.update_stock_level(selected_product, new_stock, reorder_point)
                st.success("✅ Stock level updated successfully!")
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            if current_stock is not None:
                # Create a more informative gauge chart
                fig = go.Figure()
                
                # Add gauge chart
                fig.add_trace(go.Indicator(
                    mode="gauge+number",
                    value=current_stock,
                    domain={'x': [0, 1], 'y': [0, 0.5]},
                    title={'text': "Current Stock Level", 'font': {'size': 24}},
                    gauge={
                        'axis': {'range': [0, max(current_stock * 2, 100)]},
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': reorder_point
                        },
                        'steps': [
                            {'range': [0, reorder_point], 'color': "rgba(231, 76, 60, 0.3)"},
                            {'range': [reorder_point, max(current_stock * 2, 100)], 'color': "rgba(46, 204, 113, 0.3)"}
                        ],
                        'bar': {'color': "#1f77b4"}
                    }
                ))
                
                # Add stock status indicator
                stock_status = "Low Stock" if current_stock <= reorder_point else "Adequate Stock"
                status_color = "#e74c3c" if current_stock <= reorder_point else "#2ecc71"
                
                fig.add_trace(go.Indicator(
                    mode="number+delta",
                    value=current_stock,
                    domain={'x': [0, 1], 'y': [0.6, 1]},
                    delta={'reference': reorder_point, 'relative': False},
                    title={'text': f"Stock Status: {stock_status}", 'font': {'size': 20, 'color': status_color}}
                ))
                
                fig.update_layout(
                    height=500,
                    template='plotly_white',
                    margin=dict(t=100)
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Add stock history
                st.markdown("### Stock Level History")
                history_data = analytics.inventory_df[analytics.inventory_df['product_id'] == selected_product].sort_values('date')
                if not history_data.empty:
                    fig_history = go.Figure()
                    fig_history.add_trace(go.Scatter(
                        x=history_data['date'],
                        y=history_data['starting_stock'],
                        mode='lines+markers',
                        name='Stock Level',
                        line=dict(color='#1f77b4', width=2),
                        marker=dict(size=6)
                    ))
                    fig_history.add_hline(
                        y=reorder_point,
                        line_dash="dash",
                        line_color="red",
                        annotation_text="Reorder Point"
                    )
                    fig_history.update_layout(
                        height=300,
                        template='plotly_white',
                        margin=dict(t=20),
                        showlegend=False
                    )
                    st.plotly_chart(fig_history, use_container_width=True)
    
    elif page == "💡 Improvement Opportunities":
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.title("Improvement Opportunities")
        st.markdown("</div>", unsafe_allow_html=True)
        
        opportunities = analytics.identify_improvement_opportunities()
        
        # Overview metrics
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            low_margin_count = len(opportunities['low_margin_high_sales'])
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Price Optimization</h3>
                    <h2 style='color: #e74c3c; font-size: 1.8rem;'>{low_margin_count}</h2>
                    <p style='color: #7f8c8d'>Products Need Review</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with col2:
            high_margin_count = len(opportunities['high_margin_low_sales'])
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Marketing Needed</h3>
                    <h2 style='color: #f39c12; font-size: 1.8rem;'>{high_margin_count}</h2>
                    <p style='color: #7f8c8d'>Products to Promote</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with col3:
            wastage_count = len(opportunities['high_wastage_products'])
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Wastage Issues</h3>
                    <h2 style='color: #e74c3c; font-size: 1.8rem;'>{wastage_count}</h2>
                    <p style='color: #7f8c8d'>Products at Risk</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        with col4:
            turnover_count = len(opportunities['low_turnover_products'])
            st.markdown(
                f"""<div class='metric-card'>
                    <h3 style='color: #2c3e50'>Low Turnover</h3>
                    <h2 style='color: #3498db; font-size: 1.8rem;'>{turnover_count}</h2>
                    <p style='color: #7f8c8d'>Slow Moving Items</p>
                </div>""",
                unsafe_allow_html=True
            )
        
        # Create modern tabs for detailed analysis
        st.markdown("<br>", unsafe_allow_html=True)
        opportunity_tabs = st.tabs([
            "💰  Margin Analysis",
            "📦  Inventory Issues",
            "📅  Seasonal Trends",
            "📋  Action Items"
        ])
        
        with opportunity_tabs[0]:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(
                    """<div style='background-color: white; padding: 1.5rem; border-radius: 0.8rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                        <h3 style='color: #e74c3c'>Products with Low Margin but High Sales</h3>
                        <p style='color: #7f8c8d'>These products might benefit from price optimization:</p>
                    </div>""",
                    unsafe_allow_html=True
                )
                
                fig_low_margin = go.Figure(data=[
                    go.Bar(
                        x=opportunities['low_margin_high_sales']['product_id'].astype(str),
                        y=opportunities['low_margin_high_sales']['profit_margin'],
                        marker_color='#e74c3c',
                        text=opportunities['low_margin_high_sales']['profit_margin'].apply(lambda x: f'{x:.1f}%'),
                        textposition='auto'
                    )
                ])
                fig_low_margin.update_layout(
                    title='Low Margin Products (High Sales)',
                    yaxis_title='Profit Margin (%)',
                    height=400,
                    template='plotly_white',
                    showlegend=False
                )
                st.plotly_chart(fig_low_margin, use_container_width=True)
                
                # Add interactive table with recommendations
                st.markdown("### Recommended Actions")
                for _, row in opportunities['low_margin_high_sales'].iterrows():
                    current_price = row['selling_price']
                    recommended_price = current_price * 1.1  # 10% increase
                    
                    st.markdown(
                        f"""<div style='background-color: white; padding: 1rem; border-radius: 0.5rem; margin-bottom: 0.5rem; border-left: 4px solid #e74c3c;'>
                            <h4 style='color: #2c3e50; margin: 0;'>Product {row['product_id']}</h4>
                            <p style='color: #7f8c8d; margin: 0.5rem 0;'>Current Price: ₹{current_price:.2f}</p>
                            <p style='color: #27ae60; margin: 0;'>Recommended Price: ₹{recommended_price:.2f}</p>
                        </div>""",
                        unsafe_allow_html=True
                    )
            
            with col2:
                st.markdown(
                    """<div style='background-color: white; padding: 1.5rem; border-radius: 0.8rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                        <h3 style='color: #2ecc71'>Products with High Margin but Low Sales</h3>
                        <p style='color: #7f8c8d'>These products might benefit from marketing efforts:</p>
                    </div>""",
                    unsafe_allow_html=True
                )
                
                fig_high_margin = go.Figure(data=[
                    go.Bar(
                        x=opportunities['high_margin_low_sales']['product_id'].astype(str),
                        y=opportunities['high_margin_low_sales']['profit_margin'],
                        marker_color='#2ecc71',
                        text=opportunities['high_margin_low_sales']['profit_margin'].apply(lambda x: f'{x:.1f}%'),
                        textposition='auto'
                    )
                ])
                fig_high_margin.update_layout(
                    title='High Margin Products (Low Sales)',
                    yaxis_title='Profit Margin (%)',
                    height=400,
                    template='plotly_white',
                    showlegend=False
                )
                st.plotly_chart(fig_high_margin, use_container_width=True)
                
                # Add marketing recommendations
                st.markdown("### Marketing Suggestions")
                for _, row in opportunities['high_margin_low_sales'].iterrows():
                    st.markdown(
                        f"""<div style='background-color: white; padding: 1rem; border-radius: 0.5rem; margin-bottom: 0.5rem; border-left: 4px solid #2ecc71;'>
                            <h4 style='color: #2c3e50; margin: 0;'>Product {row['product_id']}</h4>
                            <p style='color: #7f8c8d; margin: 0.5rem 0;'>Current Sales: {row['total_units']} units</p>
                            <p style='color: #27ae60; margin: 0;'>Potential Revenue Increase: ₹{row['total_revenue'] * 0.5:.2f}</p>
                        </div>""",
                        unsafe_allow_html=True
                    )
        
        with opportunity_tabs[1]:
            col1, col2 = st.columns(2)
            
            with col1:
                # Enhanced wastage visualization
                st.markdown("### High Wastage Products")
                fig_wastage = go.Figure(data=[
                    go.Bar(
                        x=opportunities['high_wastage_products']['product_id'].astype(str),
                        y=opportunities['high_wastage_products']['wastage_rate'],
                        marker_color='#e74c3c',
                        text=opportunities['high_wastage_products']['wastage_rate'].apply(lambda x: f'{x:.1f}%'),
                        textposition='auto'
                    )
                ])
                fig_wastage.update_layout(
                    title='Products with Critical Wastage',
                    yaxis_title='Wastage Rate (%)',
                    height=400,
                    template='plotly_white'
                )
                st.plotly_chart(fig_wastage, use_container_width=True)
            
            with col2:
                # Low turnover products
                st.markdown("### Low Turnover Products")
                fig_turnover = go.Figure(data=[
                    go.Bar(
                        x=opportunities['low_turnover_products']['product_id'].astype(str),
                        y=opportunities['low_turnover_products']['turnover_ratio'],
                        marker_color='#3498db',
                        text=opportunities['low_turnover_products']['turnover_ratio'].apply(lambda x: f'{x:.2f}'),
                        textposition='auto'
                    )
                ])
                fig_turnover.update_layout(
                    title='Products with Low Inventory Turnover',
                    yaxis_title='Turnover Ratio',
                    height=400,
                    template='plotly_white'
                )
                st.plotly_chart(fig_turnover, use_container_width=True)
        
        with opportunity_tabs[2]:
            # Enhanced seasonal analysis
            st.markdown("### Seasonal Sales Patterns")
            
            # Create a more informative seasonal visualization
            fig_seasonal = go.Figure()
            
            # Add peak months
            fig_seasonal.add_trace(go.Bar(
                x=opportunities['peak_months']['month'],
                y=opportunities['peak_months']['monthly_revenue'],
                name='Peak Months',
                marker_color='#2ecc71',
                text=opportunities['peak_months']['monthly_revenue'].apply(lambda x: format_currency(x)),
                textposition='auto'
            ))
            
            # Add slow months
            fig_seasonal.add_trace(go.Bar(
                x=opportunities['slow_months']['month'],
                y=opportunities['slow_months']['monthly_revenue'],
                name='Slow Months',
                marker_color='#e74c3c',
                text=opportunities['slow_months']['monthly_revenue'].apply(lambda x: format_currency(x)),
                textposition='auto'
            ))
            
            fig_seasonal.update_layout(
                title={
                    'text': 'Revenue Distribution by Month',
                    'y': 0.95,
                    'x': 0.5,
                    'xanchor': 'center',
                    'yanchor': 'top'
                },
                xaxis_title='Month',
                yaxis_title='Monthly Revenue',
                height=500,
                template='plotly_white',
                barmode='group',
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            st.plotly_chart(fig_seasonal, use_container_width=True)
            
            # Add seasonal recommendations
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(
                    """<div style='background-color: white; padding: 1.5rem; border-radius: 0.8rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                        <h3 style='color: #2ecc71'>Peak Season Strategies</h3>
                    </div>""",
                    unsafe_allow_html=True
                )
                
                for _, row in opportunities['peak_months'].iterrows():
                    st.markdown(
                        f"""<div style='background-color: white; padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0; border-left: 4px solid #2ecc71;'>
                            <h4 style='color: #2c3e50'>{row['month']}</h4>
                            <p style='color: #7f8c8d'>Revenue: {format_currency(row['monthly_revenue'])}</p>
                            <ul style='color: #2c3e50; margin: 0.5rem 0;'>
                                <li>Increase inventory levels</li>
                                <li>Plan promotional events</li>
                                <li>Optimize pricing strategy</li>
                            </ul>
                        </div>""",
                        unsafe_allow_html=True
                    )
            
            with col2:
                st.markdown(
                    """<div style='background-color: white; padding: 1.5rem; border-radius: 0.8rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                        <h3 style='color: #e74c3c'>Slow Season Strategies</h3>
                    </div>""",
                    unsafe_allow_html=True
                )
                
                for _, row in opportunities['slow_months'].iterrows():
                    st.markdown(
                        f"""<div style='background-color: white; padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0; border-left: 4px solid #e74c3c;'>
                            <h4 style='color: #2c3e50'>{row['month']}</h4>
                            <p style='color: #7f8c8d'>Revenue: {format_currency(row['monthly_revenue'])}</p>
                            <ul style='color: #2c3e50; margin: 0.5rem 0;'>
                                <li>Reduce inventory levels</li>
                                <li>Run special discounts</li>
                                <li>Focus on cost control</li>
                            </ul>
                        </div>""",
                        unsafe_allow_html=True
                    )
        
        with opportunity_tabs[3]:
            # Action items summary
            st.markdown(
                """<div style='background-color: white; padding: 1.5rem; border-radius: 0.8rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                    <h3 style='color: #2c3e50'>Priority Action Items</h3>
                </div>""",
                unsafe_allow_html=True
            )
            
            # Create action items with priority levels
            action_items = [
                {
                    'priority': 'High',
                    'category': 'Pricing',
                    'description': f'Review and adjust prices for {low_margin_count} products with low margins',
                    'impact': 'Immediate profit improvement',
                    'color': '#e74c3c'
                },
                {
                    'priority': 'High',
                    'category': 'Inventory',
                    'description': f'Address wastage issues in {wastage_count} products',
                    'impact': 'Reduce costs and improve efficiency',
                    'color': '#e74c3c'
                },
                {
                    'priority': 'Medium',
                    'category': 'Marketing',
                    'description': f'Create promotion strategy for {high_margin_count} high-margin products',
                    'impact': 'Increase sales volume',
                    'color': '#f39c12'
                },
                {
                    'priority': 'Medium',
                    'category': 'Operations',
                    'description': f'Optimize inventory for {turnover_count} low-turnover products',
                    'impact': 'Improve working capital efficiency',
                    'color': '#f39c12'
                }
            ]
            
            for item in action_items:
                st.markdown(
                    f"""<div style='background-color: white; padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0; border-left: 4px solid {item["color"]};'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <h4 style='color: #2c3e50; margin: 0;'>{item['category']}</h4>
                            <span style='background-color: {item["color"]}; color: white; padding: 0.2rem 0.5rem; border-radius: 0.3rem;'>
                                {item['priority']} Priority
                            </span>
                        </div>
                        <p style='color: #2c3e50; margin: 0.5rem 0;'>{item['description']}</p>
                        <p style='color: #7f8c8d; margin: 0;'>Impact: {item['impact']}</p>
                    </div>""",
                    unsafe_allow_html=True
                )

if __name__ == "__main__":
    main() 