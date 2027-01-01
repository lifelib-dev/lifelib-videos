# Unit-Linked Bond: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 11 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–12.7s | `title` | A unit-linked bond is an investment held inside a life insurance policy. In the United Kingdom, people use it to invest a lump sum. Here is how it works, and how lifelib models it. |
| 13.6–34.0s | `product` | Despite the name, nothing is lent here. The investor, a man of sixty-five, pays in a hundred thousand pounds. It buys units in a fund, and the bond is worth what the units are worth. If the fund goes up, so does the bond. If it goes down, the loss is his. And there is no end date: the bond runs until he cashes it in, or dies. |
| 35.0–45.2s | `cover` | The insurance itself is thin. At death, the bond pays the value of the units, plus a tenth of a per cent. On a hundred thousand pounds, that is a hundred pounds. |
| 46.7–66.1s | `tax` | So why put an investment inside insurance? Above all, for the tax rules. Each year, he can take out five per cent of what he paid in, with no tax to pay at the time. That lasts for twenty years, and whatever he doesn't use carries forward. But the tax is only put off. When the bond ends, the whole gain counts as income. |
| 68.0–85.4s | `charges` | The costs come out of the unit price. First, the insurer pays tax on what the fund earns: here, a fifth of it. Then comes its own charge, one per cent of the fund a year. Running the fund takes another tenth of a per cent. So a return of five per cent becomes two point eight. |
| 87.7–101.7s | `segments` | Leaving costs nothing. And the bond is really a hundred small ones, all the same. So to take out a larger sum, he can cash in some of them whole, or take a slice of each. The money is the same. The tax can be very different. |
| 104.3–117.3s | `model` | Now, the model. ULB_UK_S is built with modelx, and it has two spaces. Data reads three input files, once. Projection takes a policy number, and projects that bond, month by month. |
| 118.3–136.3s | `month` | Every month runs in the same order. Take the first. The fund earns four hundred and seven pounds, and a fifth of that goes on tax. The insurer's charge takes eighty-four, and the fund's costs, eight. Then four hundred and seventeen goes to the investor. What is left opens the next month. |
| 137.8–160.3s | `split` | But whose money is it? That question shapes the whole model. Withdrawals, cash-ins and death benefits are all paid out of the investor's own units. The tax and the fund's costs only pass through. Count them as income, and the insurer's earnings would look twice as big. What it really earns is its charge. Out of that, it pays its expenses, and the extra tenth of a per cent at death. |
| 161.8–168.4s | `repeat` | The model repeats this until the fund is empty. For this bond, that takes three hundred and fifty-three months. |
| 169.3–191.9s | `life` | Here is that bond over time. He takes out more than the fund earns, so it slowly runs down. After twenty years, he has had his whole hundred thousand back, and forty-one thousand is still invested. But now the allowance is used up, and every further withdrawal counts as income. At age ninety-four, the fund is empty. Had he left the money alone, it would have doubled by age ninety. |
| 193.5–204.1s | `leave` | In the model, few bonds last that long. Some investors die, and many more cash in. After ten years, fewer than half of the bonds are left. After twenty, about one in ten. |
| 205.1–216.6s | `insurer` | So this is what one bond brings the insurer, on average: eight and a half thousand pounds in charges, against one thousand in expenses. The life insurance costs it sixteen pounds. |
| 219.1–238.7s | `what` | What could change that? Move each assumption by half, up and down. Deaths hardly matter: about five per cent either way. Cashing in matters three or four times as much, and so does the fund's return. And what matters most is how much the investor takes out each year. It may be life insurance, but what counts is how long the money stays. |
| 240.1–247.3s | `end` | The unit-linked bond, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

ULB_UK_S is spoken as “U L B, U K S”, and uklib as “U K lib”.

The bond on screen is model point 1, a man of 65 who pays in £100,000 and takes out 5% of it a year. Model point 2, the same
bond with nothing taken out, gives the charges chart, the two ways of taking money out, and the “left alone” line.

Some things on screen are not part of uklib: the unit price of the opening scene, which is made up; what £100,000 grows to at
5% a year before tax and costs; the income tax side of taking money out, which applies the 5% allowance to the model’s values;
and the last results scene. Its ten extra runs of model point 1, with one assumption at a time halved or half as high again, are
made in a temporary copy (see data.py).

The 5% return, the 20% tax on it, the charges and the rates of cashing in are assumptions of uklib.

Figures: `ULB_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
