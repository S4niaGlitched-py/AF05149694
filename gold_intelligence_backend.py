"""
REGIME-AWARE EXPLAINABLE GOLD TRADING INTELLIGENCE SYSTEM
Backend Module: ML Models, Data Processing, Technical Indicators & Analysis

Author: AI Trading Systems
Version: 1.0.0
"""

from socket import close

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import yfinance as yf
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier
from sklearn.metrics import confusion_matrix, accuracy_score, precision_score, recall_score, roc_auc_score, roc_curve
import warnings
import hashlib
import json
import pickle
from pathlib import Path

warnings.filterwarnings('ignore')

# ============================================================================
# DATA FETCHING & PREPROCESSING
# ============================================================================

class GoldDataFetcher:
    """Fetch and preprocess gold price data with macroeconomic variables"""

    def __init__(self, ticker='GC=F', start_date=None, end_date=None):
        self.ticker = ticker
        self.end_date = end_date or datetime.now()
        self.start_date = start_date or (self.end_date - timedelta(days=730))
        self.df = None
        self.macro_data = None

    def fetch_data(self):
        """Fetch gold price data from yfinance"""

        try:
            self.df = yf.download(
                self.ticker,
                start=self.start_date,
                end=self.end_date,
                progress=False,
                auto_adjust=True
            )

            # Check empty data
            if self.df.empty:
                raise ValueError(f"No data found for {self.ticker}")

            # FIX MULTIINDEX COLUMNS
            if isinstance(self.df.columns, pd.MultiIndex):
                self.df.columns = self.df.columns.get_level_values(0)

            # REMOVE DUPLICATE COLUMNS
            self.df = self.df.loc[:, ~self.df.columns.duplicated()]

            # RENAME COLUMNS
            self.df.rename(columns={
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            }, inplace=True)

            # KEEP ONLY REQUIRED COLUMNS
            required_cols = ['open', 'high', 'low', 'close', 'volume']

            self.df = self.df[required_cols]

            # CONVERT TO NUMERIC
            for col in required_cols:
                self.df[col] = pd.to_numeric(
                    self.df[col],
                    errors='coerce'
                )

            # REMOVE NaN VALUES
            self.df.dropna(inplace=True)

            # RETURNS
            self.df['returns'] = self.df['close'].pct_change()

            print("Gold data fetched successfully")
            print(self.df.head())

            return self.df

        except Exception as e:
            print(f"Error fetching data: {e}")
            return None

    def fetch_macro_data(self):
        """Fetch macroeconomic data"""

        tickers = {
            'DXY': 'DX-Y.NYB',
            'oil': 'CL=F',
            'sp500': '^GSPC',
            'silver': 'SI=F'
        }

        self.macro_data = {}

        for name, ticker in tickers.items():

            try:
                data = yf.download(
                    ticker,
                    start=self.start_date,
                    end=self.end_date,
                    progress=False,
                    auto_adjust=True
                )

                if data.empty:
                    print(f"No data for {ticker}")
                    continue

                # FIX MULTIINDEX
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(0)

                # REMOVE DUPLICATES
                data = data.loc[:, ~data.columns.duplicated()]

                # STORE CLOSE COLUMN
                if 'Close' in data.columns:
                    self.macro_data[name] = pd.to_numeric(
                        data['Close'],
                        errors='coerce'
                    )

                print(f"{name} data fetched successfully")

            except Exception as e:
                print(f"Error fetching {ticker}: {e}")

        return self.macro_data

    def align_data(self):
        """Align macroeconomic data"""

        if self.macro_data:

            for name, series in self.macro_data.items():
                self.df[f'{name}_close'] = series

            # FORWARD FILL
            self.df = self.df.ffill()

            # REMOVE REMAINING NaN
            self.df.dropna(inplace=True)

        print("Data aligned successfully")

        return self.df


# ============================================================================
# TECHNICAL INDICATORS
# ============================================================================

