# Long-Term Care Insurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 25 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.1s | `title` | Long-term care insurance pays when someone can no longer manage daily life alone. Here is how it works in South Korea, and how lifelib models it. |
| 11.1–33.2s | `grades` | In South Korea, a public committee decides who needs care. Applicants are visited, scored, and given a grade: from one, the most severe, to five, and one more for mild dementia. The public scheme then pays for most of their care, at home or in a nursing home. Private insurance adds cash. It looks at one thing only: has the committee given grade one or two? |
| 34.1–56.4s | `pays` | Take a man of forty. If he is ever given grade one or two, he gets ten million won, once, and his premiums stop. Monthly payments begin too: five hundred thousand won at grade one, three hundred thousand at grade two. The first twelve are guaranteed. After that, each anniversary asks one question: is he still alive? If so, twelve more follow, for up to ten years. |
| 57.3–78.9s | `price` | For this, he pays five thousand six hundred won a month. He pays for twenty years, and is covered for fifty. Most of each premium goes into a reserve, for the late years. If he stops paying in those twenty years, he gets none of it back, and that keeps the price low. After that, he can cancel for half. And if he dies without a claim, his family receives the whole reserve. |
| 79.8–93.2s | `model` | Now, the model. LTC_KR_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 94.1–111.7s | `count` | How likely is grade one or two? The public scheme counts everyone who holds a grade. Among men, the share doubles about every five years: from two in a hundred in their late sixties, to twenty-nine past eighty-five. But of all who hold a grade, only about one in eight has grade one or two. |
| 112.7–135.3s | `flow` | Still, that is a count, and the model needs a flow: how many get there each year. Think of two pools. In the first are people with a lighter grade. When they get worse, they move on to the second: grade one or two. And there, people die at three times the usual rate. The published count gives the two levels. The model works out the flows behind them, and assumes that one in five comes straight from good health. |
| 136.2–148.4s | `month` | Every month runs in the same order. Take a hundred thousand of these policies, forty years on. The men are eighty now. About forty-one and a half thousand are left, and nobody pays premiums any more. |
| 149.3–172.2s | `steps` | Running costs go out. The committee gives about eight of the men grade one or two: ten million won each. Then come the monthly payments. Each month's newcomers are a group of their own. The model looks back over a hundred and twenty groups, and pays everyone who was alive at the last anniversary. Next, the deaths: the families receive the reserve. And last, those who cancel, for half. |
| 174.1–179.7s | `repeat` | What is left opens the next month. And so on, for six hundred months, until he turns ninety. |
| 180.7–184.8s | `thousand` | Now follow a thousand of these policies, from the first day to the last. |
| 187.4–208.1s | `fates` | Almost a third stop paying in the first twenty years, and get nothing back. Another hundred and twelve cancel later. Three hundred and thirty-eight die, and leave the reserve to their families. Two hundred reach ninety, and the cover ends. Only twenty-seven are ever given grade one or two. Yet they receive two thirds of all the money paid to customers. |
| 209.6–228.2s | `cash` | For twenty years, premiums come in. For the next thirty, money only goes out, and more than half of that after eighty. In all, the insurer pays out almost half as much again as it takes in. Interest closes the gap. At two percent a year, a premium paid at forty-five has more than doubled by eighty-five. |
| 229.1–251.6s | `rules` | But the lines between the grades are drawn by the government. It lowered the entry line twice, in 2012 and 2013, so that more people would get a grade. Suppose the line for grade two were lower too: at seventy points, not seventy-five. Claims would cost almost sixty percent more, and the insurer could not raise the price. A model like this one puts a number on that risk. |
| 253.3–260.9s | `end` | Long-term care insurance, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

LTC_KR_S is spoken letter by letter, “L T C, K R S”, and krlib as “K R lib”. The currency won is said “wahn”, so that it is not heard as “one”.

The policy on screen is model point 1. In the last scene, `data.py` moves the line for grade 2 from 75 to 70 points in a temporary copy of the model, which gives it a third of grade 3, as if the scores were spread evenly from 60 to 75. krlib does not ship that run.

The share of men who hold a grade, and the number of people with each grade, are the public scheme's count for the end of 2024, as in krlib's `product-spec.md`. That people with grade 1 or 2 die at three times the usual rate, and that one in five of them comes straight from good health, are krlib's assumptions. The interest of 2% a year is a pricing rate that one insurer has published.

Two facts are not in krlib and were checked on 1 January 2027. The committee that decides on a grade has 15 members (the public scheme's own page, longtermcare.or.kr). The entry line went from 55 to 53 points in July 2012, and to 51 in July 2013 (the amendments of the long-term care act's decree).

The people who stand above the scale of points are an illustration. The thousand policies are drawn one by one so that their numbers follow the model's expected counts.

Figures: `LTC_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
