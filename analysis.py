import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import xgboost as xgb
import json
from datetime import datetime, timedelta

class RetailAnalytics:
    def __init__(self, products_path='products.csv', 
                 transactions_path='transactions.csv',
                 inventory_path='inventory.csv',
                 stock_data_path='stock_data.json'):
        # Load datasets
        self.products_df = pd.read_csv(products_path)
        self.transactions_df = pd.read_csv(transactions_path)
        self.inventory_df = pd.read_csv(inventory_path)
        self.stock_data_path = stock_data_path
        
        # Load or initialize stock data
        try:
            with open(stock_data_path, 'r') as f:
                self.stock_data = json.load(f)
        except FileNotFoundError:
            self.stock_data = {
                "stock_levels": {},
                "reorder_thresholds": {},
                "last_updated": None
            }
        
        # Convert date columns to datetime
        self.transactions_df['date'] = pd.to_datetime(self.transactions_df['date'])
        self.transactions_df['timestamp'] = pd.to_datetime(self.transactions_df['timestamp'])
        self.inventory_df['date'] = pd.to_datetime(self.inventory_df['date'])
        
        # Prepare aggregated datasets
        self._prepare_data()
        
        # Initialize models
        self.sales_forecast_model = None
        self.inventory_model = None
        self.wastage_model = None
    
    def _prepare_data(self):
        """Prepare aggregated datasets for analysis"""
        # Daily sales by product
        self.daily_sales = self.transactions_df.groupby(['product_id', 'date']).agg(
            daily_units=('quantity', 'sum'),
            daily_revenue=('total_amount', 'sum')
        ).reset_index()
        
        # Daily sales by category
        self.category_sales = self.transactions_df.merge(
            self.products_df[['product_id', 'category']], 
            on='product_id'
        ).groupby(['category', 'date']).agg(
            daily_units=('quantity', 'sum'),
            daily_revenue=('total_amount', 'sum')
        ).reset_index()
        
        # Add weekday and month info
        self.daily_sales['weekday'] = self.daily_sales['date'].dt.dayofweek
        self.daily_sales['month'] = self.daily_sales['date'].dt.month
        self.daily_sales['day'] = self.daily_sales['date'].dt.day
        
        self.category_sales['weekday'] = self.category_sales['date'].dt.dayofweek
        self.category_sales['month'] = self.category_sales['date'].dt.month
        self.category_sales['day'] = self.category_sales['date'].dt.day
        
        # Product profitability
        self.product_profitability = self.transactions_df.groupby('product_id').agg(
            total_units=('quantity', 'sum'),
            total_revenue=('total_amount', 'sum')
        ).reset_index()
        
        self.product_profitability = self.product_profitability.merge(
            self.products_df[['product_id', 'category', 'selling_price', 'cost_price']],
            on='product_id'
        )
        
        self.product_profitability['gross_profit'] = (
            self.product_profitability['total_revenue'] - 
            (self.product_profitability['total_units'] * self.product_profitability['cost_price'])
        )
        
        self.product_profitability['profit_margin'] = (
            self.product_profitability['gross_profit'] / self.product_profitability['total_revenue']
        ) * 100
        
        # Inventory efficiency
        self.inventory_efficiency = self.inventory_df.groupby('product_id').agg(
            avg_stock=('starting_stock', 'mean'),
            total_sales=('sales_quantity', 'sum'),
            total_wastage=('wastage', 'sum')
        ).reset_index()
        
        self.inventory_efficiency['wastage_rate'] = (
            self.inventory_efficiency['total_wastage'] / 
            (self.inventory_efficiency['total_sales'] + self.inventory_efficiency['total_wastage'])
        ) * 100
        
        self.inventory_efficiency['turnover_ratio'] = (
            self.inventory_efficiency['total_sales'] / self.inventory_efficiency['avg_stock']
        )
        
        # Merge with product info
        self.inventory_efficiency = self.inventory_efficiency.merge(
            self.products_df[['product_id', 'category']], on='product_id'
        )
    
    def analyze_sales_trends(self):
        """Analyze sales trends by category and time"""
        # Weekly sales trends
        weekly_sales = self.transactions_df.copy()
        weekly_sales['week'] = weekly_sales['date'].dt.isocalendar().week
        weekly_sales = weekly_sales.groupby('week').agg(
            weekly_revenue=('total_amount', 'sum'),
            weekly_units=('quantity', 'sum')
        ).reset_index()
        
        # Category performance
        category_performance = self.transactions_df.merge(
            self.products_df[['product_id', 'category']], 
            on='product_id'
        ).groupby('category').agg(
            total_revenue=('total_amount', 'sum'),
            total_units=('quantity', 'sum')
        ).reset_index()
        
        category_performance = category_performance.sort_values(
            'total_revenue', ascending=False
        )
        
        # Hourly sales patterns
        hourly_sales = self.transactions_df.copy()
        hourly_sales['hour'] = hourly_sales['timestamp'].dt.hour
        hourly_sales = hourly_sales.groupby('hour').agg(
            hourly_revenue=('total_amount', 'sum'),
            transaction_count=('transaction_id', 'nunique')
        ).reset_index()
        
        return {
            'weekly_sales': weekly_sales,
            'category_performance': category_performance,
            'hourly_sales': hourly_sales
        }
    
    def identify_top_products(self, n=10):
        """Identify top-performing products by revenue, profit, and turnover"""
        # Top products by revenue
        top_by_revenue = self.product_profitability.sort_values(
            'total_revenue', ascending=False
        ).head(n)
        
        # Top products by profit margin
        top_by_margin = self.product_profitability.sort_values(
            'profit_margin', ascending=False
        ).head(n)
        
        # Top products by turnover
        top_by_turnover = self.inventory_efficiency.sort_values(
            'turnover_ratio', ascending=False
        ).head(n)
        
        return {
            'top_by_revenue': top_by_revenue,
            'top_by_margin': top_by_margin,
            'top_by_turnover': top_by_turnover
        }
    
    def identify_wastage_issues(self):
        """Identify products with high wastage rates"""
        wastage_issues = self.inventory_efficiency.sort_values(
            'wastage_rate', ascending=False
        ).head(10)
        
        category_wastage = self.inventory_efficiency.groupby('category').agg(
            avg_wastage_rate=('wastage_rate', 'mean'),
            total_wastage=('total_wastage', 'sum')
        ).reset_index().sort_values('avg_wastage_rate', ascending=False)
        
        return {
            'product_wastage': wastage_issues,
            'category_wastage': category_wastage
        }
    
    def update_stock_level(self, product_id, new_stock_level, reorder_threshold=None):
        """Update stock level for a product"""
        self.stock_data["stock_levels"][str(product_id)] = new_stock_level
        if reorder_threshold is not None:
            self.stock_data["reorder_thresholds"][str(product_id)] = reorder_threshold
        self.stock_data["last_updated"] = datetime.now().isoformat()
        
        with open(self.stock_data_path, 'w') as f:
            json.dump(self.stock_data, f, indent=4)

    def get_stock_level(self, product_id):
        """Get current stock level for a product"""
        return self.stock_data["stock_levels"].get(str(product_id))

    def get_product_insights(self, product_id):
        """Get detailed insights for a specific product"""
        # Basic product info
        product_info = self.products_df[self.products_df['product_id'] == product_id].iloc[0]
        
        # Sales trends
        product_sales = self.daily_sales[self.daily_sales['product_id'] == product_id]
        
        # Calculate moving averages
        product_sales['7_day_ma'] = product_sales['daily_units'].rolling(7).mean()
        product_sales['30_day_ma'] = product_sales['daily_units'].rolling(30).mean()
        
        # Profitability metrics
        profitability = self.product_profitability[
            self.product_profitability['product_id'] == product_id
        ].iloc[0]
        
        # Inventory metrics
        inventory = self.inventory_efficiency[
            self.inventory_efficiency['product_id'] == product_id
        ].iloc[0]
        
        # Peak sales days
        peak_sales = product_sales.nlargest(5, 'daily_units')
        
        # Calculate seasonality
        monthly_sales = product_sales.groupby(product_sales['date'].dt.month)['daily_units'].mean()
        
        return {
            'product_info': product_info,
            'sales_trends': product_sales,
            'profitability': profitability,
            'inventory_metrics': inventory,
            'peak_sales': peak_sales,
            'monthly_sales': monthly_sales
        }
    
    def train_sales_forecast_model(self):
        """Train a model to forecast daily sales by product using XGBoost"""
        # Prepare features for sales forecasting
        data = self.daily_sales.copy()
        
        # Add more features for better prediction
        data = data.sort_values(['product_id', 'date'])
        data['prev_day_units'] = data.groupby('product_id')['daily_units'].shift(1)
        data['prev_week_units'] = data.groupby('product_id')['daily_units'].shift(7)
        data['prev_month_units'] = data.groupby('product_id')['daily_units'].shift(30)
        data['rolling_mean_7d'] = data.groupby('product_id')['daily_units'].transform(
            lambda x: x.rolling(7, min_periods=1).mean()
        )
        data['rolling_std_7d'] = data.groupby('product_id')['daily_units'].transform(
            lambda x: x.rolling(7, min_periods=1).std()
        )
        
        # Add categorical features
        data['is_weekend'] = data['weekday'].isin([5, 6]).astype(int)
        data['is_month_start'] = (data['day'] <= 5).astype(int)
        data['is_month_end'] = (data['day'] >= 25).astype(int)
        
        # Drop rows with NaN values
        data = data.dropna()
        
        # Features and target
        X = data[[
            'product_id', 'weekday', 'month', 'day', 'prev_day_units',
            'prev_week_units', 'prev_month_units', 'rolling_mean_7d',
            'rolling_std_7d', 'is_weekend', 'is_month_start', 'is_month_end'
        ]]
        y = data['daily_units']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Create preprocessing pipeline
        categorical_features = ['product_id']
        numeric_features = [col for col in X.columns if col != 'product_id']
        
        categorical_transformer = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        numeric_transformer = StandardScaler()
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('cat', categorical_transformer, categorical_features),
                ('num', numeric_transformer, numeric_features)
            ]
        )
        
        # Create and train the XGBoost model
        model = Pipeline([
            ('preprocessor', preprocessor),
            ('regressor', xgb.XGBRegressor(
                n_estimators=200,
                learning_rate=0.1,
                max_depth=7,
                min_child_weight=3,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42
            ))
        ])
        
        model.fit(X_train, y_train)
        
        # Evaluate the model
        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Sales Forecast Model - MSE: {mse:.2f}, R²: {r2:.2f}")
        
        self.sales_forecast_model = {
            'model': model,
            'metrics': {'mse': mse, 'r2': r2},
            'feature_importance': None  # Will be computed when needed
        }
        
        return self.sales_forecast_model
    
    def train_inventory_model(self):
        """Train a model to recommend optimal inventory levels"""
        # Prepare features for inventory modeling
        inventory_data = self.inventory_df.merge(
            self.products_df[['product_id', 'category', 'reorder_point', 'shelf_life_days']],
            on='product_id'
        )
        
        # Engineer features
        inventory_data = inventory_data.sort_values(['product_id', 'date'])
        inventory_data['next_day_sales'] = inventory_data.groupby('product_id')['sales_quantity'].shift(-1)
        inventory_data['next_day_wastage'] = inventory_data.groupby('product_id')['wastage'].shift(-1)
        
        # Drop rows with NaN values
        inventory_data = inventory_data.dropna()
        
        # Features and target for optimal stock prediction
        X = inventory_data[['product_id', 'category', 'shelf_life_days', 
                          'starting_stock', 'sales_quantity', 'wastage']]
        y = inventory_data['next_day_sales'] + inventory_data['next_day_wastage']  # Optimal is next day's demand + buffer
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Create preprocessing pipeline
        categorical_features = ['product_id', 'category']
        numeric_features = ['shelf_life_days', 'starting_stock', 'sales_quantity', 'wastage']
        
        categorical_transformer = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        numeric_transformer = StandardScaler()
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('cat', categorical_transformer, categorical_features),
                ('num', numeric_transformer, numeric_features)
            ]
        )
        
        # Create and train the model
        model = Pipeline([
            ('preprocessor', preprocessor),
            ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
        ])
        
        model.fit(X_train, y_train)
        
        # Evaluate the model
        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Inventory Optimization Model - MSE: {mse:.2f}, R²: {r2:.2f}")
        
        self.inventory_model = {
            'model': model,
            'metrics': {'mse': mse, 'r2': r2}
        }
        
        return self.inventory_model
    
    def train_wastage_prediction_model(self):
        """Train a model to predict product wastage"""
        # Prepare features for wastage prediction
        wastage_data = self.inventory_df.merge(
            self.products_df[['product_id', 'category', 'shelf_life_days']],
            on='product_id'
        )
        
        # Features and target
        X = wastage_data[['product_id', 'category', 'shelf_life_days', 'starting_stock', 'sales_quantity']]
        y = wastage_data['wastage']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Create preprocessing pipeline
        categorical_features = ['product_id', 'category']
        numeric_features = ['shelf_life_days', 'starting_stock', 'sales_quantity']
        
        categorical_transformer = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        numeric_transformer = StandardScaler()
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('cat', categorical_transformer, categorical_features),
                ('num', numeric_transformer, numeric_features)
            ]
        )
        
        # Create and train the model
        model = Pipeline([
            ('preprocessor', preprocessor),
            ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
        ])
        
        model.fit(X_train, y_train)
        
        # Evaluate the model
        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Wastage Prediction Model - MSE: {mse:.2f}, R²: {r2:.2f}")
        
        self.wastage_model = {
            'model': model,
            'metrics': {'mse': mse, 'r2': r2}
        }
        
        return self.wastage_model
    
    def forecast_sales(self, days_ahead=7):
        """Forecast sales for the next several days"""
        if not self.sales_forecast_model:
            self.train_sales_forecast_model()
            
        # Get the latest date in the data
        latest_date = self.daily_sales['date'].max()
        
        # Prepare forecast dataframe
        forecast_dates = [latest_date + pd.Timedelta(days=i+1) for i in range(days_ahead)]
        
        # For each product, forecast sales
        forecasts = []
        
        for product_id in self.products_df['product_id'].unique():
            # Get product-specific recent data
            product_data = self.daily_sales[self.daily_sales['product_id'] == product_id].sort_values('date')
            
            if len(product_data) < 30:  # Need at least 30 days of data for features
                continue
                
            # Get last known values for features
            last_day_units = product_data.iloc[-1]['daily_units']
            last_week_units = product_data.iloc[-7]['daily_units'] if len(product_data) >= 7 else 0
            last_month_units = product_data.iloc[-30]['daily_units'] if len(product_data) >= 30 else 0
            
            # Calculate rolling statistics
            rolling_mean = product_data['daily_units'].rolling(7, min_periods=1).mean().iloc[-1]
            rolling_std = product_data['daily_units'].rolling(7, min_periods=1).std().iloc[-1]
            
            for forecast_date in forecast_dates:
                # Create features for this forecast day
                features = pd.DataFrame({
                    'product_id': [product_id],
                    'weekday': [forecast_date.dayofweek],
                    'month': [forecast_date.month],
                    'day': [forecast_date.day],
                    'prev_day_units': [last_day_units],
                    'prev_week_units': [last_week_units],
                    'prev_month_units': [last_month_units],
                    'rolling_mean_7d': [rolling_mean],
                    'rolling_std_7d': [rolling_std],
                    'is_weekend': [1 if forecast_date.dayofweek >= 5 else 0],
                    'is_month_start': [1 if forecast_date.day <= 5 else 0],
                    'is_month_end': [1 if forecast_date.day >= 25 else 0]
                })
                
                # Make prediction
                predicted_units = self.sales_forecast_model['model'].predict(features)[0]
                
                # Update for next iteration
                last_month_units = last_week_units
                last_week_units = last_day_units
                last_day_units = predicted_units
                
                # Update rolling statistics (simple approximation)
                rolling_mean = (rolling_mean * 6 + predicted_units) / 7
                
                forecasts.append({
                    'product_id': product_id,
                    'date': forecast_date,
                    'forecasted_units': max(0, round(predicted_units))  # Ensure non-negative
                })
        
        # Convert to dataframe
        forecast_df = pd.DataFrame(forecasts)
        
        # Add product information
        if not forecast_df.empty:
            forecast_df = forecast_df.merge(
                self.products_df[['product_id', 'category', 'selling_price']],
                on='product_id'
            )
            
            # Calculate forecasted revenue
            forecast_df['forecasted_revenue'] = forecast_df['forecasted_units'] * forecast_df['selling_price']
        
        return forecast_df
    
    def recommend_inventory_levels(self):
        """Recommend optimal inventory levels for each product"""
        if not self.inventory_model:
            self.train_inventory_model()
            
        # Get the latest inventory data for each product
        latest_inventory = self.inventory_df.sort_values('date').groupby('product_id').last().reset_index()
        
        # Merge with product data
        latest_inventory = latest_inventory.merge(
            self.products_df[['product_id', 'category', 'shelf_life_days']],
            on='product_id'
        )
        
        # Features for prediction
        X = latest_inventory[['product_id', 'category', 'shelf_life_days', 
                             'starting_stock', 'sales_quantity', 'wastage']]
        
        # Predict optimal inventory levels
        recommended_levels = self.inventory_model['model'].predict(X)
        
        # Create recommendations dataframe
        recommendations = latest_inventory[['product_id', 'ending_stock']].copy()
        recommendations['recommended_level'] = np.round(recommended_levels).astype(int)
        recommendations['to_order'] = np.maximum(0, recommendations['recommended_level'] - recommendations['ending_stock'])
        
        # Add product information
        recommendations = recommendations.merge(
            self.products_df[['product_id', 'category', 'selling_price', 'cost_price']],
            on='product_id'
        )
        
        # Calculate order cost
        recommendations['order_cost'] = recommendations['to_order'] * recommendations['cost_price']
        
        return recommendations
    
    def identify_improvement_opportunities(self):
        """Identify opportunities for improvement in inventory and sales"""
        # Products with high wastage
        high_wastage = self.inventory_efficiency.sort_values('wastage_rate', ascending=False).head(5)
        
        # Products with low turnover
        low_turnover = self.inventory_efficiency.sort_values('turnover_ratio').head(5)
        
        # Products with low profit margin but high sales
        low_margin_high_sales = self.product_profitability[
            self.product_profitability['total_units'] > self.product_profitability['total_units'].median()
        ].sort_values('profit_margin').head(5)
        
        # Products with high profit margin but low sales
        high_margin_low_sales = self.product_profitability[
            self.product_profitability['total_units'] < self.product_profitability['total_units'].median()
        ].sort_values('profit_margin', ascending=False).head(5)
        
        # Seasonal trends
        monthly_sales = self.daily_sales.groupby(['month']).agg(
            monthly_units=('daily_units', 'sum'),
            monthly_revenue=('daily_revenue', 'sum')
        ).reset_index()
        
        peak_months = monthly_sales.sort_values('monthly_revenue', ascending=False).head(3)
        slow_months = monthly_sales.sort_values('monthly_revenue').head(3)
        
        return {
            'high_wastage_products': high_wastage,
            'low_turnover_products': low_turnover,
            'low_margin_high_sales': low_margin_high_sales,
            'high_margin_low_sales': high_margin_low_sales,
            'peak_months': peak_months,
            'slow_months': slow_months
        }