class TechnicalIndicators:
    """Calculate comprehensive technical indicators"""
    
    @staticmethod
    def calculate_moving_averages(df, periods=[5, 10, 20, 50, 200]):
        """Calculate exponential moving averages"""
        for period in periods:
            df[f'ema_{period}'] = df['close'].ewm(span=period, adjust=False).mean()
        return df
    
    @staticmethod
    def calculate_bollinger_bands(df, period=20, num_std=2):
        """Calculate Bollinger Bands safely"""

    # FORCE SINGLE SERIES
        close = df['close']

    # If dataframe returned instead of series
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        #    Convert to Series
        close = pd.Series(close).astype(float)

        # Calculate Bollinger Bands
        sma = close.rolling(period).mean()
        std = close.rolling(period).std()

        bb_upper = sma + (num_std * np.std(close))
        bb_lower = sma - (num_std * np.std(close))

        # Assign safely
        df['bb_upper'] = bb_upper.values
        df['bb_middle'] = sma.values
        df['bb_lower'] = bb_lower.values

        # Avoid division by zero
        denominator = (bb_upper - bb_lower)

        bb_position = np.where(
        denominator != 0,
        (close - bb_lower) / denominator,
        0
    )

        # SAFE ASSIGNMENT
        df['bb_position'] = pd.Series(
        bb_position,
        index=df.index
    ).astype(float)

        return df
    
    @staticmethod
    def calculate_rsi(df, period=14):
        """Calculate Relative Strength Index"""
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        return df
    
    @staticmethod
    def calculate_macd(df, fast=12, slow=26, signal=9):
        """Calculate MACD"""
        ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['close'].ewm(span=slow, adjust=False).mean()
        df['macd'] = ema_fast - ema_slow
        df['macd_signal'] = df['macd'].ewm(span=signal, adjust=False).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']
        return df
    
    @staticmethod
    def calculate_atr(df, period=14):
        """Calculate Average True Range"""
        df['high_low'] = df['high'] - df['low']
        df['high_close'] = abs(df['high'] - df['close'].shift())
        df['low_close'] = abs(df['low'] - df['close'].shift())
        df['tr'] = df[['high_low', 'high_close', 'low_close']].max(axis=1)
        df['atr'] = df['tr'].rolling(period).mean()
        return df
    
    @staticmethod
    def calculate_volatility(df, period=20):
        """Calculate rolling volatility"""
        df['volatility'] = df['returns'].rolling(window=period).std() * np.sqrt(252)
        return df
    
    @staticmethod
    def calculate_adx(df, period=14):
        """Calculate ADX (Average Directional Index)"""
        df['high_diff'] = df['high'].diff()
        df['low_diff'] = -df['low'].diff()
        
        plus_dm = df['high_diff'].where((df['high_diff'] > df['low_diff']) & (df['high_diff'] > 0), 0)
        minus_dm = df['low_diff'].where((df['low_diff'] > df['high_diff']) & (df['low_diff'] > 0), 0)
        
        df['tr'] = df['high'] - df['low']
        tr_sum = df['tr'].rolling(period).sum()
        
        df['plus_di'] = 100 * (plus_dm.rolling(period).sum() / tr_sum)
        df['minus_di'] = 100 * (minus_dm.rolling(period).sum() / tr_sum)
        df['di_diff'] = abs(df['plus_di'] - df['minus_di'])
        df['adx'] = df['di_diff'].rolling(period).mean()
        
        return df
    
    @staticmethod
    def calculate_all_indicators(df):
        """Calculate all technical indicators"""
        df = TechnicalIndicators.calculate_moving_averages(df)
        df = TechnicalIndicators.calculate_bollinger_bands(df)
        df = TechnicalIndicators.calculate_rsi(df)
        df = TechnicalIndicators.calculate_macd(df)
        df = TechnicalIndicators.calculate_atr(df)
        df = TechnicalIndicators.calculate_volatility(df)
        df = TechnicalIndicators.calculate_adx(df)
        return df


# ============================================================================
# MARKET REGIME DETECTION
# ============================================================================

