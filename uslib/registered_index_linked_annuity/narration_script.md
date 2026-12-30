# Registered Index-Linked Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 52 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–12.1s | `title` | A registered index-linked annuity, or RILA, follows the stock market, with a cap on the gains, and a cushion under the losses. Here is how it works, and how lifelib models it. |
| 13.0–27.7s | `base` | It is a way to save for retirement. The owner pays one premium, then picks a stock index, and a term. On the last day of the term, the contract looks at how far the index has moved, and credits a gain, or a loss. Then a new term begins. |
| 28.7–47.6s | `share` | Take a six-year term. If the index ends forty percent up, the owner is credited all of it, up to a cap, here one hundred percent. If it ends eight percent down, a ten percent buffer absorbs the loss. And if it ends twenty-five percent down, the insurer takes the first ten, and the owner takes the other fifteen. |
| 48.5–59.2s | `shapes` | Some versions swap the cap for a fixed rate. A step rate is paid if the index ends level or higher. An edge rate is paid even after a fall, as long as the buffer covers it. |
| 60.1–81.0s | `parts` | The capped version can be rebuilt from four parts. A bond pays the premium back. A call option adds the gains. Selling a second call gives up everything above the cap. And selling a put takes on the losses beyond the buffer. On day one, they add up to exactly the premium. There is no fee: the insurer's margin is built into the cap. |
| 81.9–100.8s | `interim` | Until the term ends, the contract is worth only what those parts would sell for: its interim value. Halfway through, with the index down twenty percent, one hundred thousand dollars is worth about eighty-five thousand, not the ninety that the buffer would leave at the end. The cushion only fills in as time runs out. |
| 101.7–117.0s | `out` | If the owner leaves early, that is the value paid, less a charge that fades to zero over six years. Take out eight thousand dollars while the value is low, and the investment amount drops by more than nine. On death, at least the premium comes back. |
| 118.0–137.4s | `model` | Now, the model. RILA_US_S is built with modelx, and it has two spaces. Data reads seven input files, once. One of them is the market: the index, interest rates, and volatility. Projection takes a contract number, and projects that contract, month by month, with its own option pricer inside. |
| 138.3–162.4s | `month` | Every month runs in the same order. Take the third anniversary, with the index down twenty percent. The bond is worth about ninety-two thousand dollars. Black-Scholes prices the three options at minus seven and a half thousand. After trading costs, the interim value is eighty-four thousand, eight hundred and three. Then the owner withdraws eight thousand, and the investment amount falls by the same share. |
| 163.4–182.9s | `repeat` | On the last day of the term, the options have no time left, and the same formulas give exactly the contract's own rule: index down twenty-five percent, credit minus fifteen. Then a new term begins, with some of the money moved to a fixed account. And so it goes for three hundred and sixty months, up to age ninety. |
| 183.9–203.7s | `markets` | Now run one contract through two markets. When the index climbs, the interim value climbs too, but lags behind, and only catches up at the end. When the index falls, the value falls with it. Then, as the term runs out, the buffer does its work: the index ends twenty-five percent down, the contract only fifteen. |
| 204.6–219.6s | `cash` | Last, every amount is weighted by the chance that the contract is still in force. One premium comes in. Then money goes out for thirty years: withdrawals, death benefits, and surrenders, which peak at the end of each term, when leaving costs nothing. |
| 220.5–228.6s | `end` | Registered index-linked annuities, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

RILA is spoken as “RYE-la”, RILA_US_S as “RYE-la, U S S”, and the Scholes in Black-Scholes as “shoals”.

The contracts on screen are model points 1 to 6. In the scene with two markets, the index levels at years 0, 3 and 6 are those of the model's scenario file; the months between are a made-up path, with random steps of 16% volatility a year. In the interim value scene, market interest rates rise evenly from 4% to 5% over the first three years, as they do in the scenario file by year 3.

Figures: `RILA_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
