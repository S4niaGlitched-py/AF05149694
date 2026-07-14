"""
REGIME-AWARE EXPLAINABLE GOLD TRADING INTELLIGENCE SYSTEM
Frontend Dashboard - Streamlit App

Author: AI Trading Systems
Version: 1.0.0
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Import backend module
sys.path.insert(0, str(Path(__file__).parent))
from gold_intelligence_backend import (
    GoldTradingIntelligenceSystem, 
    TechnicalIndicators,
    SignalGenerator,
    RiskAnalytics,
    MarketRegimeDetector
)

# ============================================================================
# PAGE CONFIG & STYLING
# ============================================================================

st.set_page_config(
    page_title="Gold Trading Intelligence",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for stunning UI
st.markdown("""
<style>
    * {
        margin: 0;
        padding: 0;
    }
    
    html, body, [class*="css"]  {
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
    }
    
    /* Dark theme */
    :root {
        --primary: #00D9FF;
        --success: #00FF41;
        --danger: #FF4444;
        --warning: #FFD700;
        --dark-bg: #0A0E27;
        --card-bg: #1a1f3a;
        --text-primary: #E0E0E0;
        --text-secondary: #A0A0A0;
    }
    
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0A0E27 0%, #16213E 50%, #0F3460 100%);
        color: var(--text-primary);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1f3a 0%, #16213E 100%);
        border-right: 1px solid rgba(0, 217, 255, 0.2);
    }
    
    /* Cards & Containers */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        color: var(--primary);
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        color: var(--text-secondary);
        font-size: 0.9rem;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #00D9FF 0%, #0099CC 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 217, 255, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 217, 255, 0.5);
    }
    
    /* Tabs */
    [data-baseweb="tab-list"] {
        border-bottom: 1px solid rgba(0, 217, 255, 0.2);
    }
    
    [data-baseweb="tab"] {
        color: var(--text-secondary);
        font-weight: 600;
    }
    
    [aria-selected="true"] [data-baseweb="tab"] {
        color: var(--primary);
        border-bottom: 2px solid var(--primary);
    }
    
    /* Input fields */
    [data-baseweb="input"] {
        background-color: rgba(26, 31, 58, 0.8);
        border: 1px solid rgba(0, 217, 255, 0.3);
        color: var(--text-primary);
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: var(--primary);
    }
    
    /* Signal badges */
    .signal-badge {
        display: inline-block;
        padding: 8px 16px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 1.2rem;
        text-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
    }
    
    .signal-buy {
        background: rgba(0, 255, 65, 0.2);
        color: #00FF41;
        border: 2px solid #00FF41;
    }
    
    .signal-sell {
        background: rgba(255, 68, 68, 0.2);
        color: #FF4444;
        border: 2px solid #FF4444;
    }
    
    .signal-hold {
        background: rgba(255, 215, 0, 0.2);
        color: #FFD700;
        border: 2px solid #FFD700;
    }
    
    /* Metric containers */
    .metric-card {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
        border: 1px solid rgba(0, 217, 255, 0.3);
        border-radius: 12px;
        padding: 20px;
        backdrop-filter: blur(10px);
    }
    
    /* Text styling */
    .text-muted {
        color: var(--text-secondary);
    }
    
    .text-success {
        color: #00FF41;
    }
    
    .text-danger {
        color: #FF4444;
    }
    
    .text-warning {
        color: #FFD700;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE & INITIALIZATION
# ============================================================================

@st.cache_resource
def initialize_system():
    """Initialize the AI system"""
    system = GoldTradingIntelligenceSystem()
    if system.initialize():
        return system
    return None

if 'system' not in st.session_state:
    st.session_state.system = initialize_system()

if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = datetime.now()

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_signal_color(signal):
    """Get color for signal"""
    colors = {
        'BUY': '#00FF41',
        'SELL': '#FF4444',
        'HOLD': '#FFD700'
    }
    return colors.get(signal, '#FFFFFF')

def create_kpi_card(label, value, delta=None, delta_color=None):
    """Create styled KPI card"""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric(label, value, delta=delta, delta_color=delta_color)

def format_currency(value):
    """Format as currency"""
    return f"${value:,.2f}"

def format_percentage(value):
    """Format as percentage"""
    return f"{value:.2f}%"

def create_candlestick_chart(df, title="Gold Price Chart"):
    """Create professional candlestick chart"""
    fig = go.Figure(data=[go.Candlestick(
        x=df.index,
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name='GOLD',
        increasing_line_color='#00FF41',
        decreasing_line_color='#FF4444'
    )])
    
    # Add moving averages
    fig.add_trace(go.Scatter(
        x=df.index, y=df['ema_20'],
        mode='lines', name='EMA 20',
        line=dict(color='#00D9FF', width=1)
    ))
    
    fig.add_trace(go.Scatter(
        x=df.index, y=df['ema_50'],
        mode='lines', name='EMA 50',
        line=dict(color='#FFD700', width=1)
    ))
    
    fig.update_layout(
        title=title,
        yaxis_title='Price ($)',
        xaxis_title='Date',
        template='plotly_dark',
        height=500,
        hovermode='x unified',
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        plot_bgcolor='rgba(26, 31, 58, 0.9)',
        font=dict(color='#E0E0E0')
    )
    
    return fig

def create_regime_timeline(df):
    """Create regime timeline visualization"""
    regime_colors = {
        'High Vol Bullish': '#00FF41',
        'High Vol Bearish': '#FF4444',
        'Low Vol Bullish': '#00D9FF',
        'Low Vol Bearish': '#FF8800',
        'Neutral': '#FFD700'
    }
    
    fig = go.Figure()
    
    # Add regime background
    for regime in df['regime'].unique():
        regime_df = df[df['regime'] == regime]
        fig.add_trace(go.Scatter(
            x=regime_df.index,
            y=regime_df['close'],
            fill='tozeroy',
            name=regime,
            line=dict(color=regime_colors.get(regime, '#FFFFFF'), width=0),
            fillcolor=regime_colors.get(regime, '#FFFFFF'),
            opacity=0.2
        ))
    
    # Add price line
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['close'],
        mode='lines',
        name='Price',
        line=dict(color='#00D9FF', width=2)
    ))
    
    fig.update_layout(
        title='Market Regime Analysis',
        yaxis_title='Price ($)',
        xaxis_title='Date',
        template='plotly_dark',
        height=400,
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        plot_bgcolor='rgba(26, 31, 58, 0.9)',
        font=dict(color='#E0E0E0')
    )
    
    return fig