class MarketRegimeDetector:
    """Detect market regimes using Hidden Markov Model approach"""
    
    @staticmethod
    def detect_regimes(df, n_regimes=3):
        """Detect market regimes based on volatility and returns"""
        features = df[['returns', 'volatility']].dropna()
        
        # Normalize features
        scaler = StandardScaler()
        scaled = scaler.fit_transform(features)
        
        # Simple regime detection based on volatility and returns
        volatility_threshold_high = np.percentile(features['volatility'], 75)
        volatility_threshold_low = np.percentile(features['volatility'], 25)
        returns_threshold = 0
        
        regimes = []
        for idx, (ret, vol) in enumerate(zip(features['returns'], features['volatility'])):
            if vol > volatility_threshold_high and ret > returns_threshold:
                regime = 'High Vol Bullish'
            elif vol > volatility_threshold_high and ret < returns_threshold:
                regime = 'High Vol Bearish'
            elif vol < volatility_threshold_low and ret > returns_threshold:
                regime = 'Low Vol Bullish'
            elif vol < volatility_threshold_low and ret < returns_threshold:
                regime = 'Low Vol Bearish'
            else:
                regime = 'Neutral'
            regimes.append(regime)
        
        # Map back to original index
        df.loc[features.index, 'regime'] = regimes
        df['regime'] = df['regime'].fillna(method='ffill')
        
        return df
    
    @staticmethod
    def get_regime_probabilities(df, window=20):
        """Calculate regime probabilities"""
        regime_counts = df['regime'].rolling(window=window).apply(
            lambda x: pd.Series(x).value_counts().to_dict() if len(x) > 0 else {}
        )
        return regime_counts


# ============================================================================
# ML PREDICTION MODELS
# ============================================================================

class GoldPredictionModels:
    """Train and predict using multiple ML models"""
    
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.X_train = None
        self.y_train = None
        
    def prepare_features(self, df, look_back=5):
        """Prepare features for prediction"""
        feature_cols = [
            'returns', 'rsi', 'macd', 'macd_histogram', 'atr', 
            'volatility', 'adx', 'bb_position', 'ema_5', 'ema_20',
            'ema_50', 'plus_di', 'minus_di'
        ]
        
        # Add macro features if available
        for col in df.columns:
            if col.endswith('_close') and col not in feature_cols:
                feature_cols.append(col)
        
        # Keep only available columns
        feature_cols = [col for col in feature_cols if col in df.columns]
        self.feature_columns = feature_cols
        
        df_clean = df[feature_cols].dropna()
        
        # Normalize
        X = self.scaler.fit_transform(df_clean)
        
        # Create target: 1 if price goes up next day, 0 otherwise
        y = (df['close'].shift(-1) > df['close']).astype(int)
        y = y.loc[df_clean.index]
        
        return X, y, df_clean.index
    
    def train_models(self, X, y):
        """Train all models"""
        # Train/Test split
        split_idx = int(0.8 * len(X))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        self.X_train = X_train
        self.y_train = y_train
        
        # Random Forest
        self.models['random_forest'] = RandomForestClassifier(n_estimators=100, random_state=42)
        self.models['random_forest'].fit(X_train, y_train)
        
        # XGBoost
        self.models['xgboost'] = XGBClassifier(n_estimators=100, random_state=42, verbose=0)
        self.models['xgboost'].fit(X_train, y_train)
        
        # Gradient Boosting
        self.models['gradient_boosting'] = GradientBoostingClassifier(n_estimators=100, random_state=42)
        self.models['gradient_boosting'].fit(X_train, y_train)
        
        # Calculate metrics
        metrics = {}
        for name, model in self.models.items():
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1]
            
            metrics[name] = {
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred),
                'recall': recall_score(y_test, y_pred),
                'roc_auc': roc_auc_score(y_test, y_pred_proba)
            }
        
        return metrics, (X_test, y_test)
    
    def predict(self, X):
        """Make predictions with ensemble"""
        predictions = {}
        confidences = {}
        
        for name, model in self.models.items():
            pred = model.predict_proba(X)
            predictions[name] = pred[:, 1]  # Probability of UP
            confidences[name] = np.max(pred, axis=1)
        
        # Ensemble: average predictions
        ensemble_pred = np.mean([predictions[name] for name in self.models.keys()], axis=0)
        ensemble_conf = np.mean([confidences[name] for name in self.models.keys()], axis=0)
        
        return ensemble_pred, ensemble_conf, predictions
    
    def get_feature_importance(self, model_name='xgboost'):
        """Get feature importance"""
        if model_name in self.models:
            model = self.models[model_name]
            if hasattr(model, 'feature_importances_'):
                importance = model.feature_importances_
                feature_importance_df = pd.DataFrame({
                    'feature': self.feature_columns,
                    'importance': importance
                }).sort_values('importance', ascending=False)
                return feature_importance_df
        return None


# ============================================================================
# SIGNAL GENERATION
# ============================================================================

