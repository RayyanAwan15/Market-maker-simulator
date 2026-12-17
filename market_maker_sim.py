# Market making simulator
""" Simulates a market maker quoting bid/ask prices for one share, trading with
random customers and informed traders, and tests which settings give the best
risk-adjusted profit (Sharpe ratio) using Monte Carlo simulation."""
# Written by Rayyan Awan
# Date 15/12/2026
import random
import matplotlib.pyplot as plt
import numpy as np
def runsim(spread,informedtrader,k,accuracy,vol):
    """Benchmark (perfect information): the market maker knows the true price
       and quotes around it. Runs 1000 steps and returns the final profit
      (cash + inventory marked to market)"""
    prices = []
    price = 200
    cash = 0
    inventory = 0
    profits = []
    Inventory = []
    for i in range(1000):
       move =random.choice([-vol,vol]) # next price move, decided now but revealed at the end of the step
       if random.random() < accuracy :
          tip = move
       else:
          tip = -move
       skew = -k*inventory  # skew equation to push inventory back towards 0
       bid = price + skew - spread/2 # price we pay for share
       ask = price + skew + spread/2 # price we sell share for
       chancesomeonebuys  = max(0, 0.6 - 0.2*(ask -price ))
       chancesomeonesells = max(0, 0.6 - 0.2*(price - bid ))
       if random.random() < chancesomeonebuys:  # random customer buys from us
         cash += ask
         inventory -= 1
       if random.random() < chancesomeonesells:# random customer sells to us
         cash -= bid
         inventory += 1
       if random.random()< informedtrader and tip > 0 and ask < price + tip : # informed trader buys before the price rises
         cash += ask
         inventory -= 1
       if random.random() < informedtrader and tip < 0 and bid > price + tip : # informed trader sells before the price falls
         cash -= bid
         inventory += 1
       price += move  # reveals the next price after the secret move is made
       prices.append(price) #records the price over time for plotting later
       profits.append(cash + inventory * price)# records the profit over time for plotting later
       Inventory.append(inventory) #  records the inventory over time for plotting later


    return profits [-1]

def runsimlearning(spread,informedtrader,k,accuracy,vol,nudge):
    """Realistic version: the market maker does not know the true price.
       It quotes around its own estimate, nudging the estimate up after each buy
       and down after each sell (learning the price from order flow).
       Runs 1000 steps and returns the final profit."""
    prices = []
    price = 200
    cash = 0
    estimate = 200
    inventory = 0
    profits = []
    Inventory = []
    for i in range(1000):
       move =random.choice([-vol,vol])  #next price move, decided now but revealed at the end of the step
       if random.random() < accuracy :
          tip = move
       else:
          tip = -move
       skew = -k*inventory # skew equation to push inventory back towards 0
       bid = estimate + skew - spread/2 # price we pay for shares
       ask = estimate + skew + spread/2 # price we sell shares for
       chancesomeonebuys  = max(0, 0.6 - 0.2*(ask -price ))
       chancesomeonesells = max(0, 0.6 - 0.2*(price - bid ))
       if random.random() < chancesomeonebuys:  # random customer buys from us
         cash += ask
         inventory -= 1
         estimate += nudge
       if random.random() < chancesomeonesells:# random customer sells to us
         cash -= bid
         inventory += 1
         estimate -= nudge
       if random.random()< informedtrader and tip > 0 and ask < price + tip : # informed trader buys before the price rises
         cash += ask
         inventory -= 1
         estimate += nudge
       if random.random() < informedtrader and tip < 0 and bid > price + tip : # informed trader sells before the price falls
         cash -= bid
         inventory += 1
         estimate -= nudge
       price += move # reveals the next price after the secret move is made
       prices.append(price) #records the price over time for plotting later
       profits.append(cash + inventory * price)# records the profit over time for plotting later
       Inventory.append(inventory) #  records the inventory over time for plotting later


    return profits [-1]


spreads = [1,2,3,4,5]
ks = [0, 0.01, 0.02, 0.05, 0.1,0.2,0.5,1,2]
vols = [0.5,1,2]

# Experiment 1: skew strength (k) x spread, vol = 1, 500 runs each ----
# Finding: k = 0 (no skew) is worst. For k > 0, spread 2-3 gives the best Sharpe.
# Sharpe peaks around k = 0.5; very large k sells below fair value and falls away.
sharpegrid1 =[]
for k in ks:
   row = []
   for spread in spreads:
      results = []
      for r in range (500):
          profit = runsim(spread,0.3,k,0.7,1)
          results.append(profit)
      mean = np.mean(results)
      Std = np.std(results)
      sharpe = mean/Std
      row.append(sharpe)
      print("k is ",k,"spread is", round(spread,2) , "Mean profit is",round(mean,2) ,"Standard deviation is",round(Std,2) , "Sharpe ratio is", round(sharpe,2 ))
   sharpegrid1.append(row)

