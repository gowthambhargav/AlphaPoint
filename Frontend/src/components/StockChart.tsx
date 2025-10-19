import { useState, useEffect } from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import type { ChartOptions } from 'chart.js';

// 1. Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

type HistoricalPoint = {
  date: string;
  price: number;
};

type ApiResponse = {
  ticker: string;
  count: number;
  historical_data: HistoricalPoint[];
};

type StockChartProps = {
  ticker: string;
};

type ChartDataState = {
  labels: string[];
  datasets: {
    label: string;
    data: number[];
    borderColor?: string;
    backgroundColor?: string;
    borderWidth?: number;
    tension?: number;
    pointRadius?: number;
    pointHoverRadius?: number;
    pointHoverBackgroundColor?: string;
    pointHoverBorderColor?: string;
    pointHoverBorderWidth?: number;
    fill?: boolean;
  }[];
} | null;

const StockChart = ({ ticker }: StockChartProps) => {
  const [chartData, setChartData] = useState<ChartDataState>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        // 2. Fetch data from the FastAPI endpoint (adjust port if needed)
        const response = await fetch(`http://localhost:8000/api/v1/stock/${ticker}?period=6mo`);

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

  const data = (await response.json()) as ApiResponse;

  // 3. Prepare data for Chart.js
  const dates = data.historical_data.map((item) => item.date);
  const prices = data.historical_data.map((item) => item.price);

        setChartData({
          labels: dates,
          datasets: [
            {
              label: `${data.ticker} Closing Price (6 Months)`,
              data: prices,
              borderColor: '#81c995', // Forest green for better visibility
              backgroundColor: 'rgba(34, 139, 34, 0.1)', // Light green fill
              borderWidth: 3, // Thicker line for clarity
              tension: 0.1,
              pointRadius: 2, // Hide points for a cleaner line chart
              pointHoverRadius: 2, // Show points on hover
              pointHoverBackgroundColor: 'rgba(177, 185, 177, 1)',
              pointHoverBorderColor: 'white',
              pointHoverBorderWidth: 2,
              fill: true, // Fill area under the line
            },
          ],
        });
        setLoading(false);
      } catch (e) {
        console.error("Error fetching stock data:", e);
        setError("Failed to fetch stock data. Check the backend server.");
        setLoading(false);
      }
    };

    fetchData();
  }, [ticker]); // Re-run effect if the ticker prop changes

  if (loading) return <div>Loading chart data...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!chartData) return <div>No data to display.</div>;

  const options: ChartOptions<'line'> = {
    responsive: true,
    maintainAspectRatio: false, // Allow custom height
    plugins: {
      legend: { 
        position: 'top',
        labels: {
          font: { size: 16 }, // Larger legend text
          padding: 20,
        }
      },
      title: { 
        display: true, 
        text: `${ticker} Historical Price Chart`,
        font: { size: 20, weight: 'bold' }, // Larger, bold title
        padding: 25,
      },
      tooltip: {
        enabled: true,
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        titleColor: 'white',
        bodyColor: 'white',
        borderColor: 'rgb(34, 139, 34)',
        borderWidth: 2,
        cornerRadius: 8,
        displayColors: true,
        titleFont: {
          size: 14,
          weight: 'bold'
        },
        bodyFont: {
          size: 13
        },
        padding: 12,
        callbacks: {
          title: function(context) {
            return `Date: ${context[0].label}`;
          },
          label: function(context) {
            const value = Number(context.parsed.y);
            return `${ticker} Price: $${value.toFixed(2)}`;
          },
          afterLabel: function(context) {
            const dataIndex = context.dataIndex;
            const dataset = context.dataset.data;
            
            if (dataIndex > 0) {
              const currentPrice = Number(context.parsed.y);
              const previousPrice = Number(dataset[dataIndex - 1]);
              const change = currentPrice - previousPrice;
              const changePercent = ((change / previousPrice) * 100);
              
              const changeText = change >= 0 ? '+' : '';
              const percentText = changePercent >= 0 ? '+' : '';
              
              return [
                `Change: ${changeText}$${change.toFixed(2)}`,
                `Change %: ${percentText}${changePercent.toFixed(2)}%`
              ];
            }
            return '';
          }
        }
      },
    },
    scales: {
      x: { 
        title: { 
          display: true, 
          text: 'Date',
          font: { size: 14, weight: 'bold' }
        },
        ticks: {
          font: { size: 12 },
          maxTicksLimit: 8, // Limit x-axis labels for clarity
        },
        grid: {
          color: 'rgba(0, 0, 0, 0.1)', // Subtle grid lines
        }
      },
      y: { 
        title: { 
          display: true, 
          text: 'Price (USD)',
          font: { size: 14, weight: 'bold' }
        },
        ticks: {
          font: { size: 12 },
          callback: function(value) {
            return '$' + Number(value).toFixed(2); // Format as currency
          }
        },
        grid: {
          color: 'rgba(0, 0, 0, 0.1)', // Subtle grid lines
        }
      },
    },
  };

  // 4. Render the Line Chart
  return (
    <div style={{ 
      width: '95vw', 
      height: '80vh', 
      margin: '20px auto',
      padding: '20px',
      backgroundColor: '#252525ff',
      borderRadius: '12px',
      boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)'
    }}>
      <h2 style={{
        textAlign: 'center',
        color: '#dbdbdbff',
        marginBottom: '30px',
        fontSize: '28px',
        fontWeight: 'bold'
      }}>
        Stock Price Chart
      </h2>
      <div style={{ height: 'calc(100% - 80px)' }}>
        <Line data={chartData} options={options}  />
      </div>
    </div>
  );
};

export default StockChart;