# Sales & Revenue Analysis Dashboard

An interactive dashboard to analyze sales and revenue data. Load an Excel or CSV file, track key KPIs, and explore trends with charts and slicers. Runs fully in the browser, no backend needed.

## Features

- **Import data** from Excel (.xlsx, .xls) or CSV
- **KPI cards**: total revenue, orders, units sold, average order value, month-over-month growth
- **Charts**: monthly revenue trend, revenue by region, top 5 products, revenue by category
- **Top 5 customers** table with contribution bars
- **Slicers**: filter everything by year, region and category
- **Auto insights**: best month, top product share, strongest and weakest region
- Light and dark mode, responsive layout
- Built-in sample data to try it instantly

## Tech Stack

- HTML, CSS, JavaScript
- [Chart.js](https://www.chartjs.org/) for charts
- [SheetJS](https://sheetjs.com/) for reading Excel and CSV files

## Getting Started

1. Clone the repo
   ```bash
   git clone https://github.com/<your-username>/sales-revenue-dashboard.git
   ```
2. Open `index.html` in your browser
3. Click **Load Excel or CSV** to use your own data, or explore the sample data

## Data Format

Your file needs at least a **date** column and a **revenue/sales** column. These optional columns are detected automatically by name:

| Column | Example header names |
|---|---|
| Date | Date, Order Date |
| Revenue | Revenue, Sales, Amount, Total |
| Region | Region, State, Zone |
| Category | Category, Segment |
| Product | Product, Item, SKU |
| Customer | Customer, Client |
| Quantity | Quantity, Qty, Units |

## What I Learned

- Data visualization and dashboard design
- KPI tracking and business insight generation
- Handling and cleaning real-world spreadsheet data in JavaScript

## Future Improvements

- Date range slider
- Export filtered data
- Database connection (SQL) through a backend API

## License

MIT
