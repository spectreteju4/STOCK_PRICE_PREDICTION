# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is a **professional-grade financial analytics platform** that provides comprehensive stock market analysis through advanced machine learning and data visualization. The system combines:

- **Advanced ML Models**: LSTM, GRU, Bidirectional LSTM, and ensemble methods
- **Multi-source Data Integration**: Real-time stock data, technical indicators, news sentiment
- **Professional Analytics Dashboard**: Multi-tab interface with advanced visualizations
- **Performance Analytics**: Comprehensive metrics (RMSE, MAE, MAPE, R², correlation)
- **Multi-stock Comparison**: Side-by-side analysis with correlation heatmaps
- **Extended Forecasting**: N-day predictions with confidence intervals
- **Sentiment Analysis**: News scraping with WordCloud visualization and sentiment distribution
- **Data Export**: CSV/Excel export functionality for analysis results
- **Production-Ready Architecture**: Flask API, caching, rate limiting, authentication

## Development Commands

### Environment Setup
```powershell
# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies (no requirements.txt exists currently)
pip install numpy pandas scikit-learn tensorflow keras yfinance beautifulsoup4 requests nltk matplotlib seaborn plotly streamlit
```

### Running the Application
```powershell
# Launch the professional Flask dashboard (recommended)
python app.py
# Access at: http://localhost:5000

# Run advanced ML pipeline directly
python main.py

# Install all advanced dependencies
pip install -r requirements.txt
```

### API Endpoints Available
```powershell
# Health check
curl http://localhost:5000/api/health

# Single stock prediction
curl -X POST http://localhost:5000/api/predict -H "Content-Type: application/json" -d '{"ticker":"AAPL","model_type":"lstm","days_ahead":5}'

# Multi-stock comparison
curl -X POST http://localhost:5000/api/compare -H "Content-Type: application/json" -d '{"tickers":["AAPL","MSFT","GOOGL"],"model_type":"lstm"}'

# Extended forecasting (up to 90 days)
curl http://localhost:5000/api/forecast/AAPL/30

# Sentiment analysis with WordCloud
curl http://localhost:5000/api/sentiment-wordcloud/AAPL

# Export data as CSV
curl http://localhost:5000/api/export/AAPL/csv

# Get comprehensive analysis
curl http://localhost:5000/api/analysis/AAPL
```

### Development Tasks
```powershell
# Check code structure and imports
python -c "import main; print('Main module imports successfully')"
python -c "import app; print('App module imports successfully')"

# Test individual functions (if needed for debugging)
python -c "from main import fetch_stock_data; print(fetch_stock_data('AAPL', '2023-01-01', '2023-12-31').head())"
```

## Code Architecture

### Core Components

**main.py** - Advanced ML Pipeline (`StockPredictionSystem` class):
- **Multiple Model Support**: LSTM, GRU, Bidirectional LSTM, and ensemble methods
- **Model Persistence**: Save/load trained models with configuration
- **Advanced Data Pipeline**: Technical indicators, multi-feature preprocessing
- **Performance Evaluation**: Comprehensive metrics calculation (RMSE, MAE, MAPE, R²)
- **Future Prediction**: N-day forecasting with confidence intervals
- **Legacy Compatibility**: Backward-compatible functions for simple usage

**app.py** - Professional Flask Web Application:
- **REST API Architecture**: 12+ endpoints for comprehensive functionality
- **Multi-tab Dashboard**: Single stock, comparison, forecasting, sentiment analysis
- **Authentication & Security**: JWT tokens, rate limiting, API key protection
- **Database Integration**: User management, portfolios, alerts, prediction history
- **Advanced Features**: Caching, CORS support, comprehensive error handling

**utils/analytics_utils.py** - Advanced Analytics Engine:
- **PerformanceAnalyzer**: Comprehensive metrics, comparison tables, radar charts
- **ComparisonAnalyzer**: Multi-ticker analysis, correlation heatmaps, combined charts
- **SentimentVisualizer**: WordCloud generation, sentiment distribution analysis

### Data Flow Architecture

1. **Data Ingestion**: Yahoo Finance API → Historical stock prices
2. **News Scraping**: MarketWatch → Headlines → NLTK sentiment scores
3. **Preprocessing**: MinMaxScaler normalization → 60-day sequences
4. **Model Training**: LSTM (50→50→25→1) with Adam optimizer, MSE loss
5. **Prediction**: Test set evaluation → Inverse transform → Visualization
6. **Web Interface**: Streamlit dashboard combines predictions + sentiment

### Key Dependencies & Integrations

- **TensorFlow/Keras**: LSTM neural network implementation
- **yfinance**: Stock data API integration (Yahoo Finance)
- **BeautifulSoup + requests**: Web scraping for news sentiment
- **NLTK**: Natural language processing and sentiment analysis
- **Streamlit + Plotly**: Interactive web dashboard
- **scikit-learn**: Data preprocessing utilities

### Model Architecture Details

The LSTM model uses:
- **Input shape**: (sequence_length=60, features=1)
- **Architecture**: LSTM(50) → Dropout(0.2) → LSTM(50) → Dropout(0.2) → Dense(25) → Dense(1)
- **Training**: 20 epochs, batch_size=32, Adam optimizer
- **Data split**: 80% training, 20% testing on historical data

### Current Limitations

- No requirements.txt file exists (manual dependency installation required)
- No test suite implemented
- Hard-coded stock ticker (AAPL) in main.py
- MarketWatch scraping may be fragile to website changes
- No model persistence/saving implemented
- No error handling for API failures or network issues

## Project Structure Context

```
STOCK_PRICE_PREDICTION/
├── main.py              # Advanced ML pipeline with StockPredictionSystem
├── app.py               # Professional Flask web application
├── requirements.txt     # 70+ production dependencies
├── WARP.md             # Project documentation and guidance
├── config/
│   └── config.py       # Environment-based configuration management
├── utils/
│   ├── ml_utils.py     # Advanced ML models and ensemble methods
│   ├── data_utils.py   # Multi-source data fetching and sentiment analysis
│   └── analytics_utils.py # Performance metrics and advanced visualizations
├── templates/
│   └── index.html      # Modern multi-tab analytics dashboard
├── static/
│   ├── css/           # Stylesheets (if needed)
│   ├── js/            # JavaScript files (if needed)
│   └── img/           # Images and assets
├── models/
│   └── saved_models/   # Trained model persistence
├── data/              # Data storage and caching
├── logs/              # Application logs
├── tests/             # Test suite (planned)
├── venv/              # Python virtual environment
└── __pycache__/       # Python bytecode cache
```

**Architecture Highlights:**
- **Modular Design**: Separated concerns across utils/, config/, templates/
- **Production-Ready**: Comprehensive logging, caching, error handling
- **Scalable**: Database integration, user management, API rate limiting
- **Advanced Analytics**: Multi-model comparison, correlation analysis, forecasting
- **Professional UI**: Modern dashboard with 4 specialized tabs
- **Data Export**: CSV/Excel export capabilities
- **Extensible**: Clean architecture for adding new features
