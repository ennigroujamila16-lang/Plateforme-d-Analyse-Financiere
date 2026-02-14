import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from scipy import stats

# --- Page Configuration ---

st.set_page_config(page_title="Plateforme d'Analyse Financiere", layout="wide")


# --- Custom CSS ---
st.markdown("""
<style>
    .main { background-color: #fffff1; }
    .metric-card {
        background-color: #1e2131;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #00ffc1;
        margin-bottom: 10px;
    }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.title("📈 Plateforme d'Analyse Financiere")
st.caption("Mathematiques appliquees a la finance | 2026 Edition")

# --- Inputs Section ---

if st.button("🔄 Actualiser les donnees"):
    st.rerun() # Kat-3awed t-khdem l-page kamla

with st.container():
    col1, col2, col3 = st.columns(3)
    with col1:
        asset = st.text_input("assert (Symbole Boursier)", value="AAPL")
    with col2:
        start_date = st.date_input("Date  De Debut", value=pd.to_datetime("2024-01-01"))
    with col3:
        end_date = st.date_input("Date De Fin", value=pd.to_datetime("today"))

    col4, col5 = st.columns(2)
    with col4:
        sma_short = st.number_input("SMA Courte Periode", value=20, min_value=1)
    with col5:
        sma_long = st.number_input("SMA Longue Periode", value=50, min_value=1)

# --- Fetch Data & Correction ---
df_raw = yf.download(asset, start=start_date, end=end_date)

if df_raw.empty:
    st.error(" Il n’y a pas de données pour cet actif.Essayez des tickers comme : TSLA, MSFT, BTC-USD")
    st.stop()

#
data = pd.DataFrame(index=df_raw.index)
data["Close"] = df_raw["Close"].iloc[:, 0] if len(df_raw["Close"].shape) > 1 else df_raw["Close"]

# --- Calculations ---
data["Return"] = data["Close"].pct_change()
data["SMA_S"] = data["Close"].rolling(window=sma_short).mean()
data["SMA_L"] = data["Close"].rolling(window=sma_long).mean()

# Bollinger Bands Calculation
bb_window = 20
data["BB_Mid"] = data["Close"].rolling(window=bb_window).mean()
bb_std = data["Close"].rolling(window=bb_window).std()
data["BB_Upper"] = data["BB_Mid"] + (bb_std * 2)
data["BB_Lower"] = data["BB_Mid"] - (bb_std * 2)

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(["Aperçu", "Statistiques", "Indicateurs", "Backtesting"])

# Aperçu 
#  TAB 1: Aperçu 
with tab1:
    # 1. Metrics Row (Mean Return, Volatility, Skewness, Kurtosis)
    # Kandiro calcul dyalhom hna qbal ma n-affichiwhom
    Rendements = data["Return"].dropna()
    Rendement_moyenne = Rendements.mean() * 100
    volatilite = Rendements.std() * np.sqrt(252) * 100
    Asymetrie = Rendements.skew()
    Aplatissement= Rendements.kurtosis()

    # Affichage dyal 4 Columns 
    m1, m2, m3, m4 = st.columns(4)
    
    with m1:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #00ffcc;">
            <p style="margin:0; font-size:14px; color:#888;">Mean Return</p>
            <h3 style="margin:0; color:#00ffcc;">{Rendement_moyenne:.3f}%</h3>
            <p style="margin:0; font-size:12px; color:#555;">Daily average</p>
        </div>
        """, unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #0066ff;">
            <p style="margin:0; font-size:14px; color:#888;">Volatility</p>
            <h3 style="margin:0; color:#0066ff;">{volatilite:.2f}%</h3>
            <p style="margin:0; font-size:12px; color:#555;">Annualized σ</p>
        </div>
        """, unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #8884d8;">
            <p style="margin:0; font-size:14px; color:#888;">Skewness</p>
            <h3 style="margin:0; color:#8884d8;">{Asymetrie:.3f}</h3>
            <p style="margin:0; font-size:12px; color:#555;">Distribution asymmetry</p>
        </div>
        """, unsafe_allow_html=True)

    with m4:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #ff9900;">
            <p style="margin:0; font-size:14px; color:#888;">Kurtosis</p>
            <h3 style="margin:0; color:#ff9900;">{Aplatissement:.3f}</h3>
            <p style="margin:0; font-size:12px; color:#555;">Tail thickness</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True) # Space sghira

    # 2. Graph 1: Price & Moving Averages
    st.subheader("prix & Moyennes Mobiles")
    fig_price = go.Figure()
    
    # Price line
    fig_price.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Prix", line=dict(color="#61e907", width=2)))
    # SMA 20
    fig_price.add_trace(go.Scatter(x=data.index, y=data["SMA_S"], name=f"SMA ({sma_short})", line=dict(color="#0777f8", width=1.5)))
    # SMA 50
    fig_price.add_trace(go.Scatter(x=data.index, y=data["SMA_L"], name=f"SMA ({sma_long})", line=dict(color="#FD9A05", width=1.5)))

    fig_price.update_layout(
        template="plotly_dark", 
        height=450, 
        margin=dict(t=20, b=20, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
    )
    st.plotly_chart(fig_price, use_container_width=True)

    # 3. Graph 2: Bollinger Bands
    st.subheader("Bande De Bollinger")
    fig_bb = go.Figure()

    # Upper Band (Dashed)
    fig_bb.add_trace(go.Scatter(x=data.index, y=data["BB_Upper"], name="Bande Supérieure", line=dict(color="rgba(255, 0, 0, 0.5)", dash="dash")))
    # Middle Band
    fig_bb.add_trace(go.Scatter(x=data.index, y=data["BB_Mid"], name="Bande Médiane (SMA 20)", line=dict(color="orange")))
    # Lower Band (Dashed)
    fig_bb.add_trace(go.Scatter(x=data.index, y=data["BB_Lower"], name="Bande inférieure ", line=dict(color="rgba(0, 255, 0, 0.5)", dash="dash")))
    # Price
    fig_bb.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Prix", line=dict(color="#ffffff", width=1)))

    fig_bb.update_layout(
        template="plotly_dark", 
        height=450, 
        margin=dict(t=20, b=20, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5)
    )
    st.plotly_chart(fig_bb, use_container_width=True)

#statistics
with tab2:
    st.header("Statistiques Descriptives")
    
    # 1. Calcul dyal les metrics
    returns = data["Return"].dropna()
    mean_ret = returns.mean()
    std_daily = returns.std()
    vol_ann = std_daily * np.sqrt(252)
    skew = returns.skew()
    kurt = returns.kurtosis()
    median_ret = returns.median()
    min_ret = returns.min()
    max_ret = returns.max()

    # Affichage dyal columns 
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rendement moyen", f"{mean_ret:.4f}%")
    c1.metric("Écart-type (quotidien)", f"{std_daily:.4f}%")
    
    c2.metric("Médiane", f"{median_ret:.4f}%")
    c2.metric("Volatilité (annuelle)", f"{vol_ann:.2f}%")
    
    c3.metric("Minimum", f"{min_ret:.4f}%")
    c3.metric("Asymétrie ", f"{skew:.4f}")
    
    c4.metric("Maximum", f"{max_ret:.4f}%")
    c4.metric("Aplatissement ", f"{kurt:.4f}")

    # 2. Percentiles
    st.subheader("Percentiles")
    p1, p2, p3, p4 = st.columns(4)
    p_vals = np.percentile(returns, [5, 25, 75, 95])
    p1.metric("5e percentile", f"{p_vals[0]:.4f}%")
    p2.metric("25e percentile", f"{p_vals[1]:.4f}%")
    p3.metric("75e percentile", f"{p_vals[2]:.4f}%")
    p4.metric("95e percentile", f"{p_vals[3]:.4f}%")

    # 3. Jarque-Bera Normality Test
    st.subheader("Test de normalité de Jarque-Bera")
    jb_stat, p_value = stats.jarque_bera(returns)
    
    with st.container():
        st.markdown(f"""
        <div style="background-color: #1e2130; padding: 20px; border-radius: 10px; border: 1px solid #313348;">
            <div style="display: flex; justify-content: space-around;">
                <div><b>Statistique du test :</b><br><span style="font-size: 20px;">{jb_stat:.4f}</span></div>
                <div><b>Valeur p :</b><br><span style="font-size: 20px;">{p_value:.4f}</span></div>
            </div>
            <p style="margin-top:15px; color: {"#b70000" if p_value < 0.05 else "#340ECC"};">
                {'❌ Rejet de l’hypothèse de normalité : les rendements ne suivent pas une distribution normale' if p_value < 0.05 
                else '✅ Impossible de rejeter la normalité : les rendements suivent une distribution normale'}
            </p>
        </div>
        """, unsafe_allow_html=True)

    # 4. Returns Distribution (Histogram)
    st.subheader("Distribution des rendements")
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(x=returns, nbinsx=40, marker_color="#202222", opacity=0.8))
    fig_hist.update_layout(template="plotly_dark", height=400, margin=dict(t=10))
    st.plotly_chart(fig_hist, use_container_width=True)

    # 5. Q-Q Plot (Normality Check)
    st.subheader("Q-Q (vérification de la normalité)")
    # Calcul dyal Q-Q points
    osm, osr = stats.probplot(returns, dist="norm")
    fig_qq = go.Figure()
    fig_qq.add_trace(go.Scatter(x=osm[0], y=osm[1], mode='markers', name='Actual', marker=dict(color="#7035f8")))
    # Add diagonal line
    line = np.linspace(min(osm[0]), max(osm[0]), 100)
    fig_qq.add_trace(go.Scatter(x=line, y=line, mode='lines', name='Théorique', line=dict(color="#DF2D09", dash='dash')))
    
    fig_qq.update_layout(template="plotly_dark", height=450, showlegend=False, xaxis_title="Quantiles Théoriques", yaxis_title="Quantiles de l’échantillon")
    st.plotly_chart(fig_qq, use_container_width=True)
    st.caption(" Les points doivent s’aligner avec la diagonale rouge si les rendements suivent une distribution normale.")