class SignalGenerator:
    """Generate trading signals based on predictions and technical analysis"""
    
    @staticmethod
    def generate_signal(current_price, prediction_prob, confidence, rsi, macd, regime):
        """Generate BUY/SELL/HOLD signal"""
        
        # Base signal from prediction
        if prediction_prob > 0.6:
            base_signal = 'BUY'
        elif prediction_prob < 0.4:
            base_signal = 'SELL'
        else:
            base_signal = 'HOLD'
        
        # Confirmation from technical indicators
        if rsi > 70:
            signal = 'SELL' if base_signal != 'BUY' else 'HOLD'
        elif rsi < 30:
            signal = 'BUY' if base_signal != 'SELL' else 'HOLD'
        elif macd > 0:
            signal = base_signal if base_signal in ['BUY', 'HOLD'] else 'HOLD'
        elif macd < 0:
            signal = base_signal if base_signal in ['SELL', 'HOLD'] else 'HOLD'
        else:
            signal = base_signal
        
        # Regime confirmation
        if 'Bearish' in regime and signal == 'BUY':
            signal = 'HOLD'
        elif 'Bullish' in regime and signal == 'SELL':
            signal = 'HOLD'
        
        # Risk level
        if confidence > 0.8:
            risk_level = 'LOW'
        elif confidence > 0.6:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'HIGH'
        
        return signal, risk_level, confidence
    
    @staticmethod
    def get_signal_color(signal):
        """Get color for signal"""
        colors = {'BUY': '#00FF41', 'SELL': '#FF4444', 'HOLD': '#FFD700'}
        return colors.get(signal, '#FFFFFF')


# ============================================================================
# BACKTESTING ENGINE
# ============================================================================

class BacktestingEngine:
    """Backtest trading strategies"""
    
    def __init__(self, initial_capital=100000, commission=0.001):
        self.initial_capital = initial_capital
        self.commission = commission
        
    def backtest_ai_strategy(self, df, predictions, confidences):
        """Backtest AI-based trading strategy"""
        
        portfolio_value = [self.initial_capital]
        position = 0  # 0: no position, 1: long
        entry_price = 0
        trades = []
        
        for i in range(len(df)):
            current_price = df['close'].iloc[i]
            pred_prob = predictions[i] if i < len(predictions) else 0.5
            confidence = confidences[i] if i < len(confidences) else 0.5
            
            # Generate signal
            signal = 'BUY' if pred_prob > 0.55 else ('SELL' if pred_prob < 0.45 else 'HOLD')
            
            # Trading logic
            if signal == 'BUY' and position == 0 and confidence > 0.6:
                position = 1
                entry_price = current_price * (1 + self.commission)
                trades.append({'date': df.index[i], 'type': 'BUY', 'price': entry_price})
                
            elif signal == 'SELL' and position == 1:
                exit_price = current_price * (1 - self.commission)
                pnl = (exit_price - entry_price) / entry_price
                trades.append({'date': df.index[i], 'type': 'SELL', 'price': exit_price, 'pnl': pnl})
                position = 0
            
            # Update portfolio value
            if position == 1:
                current_value = self.initial_capital * (1 + (current_price - entry_price) / entry_price)
            else:
                current_value = portfolio_value[-1]
            
            portfolio_value.append(current_value)
        
        # Convert to DataFrame
        portfolio_df = pd.DataFrame({
            'date': df.index,
            'portfolio_value': portfolio_value[:-1],
            'price': df['close'].values
        })
        
        # Calculate metrics
        total_return = (portfolio_value[-1] - self.initial_capital) / self.initial_capital
        num_trades = len([t for t in trades if t['type'] == 'SELL'])
        win_trades = len([t for t in trades if t.get('pnl', 0) > 0])
        win_rate = (win_trades / num_trades * 100) if num_trades > 0 else 0
        
        returns = np.diff(portfolio_value) / portfolio_value[:-1]
        sharpe_ratio = (np.mean(returns) / np.std(returns) * np.sqrt(252)) if np.std(returns) > 0 else 0
        
        drawdown = np.min(portfolio_value) / np.max(portfolio_value) - 1
        
        metrics = {
            'total_return': total_return,
            'win_rate': win_rate,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': drawdown,
            'num_trades': num_trades,
            'portfolio_df': portfolio_df
        }
        
        return metrics, trades
    
    def backtest_buy_hold(self, df):
        """Backtest buy-and-hold strategy"""
        returns = (df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0]
        price_returns = df['close'].pct_change().values
        sharpe = (np.mean(price_returns) / np.std(price_returns) * np.sqrt(252)) if np.std(price_returns) > 0 else 0
        
        return {
            'total_return': returns,
            'sharpe_ratio': sharpe,
            'strategy': 'Buy & Hold'
        }