# Experiment 2: volatility x spread, k = 0.5, 500 runs each
# Finding: the best spread widens as volatility rises (vol 0.5 -> 2, vol 2 -> 4),
# because informed traders profit whenever vol - spread/2 > 0
sharpegrid2 =[]
for vol in vols:
   row = []
   for spread in spreads:
      results = []
      for r in range (500):
          profit = runsim(spread,0.3,0.5,0.7,vol)
          results.append(profit)
      mean = np.mean(results)
      Std = np.std(results)
      sharpe = mean/Std
      row.append(sharpe)
      print("Volatility is",vol, "spread is", round(spread,2) , "Mean profit is",round(mean,2) ,"Standard deviation is",round(Std,2) , "Sharpe ratio is", round(sharpe,2))
   sharpegrid2.append(row)
# Single-run check: informed trader accuracy
# One run per setting, so results are noisy; illustration only.
for accuracy in [1.0 ,0.7 ,0.5]:
    run = runsim(1,0.3,0.01, accuracy,2)
    print("Accuracy",round(accuracy,2),"profit is",round(run,2))

# Experiment 3: learning the price, nudge size sweep, 500 runs each
# Finding: nudge 1 is best (Sharpe ~2). Nudge 0 freezes the estimate and loses
# money; large nudges overreact to random trades.
nudges = [0,0.25,0.5,1,2,3,4]
for nudge in nudges:
    results= []
    for i in range(500):
       newprofit = runsimlearning(2,0.3,0.05,0.7,0.5,nudge)
       results.append(newprofit)
    mean = np.mean(results)
    Std = np.std(results)
    sharpe = mean/Std
    print("Nudge of ",nudge,"mean profit",round(mean,2) ,"std",round(Std,2),"sharpe",round(sharpe,2))

#  Benchmark: same settings with perfect information
# Finding: Sharpe ~13 vs ~2 when learning. Not knowing the true price costs
# most of the edge: price discovery is the hard part of market making.
bench =[]
for a in range (500):
   profit =runsim(2,0.3,0.05,0.7,0.5)
   bench.append(profit)
mean = np.mean(bench)
Std = np.std(bench)
sharpe = mean/Std
print("Cheating:","mean is", round(mean,2),"standard deviation " ,round(Std,2),"sharpe ratio " ,round(sharpe,2))

# Charts
plt.figure(1)
plt.imshow(sharpegrid1, origin="lower")
plt.colorbar(label = "Sharpe ratio")
plt.xticks(range(len(spreads)),spreads)
plt.yticks(range(len(ks)), ks)
plt.title("Sharpe ratio by spread and skew strength")
plt.xlabel("Spread (£)")
plt.ylabel("Skew strength (k)")
plt.savefig("heatmap_k_spread.png", dpi=150, bbox_inches="tight")

plt.figure(2)
plt.imshow(sharpegrid2 , origin= "lower")
plt.colorbar(label = "Sharpe ratio")
plt.xticks(range(len(spreads)),spreads)
plt.yticks(range(len(vols)), vols)
plt.title("Sharpe ratio by spread and volatility")
plt.xlabel("Spread (£)")
plt.ylabel("Volatility")
plt.savefig("heatmap_vol_spread.png", dpi=150, bbox_inches="tight")

# Experiment 4: profit distribution, best vs worst settings, 500 runs each
# Finding: best (spread 2, vol 0.5) ~£680 mean, no losing runs
# worst (spread 1, vol 2) ~£217 mean, wider spread of results, some losses.
profita = []
for i in range(500):
   profita.append(runsim(2,0.3,0.5,0.7,0.5))

profitb = []
for i in range(500):
   profitb.append(runsim(1,0.3,0.5,0.7,2))

plt.figure(3)
plt.hist(profita, bins = 30, alpha = 0.5, label = "Best: spread 2, vol 0.5")
plt.hist(profitb, bins = 30, alpha = 0.5, label = "Worst: spread 1, vol 2")
plt.legend()
plt.title("Profit distribution for best and worst settings")
plt.xlabel("Profit (£)")
plt.ylabel("Number of simulations")
plt.savefig("profit_histogram.png", dpi=150, bbox_inches="tight")
plt.show()