#indicators
with tab3:
    st.header("Indicateurs techniques ")

    # --- 1. RSI (Relative Strength Index) ---
    st.subheader("Indice de force relative (RSI)")
    
    # Input dyal RSI Period (ki-ban f Indicator Settings l-ta7t, walakin nasta3mlo hna)
    rsi_period = 14
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=rsi_period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_period).mean()
    rs = gain / loss
    data['RSI'] = 100 - (100 / (1 + rs))

    fig_rsi = go.Figure()
    fig_rsi.add_trace(go.Scatter(x=data.index, y=data['RSI'], name="RSI", line=dict(color="#5c56d6")))
    # Khoutout dyal Overbought (70) w Oversold (30)
    fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
    fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold ")
    
    fig_rsi.update_layout(template="plotly_dark", height=300, margin=dict(t=20, b=20))
    st.plotly_chart(fig_rsi, use_container_width=True)
    st.caption("RSI = 100 - 100/(1 + RS), where RS = Average Gains / Average Losses over 14 periods")

    st.divider()

    # --- 2. MACD (Moving Average Convergence Divergence) ---
    st.subheader("MACD (Convergence-Divergence des moyennes mobiles)")
    
    exp1 = data['Close'].ewm(span=12, adjust=False).mean()
    exp2 = data['Close'].ewm(span=26, adjust=False).mean()
    data['MACD'] = exp1 - exp2
    data['Signal'] = data['MACD'].ewm(span=9, adjust=False).mean()

    fig_macd = go.Figure()
    fig_macd.add_trace(go.Scatter(x=data.index, y=data['MACD'], name="Ligne MACD ", line=dict(color="#0066ff")))
    fig_macd.add_trace(go.Scatter(x=data.index, y=data['Signal'], name="Ligne Signal", line=dict(color="#ff9900")))
    
    fig_macd.update_layout(template="plotly_dark", height=300, margin=dict(t=20, b=20))
    st.plotly_chart(fig_macd, use_container_width=True)
    st.caption("MACD = EMA(12) - EMA(26), Signal = EMA(9) of MACD")

    # --- 3. Indicator Settings (L-blasa l-lkher f-tswira) ---
    st.markdown("Paramètres des indicateurs")
    st.markdown("### Paramètres des indicateurs")
    with st.container():
        set_col1, set_col2 = st.columns(2)
        with set_col1:
            rsi_period = st.number_input("Période RSI", value=14)
            bb_std = st.number_input("Écart-type BB", value=3)
        with set_col2:
            bb_period = st.number_input("Période BB", value=20)
        
        if st.button("Recalculer les indicateurs", use_container_width=False):
            # --- Calcul RSI ---
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=rsi_period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_period).mean()
            rs = gain / loss
            data['RSI'] = 100 - (100 / (1 + rs))

            # --- Calcul Bollinger Bands ---
            data['MA'] = data['Close'].rolling(window=bb_period).mean()
            data['BB_up'] = data['MA'] + bb_std * data['Close'].rolling(window=bb_period).std()
            data['BB_down'] = data['MA'] - bb_std * data['Close'].rolling(window=bb_period).std()

            # --- Affichage résultats ---
            st.subheader("Résultats recalculés")
            st.line_chart(data[['Close','MA','BB_up','BB_down']])
            st.line_chart(data['RSI'])

