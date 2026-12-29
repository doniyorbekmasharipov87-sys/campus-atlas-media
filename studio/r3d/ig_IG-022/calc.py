"""IG-022 numbers. Model: 365 equally likely birthdays, independent, no 29 Feb, no twins."""
import math, random
def p_match(n):
    q = 1.0
    for i in range(n): q *= (365 - i) / 365
    return 1 - q
for n in (2, 5, 10, 15, 20, 22, 23, 30, 40, 50, 57, 70):
    print(f"n={n:3d}  P(shared) = {100*p_match(n):6.2f} %   no match = {100*(1-p_match(n)):6.2f} %   pairs = {n*(n-1)//2}")
print("smallest n with P >= 50 %:", next(n for n in range(1, 400) if p_match(n) >= 0.5))
# someone shares YOUR birthday among n others: 1 - (364/365)^n
mine = lambda n: 1 - (364 / 365) ** n
print("others needed to match YOUR birthday with P >= 50 %:", next(n for n in range(1, 2000) if mine(n) >= 0.5), f"(exact {math.log(0.5)/math.log(364/365):.2f}); P(253) = {100*mine(253):.2f} %")
print("naive guess 365/2 =", 365 / 2)
# illustrative example: 50 dates, first 22 distinct, person 23 repeats one of them
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
for seed in range(1, 5000):
    r = random.Random(seed); d = [r.randrange(365) for _ in range(50)]
    if len(set(d[:22])) == 22 and d[22] in d[:22] and d[22] in d[16:22] and len(set(d[:50])) >= 47:
        break
def md(k):
    m = 0
    while k >= DAYS[m]: k -= DAYS[m]; m += 1
    return m, k + 1
print("example seed", seed, "dates (month 1-12, day):", [(md(k)[0] + 1, md(k)[1]) for k in d])
print("example: matches among the 50:", 50 - len(set(d)))
