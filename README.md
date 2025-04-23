# Retail Insight

A comprehensive retail analytics dashboard built with Streamlit that provides insights into sales performance, inventory management, and business opportunities.

## Features

- 📊 **Sales Overview**: Track revenue, transactions, and performance metrics
- 📦 **Product Analysis**: Detailed insights into individual product performance
- 📈 **Inventory Analysis**: Monitor stock levels and wastage rates
- 🔮 **Sales Forecasting**: Predict future sales trends
- 🏷️ **Stock Management**: Manage inventory levels and reorder points
- 💡 **Improvement Opportunities**: Identify areas for business optimization

## Installation

1. Clone the repository:
```bash
git clone [repository-url]
cd retail-insight
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Streamlit application:
```bash
python -m streamlit run app.py
```

2. Open your web browser and navigate to:
```
http://localhost:8501
```

## Project Structure

- `app.py`: Main Streamlit application
- `analysis.py`: Core analytics functionality
- `data/`: Directory for data files
- `requirements.txt`: Project dependencies

## Data Requirements

The application expects the following data files:
- Sales transactions data
- Product information
- Inventory records

## Features in Detail

### Sales Overview
- Total revenue and transaction metrics
- Weekly and monthly sales trends
- Category performance analysis
- Hourly sales patterns

### Product Analysis
- Individual product performance metrics
- Profitability analysis
- Sales distribution by month
- Stock status monitoring

### Inventory Analysis
- Wastage rate tracking
- Category-wise inventory metrics
- Stock level monitoring
- Reorder point management

### Sales Forecasting
- 7-day sales predictions
- Category-wise forecasting
- Trend analysis

### Stock Management
- Real-time stock level updates
- Reorder point configuration
- Stock history tracking

### Improvement Opportunities
- Margin optimization suggestions
- Marketing recommendations
- Seasonal trend analysis
- Priority action items

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Streamlit for the web framework
- Plotly for interactive visualizations
- Pandas for data manipulation 