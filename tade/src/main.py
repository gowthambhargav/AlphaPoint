from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import pandas as pd
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

app = FastAPI()

# 1. CORS Middleware: IMPORTANT for connecting React (frontend) to FastAPI (backend)
# Read allowed origins from the environment so the URL isn't hardcoded.
# Set ALLOWED_ORIGINS to a comma-separated list of origins, or to '*' to allow all.
import os

_allowed_origins_env = os.getenv('ALLOWED_ORIGINS')
if _allowed_origins_env:
    if _allowed_origins_env.strip() == '*':
        origins = ['*']
    else:
        # Split on commas and strip whitespace
        origins = [o.strip() for o in _allowed_origins_env.split(',') if o.strip()]
else:
    # Default to allowing all origins as requested. WARNING: this is insecure for
    # production environments. Prefer setting ALLOWED_ORIGINS explicitly.
    origins = ['*']

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Pydantic Response Model
class ChartDataPoint(BaseModel):
    # Data is often returned as 'Close' price for a given 'Date'
    date: str
    price: float

class ChartData(BaseModel):
    ticker: str
    count: int
    historical_data: List[ChartDataPoint]

# 3. API Endpoint to Fetch Data
@app.get("/api/v1/stock/{ticker}", response_model=ChartData)
async def get_stock_data(
    ticker: str, 
    period: Optional[str] = Query(
        default=None,
        regex=r"^(1m|2m|5m|15m|30m|60m|90m|1h|1d|5d|1wk|1mo|3mo|6mo|1y)$",
        description="Time period for historical data (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo, 6mo, 1y)"
    ),
    start_date: Optional[str] = Query(
        default=None,
        regex=r"^\d{4}-\d{2}-\d{2}$",
        description="Start date in YYYY-MM-DD format"
    ),
    end_date: Optional[str] = Query(
        default=None,
        regex=r"^\d{4}-\d{2}-\d{2}$",
        description="End date in YYYY-MM-DD format"
    ),
    single_date: Optional[str] = Query(
        default=None,
        regex=r"^\d{4}-\d{2}-\d{2}$",
        description="Get data for a single specific date (YYYY-MM-DD format). Alternative to start_date/end_date."
    ),
    interval: Optional[str] = Query(
        default="1d",
        regex=r"^(1m|2m|5m|15m|30m|60m|90m|1h|1d|5d|1wk|1mo|3mo)$",
        description="Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)"
    )
):
    """Fetches historical stock data from Yahoo Finance."""
    try:
        # Validate date parameters
        if single_date and (start_date or end_date):
            raise HTTPException(status_code=400, detail="Cannot use single_date with start_date/end_date parameters")
        
        if (start_date and not end_date) or (end_date and not start_date):
            raise HTTPException(status_code=400, detail="Both start_date and end_date must be provided together")
        
        if (start_date and end_date and period) or (single_date and period):
            raise HTTPException(status_code=400, detail="Cannot use period with date parameters")
        
        # Handle single_date parameter
        if single_date:
            start_date = single_date
            # Add one day to end_date to include the full day
            single_date_obj = datetime.strptime(single_date, '%Y-%m-%d')
            end_date = (single_date_obj + timedelta(days=1)).strftime('%Y-%m-%d')
        
        # Handle default period based on interval for intraday data
        if not period and not start_date:
            # For intraday intervals, use shorter default periods
            intraday_intervals = ['1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h']
            if interval in intraday_intervals:
                period = "7d"  # 7 days for intraday data
            else:
                period = "1y"  # 1 year for daily+ intervals
        
        # Validate interval-period compatibility
        intraday_intervals = ['1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h']
        if interval in intraday_intervals and period:
            # For intraday data, limit to shorter periods
            long_periods = ['6mo', '1y']
            if period in long_periods:
                period = "60d"  # Limit to 60 days for intraday intervals
        
        # Fetch data using yfinance
        stock = yf.Ticker(ticker)
        
        if start_date and end_date:
            # Use date range with interval
            data: pd.DataFrame = stock.history(start=start_date, end=end_date, interval=interval)
        else:
            # Use period with interval
            data: pd.DataFrame = stock.history(period=period, interval=interval)

        if data.empty:
            if start_date and end_date:
                raise HTTPException(status_code=404, detail=f"No data found for {ticker} between {start_date} and {end_date} with interval {interval}. Make sure the dates are valid trading days and not in the future.")
            else:
                raise HTTPException(status_code=404, detail=f"No data found for {ticker} with period {period} and interval {interval}")

        # Prepare data for the frontend (JSON format)
        data = data.reset_index()
        
        # Handle different column names (Date vs Datetime)
        date_column = 'Date' if 'Date' in data.columns else 'Datetime'
        data = data[[date_column, 'Close']].rename(columns={date_column: 'Date'})
        
        # Format date based on interval (include time for intraday)
        intraday_intervals = ['1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h']
        if interval in intraday_intervals:
            data['Date'] = data['Date'].dt.strftime('%Y-%m-%d %H:%M:%S')
        else:
            data['Date'] = data['Date'].dt.strftime('%Y-%m-%d')

        # Convert to a list of dictionaries for Pydantic validation and JSON output
        historical_data = [
            ChartDataPoint(date=row['Date'], price=row['Close']).model_dump()
            for index, row in data.iterrows()
        ]

        return ChartData(
            ticker=ticker.upper(), 
            count=len(historical_data),
            historical_data=historical_data
        )

    except HTTPException:
        # Re-raise HTTP exceptions (validation errors)
        raise
    except Exception as e:
        # Catch yfinance errors (e.g., invalid ticker)
        error_msg = str(e)
        if "invalid ticker" in error_msg.lower():
            raise HTTPException(status_code=404, detail=f"Invalid ticker symbol: {ticker}")
        elif "no data found" in error_msg.lower():
            raise HTTPException(status_code=404, detail=f"No data available for {ticker}")
        else:
            raise HTTPException(status_code=500, detail=f"Error fetching data: {error_msg}")

# Run the API with: uvicorn main:app --reload