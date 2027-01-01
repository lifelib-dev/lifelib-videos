# With-Profits: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 22 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.2s | `title` | In the UK, a with-profits policy shares in the profits of a large fund, with the bumps smoothed out. Here is how it works, and how lifelib models it. |
| 11.1–26.6s | `product` | Many policies pay into one fund, and the insurer invests it. Nine tenths of the profits belong to the policyholders, and one tenth to the shareholders. But the policyholders don't get a cheque. Their part is added to the policies, as bonuses. |
| 27.6–46.3s | `bonus` | There are two kinds. Take a with-profits bond: one payment of twenty-five thousand pounds. Every year, a regular bonus raises the guaranteed amount, here by two percent. Once it's added, it can't be taken away. And when the policy ends, a final bonus can come on top. That one isn't guaranteed. |
| 47.7–63.8s | `share` | So how much is fair? For each policy, the insurer keeps a record: the money paid in, plus the return the fund earned on it, less charges. This is the asset share. It isn't an account, and nobody owns it. It's the yardstick: on average, payouts should match it. |
| 65.2–86.0s | `smooth` | But markets jump, and payouts shouldn't. So the payout follows the asset share slowly: here, it moves by no more than ten percent a year, and is never more than twenty percent away. When the fund does well, a little is held back. When it does badly, a little is added. The difference goes into, or comes out of, the fund's own reserve: the estate. |
| 87.0–105.1s | `mvr` | After a crash, the guaranteed amount can be higher than the payout. But the guarantee isn't meant for people who leave early, because the others would have to pay for it. So the insurer can take something off: a market value reduction. Never at death, though. And not on a guarantee date: here, the tenth anniversary. |
| 107.0–124.0s | `model` | Now, the model. WP_UK_S is built with modelx, and it has two spaces. Data reads three input files, once. Projection takes a policy number, and projects that policy, month by month. It runs two kinds: the bond, and an older one, the endowment. |
| 125.0–143.4s | `year` | Take the bond in its sixth year, when the fund loses fifteen percent. Every month, the loss and the charges bring the asset share down. The payout follows, more slowly. The guaranteed amount stays put. So the final bonus melts away, and by the ninth month, there is a market value reduction instead. |
| 144.4–166.3s | `step` | Then the twelfth month. The bonus is declared: one percent, which adds two hundred and seventy-six pounds to the guaranteed amount. A ninth as much goes to the shareholders. The asset share closes at twenty-five thousand pounds, and the payout at almost twenty-seven. The guarantee is a thousand pounds higher still. That's the reduction for leaving now. |
| 168.2–177.8s | `repeat` | And so it goes, for seven hundred and twenty months, up to age one hundred and twenty. But the bonus comes only once in twelve. A built-in check makes sure of it. |
| 178.7–199.7s | `markets` | Now run the bond to its tenth anniversary, in two markets. At seven percent a year, it pays thirty-nine thousand pounds, all of it earned. The guarantee costs nothing. But if the fund loses fifteen percent, year after year, the asset share is down to twelve thousand. The guarantee still pays twenty-nine. The estate has to find the rest. |
| 201.9–213.1s | `window` | Timing matters. A month earlier, leaving pays only fifteen thousand. A month later, even less. So the model expects a rush: on that one date, one owner in thirteen leaves. |
| 214.9–232.4s | `endow` | Now the endowment. Sixty pounds a month, for twenty-five years. Twenty thousand pounds is guaranteed from the start, and bonuses lift that to twenty-nine thousand. At a steady five percent a year, the asset share ends up just short of that. So the guarantee pays, even without a crash. |
| 234.1–249.9s | `cash` | Last, every amount is weighted by the chance that the policy is still in force. Out come the insurer's cash flows: twenty-five years of premiums, some early surrenders, a few deaths. Then, in the very last month, more than half of the policies are paid in full. |
| 252.0–258.8s | `end` | With-profits, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

The bonds on screen are model points 1 (+7% every year) and 2 (−15% every year), and the endowment is model point 5. All three run as shipped. −15% year after year is a stress test, and the screen says so.

The market that moves, in the opening, the asset share, smoothing and market value reduction scenes, is not in uklib. `data.py` makes it up and runs model point 2 on it from the day the bond is bought, in memory only. Its first five years end at the asset share (£30,000) and the payout (£29,500) that model point 2 starts from, so that its sixth year is the one that the model part then goes through month by month.

`WP_UK_S` is spoken "W P, U K S".

Figures: `WP_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
