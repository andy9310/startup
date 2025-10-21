"""
Data Viewer for Babi Trade Scraper
View scraped data from SQLite database
Usage: python view_data.py
"""

import sqlite3
import sys
from datetime import datetime


def view_notifications(db_path: str = "babi_trade_data.db"):
    """View SPS/TBT notifications."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*70)
    print("  SPS/TBT NOTIFICATIONS")
    print("="*70)
    
    cursor.execute("""
        SELECT notification_number, title, notifying_country, 
               notification_date, status, relevant_to_koh, 
               relevant_to_vivaloe, relevant_to_noyu
        FROM sps_tbt_notifications
        ORDER BY notification_date DESC
    """)
    
    notifications = cursor.fetchall()
    
    if not notifications:
        print("\nNo notifications found in database.")
        conn.close()
        return
    
    for notif in notifications:
        print(f"\n{notif[0]} - {notif[2]}")
        print(f"  Title: {notif[1]}")
        print(f"  Date: {notif[3]} | Status: {notif[4]}")
        
        relevant_products = []
        if notif[5]:
            relevant_products.append("KOH Coconut")
        if notif[6]:
            relevant_products.append("VIVALOE")
        if notif[7]:
            relevant_products.append("NOYU Teas")
        
        if relevant_products:
            print(f"  Relevant to: {', '.join(relevant_products)}")
        print("-" * 70)
    
    print(f"\nTotal notifications: {len(notifications)}")
    conn.close()


def view_tariffs(db_path: str = "babi_trade_data.db"):
    """View tariff rates."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*70)
    print("  TARIFF RATES")
    print("="*70)
    
    cursor.execute("""
        SELECT country_name, hs_code, product_description, 
               tariff_rate, tariff_type, effective_date
        FROM tariff_rates
        ORDER BY country_name, hs_code
    """)
    
    tariffs = cursor.fetchall()
    
    if not tariffs:
        print("\nNo tariff data found in database.")
        conn.close()
        return
    
    current_country = None
    for tariff in tariffs:
        if tariff[0] != current_country:
            current_country = tariff[0]
            print(f"\n{current_country}")
            print("-" * 70)
        
        print(f"  HS Code: {tariff[1]} - {tariff[2]}")
        print(f"  Rate: {tariff[3]}% ({tariff[4]}) | Effective: {tariff[5]}")
    
    print(f"\nTotal tariff entries: {len(tariffs)}")
    conn.close()


def view_scraping_log(db_path: str = "babi_trade_data.db"):
    """View scraping activity log."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*70)
    print("  SCRAPING LOG")
    print("="*70)
    
    cursor.execute("""
        SELECT source, status, records_scraped, scraped_at, error_message
        FROM scraping_log
        ORDER BY scraped_at DESC
        LIMIT 10
    """)
    
    logs = cursor.fetchall()
    
    if not logs:
        print("\nNo scraping logs found.")
        conn.close()
        return
    
    for log in logs:
        status_icon = "✓" if log[1] == "Success" else "✗"
        print(f"\n{status_icon} {log[0]} - {log[1]}")
        print(f"  Records: {log[2]} | Time: {log[3]}")
        if log[4]:
            print(f"  Error: {log[4]}")
    
    conn.close()


def export_to_csv(db_path: str = "babi_trade_data.db"):
    """Export data to CSV files."""
    import csv
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Export notifications
    cursor.execute("SELECT * FROM sps_tbt_notifications")
    notifications = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    
    with open("notifications_export.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(notifications)
    
    print(f"✓ Exported {len(notifications)} notifications to notifications_export.csv")
    
    # Export tariffs
    cursor.execute("SELECT * FROM tariff_rates")
    tariffs = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    
    with open("tariffs_export.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(tariffs)
    
    print(f"✓ Exported {len(tariffs)} tariff rates to tariffs_export.csv")
    
    conn.close()


def main():
    """Main menu."""
    db_path = "babi_trade_data.db"
    
    if not sqlite3.connect(db_path):
        print(f"[ERROR] Database not found: {db_path}")
        print("Run 'python run_scraper.py' first to create the database.")
        sys.exit(1)
    
    while True:
        print("\n" + "="*70)
        print("  BABI TRADE DATA VIEWER")
        print("="*70)
        print("\n1. View SPS/TBT Notifications")
        print("2. View Tariff Rates")
        print("3. View Scraping Log")
        print("4. Export to CSV")
        print("5. Exit")
        
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == "1":
            view_notifications(db_path)
        elif choice == "2":
            view_tariffs(db_path)
        elif choice == "3":
            view_scraping_log(db_path)
        elif choice == "4":
            export_to_csv(db_path)
        elif choice == "5":
            print("\nGoodbye!")
            break
        else:
            print("\n[ERROR] Invalid option. Please select 1-5.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
