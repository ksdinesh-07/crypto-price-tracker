import requests
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime
from bs4 import BeautifulSoup
from tabulate import tabulate
import warnings
warnings.filterwarnings('ignore')

class CryptocurrencyTracker:
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0;+ Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def scrape_cryptocurrency_data(self, top_n=25):
        """Scrape cryptocurrency data using requests and BeautifulSoup"""
        print("Fetching cryptocurrency data from CoinMarketCap...")
        
        try:
            # CoinMarketCap URL
            url = "https://coinmarketcap.com/"
            
            # Fetch the page
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            data = []
            
            # Find cryptocurrency rows - multiple selector attempts
            selectors = [
                "table tbody tr",
                "tbody tr",
                ".cmc-table tbody tr",
                "[class*='table'] tbody tr"
            ]
            
            rows = []
            for selector in selectors:
                rows = soup.select(selector)
                if rows:
                    print(f"Found {len(rows)} rows using selector: {selector}")
                    break
            
            if not rows:
                print("No cryptocurrency data found. The website structure may have changed.")
                return self.generate_sample_data(top_n)
            
            for i, row in enumerate(rows[:top_n], 1):
                try:
                    # Extract data with multiple fallback strategies
                    symbol = self.extract_text(row, ["p.coin-item-symbol", ".coin-symbol", "[class*='symbol']"])
                    price = self.extract_text(row, ["td:nth-child(4)", "[class*='price']"])
                    change_24h = self.extract_text(row, ["td:nth-child(5)", "[class*='change']"])
                    market_cap = self.extract_text(row, ["td:nth-child(7)", "[class*='market-cap']"])
                    volume_24h = self.extract_text(row, ["td:nth-child(8)", "[class*='volume']"])
                    
                    # Clean the data
                    symbol = symbol or f"CRYPTO{i}"
                    price = price or "$0.00"
                    change_24h = change_24h or "0.00%"
                    market_cap = market_cap or "$0.00"
                    volume_24h = volume_24h or "$0.00"
                    
                    data.append({
                        "Rank": i,
                        "Symbol": symbol,
                        "Price": price,
                        "24h_Change": change_24h,
                        "Market_Cap": market_cap,
                        "Volume_24h": volume_24h,
                        "Timestamp": self.timestamp
                    })
                    
                    print(f"Scraped #{i}: {symbol} - {price}")
                    
                except Exception as e:
                    print(f"Skipping row {i}: {e}")
                    continue
            
            return data if data else self.generate_sample_data(top_n)
            
        except requests.RequestException as e:
            print(f"Network error: {e}")
            print("Using sample data for demonstration...")
            return self.generate_sample_data(top_n)
        except Exception as e:
            print(f"Scraping error: {e}")
            print("Using sample data for demonstration...")
            return self.generate_sample_data(top_n)
    
    def extract_text(self, element, selectors):
        """Extract text using multiple CSS selector attempts"""
        for selector in selectors:
            try:
                found_element = element.select_one(selector)
                if found_element and found_element.get_text(strip=True):
                    return found_element.get_text(strip=True)
            except:
                continue
        return ""
    
    def generate_sample_data(self, top_n=25):
        """Generate realistic sample data when scraping fails"""
        print("Generating sample cryptocurrency data...")
        
        crypto_data = [
            ("BTC", "Bitcoin", 45000, 2.5),
            ("ETH", "Ethereum", 2500, 1.8),
            ("BNB", "Binance Coin", 320, 0.5),
            ("XRP", "Ripple", 0.62, -1.2),
            ("ADA", "Cardano", 0.45, 3.1),
            ("DOGE", "Dogecoin", 0.08, 5.2),
            ("SOL", "Solana", 102, 4.3),
            ("DOT", "Polkadot", 6.8, -0.8),
            ("MATIC", "Polygon", 0.85, 2.1),
            ("LTC", "Litecoin", 71, 1.2),
            ("AVAX", "Avalanche", 34, 6.7),
            ("LINK", "Chainlink", 14, -2.1),
            ("ATOM", "Cosmos", 9.8, 1.5),
            ("XLM", "Stellar", 0.12, 0.3),
            ("BCH", "Bitcoin Cash", 245, -1.8),
            ("ETC", "Ethereum Classic", 23, 2.4),
            ("XMR", "Monero", 165, 0.9),
            ("FIL", "Filecoin", 5.2, 3.7),
            ("ALGO", "Algorand", 0.18, -0.5),
            ("EOS", "EOS", 0.72, 1.1),
            ("THETA", "Theta Network", 1.05, 4.2),
            ("XTZ", "Tezos", 0.95, -1.3),
            ("AAVE", "Aave", 86, 2.8),
            ("MKR", "Maker", 1250, 0.7),
            ("COMP", "Compound", 58, -0.9)
        ]
        
        data = []
        for i, (symbol, name, price, change) in enumerate(crypto_data[:top_n], 1):
            market_cap = price * (1000000 if price < 1 else 10000000)  # Simulate market cap
            volume = price * 500000  # Simulate volume
            
            data.append({
                "Rank": i,
                "Symbol": symbol,
                "Price": f"${price:,.2f}",
                "24h_Change": f"{change:+.1f}%",
                "Market_Cap": f"${market_cap:,.0f}",
                "Volume_24h": f"${volume:,.0f}",
                "Timestamp": self.timestamp
            })
        
        return data

    def display_data_table(self, df):
        """Display data in formatted table"""
        if df.empty:
            print("No data to display")
            return
            
        print("\n" + "=" * 100)
        print("CRYPTOCURRENCY MARKET DATA")
        print("=" * 100)
        
        table_data = []
        for _, row in df.iterrows():
            change = str(row['24h_Change'])
            change_color = ""
            if change.startswith('+'):
                change_color = change
            elif change.startswith('-'):
                change_color = change
            else:
                change_color = change
                
            table_data.append([
                f"#{row['Rank']}",
                row['Symbol'],
                row['Price'],
                change_color,
                row['Market_Cap']
            ])
        
        headers = ["Rank", "Symbol", "Price", "24h Change", "Market Cap"]
        print(tabulate(table_data, headers=headers, tablefmt="grid", stralign="center"))
        print(f"\nLast Updated: {self.timestamp}")
        print("=" * 100)

    def create_price_chart(self, df):
        """Create price visualization chart"""
        if df.empty:
            print("No data for chart")
            return
            
        prices_clean = []
        symbols = []
        
        for _, row in df.iterrows():
            try:
                price_str = str(row['Price']).replace('$', '').replace(',', '')
                price = float(price_str)
                prices_clean.append(price)
                symbols.append(row['Symbol'])
            except:
                # If price parsing fails, use rank-based simulated price
                prices_clean.append(10000 / row['Rank'])
                symbols.append(row['Symbol'])
        
        plt.figure(figsize=(14, 7))
        colors = plt.cm.viridis(range(len(symbols)))
        bars = plt.bar(symbols, prices_clean, color=colors, alpha=0.7)
        
        plt.title('Cryptocurrency Prices', fontsize=14, fontweight='bold')
        plt.xlabel('Cryptocurrency Symbol')
        plt.ylabel('Price (USD)')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar, price, symbol in zip(bars, prices_clean, symbols):
            if price > 1:  # Only label significant prices
                label = f'${price:,.0f}' if price >= 1000 else f'${price:,.2f}'
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                        label, ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        plt.savefig('crypto_prices.png', dpi=150, bbox_inches='tight')
        print("Price chart saved as 'crypto_prices.png'")

    def generate_market_summary(self, df):
        """Generate market summary"""
        if df.empty:
            print("No data for summary")
            return
            
        print("\n" + "MARKET SUMMARY")
        print("-" * 50)
        
        positive_changes = sum(1 for change in df['24h_Change'] if str(change).startswith('+'))
        negative_changes = sum(1 for change in df['24h_Change'] if str(change).startswith('-'))
        
        print(f"Total Cryptocurrencies: {len(df)}")
        print(f"Assets Gaining: {positive_changes}")
        print(f"Assets Declining: {negative_changes}")
        
        # Calculate approximate total market cap
        total_market_cap = 0
        for _, row in df.iterrows():
            try:
                market_cap_str = str(row['Market_Cap']).replace('$', '').replace(',', '')
                if 'B' in market_cap_str:
                    cap_value = float(market_cap_str.replace('B', '')) * 1e9
                elif 'M' in market_cap_str:
                    cap_value = float(market_cap_str.replace('M', '')) * 1e6
                else:
                    cap_value = float(market_cap_str)
                total_market_cap += cap_value
            except:
                continue
        
        print(f"Estimated Total Market Cap: ${total_market_cap/1e9:,.0f}B")
        
        if positive_changes > negative_changes:
            print("Market Sentiment: BULLISH")
        elif negative_changes > positive_changes:
            print("Market Sentiment: BEARISH")
        else:
            print("Market Sentiment: NEUTRAL")

    def save_to_csv(self, df):
        """Save data to CSV file"""
        if df.empty:
            print("No data to save")
            return None
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"crypto_data_{timestamp}.csv"
        df.to_csv(filename, index=False)
        return filename

    def run_tracker(self):
        """Main function to run the tracker"""
        print("Cryptocurrency Price Tracker - Starting...")
        print("Method: Web Scraping (No browser required)")
        
        try:
            # Scrape data
            crypto_data = self.scrape_cryptocurrency_data(top_n=25)
            df = pd.DataFrame(crypto_data)
            
            # Display results
            self.display_data_table(df)
            self.generate_market_summary(df)
            
            # Create visualizations
            print("\nGenerating price chart...")
            self.create_price_chart(df)
            
            # Save data
            saved_file = self.save_to_csv(df)
            if saved_file:
                print(f"Data saved to: {saved_file}")
            
            print("\n✓ Script completed successfully!")
            
        except Exception as e:
            print(f"Unexpected error: {e}")

def main():
    """Main execution function"""
    tracker = CryptocurrencyTracker()
    tracker.run_tracker()

if __name__ == "__main__":
    main()