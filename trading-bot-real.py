'''
This script will detect supply/demand zones to create signals for trading

Name     : Name     : 
Type     : Forex Hedged USD
Server   : MetaQuotes-Demo
Login    : 105704722
Password : McA!4eBx
Investor : 4s*aDpHh

server: brownfosman5000
pword: m@Nbm52:?r?%>-@
'''




import MetaTrader5 as mt5
import pandas as pd
import json


pd.set_option('display.max_rows', None)


# Connect to MT5
mt5.initialize()

if not mt5.initialize():
    print("initialize() failed")
    mt5.shutdown()
 

symbol = "EURUSD"
symbols = ["EURUSD","USDCHF","USDJPY","GBPUSD","AUDUSD","USDCAD","NZDUSD","AUDJPY","EURGBP","EURJPY","GBPJPY","EURCAD","GBPCAD","AUDJPY","AUDCAD","NZDJPY","CHFJPY","USDSGD","USDHKD","USDMXN","USDZAR","USDTRY","EURTRY"]

for symbol in symbols:
    timeframe = mt5.TIMEFRAME_H4
    print("Checking symbol: "+ symbol)
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 50)


    # create DataFrame out of the obtained data
    rates_frame = pd.DataFrame(rates)
    # convert time in seconds into the datetime format
    rates_frame['time']=pd.to_datetime(rates_frame['time'], unit='s')

    # print("\nDisplay dataframe with data")
    # print(rates_frame) 

    with open(symbol + "_candles.txt", "w", encoding="utf-8") as f:
        f.write("Display dataframe with data\n")
        f.write(str(rates_frame))

    with open(symbol + "_zones.txt", "w", encoding="utf-8") as f:
        f.write("Demand and Supply Boxes: \n")



    #Detect Supply and Demand zones
    def detect_zones(rates_df, lookback=10, impulse_mult=2):
        zones = []

        #Get body size of candle to determine impulsivity
        rates_df["body"] = abs(rates_df["close"] - rates_df["open"])

        #Get avg candle body sizes to determine if body of current candle is abnormal
        avg_body = rates_df["body"].rolling(20).mean()

        #Loop thru each candle from the lookback on up so we have some history to compare to when viewing current candle
        for i in range(lookback, len(rates_df)):
            #initialize body size of current candle
            body = rates_df.iloc[i]["body"]
            #initialize avg body size within the area of the current candle aka 20 before from rolling
            avg = avg_body.iloc[i]

            # Bullish impulse → Demand
            #if close is higher than open it's bullish
            #if body is bigger than the average times our impulse multiplier it's significant
            if rates_df.iloc[i]["close"] > rates_df.iloc[i]["open"] and body > avg * impulse_mult:
                #This is for when we just looked for impulse on one candle. So we got the box of the candles before it, before we found the min and max of that group of candles
                base = rates_df.iloc[i-lookback:i]
                
                
                recent_high = rates_df["high"].iloc[i-lookback:i].max()
                recent_low = rates_df["low"].iloc[i-lookback:i].min()
                # print("High: " + str(recent_high))
                # print("Low: " + str(recent_low))
                # print("\n")

                bull_break = rates_df.iloc[i]["close"] > recent_high
                zone = {
                    "type": "demand",
                    "low": base["low"].min(),
                    "high": base["high"].max(),
                    "created_at": rates_df.iloc[i]["time"],
                    "base_candle_index_beg" : i-lookback,
                    "base_candle_index_end" : i,
                    "recent_high: " : str(recent_high),
                    "recent_low: " : str(recent_low),
                    "bullish_break_above": bull_break,
                    "break_candle_index": i

                }

                #Return a file where it records significant bullish movement and left the lookback box
                if bull_break:
                    # zone_df = pd.DataFrame(zone)
                    with open(symbol + "_zones.txt", "a", encoding="utf-8") as f:
                        f.write(str(zone) + "\n")

                zones.append(zone)

            # Bearish impulse → Supply
            elif rates_df.iloc[i]["close"] < rates_df.iloc[i]["open"] and body > avg * impulse_mult:
                base = rates_df.iloc[i-lookback:i]
                
                recent_high = rates_df["high"].iloc[i-lookback:i].max()
                recent_low = rates_df["low"].iloc[i-lookback:i].min()

                bear_break = rates_df.iloc[i]["close"] < recent_low

                zone = {
                    "type": "supply",
                    "low": base["low"].min(),
                    "high": base["high"].max(),
                    "created_at": rates_df.iloc[i]["time"],
                    "base_candle_index_beg" : i-lookback,
                    "base_candle_index_end" : i,
                    "recent_high: " : str(recent_high),
                    "recent_low: " : str(recent_low),
                    "bearish_break_below": bear_break,
                    "break_candle_index": i
                }


                #Return a file where it records significant bearish movement and left the lookback box
                if bear_break:
                    # zone_df = pd.DataFrame(zone)
                    with open(symbol +"_zones.txt", "a", encoding="utf-8") as f:
                        f.write(str(zone) + "\n")
                zones.append(zone)

        return zones


    # print(detect_zones(rates_frame))

    detect_zones(rates_frame)


    # with open("file.txt", "w", encoding="utf-8") as f:
    #     f.write("Demand Zones\n")
    #     f.write(str(detect_zones(rates_frame)))

