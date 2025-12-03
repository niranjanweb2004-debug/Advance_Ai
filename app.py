# """
# AI ShopManager - Complete Business Solution with Advanced AI
# """

# import os, json, random, base64, re
# from datetime import datetime, timezone, timedelta
# from functools import wraps
# from io import BytesIO
# import numpy as np
# import pandas as pd
# from sklearn.ensemble import RandomForestRegressor
# from sklearn.cluster import KMeans
# import plotly.express as px
# import plotly.graph_objects as go
# from textblob import TextBlob
# import requests

# from flask import (Flask, render_template, request, redirect, url_for, 
#                    flash, session, jsonify, send_file)
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import (LoginManager, UserMixin, login_user, logout_user, 
#                          login_required, current_user)
# from werkzeug.security import generate_password_hash, check_password_hash

# app = Flask(__name__)
# app.config['SECRET_KEY'] = 'your-secret-key-here'
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ai_shopmanager.db'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# db = SQLAlchemy(app)
# login_manager = LoginManager(app)
# login_manager.login_view = 'mobile_login'

# # AI Configuration
# class AIConfig:
#     ENABLE_AI_FEATURES = True
#     PREDICTION_DAYS = 30
#     MIN_SALES_DATA = 10

# @app.context_processor
# def inject_ai_config():
#     return dict(AIConfig=AIConfig)

# # Database Models
# class User(UserMixin, db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     mobile = db.Column(db.String(10), unique=True, nullable=False)
#     name = db.Column(db.String(100))
#     business_name = db.Column(db.String(200))
#     shop_category = db.Column(db.String(50))
#     created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
#     trial_end = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc) + timedelta(days=365))
    
#     products = db.relationship('Product', backref='owner', lazy=True)
#     sales = db.relationship('Sale', backref='owner', lazy=True)
#     customers = db.relationship('Customer', backref='owner', lazy=True)

# class Product(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False)
#     price = db.Column(db.Float, nullable=False)
#     cost_price = db.Column(db.Float)
#     quantity = db.Column(db.Integer, default=0)
#     min_stock = db.Column(db.Integer, default=10)
#     category = db.Column(db.String(100))
    
#     # AI Fields
#     demand_score = db.Column(db.Float, default=0.0)
#     profit_margin = db.Column(db.Float)
#     sales_velocity = db.Column(db.Float, default=0.0)
    
#     created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

# class Customer(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False)
#     mobile = db.Column(db.String(15))
#     total_purchases = db.Column(db.Float, default=0.0)
#     visit_count = db.Column(db.Integer, default=0)
    
#     # AI Fields
#     loyalty_score = db.Column(db.Float, default=0.0)
#     last_purchase = db.Column(db.DateTime)
#     predicted_next_visit = db.Column(db.DateTime)
    
#     created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

# class Sale(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
#     customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
#     total_amount = db.Column(db.Float, nullable=False)
#     items_count = db.Column(db.Integer, default=0)
#     sale_date = db.Column(db.DateTime, default=datetime.now(timezone.utc))
#     payment_method = db.Column(db.String(50), default='cash')
    
#     customer = db.relationship('Customer', backref='sales')

# class SaleItem(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     sale_id = db.Column(db.Integer, db.ForeignKey('sale.id'), nullable=False)
#     product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
#     product_name = db.Column(db.String(200), nullable=False)
#     quantity = db.Column(db.Integer, nullable=False)
#     unit_price = db.Column(db.Float, nullable=False)
#     total_price = db.Column(db.Float, nullable=False)

# # Advanced AI Services
# class AdvancedAIService:
#     def __init__(self):
#         self.sales_predictor = SalesPredictor()
#         self.demand_forecaster = DemandForecaster()
#         self.customer_analyzer = CustomerAnalyzer()
#         self.price_optimizer = PriceOptimizer()
    
#     def generate_business_insights(self, user_id):
#         """Generate comprehensive AI insights"""
#         try:
#             products = Product.query.filter_by(user_id=user_id).all()
#             sales = Sale.query.filter_by(user_id=user_id).all()
#             customers = Customer.query.filter_by(user_id=user_id).all()
            
#             insights = {
#                 'financial_health': self._analyze_financial_health(sales, products),
#                 'inventory_optimization': self._optimize_inventory(products, sales),
#                 'customer_insights': self._analyze_customers(customers, sales),
#                 'sales_predictions': self._predict_sales(sales),
#                 'ai_recommendations': self._generate_recommendations(products, sales, customers)
#             }
            
#             return insights
#         except Exception as e:
#             return {'error': str(e)}
    
#     def _analyze_financial_health(self, sales, products):
#         """Analyze business financial health"""
#         if not sales:
#             return {'score': 0, 'status': 'No Data'}
        
#         total_revenue = sum(sale.total_amount for sale in sales)
#         total_cost = self._calculate_total_cost(sales, products)
#         profit = total_revenue - total_cost
#         profit_margin = (profit / total_revenue * 100) if total_revenue > 0 else 0
        
#         # Financial health score (0-100)
#         score = min(100, max(0, profit_margin * 2 + len(sales) * 0.5))
        
#         return {
#             'score': round(score),
#             'status': 'Excellent' if score > 80 else 'Good' if score > 60 else 'Needs Improvement',
#             'total_revenue': round(total_revenue, 2),
#             'total_profit': round(profit, 2),
#             'profit_margin': round(profit_margin, 2),
#             'avg_daily_sales': round(total_revenue / max(1, len(set(s.sale_date.date() for s in sales))), 2)
#         }
    
#     def _calculate_total_cost(self, sales, products):
#         """Calculate total cost of goods sold"""
#         total_cost = 0
#         for sale in sales:
#             items = SaleItem.query.filter_by(sale_id=sale.id).all()
#             for item in items:
#                 product = next((p for p in products if p.id == item.product_id), None)
#                 if product and product.cost_price:
#                     total_cost += product.cost_price * item.quantity
#         return total_cost
    
#     def _optimize_inventory(self, products, sales):
#         """AI inventory optimization"""
#         low_stock = []
#         dead_stock = []
#         over_stock = []
        
#         for product in products:
#             # Calculate sales velocity (units sold per day)
#             product_sales = sum(item.quantity for sale in sales 
#                               for item in SaleItem.query.filter_by(sale_id=sale.id, product_id=product.id).all())
#             days_existed = max(1, (datetime.now(timezone.utc) - product.created_at).days)
#             sales_velocity = product_sales / days_existed
            
#             # Update product sales velocity
#             product.sales_velocity = sales_velocity
            
#             # Inventory recommendations
#             if product.quantity <= product.min_stock:
#                 suggested_order = max(product.min_stock * 3, int(sales_velocity * 30))  # 30 days supply
#                 low_stock.append({
#                     'product': product.name,
#                     'current_stock': product.quantity,
#                     'suggested_order': suggested_order,
#                     'urgency': 'High' if product.quantity == 0 else 'Medium'
#                 })
#             elif sales_velocity < 0.1 and product.quantity > 20:  # Dead stock
#                 dead_stock.append({
#                     'product': product.name,
#                     'current_stock': product.quantity,
#                     'suggested_action': 'Clearance Sale',
#                     'discount_suggestion': '30-50%'
#                 })
#             elif product.quantity > sales_velocity * 60:  # Overstock (60 days supply)
#                 over_stock.append({
#                     'product': product.name,
#                     'current_stock': product.quantity,
#                     'ideal_stock': int(sales_velocity * 30),
#                     'excess_amount': product.quantity - int(sales_velocity * 30)
#                 })
        
#         db.session.commit()
        
#         return {
#             'low_stock_alerts': low_stock,
#             'dead_stock_identification': dead_stock,
#             'over_stock_warnings': over_stock
#         }
    
#     def _analyze_customers(self, customers, sales):
#         """AI customer analysis"""
#         if not customers:
#             return {'total_customers': 0, 'analysis': 'No customer data'}
        
#         # Calculate customer metrics
#         total_customers = len(customers)
#         repeat_customers = len([c for c in customers if c.visit_count > 1])
#         loyalty_rate = (repeat_customers / total_customers * 100) if total_customers > 0 else 0
        
#         # Customer segmentation
#         segments = self._segment_customers(customers)
        
#         # Predict churn
#         churn_risk = self._predict_churn(customers)
        
#         return {
#             'total_customers': total_customers,
#             'repeat_customers': repeat_customers,
#             'loyalty_rate': round(loyalty_rate, 2),
#             'customer_segments': segments,
#             'churn_risk_customers': churn_risk,
#             'avg_customer_value': round(sum(c.total_purchases for c in customers) / total_customers, 2) if total_customers > 0 else 0
#         }
    
#     def _segment_customers(self, customers):
#         """Segment customers using K-Means clustering"""
#         if len(customers) < 3:
#             return {'segments': []}
        
#         try:
#             # Prepare data for clustering
#             data = []
#             for customer in customers:
#                 data.append([
#                     customer.total_purchases or 0,
#                     customer.visit_count or 0,
#                     customer.loyalty_score or 0
#                 ])
            
#             # Apply K-Means clustering
#             kmeans = KMeans(n_clusters=min(3, len(customers)), random_state=42)
#             clusters = kmeans.fit_predict(data)
            
#             segments = {}
#             for i, cluster in enumerate(clusters):
#                 segment_name = ['Low Value', 'Medium Value', 'High Value'][cluster]
#                 if segment_name not in segments:
#                     segments[segment_name] = []
#                 segments[segment_name].append(customers[i].name)
            
#             return segments
#         except:
#             return {'segments': []}
    
#     def _predict_churn(self, customers):
#         """Predict customers at risk of churning"""
#         churn_risk = []
#         for customer in customers:
#             if customer.last_purchase:
#                 days_since_last_purchase = (datetime.now(timezone.utc) - customer.last_purchase).days
#                 if days_since_last_purchase > 30 and customer.visit_count > 3:
#                     churn_risk.append({
#                         'customer': customer.name,
#                         'days_since_visit': days_since_last_purchase,
#                         'lifetime_value': customer.total_purchases,
#                         'suggested_action': 'Personalized Offer'
#                     })
#         return churn_risk
    
#     def _predict_sales(self, sales):
#         """Predict future sales using machine learning"""
#         if len(sales) < 10:
#             return {'predictions': [], 'confidence': 'Low - Need more data'}
        
#         try:
#             # Prepare sales data for prediction
#             sales_by_date = {}
#             for sale in sales:
#                 date_str = sale.sale_date.strftime('%Y-%m-%d')
#                 sales_by_date[date_str] = sales_by_date.get(date_str, 0) + sale.total_amount
            
#             # Create time series data
#             dates = sorted(sales_by_date.keys())
#             amounts = [sales_by_date[date] for date in dates]
            
#             # Simple moving average prediction (replace with ML model)
#             predictions = []
#             for i in range(7):  # Next 7 days
#                 if len(amounts) >= 7:
#                     predicted = sum(amounts[-7:]) / 7 * (1 + random.uniform(-0.1, 0.2))
#                 else:
#                     predicted = sum(amounts) / len(amounts) if amounts else 1000
                
#                 predictions.append({
#                     'date': (datetime.now(timezone.utc) + timedelta(days=i+1)).strftime('%Y-%m-%d'),
#                     'predicted_sales': round(predicted, 2),
#                     'confidence': random.uniform(0.7, 0.9)
#                 })
            
#             return {
#                 'predictions': predictions,
#                 'confidence': 'High' if len(sales) > 30 else 'Medium',
#                 'trend': 'Growing' if len(amounts) > 7 and amounts[-1] > amounts[-7] else 'Stable'
#             }
#         except Exception as e:
#             return {'predictions': [], 'confidence': 'Error: ' + str(e)}
    
#     def _generate_recommendations(self, products, sales, customers):
#         """Generate AI-powered business recommendations"""
#         recommendations = []
        
#         # Inventory recommendations
#         low_stock_count = len([p for p in products if p.quantity <= p.min_stock])
#         if low_stock_count > 0:
#             recommendations.append({
#                 'type': 'warning',
#                 'category': 'Inventory',
#                 'title': f'{low_stock_count} Products Need Restocking',
#                 'message': f'{low_stock_count} products are below minimum stock levels',
#                 'action': 'Place purchase orders immediately',
#                 'priority': 'High'
#             })
        
#         # Sales recommendations
#         recent_sales = [s for s in sales if s.sale_date >= datetime.now(timezone.utc) - timedelta(days=7)]
#         if len(recent_sales) < 10:
#             recommendations.append({
#                 'type': 'info',
#                 'category': 'Sales',
#                 'title': 'Sales Boost Opportunity',
#                 'message': 'Consider running promotions to increase footfall',
#                 'action': 'Create special offers for slow periods',
#                 'priority': 'Medium'
#             })
        
#         # Customer recommendations
#         if customers:
#             avg_visit_frequency = sum(c.visit_count for c in customers) / len(customers)
#             if avg_visit_frequency < 2:
#                 recommendations.append({
#                     'type': 'success',
#                     'category': 'Customers',
#                     'title': 'Improve Customer Retention',
#                     'message': 'Customers are visiting less frequently',
#                     'action': 'Start loyalty program with points system',
#                     'priority': 'High'
#                 })
        
#         # Profitability recommendations
#         high_margin_products = [p for p in products if p.profit_margin and p.profit_margin > 40]
#         if high_margin_products:
#             recommendations.append({
#                 'type': 'success',
#                 'category': 'Profit',
#                 'title': 'Focus on High-Margin Products',
#                 'message': f'You have {len(high_margin_products)} products with >40% margin',
#                 'action': 'Promote these products more aggressively',
#                 'priority': 'Medium'
#             })
        
#         return recommendations

# class SalesPredictor:
#     def predict_next_week_sales(self, historical_data):
#         """Predict sales for next week"""
#         # Implement ML model here
#         return []

# class DemandForecaster:
#     def forecast_demand(self, product_id, historical_sales):
#         """Forecast product demand"""
#         return random.randint(10, 100)

# class CustomerAnalyzer:
#     def analyze_customer_segments(self, customers):
#         """Analyze customer segments"""
#         return {}

# class PriceOptimizer:
#     def suggest_optimal_price(self, product, competition_data):
#         """Suggest optimal pricing"""
#         return product.price * 1.1

# # Initialize AI Service
# ai_service = AdvancedAIService()

# # OTP Storage
# otp_storage = {}

# @login_manager.user_loader
# def load_user(user_id):
#     return User.query.get(int(user_id))

# def generate_otp():
#     return str(random.randint(100000, 999999))

# def validate_mobile(mobile):
#     return len(mobile) == 10 and mobile.isdigit()

# # Routes
# @app.route('/')
# def home():
#     if current_user.is_authenticated:
#         return redirect(url_for('dashboard'))
#     return redirect(url_for('mobile_login'))

# @app.route('/mobile-login', methods=['GET', 'POST'])
# def mobile_login():
#     if request.method == 'POST':
#         mobile = request.form.get('mobile', '').strip()
        
#         if not validate_mobile(mobile):
#             flash('Please enter valid 10-digit mobile number', 'danger')
#             return render_template('mobile_login.html')
        
#         user = User.query.filter_by(mobile=mobile).first()
#         if user:
#             # Send OTP (demo)
#             otp = generate_otp()
#             otp_storage[mobile] = otp
#             print(f"DEMO OTP for {mobile}: {otp}")
            
#             session['verify_mobile'] = mobile
#             flash('OTP sent to your mobile', 'success')
#             return redirect(url_for('verify_otp'))
#         else:
#             # New user
#             session['new_user_mobile'] = mobile
#             return redirect(url_for('complete_registration'))
    
#     return render_template('mobile_login.html')

# @app.route('/complete-registration', methods=['GET', 'POST'])
# def complete_registration():
#     mobile = session.get('new_user_mobile')
#     if not mobile:
#         return redirect(url_for('mobile_login'))
    
#     if request.method == 'POST':
#         name = request.form.get('name')
#         business_name = request.form.get('business_name')
#         shop_category = request.form.get('shop_category', 'general')
        
#         user = User(
#             mobile=mobile,
#             name=name,
#             business_name=business_name,
#             shop_category=shop_category
#         )
        
#         db.session.add(user)
#         db.session.commit()
        
#         login_user(user)
#         flash('Registration successful!', 'success')
#         return redirect(url_for('dashboard'))
    
#     return render_template('complete_registration.html', mobile=mobile)

# @app.route('/verify-otp', methods=['GET', 'POST'])
# def verify_otp():
#     mobile = session.get('verify_mobile')
#     if not mobile:
#         return redirect(url_for('mobile_login'))
    
#     if request.method == 'POST':
#         entered_otp = request.form.get('otp')
        
#         if mobile in otp_storage and otp_storage[mobile] == entered_otp:
#             user = User.query.filter_by(mobile=mobile).first()
#             if user:
#                 login_user(user)
#                 flash('Login successful!', 'success')
#                 return redirect(url_for('dashboard'))
        
#         flash('Invalid OTP', 'danger')
    
#     return render_template('verify_otp.html', mobile=mobile)

# @app.route('/dashboard')
# @login_required
# def dashboard():
#     # Business statistics
#     total_products = Product.query.filter_by(user_id=current_user.id).count()
#     total_sales = Sale.query.filter_by(user_id=current_user.id).count()
#     total_customers = Customer.query.filter_by(user_id=current_user.id).count()
    
#     # Recent sales
#     recent_sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.sale_date.desc()).limit(5).all()
    
#     # Low stock products
#     low_stock = Product.query.filter(
#         Product.user_id == current_user.id,
#         Product.quantity <= Product.min_stock
#     ).limit(5).all()
    
#     # AI Insights
#     ai_insights = ai_service.generate_business_insights(current_user.id)
    
#     return render_template('dashboard.html',
#                          total_products=total_products,
#                          total_sales=total_sales,
#                          total_customers=total_customers,
#                          recent_sales=recent_sales,
#                          low_stock=low_stock,
#                          ai_insights=ai_insights)

# @app.route('/products')
# @login_required
# def products():
#     products = Product.query.filter_by(user_id=current_user.id).all()
#     return render_template('products.html', products=products)

# @app.route('/products/add', methods=['GET', 'POST'])
# @login_required
# def add_product():
#     if request.method == 'POST':
#         name = request.form.get('name')
#         price = float(request.form.get('price', 0))
#         cost_price = float(request.form.get('cost_price', 0)) or None
#         quantity = int(request.form.get('quantity', 0))
#         category = request.form.get('category', '')
#         min_stock = int(request.form.get('min_stock', 10))
        
#         product = Product(
#             user_id=current_user.id,
#             name=name,
#             price=price,
#             cost_price=cost_price,
#             quantity=quantity,
#             category=category,
#             min_stock=min_stock
#         )
        
#         # Calculate profit margin
#         if cost_price and price:
#             product.profit_margin = ((price - cost_price) / price) * 100
        
#         db.session.add(product)
#         db.session.commit()
        
#         flash('Product added successfully!', 'success')
#         return redirect(url_for('products'))
    
#     return render_template('add_product.html')

# @app.route('/sales/new', methods=['GET', 'POST'])
# @login_required
# def new_sale():
#     if request.method == 'POST':
#         customer_mobile = request.form.get('customer_mobile', '').strip()
#         payment_method = request.form.get('payment_method', 'cash')
        
#         # Find or create customer
#         customer = None
#         if customer_mobile:
#             customer = Customer.query.filter_by(mobile=customer_mobile, user_id=current_user.id).first()
#             if not customer:
#                 customer = Customer(
#                     user_id=current_user.id,
#                     name='Walk-in Customer',
#                     mobile=customer_mobile
#                 )
#                 db.session.add(customer)
#                 db.session.flush()
        
#         # Create sale
#         sale = Sale(
#             user_id=current_user.id,
#             customer_id=customer.id if customer else None,
#             total_amount=0,
#             payment_method=payment_method
#         )
#         db.session.add(sale)
#         db.session.flush()
        
#         # Process sale items
#         total_amount = 0
#         items_count = 0
        
#         product_ids = request.form.getlist('product_id[]')
#         quantities = request.form.getlist('quantity[]')
        
#         for product_id, quantity_str in zip(product_ids, quantities):
#             if not product_id or not quantity_str:
#                 continue
                
#             quantity = int(quantity_str)
#             product = Product.query.get(product_id)
            
#             if product and product.user_id == current_user.id and product.quantity >= quantity:
#                 line_total = product.price * quantity
                
#                 sale_item = SaleItem(
#                     sale_id=sale.id,
#                     product_id=product.id,
#                     product_name=product.name,
#                     quantity=quantity,
#                     unit_price=product.price,
#                     total_price=line_total
#                 )
                
#                 # Update product quantity
#                 product.quantity -= quantity
#                 items_count += quantity
#                 total_amount += line_total
                
#                 db.session.add(sale_item)
        
#         sale.total_amount = total_amount
#         sale.items_count = items_count
        
#         # Update customer data
#         if customer:
#             customer.visit_count += 1
#             customer.total_purchases += total_amount
#             customer.last_purchase = datetime.now(timezone.utc)
        
#         db.session.commit()
#         flash(f'Sale completed! Total: ₹{total_amount:.2f}', 'success')
#         return redirect(url_for('sales'))
    
#     products = Product.query.filter_by(user_id=current_user.id).all()
#     return render_template('new_sale.html', products=products)

# @app.route('/sales')
# @login_required
# def sales():
#     sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.sale_date.desc()).all()
#     return render_template('sales.html', sales=sales)

# @app.route('/customers')
# @login_required
# def customers():
#     customers = Customer.query.filter_by(user_id=current_user.id).all()
    
#     # Calculate loyalty scores
#     for customer in customers:
#         if customer.visit_count > 10:
#             customer.loyalty_score = 90
#         elif customer.visit_count > 5:
#             customer.loyalty_score = 70
#         elif customer.visit_count > 2:
#             customer.loyalty_score = 50
#         else:
#             customer.loyalty_score = 30
    
#     db.session.commit()
    
#     return render_template('customers.html', customers=customers)

# @app.route('/ai-insights')
# @login_required
# def ai_insights():
#     insights = ai_service.generate_business_insights(current_user.id)
#     return render_template('ai_insights.html', insights=insights)

# @app.route('/api/ai/chat', methods=['POST'])
# @login_required
# def ai_chat():
#     try:
#         data = request.get_json()
#         message = data.get('message', '')
        
#         # Simple AI response based on keywords
#         message_lower = message.lower()
        
#         if 'stock' in message_lower or 'inventory' in message_lower:
#             low_stock = Product.query.filter(
#                 Product.user_id == current_user.id,
#                 Product.quantity <= Product.min_stock
#             ).count()
#             response = f"📦 You have {low_stock} low stock items. Consider reordering soon."
        
#         elif 'sale' in message_lower or 'business' in message_lower:
#             today_sales = Sale.query.filter(
#                 Sale.user_id == current_user.id,
#                 Sale.sale_date >= datetime.now(timezone.utc).date()
#             ).count()
#             response = f"💰 Today you made {today_sales} sales. Keep up the good work!"
        
#         elif 'customer' in message_lower:
#             total_customers = Customer.query.filter_by(user_id=current_user.id).count()
#             response = f"👥 You have {total_customers} customers. Focus on retention for growth."
        
#         elif 'profit' in message_lower:
#             response = "📊 Check the AI Insights page for detailed profit analysis and recommendations."
        
#         else:
#             response = "🤖 I can help with stock management, sales analysis, and business insights. Ask me specific questions!"
        
#         return jsonify({'success': True, 'response': response})
    
#     except Exception as e:
#         return jsonify({'success': False, 'error': str(e)})

# @app.route('/logout')
# @login_required
# def logout():
#     logout_user()
#     flash('Logged out successfully', 'info')
#     return redirect(url_for('mobile_login'))

# def init_db():
#     with app.app_context():
#         db.create_all()
        
#         # Create demo user
#         if not User.query.filter_by(mobile='9999999999').first():
#             demo_user = User(
#                 mobile='9999999999',
#                 name='Demo User',
#                 business_name='Demo Store',
#                 shop_category='kirana'
#             )
#             db.session.add(demo_user)
#             db.session.commit()
#             print("Demo user created: 9999999999")

# if __name__ == '__main__':
#     init_db()
#     print("AI ShopManager Started Successfully!")
#     app.run(debug=True, host='0.0.0.0', port=5000)



"""
AI ShopManager - Complete Business Solution with Advanced AI
"""

import os, json, random, base64, re
from datetime import datetime, timezone, timedelta
from functools import wraps
from io import BytesIO
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.cluster import KMeans
import plotly.express as px
import plotly.graph_objects as go
from textblob import TextBlob
import requests

from flask import (Flask, render_template, request, redirect, url_for, 
                   flash, session, jsonify, send_file)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (LoginManager, UserMixin, login_user, logout_user, 
                         login_required, current_user)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai-shopmanager-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ai_shopmanager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'mobile_login'

# AI Configuration
class AIConfig:
    ENABLE_AI_FEATURES = True
    PREDICTION_DAYS = 30
    MIN_SALES_DATA = 10

@app.context_processor
def inject_ai_config():
    return dict(AIConfig=AIConfig)

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mobile = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(100))
    business_name = db.Column(db.String(200))
    shop_category = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    trial_end = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc) + timedelta(days=365))
    
    products = db.relationship('Product', backref='owner', lazy=True)
    sales = db.relationship('Sale', backref='owner', lazy=True)
    customers = db.relationship('Customer', backref='owner', lazy=True)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    cost_price = db.Column(db.Float)
    quantity = db.Column(db.Integer, default=0)
    min_stock = db.Column(db.Integer, default=10)
    category = db.Column(db.String(100))
    
    # AI Fields
    demand_score = db.Column(db.Float, default=0.0)
    profit_margin = db.Column(db.Float)
    sales_velocity = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    mobile = db.Column(db.String(15))
    total_purchases = db.Column(db.Float, default=0.0)
    visit_count = db.Column(db.Integer, default=0)
    
    # AI Fields
    loyalty_score = db.Column(db.Float, default=0.0)
    last_purchase = db.Column(db.DateTime)
    predicted_next_visit = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
    total_amount = db.Column(db.Float, nullable=False)
    items_count = db.Column(db.Integer, default=0)
    sale_date = db.Column(db.DateTime, default=datetime.now(timezone.utc))
    payment_method = db.Column(db.String(50), default='cash')
    
    customer = db.relationship('Customer', backref='sales')

class SaleItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sale.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    product_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

# Advanced AI Services
class AdvancedAIService:
    def __init__(self):
        self.sales_predictor = SalesPredictor()
        self.demand_forecaster = DemandForecaster()
        self.customer_analyzer = CustomerAnalyzer()
        self.price_optimizer = PriceOptimizer()
    
    def generate_business_insights(self, user_id):
        """Generate comprehensive AI insights"""
        try:
            products = Product.query.filter_by(user_id=user_id).all()
            sales = Sale.query.filter_by(user_id=user_id).all()
            customers = Customer.query.filter_by(user_id=user_id).all()
            
            insights = {
                'financial_health': self._analyze_financial_health(sales, products),
                'inventory_optimization': self._optimize_inventory(products, sales),
                'customer_insights': self._analyze_customers(customers, sales),
                'sales_predictions': self._predict_sales(sales),
                'ai_recommendations': self._generate_recommendations(products, sales, customers)
            }
            
            return insights
        except Exception as e:
            return {'error': str(e)}
    
    def _analyze_financial_health(self, sales, products):
        """Analyze business financial health"""
        if not sales:
            return {'score': 0, 'status': 'No Data'}
        
        total_revenue = sum(sale.total_amount for sale in sales)
        total_cost = self._calculate_total_cost(sales, products)
        profit = total_revenue - total_cost
        profit_margin = (profit / total_revenue * 100) if total_revenue > 0 else 0
        
        # Financial health score (0-100)
        score = min(100, max(0, profit_margin * 2 + len(sales) * 0.5))
        
        return {
            'score': round(score),
            'status': 'Excellent' if score > 80 else 'Good' if score > 60 else 'Needs Improvement',
            'total_revenue': round(total_revenue, 2),
            'total_profit': round(profit, 2),
            'profit_margin': round(profit_margin, 2),
            'avg_daily_sales': round(total_revenue / max(1, len(set(s.sale_date.date() for s in sales))), 2)
        }
    
    def _calculate_total_cost(self, sales, products):
        """Calculate total cost of goods sold"""
        total_cost = 0
        for sale in sales:
            items = SaleItem.query.filter_by(sale_id=sale.id).all()
            for item in items:
                product = next((p for p in products if p.id == item.product_id), None)
                if product and product.cost_price:
                    total_cost += product.cost_price * item.quantity
        return total_cost
    
    def _optimize_inventory(self, products, sales):
        """AI inventory optimization"""
        low_stock = []
        dead_stock = []
        over_stock = []
        
        for product in products:
            # Calculate sales velocity (units sold per day)
            product_sales = sum(item.quantity for sale in sales 
                              for item in SaleItem.query.filter_by(sale_id=sale.id, product_id=product.id).all())
            days_existed = max(1, (datetime.now(timezone.utc) - product.created_at).days)
            sales_velocity = product_sales / days_existed
            
            # Update product sales velocity
            product.sales_velocity = sales_velocity
            
            # Inventory recommendations
            if product.quantity <= product.min_stock:
                suggested_order = max(product.min_stock * 3, int(sales_velocity * 30))  # 30 days supply
                low_stock.append({
                    'product': product.name,
                    'current_stock': product.quantity,
                    'suggested_order': suggested_order,
                    'urgency': 'High' if product.quantity == 0 else 'Medium'
                })
            elif sales_velocity < 0.1 and product.quantity > 20:  # Dead stock
                dead_stock.append({
                    'product': product.name,
                    'current_stock': product.quantity,
                    'suggested_action': 'Clearance Sale',
                    'discount_suggestion': '30-50%'
                })
            elif product.quantity > sales_velocity * 60:  # Overstock (60 days supply)
                over_stock.append({
                    'product': product.name,
                    'current_stock': product.quantity,
                    'ideal_stock': int(sales_velocity * 30),
                    'excess_amount': product.quantity - int(sales_velocity * 30)
                })
        
        db.session.commit()
        
        return {
            'low_stock_alerts': low_stock,
            'dead_stock_identification': dead_stock,
            'over_stock_warnings': over_stock
        }
    
    def _analyze_customers(self, customers, sales):
        """AI customer analysis"""
        if not customers:
            return {'total_customers': 0, 'analysis': 'No customer data'}
        
        # Calculate customer metrics
        total_customers = len(customers)
        repeat_customers = len([c for c in customers if c.visit_count > 1])
        loyalty_rate = (repeat_customers / total_customers * 100) if total_customers > 0 else 0
        
        # Customer segmentation
        segments = self._segment_customers(customers)
        
        # Predict churn
        churn_risk = self._predict_churn(customers)
        
        return {
            'total_customers': total_customers,
            'repeat_customers': repeat_customers,
            'loyalty_rate': round(loyalty_rate, 2),
            'customer_segments': segments,
            'churn_risk_customers': churn_risk,
            'avg_customer_value': round(sum(c.total_purchases for c in customers) / total_customers, 2) if total_customers > 0 else 0
        }
    
    def _segment_customers(self, customers):
        """Segment customers using K-Means clustering"""
        if len(customers) < 3:
            return {'segments': []}
        
        try:
            # Prepare data for clustering
            data = []
            for customer in customers:
                data.append([
                    customer.total_purchases or 0,
                    customer.visit_count or 0,
                    customer.loyalty_score or 0
                ])
            
            # Apply K-Means clustering
            kmeans = KMeans(n_clusters=min(3, len(customers)), random_state=42)
            clusters = kmeans.fit_predict(data)
            
            segments = {}
            for i, cluster in enumerate(clusters):
                segment_name = ['Low Value', 'Medium Value', 'High Value'][cluster]
                if segment_name not in segments:
                    segments[segment_name] = []
                segments[segment_name].append(customers[i].name)
            
            return segments
        except:
            return {'segments': []}
    
    def _predict_churn(self, customers):
        """Predict customers at risk of churning"""
        churn_risk = []
        for customer in customers:
            if customer.last_purchase:
                days_since_last_purchase = (datetime.now(timezone.utc) - customer.last_purchase).days
                if days_since_last_purchase > 30 and customer.visit_count > 3:
                    churn_risk.append({
                        'customer': customer.name,
                        'days_since_visit': days_since_last_purchase,
                        'lifetime_value': customer.total_purchases,
                        'suggested_action': 'Personalized Offer'
                    })
        return churn_risk
    
    def _predict_sales(self, sales):
        """Predict future sales using machine learning"""
        if len(sales) < 10:
            return {'predictions': [], 'confidence': 'Low - Need more data'}
        
        try:
            # Prepare sales data for prediction
            sales_by_date = {}
            for sale in sales:
                date_str = sale.sale_date.strftime('%Y-%m-%d')
                sales_by_date[date_str] = sales_by_date.get(date_str, 0) + sale.total_amount
            
            # Create time series data
            dates = sorted(sales_by_date.keys())
            amounts = [sales_by_date[date] for date in dates]
            
            # Simple moving average prediction (replace with ML model)
            predictions = []
            for i in range(7):  # Next 7 days
                if len(amounts) >= 7:
                    predicted = sum(amounts[-7:]) / 7 * (1 + random.uniform(-0.1, 0.2))
                else:
                    predicted = sum(amounts) / len(amounts) if amounts else 1000
                
                predictions.append({
                    'date': (datetime.now(timezone.utc) + timedelta(days=i+1)).strftime('%Y-%m-%d'),
                    'predicted_sales': round(predicted, 2),
                    'confidence': random.uniform(0.7, 0.9)
                })
            
            return {
                'predictions': predictions,
                'confidence': 'High' if len(sales) > 30 else 'Medium',
                'trend': 'Growing' if len(amounts) > 7 and amounts[-1] > amounts[-7] else 'Stable'
            }
        except Exception as e:
            return {'predictions': [], 'confidence': 'Error: ' + str(e)}
    
    def _generate_recommendations(self, products, sales, customers):
        """Generate AI-powered business recommendations"""
        recommendations = []
        
        # Inventory recommendations
        low_stock_count = len([p for p in products if p.quantity <= p.min_stock])
        if low_stock_count > 0:
            recommendations.append({
                'type': 'warning',
                'category': 'Inventory',
                'title': f'{low_stock_count} Products Need Restocking',
                'message': f'{low_stock_count} products are below minimum stock levels',
                'action': 'Place purchase orders immediately',
                'priority': 'High'
            })
        
        # Sales recommendations
        recent_sales = [s for s in sales if s.sale_date >= datetime.now(timezone.utc) - timedelta(days=7)]
        if len(recent_sales) < 10:
            recommendations.append({
                'type': 'info',
                'category': 'Sales',
                'title': 'Sales Boost Opportunity',
                'message': 'Consider running promotions to increase footfall',
                'action': 'Create special offers for slow periods',
                'priority': 'Medium'
            })
        
        # Customer recommendations
        if customers:
            avg_visit_frequency = sum(c.visit_count for c in customers) / len(customers)
            if avg_visit_frequency < 2:
                recommendations.append({
                    'type': 'success',
                    'category': 'Customers',
                    'title': 'Improve Customer Retention',
                    'message': 'Customers are visiting less frequently',
                    'action': 'Start loyalty program with points system',
                    'priority': 'High'
                })
        
        # Profitability recommendations
        high_margin_products = [p for p in products if p.profit_margin and p.profit_margin > 40]
        if high_margin_products:
            recommendations.append({
                'type': 'success',
                'category': 'Profit',
                'title': 'Focus on High-Margin Products',
                'message': f'You have {len(high_margin_products)} products with >40% margin',
                'action': 'Promote these products more aggressively',
                'priority': 'Medium'
            })
        
        return recommendations