#backtesting
with tab4:
    st.header("Backtesting de stratégie (Bandes de Bollinger)")

# --- 1. Logique de la stratégie ---
# Achat (1) si le prix < Bande inférieure
# Vente (-1) si le prix > Bande supérieure
data['Signal'] = 0
data.loc[data['Close'] < data['BB_Lower'], 'Signal'] = 1
data.loc[data['Close'] > data['BB_Upper'], 'Signal'] = -1

# "Position" indique si tu es en achat (1) ou sorti (0)
data['Position'] = data['Signal'].replace(0, method='ffill')

# Calcul du rendement de la stratégie
data['Strategy_Return'] = data['Return'] * data['Position'].shift(1)

# Rendements cumulés (marché et stratégie)
data['Cum_Market_Return'] = (1 + data['Return']).cumprod()
data['Cum_Strategy_Return'] = (1 + data['Strategy_Return']).cumprod()

# --- 2. Affichage des résultats ---
col_b1, col_b2 = st.columns(2)
final_market = (data['Cum_Market_Return'].iloc[-1] - 1) * 100
final_strat = (data['Cum_Strategy_Return'].iloc[-1] - 1) * 100

with col_b1:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("Rendement du marché (Buy & Hold)", f"{final_market:.2f}%")
    st.markdown('</div>', unsafe_allow_html=True)
