# Single Premium Immediate Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 27 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.0s | `title` | A single premium immediate annuity, or SPIA, turns one payment into an income for life. Here is how it works, and how lifelib models it. |
| 11.0–32.7s | `product` | Life insurance pays when someone dies. An annuity does the opposite: it pays for as long as they live. The buyer hands over one premium, and a payment arrives every month. It can stay level, or grow a little each year: here, by three percent. In return, the buyer gives up the premium for good. There is no account, no cash value, and no way to surrender. |
| 33.7–52.6s | `life` | How long will the payments last? For one person, nobody can say. Some die early, and their payments stop. Others live past a hundred, and receive far more than they paid. But across many people, a pattern appears, and the insurer can plan for it. The real danger is that everyone lives longer than expected. |
| 53.5–79.6s | `forms` | What if death comes early? Say, after four years. In the basic contract, the payments simply stop. So buyers can add a guarantee. With a period certain, payments run for at least a set time: here, ten years. A cash refund returns the rest of the premium in one sum. An installment refund returns the same amount, by keeping the payments going. Or the period certain can stand alone, with nothing after it. Usually, the stronger the guarantee, the smaller the payment. |
| 80.5–103.4s | `joint` | An annuity can also cover two people. After the first death, the survivor keeps receiving payments, often reduced: here, to two thirds. But whose death counts? In some contracts, either one. In others, only the primary annuitant's. So if the joint annuitant dies first, one contract drops to three hundred and forty-three dollars a month. The other stays at five hundred and fifteen. |
| 104.3–117.3s | `model` | Now, the model. SPIA_US_S is built with modelx, and it has two spaces. Data reads four input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 118.3–135.6s | `month` | Every month runs in the same order. Take a couple, twenty years in. The scheduled payment has grown to about nine hundred dollars. But who is still alive to receive it? Mortality rates give each person's chance. Put together, there are three cases: both alive, just one, or neither. |
| 135.9–149.4s | `share` | Both alive means the full payment. One means two thirds. So on average, eighty-three percent is due. A period certain would lift that to a hundred. Multiply, add the insurer's expenses, and the month is done. |
| 150.3–160.0s | `repeat` | The survival chances carry over into the next month. So the model steps through six hundred and ninety-six months, until the younger annuitant would turn a hundred and twenty. |
| 160.9–176.9s | `cash` | Out come the insurer's cash flows. Two forces pull against each other. The scheduled payment grows every year. The share that is due shrinks, as people die. At first, growth wins. Expected payments peak in year twenty-four. Then they fade to nothing. |
| 177.9–195.0s | `longer` | And if people live longer than expected? Cut the death rates by a fifth, and each person lives about two years longer. The total paid out rises by about a tenth. Nothing softens that. Nobody lapses, and nobody can surrender. Here, how long people live is everything. |
| 195.9–203.2s | `end` | The immediate annuity, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

SPIA is spoken as a word, “SPEE-uh”, and SPIA_US_S as “SPEE-uh, U S S”.

The contracts on screen are model points 1 to 4 for the two-person contracts, and 8 for the month and the results. The five payout forms are model point 7 with an early death, set up by `data.py` in a temporary copy of the model.

Figures: `SPIA_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
