# Stock Data API 📈

A FastAPI-based REST API that provides historical stock market data using Yahoo Finance. This API allows you to fetch stock prices with flexible time periods, date ranges, and intervals.

## 🚀 Features

- **Real-time Stock Data**: Fetch historical stock prices from Yahoo Finance
- **Flexible Time Periods**: Support for periods from 1 minute to 1 year
- **Custom Date Ranges**: Get data between specific dates
- **Multiple Intervals**: From 1-minute to monthly data intervals
- **CORS Enabled**: Ready for frontend integration
- **Data Count**: Returns the number of data points fetched
- **Error Handling**: Comprehensive error messages and validation

## 🛠️ Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **yfinance**: Python library for accessing Yahoo Finance data
- **Pandas**: Data manipulation and analysis
- **Pydantic**: Data validation using Python type annotations
- **Uvicorn**: ASGI server for running the API

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd tade
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .
   ```

3. **Activate virtual environment**
   ```bash
   # Windows
   Scripts\activate
   
   # macOS/Linux
   source bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install fastapi uvicorn yfinance pandas
   ```

## 🚀 Running the API

```bash
uvicorn src.main:app --reload
```

The API will be available at: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

## 📊 API Endpoints

### Get Stock Data
```
GET /api/v1/stock/{ticker}
```

## 📋 Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `ticker` | string | Stock symbol (required) | `AAPL`, `MSFT`, `GOOGL` |
| `period` | string | Time period | `1d`, `5d`, `1mo`, `1y` |
| `interval` | string | Data interval | `1m`, `15m`, `1h`, `1d` |
| `start_date` | string | Start date (YYYY-MM-DD) | `2024-01-01` |
| `end_date` | string | End date (YYYY-MM-DD) | `2024-12-31` |
| `single_date` | string | Single specific date | `2024-10-18` |

### Available Periods
- **Minutes**: `1m`, `2m`, `5m`, `15m`, `30m`, `60m`, `90m`
- **Hours**: `1h`
- **Days**: `1d`, `5d`
- **Weeks**: `1wk`
- **Months**: `1mo`, `3mo`, `6mo`
- **Years**: `1y`

### Available Intervals
- **Intraday**: `1m`, `2m`, `5m`, `15m`, `30m`, `60m`, `90m`, `1h`
- **Daily+**: `1d`, `5d`, `1wk`, `1mo`, `3mo`

## 🔍 Usage Examples

### 1. Basic Stock Data (1 year, daily)
```bash
GET http://127.0.0.1:8000/api/v1/stock/AAPL
```

### 2. Intraday Data (15-minute intervals)
```bash
GET http://127.0.0.1:8000/api/v1/stock/AAPL?interval=15m&period=1d
```

### 3. Specific Date Range
```bash
GET http://127.0.0.1:8000/api/v1/stock/AAPL?start_date=2024-01-01&end_date=2024-12-31&interval=1d
```

### 4. Single Date (Easy way)
```bash
GET http://127.0.0.1:8000/api/v1/stock/AAPL?single_date=2024-10-18&interval=15m
```

### 5. High-frequency Data
```bash
GET http://127.0.0.1:8000/api/v1/stock/TSLA?interval=1m&period=1d
```

## 📤 Response Format

```json
{
  "ticker": "AAPL",
  "count": 26,
  "historical_data": [
    {
      "date": "2024-10-18 09:30:00",
      "price": 150.25
    },
    {
      "date": "2024-10-18 09:45:00",
      "price": 150.50
    }
  ]
}
```

## 🔧 About yfinance

**yfinance** is a popular Python library that provides a reliable way to download market data from Yahoo Finance. Here's what makes it powerful:

### Key Features:
- **Free Access**: No API keys required
- **Comprehensive Data**: Historical prices, dividends, splits, and more
- **Multiple Markets**: Supports stocks, ETFs, indices, currencies
- **Real-time Data**: Access to current and historical market data
- **Easy Integration**: Simple Python interface

### Data Sources:
- **Yahoo Finance**: Primary data source
- **Global Markets**: US, European, Asian markets
- **Asset Classes**: Stocks, ETFs, mutual funds, indices, currencies

### Limitations:
- **Rate Limits**: Yahoo Finance may throttle excessive requests
- **Data Accuracy**: Depends on Yahoo Finance data quality
- **Availability**: Some historical intraday data is limited
- **No Guarantees**: Free service with no SLA

## ⚠️ Important Notes

### Date Limitations:
- **Trading Days Only**: Data available only for market trading days (Monday-Friday)
- **Market Hours**: Intraday data reflects market hours (9:30 AM - 4:00 PM EST)
- **Historical Limits**: Intraday data availability is limited to recent months
- **No Future Dates**: Cannot fetch data for future dates

### Data Frequency:
- **1-minute data**: Limited to last 30 days
- **15-minute data**: Available for several months
- **Daily data**: Available for many years
- **Real-time**: 15-20 minute delay for free data

## 🔄 CORS Configuration

The API is configured to accept requests from:
- `http://localhost:3000` (React development server)

To add more origins, modify the `origins` list in `main.py`:

```python
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://yourdomain.com"
]
```

## 🚨 Error Handling

The API provides detailed error messages:

- **400**: Bad request (invalid parameters)
- **404**: No data found (invalid ticker or dates)
- **422**: Validation error (invalid format)
- **500**: Server error (yfinance issues)

## 📝 Example Use Cases

1. **Trading Dashboard**: Real-time price monitoring
2. **Technical Analysis**: Historical data for chart patterns
3. **Portfolio Tracking**: Multi-stock data aggregation
4. **Research Tools**: Historical performance analysis
5. **Mobile Apps**: Stock price data for mobile applications

## 🔮 Future Enhancements

- [ ] Add more data fields (Open, High, Low, Volume)
- [ ] Support for multiple tickers in single request
- [ ] Data caching for improved performance
- [ ] Rate limiting and API key authentication
- [ ] Support for crypto and forex data
- [ ] Real-time WebSocket streaming

## 📄 License

This project is open source. Feel free to use and modify as needed.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

---

<div align="center">

*Built with ❤️ using FastAPI and yfinance*

**Created by [@gowthambhargav](https://github.com/gowthambhargav)**

</div>