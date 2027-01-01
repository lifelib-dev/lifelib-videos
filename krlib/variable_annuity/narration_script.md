# Variable Annuity in South Korea: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 23 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.4s | `title` | A variable annuity builds a pension in investment funds, with a safety net underneath. Here is how it works in South Korea, and how lifelib models it. |
| 11.3–30.0s | `product` | Take a man of forty. He pays in three hundred thousand won a month for ten years, thirty-six million in all. The money buys units in funds, here half in bonds and half in stocks. His account rises and falls with them. Then, at sixty, it turns into a pension, paid every year for as long as he lives. |
| 31.4–48.0s | `net` | Two guarantees protect him from a bad market. If he dies before sixty, his family gets at least what he has paid in. If he reaches sixty, his pension is worked out on at least that much. But there is a hole in the net: if he cashes in before sixty, nothing is guaranteed. |
| 49.3–71.1s | `fees` | The charges come off at three points. First, from each premium: of three hundred thousand won, about two hundred and seventy-four thousand reaches the funds. Second, from the account, every month. Most of that pays for the guarantee at sixty: nine thousand won a month for seven years, however small the account is. Third, inside the funds: half a percent a year. |
| 72.8–88.4s | `leaving` | Leaving early costs extra: a surrender charge that takes seven years to fade away. In the first three months, it is bigger than the whole account, and he gets nothing back. Even after ten years, in the model's main case, he gets slightly less than he has paid in. |
| 90.0–103.1s | `model` | Now, the model. VA_KR_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 104.0–125.1s | `month` | Take the first month. The premium comes in, its charges come off, and the rest buys units. The monthly charges take nine thousand and ninety-seven won. The funds earn six hundred and fifty-three, and keep a hundred and eleven as their fee. That leaves two hundred and sixty-five thousand. Last, the model takes out the contracts that end this month. |
| 126.5–149.9s | `ledgers` | But where is the money? By law, the funds sit in a separate account, apart from the insurer's own money. So the model keeps two ledgers. Most of each premium crosses to the funds, and the charges cross back. At sixty, so does the whole account, to pay the pension. Each crossing leaves one ledger and enters the other, so the two must add up to the contract's own cash flow. The model checks that every month. |
| 151.7–156.4s | `repeat` | It repeats this for nine hundred and sixty months, up to age one hundred and twenty. |
| 157.3–176.9s | `life` | Here is that contract over time, if he stays. While he pays in, the charges hold the account just below what he has paid. Then it pulls ahead. At sixty, it has reached forty-three point nine million won, enough for a pension of about two point two million a year. By seventy-six, he has had all his premiums back. |
| 178.9–198.8s | `cases` | But nobody knows what the funds will earn. In Korea, an insurer has to show three cases: here, minus one percent a year, two and a half, and three and three quarters. In the better two, the account ends above what he paid in. At minus one percent, it ends at twenty-six million, and the insurer adds ten, to bring it back to thirty-six. |
| 200.9–220.0s | `random` | So what does the guarantee cost the insurer? In the main case, nothing. But that is only one market. Here are a thousand random ones, with the same average growth. In more than one in five, the account falls short, and the insurer has to pay. One path shows how the guarantee works. It takes many to show what it costs. |
| 220.9–235.4s | `stay` | And it only pays out to those who stay until sixty. Few do. In Korea, only about three in ten variable policies are said to last seven years, and the model is set to match. Out of a hundred contracts, nine are left at sixty. |
| 237.3–250.5s | `cash` | That shows in the cash flows. Premiums come in for ten years, but less each year, as people leave. And of everything paid out to customers, about two thirds goes to those who left early, and only a third to pensions. |
| 252.4–259.9s | `end` | The variable annuity, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

`VA_KR_S` is spoken “V A, K R S”, and krlib “K R lib”.

The contract on screen is model point 1, a man of 40 who pays in ₩300,000 a month for ten years and draws his pension from 60. Points 4 and 5 are the same contract at the other two returns that a Korean illustration has to show. All three run as shipped.

Some markets on screen are not in krlib: the one of the opening chapter, in which the account rises and falls, the falling one of the guarantee scene, and the thousand random ones. `data.py` makes them by adding random swings to the funds’ returns of model point 1, 20% a year for stocks and 5% for bonds, in memory only. The swings are made up for the video. Each fund keeps the average compound growth that krlib gives it. The model does not rebalance the funds, so that in these markets the share in bonds drifts.

The three returns follow the rule for 2026, when the average declared rate was 2.50%.

That about three in ten variable policies last seven years comes from the Financial Supervisory Service (November 2016, 30%) and the Korea Insurance Research Institute (2018, below 30%). It covers all variable insurance, not only variable annuities.

Figures: `VA_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