# ============================================================================
# RISK ANALYTICS
# ============================================================================

class RiskAnalytics:
    """Calculate risk metrics and analytics"""
    
    @staticmethod
    def calculate_var(returns, confidence_level=0.95):
        """Calculate Value at Risk"""
        return np.percentile(returns, (1 - confidence_level) * 100)
    
    @staticmethod
    def calculate_cvar(returns, confidence_level=0.95):
        """Calculate Conditional Value at Risk (Expected Shortfall)"""
        var = RiskAnalytics.calculate_var(returns, confidence_level)
        return returns[returns <= var].mean()
    
    @staticmethod
    def calculate_risk_metrics(df, portfolio_returns):
        """Calculate comprehensive risk metrics"""
        
        metrics = {
            'volatility': df['returns'].std() * np.sqrt(252),
            'var_95': RiskAnalytics.calculate_var(portfolio_returns, 0.95),
            'cvar_95': RiskAnalytics.calculate_cvar(portfolio_returns, 0.95),
            'skewness': df['returns'].skew(),
            'kurtosis': df['returns'].kurtosis()
        }
        
        return metrics
    
    @staticmethod
    def monte_carlo_simulation(current_price, returns, num_simulations=1000, days=30):
        """Run Monte Carlo simulation"""
        mean_return = returns.mean()
        std_return = returns.std()
        
        simulations = np.zeros((num_simulations, days))
        simulations[:, 0] = current_price
        
        for i in range(1, days):
            random_returns = np.random.normal(mean_return, std_return, num_simulations)
            simulations[:, i] = simulations[:, i-1] * (1 + random_returns)
        
        return simulations


# ============================================================================
# EXPLAINABILITY (SHAP-like Feature Attribution)
# ============================================================================

class ExplainabilityEngine:
    """Generate explainable AI insights"""
    
    @staticmethod
    def explain_prediction(df, current_idx, model, X, scaler, feature_columns):
        """Generate explanation for prediction"""
        
        explanation = {}
        
        # Get current values
        current_row = X[current_idx:current_idx+1]
        
        # Get model predictions
        pred_proba = model.predict_proba(current_row)
        
        # Feature importance from model
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
        else:
            importance = np.abs(model.coef_[0]) if hasattr(model, 'coef_') else np.ones(len(feature_columns))
        
        # Create explanation
        top_features = np.argsort(importance)[-5:][::-1]
        
        explanation['top_features'] = []
        for idx in top_features:
            if idx < len(feature_columns):
                explanation['top_features'].append({
                    'feature': feature_columns[idx],
                    'importance': float(importance[idx]),
                    'value': float(current_row[0, idx])
                })
        
        # Technical interpretation
        interpretation = ExplainabilityEngine.interpret_technical_factors(df.iloc[current_idx])
        explanation['interpretation'] = interpretation
        
        return explanation
    
    @staticmethod
    def interpret_technical_factors(row):
        """Interpret technical factors"""
        factors = []
        
        # RSI interpretation
        if pd.notna(row.get('rsi')):
            if row['rsi'] > 70:
                factors.append("🔴 RSI Overbought (>70) - Potential reversal")
            elif row['rsi'] < 30:
                factors.append("🟢 RSI Oversold (<30) - Potential bounce")
            elif row['rsi'] > 50:
                factors.append("🟢 RSI Bullish momentum")
            else:
                factors.append("🔴 RSI Bearish momentum")
        
        # MACD interpretation
        if pd.notna(row.get('macd')):
            if row['macd'] > 0 and row.get('macd_signal', 0) > 0:
                factors.append("🟢 MACD Bullish alignment")
            elif row['macd'] < 0 and row.get('macd_signal', 0) < 0:
                factors.append("🔴 MACD Bearish alignment")
        
        # Bollinger Bands interpretation
        if pd.notna(row.get('bb_position')):
            if row['bb_position'] > 0.8:
                factors.append("📈 Price near upper Bollinger Band")
            elif row['bb_position'] < 0.2:
                factors.append("📉 Price near lower Bollinger Band")
        
        # Volatility interpretation
        if pd.notna(row.get('volatility')):
            if row['volatility'] > 0.30:
                factors.append("⚠️ High Volatility environment")
            elif row['volatility'] < 0.10:
                factors.append("😴 Low Volatility - Range-bound")
        
        return factors


