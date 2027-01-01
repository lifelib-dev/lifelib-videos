# Index-Participation Annuity (Indexpolice): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 38 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–13.8s | `title` | An index-participation annuity, or Indexpolice, builds a pension that can share in the gains of a stock index, but never in its losses. Here is how it works in Germany, and how lifelib models it. |
| 14.8–36.8s | `product` | Take a man of forty. He pays in two thousand four hundred euros a year until he is sixty-seven, almost sixty-five thousand in all. The money is not invested in stocks. It goes into the insurer's own pool. At sixty-seven, it turns into a pension for life, or he takes it as a lump sum. And by then, at least ninety percent of what he has paid in is guaranteed. |
| 38.3–56.1s | `choice` | Every year, his savings earn two things. One percent is guaranteed. On top comes his share of the insurer's profits: here, two and a half percent. And each year, he has a choice. He can take that share as interest. Or he can give it up, and take part in a stock index for a year instead. |
| 57.4–77.1s | `cap` | The index counts month by month. A rise counts only up to a cap, here three percent. A fall counts in full. Then the twelve months are added up. In the ninth year of this example, that makes eight point nine percent on his savings, over seventeen hundred euros. Taken as interest, his share would have been less than five hundred. |
| 79.1–99.5s | `trap` | But look at the year after. The index ends more than six percent higher. Yet its best months count for only three percent each, and its bad ones in full. Added up, they come to less than zero. The index went up, and he gets nothing. But he loses nothing, either. Earlier gains are locked in. All he has missed is the interest, about six hundred euros. |
| 101.4–121.6s | `price` | So who sets the cap? The insurer spends his share of the profits on options, and the cap is as high as that money can buy. More profit means a higher cap. Wilder markets mean a lower one. So it changes every year, and he sees it before he chooses. Some insurers have no cap. They credit a part of the index's whole year instead. |
| 123.4–136.1s | `leave` | If he leaves early, he gets his savings, less two percent. If he dies, his family gets them, but never less than half of all the premiums he had planned to pay. Either way, the index year still running pays nothing. |
| 137.6–150.9s | `model` | Now, the model. Index_DE_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 151.8–174.2s | `year` | Take the ninth year again. It opens with nineteen thousand four hundred euros. The premium goes in, less its charge. The yearly charge comes out, and the guaranteed one percent goes in. Then the model caps the twelve months, adds them up, and credits eight point nine percent of the opening amount. The year closes at twenty-three thousand six hundred. And the credit joins the guarantee. |
| 175.7–187.9s | `clocks` | So the savings move once a year. But people can leave, or die, in any month. So the model runs on two clocks: twenty-seven years for the savings, and three hundred and twenty-four months for the contracts. |
| 188.8–209.3s | `life` | Here is the whole contract, in the example market that comes with the model. The index pays in six of the first thirteen years. Then come fourteen years with nothing, although the index rises in six of them. At sixty-seven, he has seventy-three thousand five hundred euros. With interest every year, he would have had ninety-five thousand. |
| 211.2–235.5s | `random` | So is the index a bad choice? One market can't tell. Here are a thousand random ones, with the model's own assumptions. The example turns out to be a very unlucky one: only eight do worse. In almost two years out of three, the index pays nothing. But its good years pay more. Over all the years, it averages two point nine percent, against two and a half as interest. At sixty-seven, it is ahead in fifty-seven markets out of a hundred. |
| 237.2–247.1s | `caps` | And that depends on the cap. Half a point lower, and the index is ahead in only about a quarter of them. Half a point higher, and it is ahead in about four out of five. |
| 249.3–266.2s | `cash` | Last, the insurer's cash flows. Premiums come in for twenty-seven years, fewer each year, as people leave. Only about four in ten are still there at sixty-seven. But they take two thirds of everything that the insurer pays its customers, all in the very last month. |
| 267.1–274.4s | `end` | The Indexpolice, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken as “D E lib”, Index_DE_S as “index, D E S”, and Indexpolice as “index po-LEE-suh”, as in German.

The contract on screen is model point 1: a man of 40 who pays in €2,400 a year until 67, and takes the index every year. Two more contracts run as delib ships them: the same one with interest every year (model point 11), and the same one with 60% of the index’s whole year instead of a cap (model point 2).

The example market is delib’s own, `eqidx_vol17` of `index_return_table.csv`: monthly returns drawn at random, with a mean of 0.6% and a standard deviation of 5%. Only its years 9 and 10 are set by hand, as delib’s worked examples of a good year and of one in which the index rises and pays nothing. The whole is an unlucky draw, as only 8 of the thousand random markets end lower.

Three things on screen are not part of delib: the market of the opening and of the cover image, which is made up; the thousand random markets; and the caps of 2.5% and 3.5%. `data.py` draws the random markets with the mean and the swings of delib’s example, and runs model point 1 on each of them, in memory only. None is picked: market k comes from the random seed k.

The cap of 3% and the profit share of 2.5% are delib’s assumptions. Its technical notes say that the two do not quite fit together: at these swings, 2.5% would buy a cap somewhat above 3%. The scene about the caps says so too, and shows how much a higher cap is worth.

That about half of all index years in Germany have paid nothing so far comes from the yearly survey of the Institut für Vorsorge und Finanzplanung (IVFP), as reported on 3 February 2026: https://www.cash-online.de/a/ivfp-analyse-2026-50-prozent-der-vermittler-beraten-nicht-mehr-zu-indexpolicen-711129/

Figures: `Index_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