with col_b2:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("Rendement de la stratégie (BB Strategy)", f"{final_strat:.2f}%", 
              delta=f"{(final_strat - final_market):.2f}% vs Marché")
    st.markdown('</div>', unsafe_allow_html=True)

# --- 3. Graphique de performance ---
st.subheader("Comparaison des performances")
fig_backtest = go.Figure()
fig_backtest.add_trace(go.Scatter(x=data.index, y=data['Cum_Market_Return'], 
                                name="Buy & Hold (Marché)", line=dict(color="gray", dash="dot")))
fig_backtest.add_trace(go.Scatter(x=data.index, y=data['Cum_Strategy_Return'], 
                                name="Stratégie BB", line=dict(color="#00ffcc", width=3)))

fig_backtest.update_layout(template="plotly_dark", height=450, 
                          yaxis_title="Croissance de 1 $", xaxis_title="Date")
st.plotly_chart(fig_backtest, use_container_width=True)

# --- 4. Analyse du drawdown (perte maximale) ---
st.subheader("Drawdown de la stratégie")
peak = data['Cum_Strategy_Return'].cummax()
drawdown = (data['Cum_Strategy_Return'] - peak) / peak

fig_drawdown = go.Figure()
fig_drawdown.add_trace(go.Scatter(x=data.index, y=drawdown * 100, 
                                 fill='tozeroy', name="Drawdown", line=dict(color="red")))
fig_drawdown.update_layout(template="plotly_dark", height=300, yaxis_title="Drawdown %")
st.plotly_chart(fig_drawdown, use_container_width=True)

st.caption("Un drawdown est une baisse du sommet au creux sur une période donnée pour un investissement.")

#  Graphique 1 : Prix & Moyennes mobiles
st.subheader("Prix & Moyennes mobiles")
fig_price = go.Figure()
fig_price.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Prix", line=dict(color="#00ffcc", width=2)))
fig_price.add_trace(go.Scatter(x=data.index, y=data["SMA_S"], name=f"SMA {sma_short}", line=dict(color="#ff9900", width=1.5)))
fig_price.add_trace(go.Scatter(x=data.index, y=data["SMA_L"], name=f"SMA {sma_long}", line=dict(color="#0066ff", width=1.5)))

fig_price.update_layout(template="plotly_dark", height=450, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig_price, use_container_width=True)

#  Graphique 2 : Bandes de Bollinger
st.subheader("Bandes de Bollinger")
fig_bb = go.Figure()

fig_bb.add_trace(go.Scatter(x=data.index, y=data["BB_Upper"], name="Bande supérieure", line=dict(color="rgba(255, 0, 0, 0.5)", dash="dash")))
fig_bb.add_trace(go.Scatter(x=data.index, y=data["BB_Mid"], name="Bande médiane (SMA 20)", line=dict(color="orange")))
fig_bb.add_trace(go.Scatter(x=data.index, y=data["BB_Lower"], name="Bande inférieure", line=dict(color="rgba(0, 255, 0, 0.5)", dash="dash")))
fig_bb.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Prix", line=dict(color="#710866", width=1)))

fig_bb.update_layout(template="plotly_dark", height=450, margin=dict(t=20, b=20), legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig_bb, use_container_width=True)

    
 