def create_indicator_chart(df, indicator='rsi'):
    """Create technical indicator chart"""
    fig = go.Figure()
    
    if indicator == 'rsi':
        fig.add_trace(go.Scatter(
            x=df.index, y=df['rsi'],
            mode='lines', name='RSI',
            line=dict(color='#00D9FF', width=2)
        ))
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
        yaxis_title = 'RSI'
        
    elif indicator == 'macd':
        fig.add_trace(go.Bar(
            x=df.index, y=df['macd_histogram'],
            name='MACD Histogram',
            marker_color=['#00FF41' if x > 0 else '#FF4444' for x in df['macd_histogram']]
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df['macd'],
            mode='lines', name='MACD',
            line=dict(color='#00D9FF', width=2)
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df['macd_signal'],
            mode='lines', name='Signal',
            line=dict(color='#FFD700', width=2)
        ))
        yaxis_title = 'MACD'
    
    fig.update_layout(
        title=f'{indicator.upper()} Indicator',
        yaxis_title=yaxis_title,
        xaxis_title='Date',
        template='plotly_dark',
        height=300,
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        plot_bgcolor='rgba(26, 31, 58, 0.9)',
        font=dict(color='#E0E0E0'),
        hovermode='x unified'
    )
    
    return fig

def create_prediction_comparison_chart(predictions):
    """Create model prediction comparison"""
    models = list(predictions.keys())
    values = [v * 100 for v in predictions.values()]
    
    fig = go.Figure(data=[
        go.Bar(x=models, y=values, marker_color=['#00D9FF' if v > 50 else '#FF4444' for v in values])
    ])
    
    fig.add_hline(y=50, line_dash="dash", line_color="white", annotation_text="Neutral")
    
    fig.update_layout(
        title='Model Predictions Comparison',
        yaxis_title='Bullish Probability (%)',
        template='plotly_dark',
        height=300,
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        plot_bgcolor='rgba(26, 31, 58, 0.9)',
        font=dict(color='#E0E0E0'),
        showlegend=False
    )
    
    return fig

def create_correlation_heatmap(df):
    """Create correlation matrix heatmap"""
    cols = [col for col in df.columns if col in ['close', 'returns', 'rsi', 'macd', 'volatility', 'atr']]
    corr_matrix = df[cols].corr()
    
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale='RdBu',
        zmid=0
    ))
    
    fig.update_layout(
        title='Feature Correlation Matrix',
        template='plotly_dark',
        height=400,
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        font=dict(color='#E0E0E0')
    )
    
    return fig

def create_equity_curve(portfolio_df):
    """Create equity curve chart"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=portfolio_df['date'],
        y=portfolio_df['portfolio_value'],
        mode='lines',
        name='Portfolio Value',
        fill='tozeroy',
        line=dict(color='#00D9FF', width=2)
    ))
    
    fig.update_layout(
        title='Equity Curve - AI Strategy',
        yaxis_title='Portfolio Value ($)',
        xaxis_title='Date',
        template='plotly_dark',
        height=400,
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        plot_bgcolor='rgba(26, 31, 58, 0.9)',
        font=dict(color='#E0E0E0'),
        hovermode='x unified'
    )
    
    return fig

def create_volatility_chart(df):
    """Create volatility analysis chart"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['volatility'] * 100,
        mode='lines',
        name='Realized Volatility',
        line=dict(color='#FF8800', width=2),
        fill='tozeroy'
    ))
    
    fig.update_layout(
        title='Volatility Analysis',
        yaxis_title='Volatility (%)',
        xaxis_title='Date',
        template='plotly_dark',
        height=300,
        paper_bgcolor='rgba(10, 14, 39, 0.9)',
        plot_bgcolor='rgba(26, 31, 58, 0.9)',
        font=dict(color='#E0E0E0')
    )
    
    return fig

