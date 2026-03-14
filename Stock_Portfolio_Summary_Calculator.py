def get_float(prompt):
    while True:
        try:
            return float(input(prompt))
        except:
            pass

def get_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except:
            pass

symbols = []
buy_prices = []
current_prices = []
shares = []

for i in range(3):
    symbol = input("Stock symbol: ").upper()
    symbols.append(symbol)
    buy_prices.append(get_float("Buy price: "))
    current_prices.append(get_float("Current price: "))
    shares.append(get_int("Shares: "))

values = []
gains = []
percents = []

for i in range(3):
    value = current_prices[i] * shares[i]
    cost = buy_prices[i] * shares[i]
    gain = value - cost
    percent = (gain / cost) * 100
    values.append(value)
    gains.append(gain)
    percents.append(percent)

total_value = sum(values)
total_cost = sum([buy_prices[i] * shares[i] for i in range(3)])
total_gain = total_value - total_cost
total_percent = (total_gain / total_cost) * 100

print("\nPORTFOLIO SUMMARY")
for i in range(3):
    print(symbols[i], values[i], gains[i], f"{percents[i]:.2f}%")

print("TOTAL VALUE:", total_value)
print("TOTAL GAIN:", total_gain)
print("TOTAL RETURN:", f"{total_percent:.2f}%")