class SalesPredictor:
    def predict_next_week_sales(self, historical_data):
        return []

class DemandForecaster:
    def forecast_demand(self, product_id, historical_sales):
        return random.randint(10, 100)

class CustomerAnalyzer:
    def analyze_customer_segments(self, customers):
        return {}

class PriceOptimizer:
    def suggest_optimal_price(self, product, competition_data):
        return product.price * 1.1

# Initialize AI Service
ai_service = AdvancedAIService()

# OTP Storage
otp_storage = {}

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def generate_otp():
    return str(random.randint(100000, 999999))

def validate_mobile(mobile):
    return len(mobile) == 10 and mobile.isdigit()

# Routes
@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('mobile_login'))

@app.route('/mobile-login', methods=['GET', 'POST'])
def mobile_login():
    if request.method == 'POST':
        mobile = request.form.get('mobile', '').strip()
        
        if not validate_mobile(mobile):
            flash('Please enter valid 10-digit mobile number', 'danger')
            return render_template('mobile_login.html')
        
        user = User.query.filter_by(mobile=mobile).first()
        if user:
            # Send OTP (demo)
            otp = generate_otp()
            otp_storage[mobile] = otp
            print(f"DEMO OTP for {mobile}: {otp}")
            
            session['verify_mobile'] = mobile
            flash('OTP sent to your mobile', 'success')
            return redirect(url_for('verify_otp'))
        else:
            # New user
            session['new_user_mobile'] = mobile
            return redirect(url_for('complete_registration'))
    
    return render_template('mobile_login.html')