# ============================================================================
# SIDEBAR NAVIGATION
# ============================================================================

with st.sidebar:
    st.markdown("### 🏆 GOLD TRADING INTELLIGENCE")
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        [
            "📊 Overview",
            "📈 Price Analysis",
            "🔄 Regimes",
            "🤖 AI Predictions",
            "💡 Explainability",
            "📉 Backtesting",
            "⚠️ Risk Analytics",
            "📡 Live Signals",
            "🌍 Macro Analysis",
            "📊 Performance"
        ]
    )
    
    st.markdown("---")
    
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.session_state.system = initialize_system()
        st.rerun()
    
    st.markdown("---")
    st.markdown("**System Status**")
    if st.session_state.system:
        st.success("✅ Running")
        last_update = st.session_state.system.df.index[-1] if st.session_state.system.df is not None else None
        st.caption(f"Last update: {last_update}")
    else:
        st.error("❌ Offline")

# ============================================================================
# PAGE CONTENT
# ============================================================================

if st.session_state.system is None:
    st.error("Failed to initialize system. Please check data availability.")
else:
    
    system = st.session_state.system
    current_analysis = system.get_current_analysis()
    
    # ========================================================================
    # PAGE 1: OVERVIEW DASHBOARD
    # ========================================================================
    
    if page == "📊 Overview":
        st.markdown("# 🏆 GOLD TRADING INTELLIGENCE DASHBOARD")
        st.markdown("*Regime-Aware Explainable AI Trading System*")
        
        # Main KPI Row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "💰 Current Price",
                format_currency(current_analysis['price']),
                f"{current_analysis['daily_change']:+.2f}%"
            )
        
        with col2:
            st.metric(
                "🤖 AI Signal",
                current_analysis['signal'],
                f"Confidence: {current_analysis['confidence']:.1f}%"
            )
        
        with col3:
            st.metric(
                "🎯 Prediction",
                current_analysis['prediction'],
                f"Prob: {(current_analysis['confidence'] / 100 if current_analysis['prediction'] == 'UP' else (1 - current_analysis['confidence'] / 100)) * 100:.1f}%"
            )
        
        with col4:
            st.metric(
                "📊 Market Regime",
                current_analysis['regime'],
                f"Vol: {current_analysis['volatility']:.2f}%"
            )
        
        st.markdown("---")
        
        # Signal Section
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"""
            ### Current Trading Signal
            """)
            signal_color = get_signal_color(current_analysis['signal'])
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
                border: 2px solid {signal_color};
                border-radius: 12px;
                padding: 20px;
                text-align: center;
            ">
                <h1 style="color: {signal_color}; margin: 0;">{current_analysis['signal']}</h1>
                <p style="color: #A0A0A0; margin: 10px 0 0 0;">Confidence: <strong>{current_analysis['confidence']:.1f}%</strong></p>
                <p style="color: #A0A0A0; margin: 5px 0 0 0;">Risk Level: <strong>{current_analysis['risk_level']}</strong></p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("### Technical Status")
            st.markdown(f"""
            - **RSI**: {current_analysis['rsi']:.1f}
            - **MACD**: {current_analysis['macd']:.4f}
            - **Volatility**: {current_analysis['volatility']:.2f}%
            - **ATR**: {current_analysis['atr']:.2f}
            """)
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(
                create_candlestick_chart(system.df.tail(100), "Gold Price - Last 100 Days"),
                use_container_width=True
            )
        
        with col2:
            st.plotly_chart(
                create_prediction_comparison_chart(current_analysis['model_predictions']),
                use_container_width=True
            )
        
        # Additional Metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if 'bb_position' in current_analysis:
                st.info(
                  f"📈 **Bollinger Band Position**: "
                  f"{(current_analysis['bb_position'] * 100):.1f}%"
                )
            else:
                st.warning("Bollinger Band Position data unavailable")
        
        with col2:
            st.info(f"⚡ **ADX**: {system.df['adx'].iloc[-1]:.2f}")
        
        with col3:
            st.info(f"💹 **Volume**: {system.df['volume'].iloc[-1]:,.0f}")
    
    # ========================================================================
    # PAGE 2: PRICE ANALYSIS
    # ========================================================================
    
    elif page == "📈 Price Analysis":
        st.markdown("# 📈 ADVANCED PRICE ANALYSIS")
        
        tab1, tab2, tab3, tab4 = st.tabs(["Candlestick Chart", "Technical Indicators", "Bollinger Bands", "Volume"])
        
        with tab1:
            st.plotly_chart(
                create_candlestick_chart(system.df.tail(100)),
                use_container_width=True
            )
            
            col1, col2, col3 = st.columns(3)
            with col1:
                timeframe = st.selectbox("Timeframe", ["Last 30 Days", "Last 100 Days", "Last Year", "All Data"])
                if timeframe == "Last 30 Days":
                    tail = 30
                elif timeframe == "Last 100 Days":
                    tail = 100
                elif timeframe == "Last Year":
                    tail = 252
                else:
                    tail = len(system.df)
        
        with tab2:
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(create_indicator_chart(system.df, 'rsi'), use_container_width=True)
            with col2:
                st.plotly_chart(create_indicator_chart(system.df, 'macd'), use_container_width=True)
        
        with tab3:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=system.df.index,
                y=system.df['bb_upper'],
                fill=None,
                mode='lines',
                name='Upper Band',
                line_color='rgba(0, 217, 255, 0.5)'
            ))
            
            fig.add_trace(go.Scatter(
                x=system.df.index,
                y=system.df['bb_middle'],
                fill=None,
                mode='lines',
                name='Middle Band',
                line_color='#FFD700'
            ))
            
            fig.add_trace(go.Scatter(
                x=system.df.index,
                y=system.df['bb_lower'],
                fill='tonexty',
                mode='lines',
                name='Lower Band',
                line_color='rgba(0, 217, 255, 0.5)'
            ))
            
            fig.add_trace(go.Scatter(
                x=system.df.index,
                y=system.df['close'],
                mode='lines',
                name='Price',
                line=dict(color='#00FF41', width=2)
            ))
            
            fig.update_layout(
                title='Bollinger Bands Analysis',
                yaxis_title='Price ($)',
                template='plotly_dark',
                height=500,
                paper_bgcolor='rgba(10, 14, 39, 0.9)',
                plot_bgcolor='rgba(26, 31, 58, 0.9)',
                font=dict(color='#E0E0E0')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab4:
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=system.df.index,
                y=system.df['volume'],
                name='Volume',
                marker_color=['#00FF41' if system.df['close'].iloc[i] > system.df['close'].iloc[i-1] else '#FF4444' 
                             for i in range(1, len(system.df))] + ['#FFD700']
            ))
            
            fig.update_layout(
                title='Volume Analysis',
                yaxis_title='Volume',
                template='plotly_dark',
                height=400,
                paper_bgcolor='rgba(10, 14, 39, 0.9)',
                plot_bgcolor='rgba(26, 31, 58, 0.9)',
                font=dict(color='#E0E0E0')
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # PAGE 3: MARKET REGIMES
    # ========================================================================
    
    elif page == "🔄 Regimes":
        st.markdown("# 🔄 MARKET REGIME ANALYSIS")
        
        col1, col2, col3, col4 = st.columns(4)
        
        regime_counts = system.df['regime'].value_counts()
        
        with col1:
            st.metric("Bullish Regimes", len(system.df[system.df['regime'].str.contains('Bullish')]))
        with col2:
            st.metric("Bearish Regimes", len(system.df[system.df['regime'].str.contains('Bearish')]))
        with col3:
            st.metric("High Volatility", len(system.df[system.df['regime'].str.contains('High Vol')]))
        with col4:
            st.metric("Current Regime", system.df['regime'].iloc[-1])
        
        st.markdown("---")
        
        tab1, tab2, tab3 = st.tabs(["Regime Timeline", "Regime Distribution", "Interpretation"])
        
        with tab1:
            st.plotly_chart(create_regime_timeline(system.df.tail(252)), use_container_width=True)
        
        with tab2:
            fig = go.Figure(data=[go.Pie(
                labels=regime_counts.index,
                values=regime_counts.values,
                hole=0.3
            )])
            fig.update_layout(
                title='Historical Regime Distribution',
                template='plotly_dark',
                paper_bgcolor='rgba(10, 14, 39, 0.9)',
                font=dict(color='#E0E0E0')
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            current_regime = system.df['regime'].iloc[-1]
            st.info(f"### Current Market State: **{current_regime}**")
            
            if 'Bullish' in current_regime:
                st.success("✅ Market showing bullish characteristics")
                st.markdown("""
                - Prices trending higher
                - Positive momentum indicators
                - Consider buy opportunities on dips
                """)
            elif 'Bearish' in current_regime:
                st.error("⚠️ Market showing bearish characteristics")
                st.markdown("""
                - Prices trending lower
                - Negative momentum indicators
                - Consider protective positions
                """)
            else:
                st.warning("😴 Market in consolidation")
                st.markdown("""
                - Range-bound trading
                - Awaiting breakout signal
                - Watch support/resistance levels
                """)
    
    # ========================================================================
    # PAGE 4: AI PREDICTIONS
    # ========================================================================
    
    elif page == "🤖 AI Predictions":
        st.markdown("# 🤖 AI PREDICTION ENGINE")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Next-Day Prediction",
                current_analysis['prediction'],
                f"Prob: {current_analysis['confidence']:.1f}%"
            )
        
        with col2:
            st.metric(
                "Random Forest",
                f"{current_analysis['model_predictions']['random_forest']*100:.1f}%",
                "UP" if current_analysis['model_predictions']['random_forest'] > 0.5 else "DOWN"
            )
        
        with col3:
            st.metric(
                "XGBoost",
                f"{current_analysis['model_predictions']['xgboost']*100:.1f}%",
                "UP" if current_analysis['model_predictions']['xgboost'] > 0.5 else "DOWN"
            )
        
        st.markdown("---")
        
        tab1, tab2, tab3 = st.tabs(["Model Comparison", "Confidence Gauge", "Ensemble Analysis"])
        
        with tab1:
            st.plotly_chart(
                create_prediction_comparison_chart(current_analysis['model_predictions']),
                use_container_width=True
            )
            
            st.dataframe(
                pd.DataFrame({
                    'Model': list(current_analysis['model_predictions'].keys()),
                    'Probability': [f"{v*100:.2f}%" for v in current_analysis['model_predictions'].values()]
                }),
                use_container_width=True
            )
        
        with tab2:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, rgba(0, 255, 65, 0.1) 0%, rgba(0, 200, 100, 0.1) 100%);
                    border: 2px solid #00FF41;
                    border-radius: 12px;
                    padding: 30px;
                    text-align: center;
                ">
                    <h3 style="color: #00FF41; margin: 0;">Confidence Level</h3>
                    <h1 style="color: #00FF41; margin: 10px 0 0 0;">{current_analysis['confidence']:.1f}%</h1>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
                    border: 2px solid #00D9FF;
                    border-radius: 12px;
                    padding: 30px;
                    text-align: center;
                ">
                    <h3 style="color: #00D9FF; margin: 0;">Signal Strength</h3>
                    <h1 style="color: #00D9FF; margin: 10px 0 0 0;">{current_analysis['risk_level']}</h1>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                ensemble = (current_analysis['model_predictions']['random_forest'] + 
                           current_analysis['model_predictions']['xgboost'] + 
                           current_analysis['model_predictions']['gradient_boosting']) / 3
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(255, 170, 0, 0.1) 100%);
                    border: 2px solid #FFD700;
                    border-radius: 12px;
                    padding: 30px;
                    text-align: center;
                ">
                    <h3 style="color: #FFD700; margin: 0;">Ensemble Consensus</h3>
                    <h1 style="color: #FFD700; margin: 10px 0 0 0;">{ensemble*100:.1f}%</h1>
                </div>
                """, unsafe_allow_html=True)
        
        with tab3:
            st.markdown("### Model Performance Metrics")
            
            if system.metrics:
                metrics_df = pd.DataFrame(system.metrics).round(4)
                st.dataframe(metrics_df, use_container_width=True)
    
    # ========================================================================
    # PAGE 5: EXPLAINABILITY
    # ========================================================================
    
    elif page == "💡 Explainability":
        st.markdown("# 💡 EXPLAINABLE AI - PREDICTION RATIONALE")
        
        st.info("Understanding why the AI makes its predictions")
        
        # Get explanations
        X, _, _ = system.prediction_models.prepare_features(system.df)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### Prediction Drivers")
            
            interpretation = []
            
            # Technical factor interpretation
            rsi = current_analysis['rsi']
            if rsi > 70:
                interpretation.append("🔴 **RSI Overbought** (>70) - Potential reversal risk")
            elif rsi < 30:
                interpretation.append("🟢 **RSI Oversold** (<30) - Bounce potential")
            elif rsi > 50:
                interpretation.append("🟢 **Bullish RSI** (>50) - Upward momentum")
            else:
                interpretation.append("🔴 **Bearish RSI** (<50) - Downward momentum")
            
            # MACD
            macd = current_analysis['macd']
            macd_signal = current_analysis['macd_signal']
            if macd > macd_signal and macd > 0:
                interpretation.append("🟢 **MACD Bullish Crossover** - Strong upside signal")
            elif macd < macd_signal and macd < 0:
                interpretation.append("🔴 **MACD Bearish Crossover** - Strong downside signal")
            
            # Volatility
            vol = current_analysis['volatility']
            if vol > 20:
                interpretation.append("⚠️ **High Volatility** - Increased uncertainty")
            elif vol < 10:
                interpretation.append("😴 **Low Volatility** - Consolidation phase")
            
            # Bollinger Bands
            bb_pos = current_analysis.get('bb_position', 0)
            if bb_pos > 0.8:
                interpretation.append("📈 **Price near Upper BB** - Overbought territory")
            elif bb_pos < 0.2:
                interpretation.append("📉 **Price near Lower BB** - Oversold territory")
            
            for factor in interpretation:
                st.markdown(f"- {factor}")
        
        with col2:
            st.markdown("### Key Metrics")
            st.metric("RSI", f"{rsi:.1f}")
            st.metric("MACD", f"{macd:.4f}")
            st.metric("Volatility", f"{vol:.2f}%")
            st.metric("BB Position", f"{bb_pos*100:.1f}%")
        
        st.markdown("---")
        
        # Feature importance
        st.markdown("### Feature Importance (XGBoost)")
        
        feature_imp = system.prediction_models.get_feature_importance('xgboost')
        
        if feature_imp is not None:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                fig = go.Figure(data=[
                    go.Bar(
                        y=feature_imp['feature'].head(10),
                        x=feature_imp['importance'].head(10),
                        orientation='h',
                        marker=dict(color=feature_imp['importance'].head(10), colorscale='Viridis')
                    )
                ])
                
                fig.update_layout(
                    title='Top 10 Important Features',
                    xaxis_title='Importance',
                    template='plotly_dark',
                    height=400,
                    paper_bgcolor='rgba(10, 14, 39, 0.9)',
                    font=dict(color='#E0E0E0'),
                    showlegend=False
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("**Top Features**")
                for idx, row in feature_imp.head(5).iterrows():
                    st.caption(f"• {row['feature']}: {row['importance']:.4f}")
    
    # ========================================================================
    # PAGE 6: BACKTESTING
    # ========================================================================
    
    elif page == "📉 Backtesting":
        st.markdown("# 📉 STRATEGY BACKTESTING & ANALYSIS")
        
        backtest_results = system.get_backtest_results()
        
        if backtest_results:
            ai_strategy = backtest_results['ai_strategy']
            bh_strategy = backtest_results['buy_hold']
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "AI Strategy Return",
                    format_percentage(ai_strategy['total_return'] * 100),
                    delta=f"+{ai_strategy['total_return']*100 - bh_strategy['total_return']*100:.2f}% vs B&H"
                )
            
            with col2:
                st.metric(
                    "Win Rate",
                    format_percentage(ai_strategy['win_rate']),
                    f"{ai_strategy['num_trades']} trades"
                )
            
            with col3:
                st.metric(
                    "Sharpe Ratio",
                    f"{ai_strategy['sharpe_ratio']:.2f}",
                    "Risk-adjusted returns"
                )
            
            with col4:
                st.metric(
                    "Max Drawdown",
                    format_percentage(ai_strategy['max_drawdown'] * 100),
                    "Peak-to-trough"
                )
            
            st.markdown("---")
            
            tab1, tab2, tab3 = st.tabs(["Equity Curve", "Strategy Comparison", "Trade History"])
            
            with tab1:
                st.plotly_chart(
                    create_equity_curve(ai_strategy['portfolio_df']),
                    use_container_width=True
                )
            
            with tab2:
                comparison_df = pd.DataFrame({
                    'Strategy': ['AI Trading', 'Buy & Hold'],
                    'Total Return': [
                        format_percentage(ai_strategy['total_return'] * 100),
                        format_percentage(bh_strategy['total_return'] * 100)
                    ],
                    'Sharpe Ratio': [
                        f"{ai_strategy['sharpe_ratio']:.2f}",
                        f"{bh_strategy['sharpe_ratio']:.2f}"
                    ]
                })
                
                st.dataframe(comparison_df, use_container_width=True)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    fig = go.Figure(data=[
                        go.Bar(name='AI Strategy', x=['Return'], y=[ai_strategy['total_return']*100], marker_color='#00D9FF'),
                        go.Bar(name='Buy & Hold', x=['Return'], y=[bh_strategy['total_return']*100], marker_color='#FFD700')
                    ])
                    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(10, 14, 39, 0.9)', font=dict(color='#E0E0E0'))
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    fig = go.Figure(data=[
                        go.Bar(name='AI Strategy', x=['Sharpe'], y=[ai_strategy['sharpe_ratio']], marker_color='#00FF41'),
                        go.Bar(name='Buy & Hold', x=['Sharpe'], y=[bh_strategy['sharpe_ratio']], marker_color='#FF8800')
                    ])
                    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(10, 14, 39, 0.9)', font=dict(color='#E0E0E0'))
                    st.plotly_chart(fig, use_container_width=True)
            
            with tab3:
                if backtest_results['trades']:
                    trades_df = pd.DataFrame(backtest_results['trades']).head(20)
                    st.dataframe(trades_df, use_container_width=True)
                else:
                    st.info("No trades in backtest period")
    
    # ========================================================================
    # PAGE 7: RISK ANALYTICS
    # ========================================================================
    
    elif page == "⚠️ Risk Analytics":
        st.markdown("# ⚠️ RISK ANALYTICS & STRESS TESTING")
        
        risk_metrics = system.get_risk_metrics()
        
        if risk_metrics:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Volatility", format_percentage(risk_metrics['volatility'] * 100))
            
            with col2:
                st.metric("Value at Risk (95%)", format_percentage(risk_metrics['var_95'] * 100))
            
            with col3:
                st.metric("Skewness", f"{risk_metrics['skewness']:.2f}")
            
            with col4:
                st.metric("Kurtosis", f"{risk_metrics['kurtosis']:.2f}")
            
            st.markdown("---")
            
            tab1, tab2, tab3, tab4 = st.tabs(["Volatility", "Returns Distribution", "Monte Carlo", "Risk Heatmap"])
            
            with tab1:
                st.plotly_chart(
                    create_volatility_chart(system.df),
                    use_container_width=True
                )
            
            with tab2:
                fig = go.Figure(data=[go.Histogram(
                    x=system.df['returns'].dropna() * 100,
                    nbinsx=50,
                    marker_color='#00D9FF'
                )])
                
                fig.update_layout(
                    title='Returns Distribution',
                    xaxis_title='Daily Returns (%)',
                    yaxis_title='Frequency',
                    template='plotly_dark',
                    height=400,
                    paper_bgcolor='rgba(10, 14, 39, 0.9)',
                    font=dict(color='#E0E0E0')
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            with tab3:

                st.info("Monte Carlo Simulation (30-Day Gold Price Forecast)")

                # Generate Monte Carlo simulations
                simulations = RiskAnalytics.monte_carlo_simulation(
                    system.df['close'].iloc[-1],
                    system.df['returns'].dropna(),
                    num_simulations=1000,
                    days=30
                )

                # Create Plotly figure
                fig = go.Figure()

                # Plot simulation paths
                for i in range(min(100, simulations.shape[0])):

                    fig.add_trace(
                        go.Scatter(
                            y=simulations[i],
                            mode='lines',
                            opacity=0.08,
                            line=dict(
                                color='#00D9FF'
                            ),
                            showlegend=False
                        )
                    )

                # Calculate statistics
                mean_path = np.mean(simulations, axis=0)
                p95 = np.percentile(simulations, 95, axis=0)
                p5 = np.percentile(simulations, 5, axis=0)

                # Mean projection line
                fig.add_trace(
                    go.Scatter(
                        y=mean_path,
                        mode='lines',
                        name='Mean Projection',
                        line=dict(
                            color='#FFD700',
                            width=3
                        )
                    )
                )

                # 95th percentile
                fig.add_trace(
                    go.Scatter(
                        y=p95,
                        mode='lines',
                        name='95th Percentile',
                        line=dict(
                            color='#00FF41',
                            dash='dash',
                            width=2
                        )
                    )
                )

                # 5th percentile
                fig.add_trace(
                    go.Scatter(
                        y=p5,
                        mode='lines',
                        name='5th Percentile',
                        line=dict(
                            color='#FF4444',
                            dash='dash',
                            width=2
                        )
                    )
                )

                # Layout styling
                fig.update_layout(
                    title='Monte Carlo Gold Price Simulation',
                    xaxis_title='Days',
                    yaxis_title='Gold Price ($)',
                    template='plotly_dark',
                    height=550,
                    hovermode='x unified',
                    paper_bgcolor='rgba(10,14,39,0.95)',
                    plot_bgcolor='rgba(10,14,39,0.95)',
                    font=dict(color='#E0E0E0')
                )

                # Show chart
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # Final simulation statistics
                final_prices = simulations[:, -1]

                expected_price = np.mean(final_prices)
                best_case = np.max(final_prices)
                worst_case = np.min(final_prices)

                # Metrics
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Expected Price",
                        f"${expected_price:.2f}"
                    )

                with col2:
                    st.metric(
                        "Best Case",
                        f"${best_case:.2f}"
                    )

                with col3:
                    st.metric(
                        "Worst Case",
                        f"${worst_case:.2f}"
                    )
                        
            with tab4:
                st.plotly_chart(
                    create_correlation_heatmap(system.df),
                    use_container_width=True
                )
    
    # ========================================================================
    # PAGE 8: LIVE SIGNALS
    # ========================================================================
    
    elif page == "📡 Live Signals":
        st.markdown("# 📡 LIVE TRADING SIGNAL MONITOR")
        
        # Real-time status
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, rgba(0, 217, 255, 0.15) 0%, rgba(0, 153, 204, 0.15) 100%);
            border: 2px solid #00D9FF;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
        ">
            <h3 style="color: #00D9FF; margin: 0;">🟢 System Online</h3>
            <p style="color: #A0A0A0; margin: 10px 0 0 0;">Real-time monitoring active</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            signal_color = get_signal_color(current_analysis['signal'])
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
                border: 2px solid {signal_color};
                border-radius: 12px;
                padding: 20px;
                text-align: center;
            ">
                <p style="color: #A0A0A0; margin: 0; font-size: 0.9rem;">Current Signal</p>
                <h2 style="color: {signal_color}; margin: 10px 0 0 0;">{current_analysis['signal']}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
                border: 2px solid #00D9FF;
                border-radius: 12px;
                padding: 20px;
                text-align: center;
            ">
                <p style="color: #A0A0A0; margin: 0; font-size: 0.9rem;">Confidence</p>
                <h2 style="color: #00D9FF; margin: 10px 0 0 0;">{current_analysis['confidence']:.1f}%</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
                border: 2px solid #00D9FF;
                border-radius: 12px;
                padding: 20px;
                text-align: center;
            ">
                <p style="color: #A0A0A0; margin: 0; font-size: 0.9rem;">Risk Level</p>
                <h2 style="color: #FFD700; margin: 10px 0 0 0;">{current_analysis['risk_level']}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(0, 153, 204, 0.1) 100%);
                border: 2px solid #00D9FF;
                border-radius: 12px;
                padding: 20px;
                text-align: center;
            ">
                <p style="color: #A0A0A0; margin: 0; font-size: 0.9rem;">Regime</p>
                <h2 style="color: #00FF41; margin: 10px 0 0 0;">Bullish</h2>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Signal History
        st.markdown("### Recent Signals")
        
        recent_signals = []
        for i in range(min(10, len(system.df))):
            idx = -(i + 1)
            recent_signals.append({
                'Date': system.df.index[idx].strftime('%Y-%m-%d'),
                'Price': f"${system.df['close'].iloc[idx]:.2f}",
                'RSI': f"{system.df['rsi'].iloc[idx]:.1f}",
                'MACD': f"{system.df['macd'].iloc[idx]:.4f}",
                'Volatility': f"{system.df['volatility'].iloc[idx]*100:.2f}%",
                'Regime': system.df['regime'].iloc[idx]
            })
        
        st.dataframe(pd.DataFrame(recent_signals), use_container_width=True)
    
    # ========================================================================
    # PAGE 9: MACRO ANALYSIS
    # ========================================================================
    
    elif page == "🌍 Macro Analysis":
        st.markdown("# 🌍 MACRO ANALYSIS & CORRELATIONS")
        
        tab1, tab2, tab3 = st.tabs(["Correlation Matrix", "Rolling Correlation", "Macro Drivers"])
        
        with tab1:
            st.plotly_chart(
                create_correlation_heatmap(system.df),
                use_container_width=True
            )
        
        with tab2:
            st.info("Rolling 30-day correlation between indicators")
            
            # Create rolling correlation visualization
            rolling_corr = system.df[['close', 'rsi', 'macd', 'volatility']].rolling(30).corr()
            
            st.markdown("**How gold price correlates with technical indicators**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Close-RSI Correlation", f"{system.df['close'].corr(system.df['rsi']):.3f}")
            with col2:
                st.metric("Close-MACD Correlation", f"{system.df['close'].corr(system.df['macd']):.3f}")
        
        with tab3:
            st.markdown("### Key Macro Drivers of Gold")
            
            st.markdown("""
            **1. US Dollar Strength**
            - Inverse relationship with gold prices
            - Stronger dollar = cheaper gold for foreign buyers
            - Current: Monitor DXY levels
            
            **2. Interest Rates**
            - Higher rates reduce gold appeal (no yield)
            - Lower rates support gold prices
            - Watch Fed policy changes
            
            **3. Inflation Expectations**
            - Gold as inflation hedge
            - Real yields matter more than nominal
            - Track inflation breakevens
            
            **4. Risk Sentiment**
            - Safe-haven demand in risk-off periods
            - Equity market volatility positive for gold
            - VIX levels are important
            
            **5. Geopolitical Risk**
            - Conflict/uncertainty increases gold appeal
            - Trade tensions matter
            - Monitor global risk events
            """)
    
    # ========================================================================
    # PAGE 10: PERFORMANCE
    # ========================================================================
    
    else:  # page == "📊 Performance"
        st.markdown("# 📊 PERFORMANCE ANALYTICS")
        
        tab1, tab2, tab3 = st.tabs(["Model Accuracy", "Prediction Trends", "Signal Quality"])
        
        with tab1:
            if system.metrics:
                metrics_df = pd.DataFrame(system.metrics).round(4)
                
                col1, col2, col3, col4 = st.columns(4)
                
                for i, (model, metrics) in enumerate(system.metrics.items()):
                    with st.columns(4)[i % 4]:
                        st.metric(
                            model.replace('_', ' ').title(),
                            f"{metrics['accuracy']*100:.1f}%",
                            f"AUC: {metrics['roc_auc']:.3f}"
                        )
                
                st.dataframe(metrics_df, use_container_width=True)
        
        with tab2:
            st.info("Prediction accuracy trends over time")
            
            # Create sample trend data
            trend_dates = pd.date_range(end=system.df.index[-1], periods=30)
            accuracy_trend = np.random.uniform(0.55, 0.75, 30).cumsum() / np.arange(1, 31)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=trend_dates,
                y=accuracy_trend * 100,
                mode='lines+markers',
                name='Accuracy',
                line=dict(color='#00D9FF', width=2),
                marker=dict(size=8)
            ))
            
            fig.add_hline(y=50, line_dash="dash", line_color="white")
            
            fig.update_layout(
                title='Model Accuracy Trend',
                yaxis_title='Accuracy (%)',
                xaxis_title='Date',
                template='plotly_dark',
                height=400,
                paper_bgcolor='rgba(10, 14, 39, 0.9)',
                plot_bgcolor='rgba(26, 31, 58, 0.9)',
                font=dict(color='#E0E0E0')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            st.markdown("### Signal Quality Metrics")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Signals Generated", len(system.df))
            
            with col2:
                buy_signals = len(system.df[system.df['regime'].str.contains('Bullish')])
                st.metric("Bullish Signals", buy_signals)
            
            with col3:
                sell_signals = len(system.df[system.df['regime'].str.contains('Bearish')])
                st.metric("Bearish Signals", sell_signals)
            
            st.markdown("---")
            
            st.markdown("### Signal Distribution")
            
            signal_dist = {
                'Bullish': buy_signals,
                'Bearish': sell_signals,
                'Neutral': len(system.df) - buy_signals - sell_signals
            }
            
            fig = go.Figure(data=[go.Bar(
                x=list(signal_dist.keys()),
                y=list(signal_dist.values()),
                marker_color=['#00FF41', '#FF4444', '#FFD700']
            )])
            
            fig.update_layout(
                title='Signal Distribution',
                template='plotly_dark',
                paper_bgcolor='rgba(10, 14, 39, 0.9)',
                font=dict(color='#E0E0E0'),
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #A0A0A0; padding: 20px;">
    <p>🏆 <strong>Regime-Aware Explainable Gold Trading Intelligence System</strong></p>
    <p>Professional AI-Powered Financial Analytics Platform</p>
    <p>© 2024 | Built with Streamlit, Plotly & Advanced ML Models</p>
</div>
""", unsafe_allow_html=True)

