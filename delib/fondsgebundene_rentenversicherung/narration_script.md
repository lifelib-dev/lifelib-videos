# Unit-Linked Deferred Annuity in Germany: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 48 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.6s | `title` | In Germany, millions of people are building a pension in investment funds, with a unit-linked deferred annuity. Here is how it works, and how lifelib models it. |
| 11.5–31.3s | `product` | Take a man of thirty-seven. He pays in two hundred euros a month for thirty years, seventy-two thousand in all. The money buys units in a fund. At sixty-seven, the fund turns into a pension, for as long as he lives. Until then, the insurer owes him units, not euros. If their price falls, the loss is his. |
| 32.7–51.2s | `rate` | Of that pension, one thing is guaranteed: the rate. For every ten thousand euros in the fund, he gets at least twenty-five a month, for life. That is fixed on the day he signs, thirty years ahead. If the rate at sixty-seven is higher, he gets that one. But how many ten thousands there will be, nobody can promise. |
| 52.7–72.6s | `charges` | Charges come off first. Of each two hundred euros, eight pays for running the contract. For the first five years, thirty more pays for selling it: eighteen hundred in all. So at first, only a hundred and sixty-two euros buys units. Then, every month, smaller charges take units away. And the fund has costs of its own. |
| 74.1–90.7s | `leaving` | He can leave at any time, but he gets only what his units are worth. In the model's main case, after one year, that is about four fifths of what he has paid in, and it takes almost eight years to catch up. If he dies, his family gets the fund, or all he has paid in, whichever is more. |
| 92.3–107.9s | `tax` | Tax rewards patience. While he saves, nothing is taxed. From sixty-two, after at least twelve years, he can take the money in one sum, and at most half of the gain is taxed. Or he waits for the pension, and only seventeen percent of it counts as income. |
| 109.5–122.7s | `model` | Now, the model. FRV_DE_S is built with modelx, and it has two spaces. Data reads six input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 123.6–142.6s | `month` | The model counts in units. In the first month, a hundred and sixty-two euros buys one point six two of them. The price goes up a little. Then the charges take units away: three hundredths of one. What is left, one point five nine, opens the next month. Last, the model takes out the contracts that end. |
| 144.0–163.5s | `split` | But whose money is it? The fund is the saver's. So almost everything the model pays out is his own money: sixty-five thousand euros for each contract sold, and only four euros of that come from the insurer. That is why the insurer's cash flow leaves the fund out. It counts the charges coming in, and the costs going out. |
| 165.8–170.9s | `repeat` | Then the model repeats the month, three hundred and sixty times, until he is sixty-seven. |
| 172.4–192.8s | `life` | Here is that contract, if he stays. The fund is assumed to earn five percent a year. At first, the charges hold it below what he has paid in. Then it pulls ahead. At sixty-seven, it has reached almost a hundred and thirty thousand euros. At twenty-five for every ten thousand, that is a pension of three hundred and twenty-four euros a month. |
| 194.7–213.8s | `costs` | What did the charges cost him? Without them, he would have a hundred and sixty-four thousand. His five percent a year has become three point seven, and in Germany, the insurer has to show him that gap before he signs. More than half of it comes from the charges that look smallest: three quarters of a percent of the fund, every year. |
| 215.7–234.9s | `random` | But no one knows what a fund will earn. Here are a thousand random markets, with the same average growth. The rate is the same in all of them. The pension is not. In the middle, it is about three hundred and thirty-five euros a month. In the worst tenth, less than a hundred and seventy. In the best, more than seven hundred. |
| 236.7–250.8s | `stay` | Most contracts never get that far. In the model, six in every hundred savers leave each year at first, then fewer, until a jump at sixty-two, when the tax rule is met. Out of a thousand, about three hundred reach sixty-seven. |
| 252.4–274.9s | `insurer` | And the insurer? On the first day, it spends two thousand euros, most of it on the sale. It earns that back from the charges, but only if people stay, and it breaks even in the ninth year. In the end, the model leaves it two thousand euros for each contract sold. In a bad market, it earns less. But even in the worst of the thousand, it doesn't lose money. The losses are the saver's. |
| 276.8–284.6s | `end` | The unit-linked deferred annuity, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

`FRV_DE_S` is spoken “F R V, D E S”, and delib “D E lib”.

The contract on screen is model point 1, a man of 37 who pays in €200 a month for thirty years and draws his pension from 67. It runs as shipped, with a fund that earns 5% a year.

Some runs on screen are not in delib. `data.py` makes them from model point 1, in memory only:

- The thousand random markets. Random swings of 15% a year are added to the model’s own monthly return, which keeps its average compound growth. The swings are made up for the video. The market of the opening chapter, in which the price falls, is one of them.
- The contract without charges, and then with one charge after another, for the scene on what the charges cost. What each charge takes depends a little on that order, and the total does not. The same contract on delib’s other three price lists gives the 0.8 and 2.8 points in the line at the bottom of that scene.

What does not come from the model:

- “Millions of people”: 5.8 million unit-linked pension contracts were in force at the end of 2023 (German Insurance Association, GDV).
- The tax rules are those of January 2027 for contracts signed since 2012 (Income Tax Act, § 20 (1) no. 6 and § 22 no. 1).
- The gap that the insurer has to show before he signs is the Effektivkosten (VVG-InfoV, § 2 (1) no. 9). The 1.3 points on screen are the model’s own measure of it.
- The rate of €22.91 comes from one insurer’s documents of 2024, for the same age and term. The €25 is delib’s own assumption.

Figures: `FRV_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
