"""
Vercel-optimized Flask application for Stock Price Prediction Platform
"""
import os
import sys
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_cors import CORS
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

import plotly.graph_objects as go
import plotly.utils
import pandas as pd
import numpy as np
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Configuration for Vercel
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///stock_app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
cors = CORS(app)
cache = Cache(app, config={'CACHE_TYPE': 'simple'})
db = SQLAlchemy(app)
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_premium = db.Column(db.Boolean, default=False)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# Create tables
with app.app_context():
    db.create_all()

# Utility functions
def login_required(f):
    """Decorator to require user login for certain routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged in user"""
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

def validate_ticker(ticker):
    """Validate stock ticker format"""
    if not ticker or len(ticker) > 10 or not ticker.isalnum():
        return False
    return True

# Basic stock data fetcher (simplified for Vercel)
def get_basic_stock_data(ticker):
    """Get basic stock data using yfinance"""
    try:
        import yfinance as yf
        stock = yf.Ticker(ticker)
        data = stock.history(period="1y")
        info = stock.info
        
        if data.empty:
            return None
            
        current_price = data['Close'].iloc[-1]
        price_change = current_price - data['Close'].iloc[-2]
        price_change_pct = (price_change / data['Close'].iloc[-2]) * 100
        
        return {
            'data': data,
            'current_price': current_price,
            'price_change': price_change,
            'price_change_pct': price_change_pct,
            'company_name': info.get('longName', ticker),
            'market_cap': info.get('marketCap', 0)
        }
    except Exception as e:
        logger.error(f"Error fetching stock data: {str(e)}")
        return None

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Please fill in all fields', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        # Basic validation
        if not all([username, email, password, confirm_password]):
            flash('Please fill in all fields', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('register.html')
        
        # Check if user exists
        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            flash('Username or email already exists', 'error')
            return render_template('register.html')
        
        # Create user
        try:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            session['user_id'] = user.id
            session['username'] = user.username
            
            flash(f'Account created successfully! Welcome, {username}!', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Registration error: {str(e)}")
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('login'))

# Main Routes
@app.route('/')
def index():
    """Redirect to login or dashboard"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    user = get_current_user()
    return render_template('index.html', user=user)

# API Routes
@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '2.0.0'
    })

@app.route('/api/predict', methods=['POST'])
@limiter.limit("10 per minute")
@login_required
def predict():
    """Basic prediction endpoint"""
    try:
        data = request.get_json()
        ticker = data.get('ticker', 'AAPL').upper()
        
        if not validate_ticker(ticker):
            return jsonify({'success': False, 'error': 'Invalid ticker symbol'}), 400
        
        # Get stock data
        stock_info = get_basic_stock_data(ticker)
        if not stock_info:
            return jsonify({'success': False, 'error': 'Failed to fetch stock data'}), 400
        
        # Create basic chart
        fig = go.Figure()
        
        stock_data = stock_info['data']
        fig.add_trace(go.Scatter(
            x=stock_data.index,
            y=stock_data['Close'],
            mode='lines',
            name='Stock Price',
            line=dict(color='#2E86AB', width=2)
        ))
        
        fig.update_layout(
            title=f"{ticker} Stock Price",
            xaxis_title="Date",
            yaxis_title="Price ($)",
            template="plotly_white",
            height=400
        )
        
        # Simple prediction (basic trend)
        recent_prices = stock_data['Close'].tail(5).values
        trend = np.polyfit(range(5), recent_prices, 1)[0]
        
        response_data = {
            'success': True,
            'ticker': ticker,
            'current_price': float(stock_info['current_price']),
            'price_change': float(stock_info['price_change']),
            'price_change_pct': float(stock_info['price_change_pct']),
            'company_name': stock_info['company_name'],
            'market_cap': stock_info['market_cap'],
            'trend': 'upward' if trend > 0 else 'downward',
            'chart': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error in prediction endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Prediction failed',
            'details': str(e) if app.debug else None
        }), 500

@app.route('/api/analyze-article', methods=['POST'])
@limiter.limit("20 per hour")
@login_required
def analyze_article():
    """Basic article analysis"""
    try:
        # Get article text
        if request.is_json:
            data = request.get_json()
            article_text = data.get('text', '')
        else:
            article_text = request.form.get('text', '')
        
        if len(article_text) < 50:
            return jsonify({
                'success': False,
                'error': 'Article text too short'
            }), 400
        
        # Basic sentiment analysis
        try:
            from textblob import TextBlob
            blob = TextBlob(article_text)
            sentiment_score = blob.sentiment.polarity
            
            # Simple ticker detection
            import re
            ticker_pattern = r'\b[A-Z]{1,5}\b'
            potential_tickers = re.findall(ticker_pattern, article_text.upper())
            
            # Filter common words
            common_words = {'THE', 'AND', 'OR', 'BUT', 'IN', 'ON', 'AT', 'TO', 'FOR', 'OF', 'WITH', 'BY', 'THIS', 'THAT'}
            tickers = [t for t in potential_tickers if t not in common_words and len(t) <= 5][:5]
            
            response_data = {
                'success': True,
                'analysis': {
                    'sentiment_score': sentiment_score,
                    'sentiment_label': 'Positive' if sentiment_score > 0.1 else 'Negative' if sentiment_score < -0.1 else 'Neutral',
                    'detected_tickers': tickers,
                    'confidence_score': 0.7,  # Basic confidence
                    'processing_time': 0.5
                }
            }
            
            return jsonify(response_data)
            
        except ImportError:
            return jsonify({
                'success': False,
                'error': 'NLP libraries not available'
            }), 500
        
    except Exception as e:
        logger.error(f"Error in article analysis: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Article analysis failed'
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({'error': 'Rate limit exceeded'}), 429

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# For Vercel
if __name__ == "__main__":
    app.run(debug=False)