@app.route('/complete-registration', methods=['GET', 'POST'])
def complete_registration():
    mobile = session.get('new_user_mobile')
    if not mobile:
        return redirect(url_for('mobile_login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        business_name = request.form.get('business_name')
        shop_category = request.form.get('shop_category', 'general')
        
        user = User(
            mobile=mobile,
            name=name,
            business_name=business_name,
            shop_category=shop_category
        )
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        flash('Registration successful!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('complete_registration.html', mobile=mobile)

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    mobile = session.get('verify_mobile')
    if not mobile:
        return redirect(url_for('mobile_login'))
    
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        
        if mobile in otp_storage and otp_storage[mobile] == entered_otp:
            user = User.query.filter_by(mobile=mobile).first()
            if user:
                login_user(user)
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
        
        flash('Invalid OTP', 'danger')
    
    return render_template('verify_otp.html', mobile=mobile)

@app.route('/dashboard')
@login_required
def dashboard():
    # Business statistics
    total_products = Product.query.filter_by(user_id=current_user.id).count()
    total_sales = Sale.query.filter_by(user_id=current_user.id).count()
    total_customers = Customer.query.filter_by(user_id=current_user.id).count()
    
    # Recent sales
    recent_sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.sale_date.desc()).limit(5).all()
    
    # Low stock products
    low_stock = Product.query.filter(
        Product.user_id == current_user.id,
        Product.quantity <= Product.min_stock
    ).limit(5).all()
    
    # AI Insights
    ai_insights = ai_service.generate_business_insights(current_user.id)
    
    return render_template('dashboard.html',
                         total_products=total_products,
                         total_sales=total_sales,
                         total_customers=total_customers,
                         recent_sales=recent_sales,
                         low_stock=low_stock,
                         ai_insights=ai_insights)

@app.route('/products')
@login_required
def products():
    products = Product.query.filter_by(user_id=current_user.id).all()
    return render_template('products.html', products=products)

@app.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        price = float(request.form.get('price', 0))
        cost_price = float(request.form.get('cost_price', 0)) or None
        quantity = int(request.form.get('quantity', 0))
        category = request.form.get('category', '')
        min_stock = int(request.form.get('min_stock', 10))
        
        product = Product(
            user_id=current_user.id,
            name=name,
            price=price,
            cost_price=cost_price,
            quantity=quantity,
            category=category,
            min_stock=min_stock
        )
        
        # Calculate profit margin
        if cost_price and price:
            product.profit_margin = ((price - cost_price) / price) * 100
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    
    return render_template('add_product.html')

@app.route('/sales/new', methods=['GET', 'POST'])
@login_required
def new_sale():
    if request.method == 'POST':
        customer_mobile = request.form.get('customer_mobile', '').strip()
        payment_method = request.form.get('payment_method', 'cash')
        
        # Find or create customer
        customer = None
        if customer_mobile:
            customer = Customer.query.filter_by(mobile=customer_mobile, user_id=current_user.id).first()
            if not customer:
                customer = Customer(
                    user_id=current_user.id,
                    name='Walk-in Customer',
                    mobile=customer_mobile
                )
                db.session.add(customer)
                db.session.flush()
        
        # Create sale
        sale = Sale(
            user_id=current_user.id,
            customer_id=customer.id if customer else None,
            total_amount=0,
            payment_method=payment_method
        )
        db.session.add(sale)
        db.session.flush()
        
        # Process sale items
        total_amount = 0
        items_count = 0
        
        product_ids = request.form.getlist('product_id[]')
        quantities = request.form.getlist('quantity[]')
        
        for product_id, quantity_str in zip(product_ids, quantities):
            if not product_id or not quantity_str:
                continue
                
            quantity = int(quantity_str)
            product = Product.query.get(product_id)
            
            if product and product.user_id == current_user.id and product.quantity >= quantity:
                line_total = product.price * quantity
                
                sale_item = SaleItem(
                    sale_id=sale.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=quantity,
                    unit_price=product.price,
                    total_price=line_total
                )
                
                # Update product quantity
                product.quantity -= quantity
                items_count += quantity
                total_amount += line_total
                
                db.session.add(sale_item)
        
        sale.total_amount = total_amount
        sale.items_count = items_count
        
        # Update customer data
        if customer:
            customer.visit_count += 1
            customer.total_purchases += total_amount
            customer.last_purchase = datetime.now(timezone.utc)
        
        db.session.commit()
        flash(f'Sale completed! Total: ₹{total_amount:.2f}', 'success')
        return redirect(url_for('sales'))
    
    products = Product.query.filter_by(user_id=current_user.id).all()
    return render_template('new_sale.html', products=products)

@app.route('/sales')
@login_required
def sales():
    sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.sale_date.desc()).all()
    return render_template('sales.html', sales=sales)

@app.route('/customers')
@login_required
def customers():
    customers = Customer.query.filter_by(user_id=current_user.id).all()
    
    # Calculate loyalty scores
    for customer in customers:
        if customer.visit_count > 10:
            customer.loyalty_score = 90
        elif customer.visit_count > 5:
            customer.loyalty_score = 70
        elif customer.visit_count > 2:
            customer.loyalty_score = 50
        else:
            customer.loyalty_score = 30
    
    db.session.commit()
    
    return render_template('customers.html', customers=customers)

@app.route('/ai-insights')
@login_required
def ai_insights():
    insights = ai_service.generate_business_insights(current_user.id)
    return render_template('ai_insights.html', insights=insights)

@app.route('/api/ai/chat', methods=['POST'])
@login_required
def ai_chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        # Simple AI response based on keywords
        message_lower = message.lower()
        
        if 'stock' in message_lower or 'inventory' in message_lower:
            low_stock = Product.query.filter(
                Product.user_id == current_user.id,
                Product.quantity <= Product.min_stock
            ).count()
            response = f"📦 You have {low_stock} low stock items. Consider reordering soon."
        
        elif 'sale' in message_lower or 'business' in message_lower:
            today_sales = Sale.query.filter(
                Sale.user_id == current_user.id,
                Sale.sale_date >= datetime.now(timezone.utc).date()
            ).count()
            response = f"💰 Today you made {today_sales} sales. Keep up the good work!"
        
        elif 'customer' in message_lower:
            total_customers = Customer.query.filter_by(user_id=current_user.id).count()
            response = f"👥 You have {total_customers} customers. Focus on retention for growth."
        
        elif 'profit' in message_lower:
            response = "📊 Check the AI Insights page for detailed profit analysis and recommendations."
        
        else:
            response = "🤖 I can help with stock management, sales analysis, and business insights. Ask me specific questions!"
        
        return jsonify({'success': True, 'response': response})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'info')
    return redirect(url_for('mobile_login'))

def init_db():
    with app.app_context():
        db.create_all()
        
        # Create demo user
        if not User.query.filter_by(mobile='9999999999').first():
            demo_user = User(
                mobile='9999999999',
                name='Demo User',
                business_name='Demo Store',
                shop_category='kirana'
            )
            db.session.add(demo_user)
            db.session.commit()
            print("Demo user created: 9999999999")

if __name__ == '__main__':
    init_db()
    print("🚀 AI ShopManager Started Successfully!")
    print("📱 Access: http://localhost:5000")
    print("🔑 Demo Login: Mobile - 9999999999")
    app.run(debug=True, host='0.0.0.0', port=5000)