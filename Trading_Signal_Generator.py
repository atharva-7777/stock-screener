def main():
    print("=" * 60)
    print("TRADING SIGNAL GENERATOR")
    print("=" * 60)

    symbol = input("Enter stock symbol: ").upper()
    current_price = float(input("Enter current price: "))
    ma_50 = float(input("Enter 50-day moving average: "))
    ma_200 = float(input("Enter 200-day moving average: "))
    rsi = float(input("Enter RSI (0-100): "))
    volume = int(input("Enter current volume: "))
    avg_volume = int(input("Enter average volume: "))

    golden_cross = ma_50 > ma_200
    death_cross = ma_50 < ma_200

    buy = False
    sell = False
    hold = True

    if current_price > ma_50 and current_price > ma_200 and rsi < 70 and volume > avg_volume:
        buy = True
        hold = False
        reason = "Bullish trend with strong momentum and volume"

    elif (current_price < ma_50 and current_price < ma_200) or rsi > 70:
        sell = True
        hold = False
        if current_price < ma_50 and current_price < ma_200:
            reason = "Bearish trend below key averages"
        else:
            reason = "Overbought momentum"

    print("\n" + "=" * 60)
    print("SIGNAL FOR", symbol)
    print("=" * 60)

    if buy:
        print("BUY")
        print(reason)
        if golden_cross:
            print("Golden Cross confirmed")

    elif sell:
        print("SELL")
        print(reason)
        if death_cross:
            print("Death Cross confirmed")

    else:
        print("HOLD")
        print("No strong directional bias")

if __name__ == "__main__":
    main()