# ============================================================================
# MAIN ORCHESTRATOR
# ============================================================================

class GoldTradingIntelligenceSystem:
    """Main orchestrator for the entire system"""
    
    def __init__(self):
        self.data_fetcher = None
        self.indicator_calculator = TechnicalIndicators()
        self.regime_detector = MarketRegimeDetector()
        self.prediction_models = GoldPredictionModels()
        self.signal_generator = SignalGenerator()
        self.backtest_engine = BacktestingEngine()
        self.risk_analytics = RiskAnalytics()
        self.explainability = ExplainabilityEngine()
        self.df = None
        self.metrics = None
        
    def initialize(self, ticker='GC=F', days=730):
        """Initialize and train the system"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Fetch data
        self.data_fetcher = GoldDataFetcher(ticker=ticker, start_date=start_date, end_date=end_date)
        self.df = self.data_fetcher.fetch_data()
        self.data_fetcher.fetch_macro_data()
        self.df = self.data_fetcher.align_data()
        
        if self.df is None or len(self.df) < 100:
            return False
        
        # Calculate indicators
        self.df = self.indicator_calculator.calculate_all_indicators(self.df)
        
        # Detect regimes
        self.df = self.regime_detector.detect_regimes(self.df)
        
        # Prepare and train models
        X, y, indices = self.prediction_models.prepare_features(self.df)
        
        if len(X) < 50:
            return False
        
        self.metrics, test_data = self.prediction_models.train_models(X, y)
        
        return True
    
    def get_current_analysis(self):
        """Get current market analysis"""
        if self.df is None or len(self.df) == 0:
            return None
        
        current = self.df.iloc[-1]
        
        # Prepare features for prediction
        X, _, _ = self.prediction_models.prepare_features(self.df)
        
        # Make prediction
        pred_prob, confidence, model_preds = self.prediction_models.predict(X[-1:])
        
        # Generate signal
        signal, risk_level, _ = self.signal_generator.generate_signal(
            current['close'],
            pred_prob[0],
            confidence[0],
            current.get('rsi', 50),
            current.get('macd', 0),
            current.get('regime', 'Neutral')
        )
        
        analysis = {
            'timestamp': self.df.index[-1],
            'price': float(current['close']),
            'daily_change': float(current['returns'] * 100) if pd.notna(current['returns']) else 0,
            'regime': current.get('regime', 'Neutral'),
            'prediction': 'UP' if pred_prob[0] > 0.5 else 'DOWN',
            'confidence': float(confidence[0] * 100),
            'signal': signal,
            'risk_level': risk_level,
            'rsi': float(current.get('rsi', 50)),
            'macd': float(current.get('macd', 0)),
            'macd_signal': float(current.get('macd_signal', 0)),
            'volatility': float(current.get('volatility', 0)) * 100,
            'atr': float(current.get('atr', 0)),
            'bb_upper': float(current.get('bb_upper', 0)),
            'bb_middle': float(current.get('bb_middle', 0)),
            'bb_lower': float(current.get('bb_lower', 0)),
            'model_predictions': {name: float(prob[0]) for name, prob in model_preds.items()},
        }
        
        return analysis
    
    def get_backtest_results(self):
        """Get backtesting results"""
        if self.df is None:
            return None
        
        X, _, _ = self.prediction_models.prepare_features(self.df)
        _, confidence, _ = self.prediction_models.predict(X)
        pred_prob, _, _ = self.prediction_models.predict(X)
        
        ai_metrics, trades = self.backtest_engine.backtest_ai_strategy(
            self.df, pred_prob, confidence
        )
        bh_metrics = self.backtest_engine.backtest_buy_hold(self.df)
        
        return {
            'ai_strategy': ai_metrics,
            'buy_hold': bh_metrics,
            'trades': trades
        }
    
    def get_risk_metrics(self):
        """Get risk analytics"""
        if self.df is None:
            return None
        
        portfolio_returns = self.df['returns'].dropna().values
        risk_metrics = self.risk_analytics.calculate_risk_metrics(self.df, portfolio_returns)
        
        return risk_metrics

