# Results

Exact match in %, SG.NOM excluded. CI: 95% bootstrap over lemmas. Hard = lemmas with a spelling or harmony tag.

## dev (250 lemmas, 2942 items)

| System | Acc. | 95% CI | Runs | Std | Stable | Paradigms | Easy | Hard | SG | PL |
|---|---|---|---|---|---|---|---|---|---|---|
| copy | 0.0 | 0.0 to 0.0 | 1 | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| suffix_table[seed_10] | 54.5 | 49.0 to 60.2 | 1 | 0.0 | 100.0 | 46.0 | 53.6 | 59.7 | 65.3 | 43.2 |
| rule_table[none] | 63.5 | 58.3 to 68.6 | 1 | 0.0 | 100.0 | 51.2 | 62.9 | 66.8 | 74.3 | 52.3 |
| agent[qwen3-8b, no loop] | 70.8 | 65.3 to 76.3 | 3 | 0.0 | 100.0 | 68.0 | 70.1 | 75.4 | 73.6 | 68.0 |
| agent[gpt-5.1-2025-11-13] | 74.2 | 69.6 to 78.8 | 1 | 0.0 | 100.0 | 37.2 | 74.7 | 71.4 | 68.1 | 80.6 |
| agent[qwen3-8b] | 74.9 | 69.9 to 79.5 | 3 | 0.0 | 100.0 | 58.8 | 75.0 | 74.2 | 76.9 | 72.8 |
| suffix_table[seed_25] | 75.0 | 69.6 to 80.3 | 1 | 0.0 | 100.0 | 73.6 | 75.2 | 74.0 | 77.6 | 72.3 |
| suffix_table[seed_100] | 86.6 | 82.5 to 90.5 | 1 | 0.0 | 100.0 | 84.8 | 86.4 | 88.1 | 87.7 | 85.4 |
| agent[gpt-5.1-2025-11-13, no loop] | 90.0 | 87.7 to 92.1 | 1 | 0.0 | 100.0 | 58.0 | 90.2 | 88.8 | 88.3 | 91.7 |
| rule_table[expert] | 98.9 | 97.6 to 99.8 | 1 | 0.0 | 100.0 | 98.4 | 99.2 | 97.1 | 99.7 | 98.1 |
| suffix_table[seed_all] | 99.3 | 98.3 to 99.9 | 1 | 0.0 | 100.0 | 98.0 | 99.4 | 98.3 | 99.1 | 99.5 |
| rule_table[reference] | 99.6 | 98.8 to 100.0 | 1 | 0.0 | 100.0 | 99.6 | 100.0 | 97.1 | 99.7 | 99.5 |
| rules | 99.6 | 98.8 to 100.0 | 1 | 0.0 | 100.0 | 99.6 | 100.0 | 97.1 | 99.7 | 99.5 |

## test (500 lemmas, 5891 items)

| System | Acc. | 95% CI | Runs | Std | Stable | Paradigms | Easy | Hard | SG | PL |
|---|---|---|---|---|---|---|---|---|---|---|
| copy | 0.0 | 0.0 to 0.0 | 1 | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| suffix_table[seed_10] | 55.0 | 51.2 to 59.0 | 1 | 0.0 | 100.0 | 46.2 | 54.1 | 60.5 | 64.7 | 45.0 |
| rule_table[none] | 62.5 | 58.9 to 66.1 | 1 | 0.0 | 100.0 | 50.2 | 61.3 | 69.3 | 73.1 | 51.5 |
| llama3.1-8b[0-shot] | 67.2 | 64.6 to 69.7 | 1 | 0.0 | 100.0 | 11.6 | 68.7 | 58.4 | 61.8 | 72.7 |
| agent[qwen3-8b, no loop] | 70.4 | 66.6 to 74.2 | 3 | 0.0 | 100.0 | 66.6 | 69.7 | 74.8 | 73.2 | 67.6 |
| suffix_table[seed_25] | 72.1 | 68.3 to 75.9 | 1 | 0.0 | 100.0 | 70.2 | 71.1 | 78.3 | 74.9 | 69.2 |
| agent[qwen3-8b] | 73.1 | 69.5 to 76.6 | 3 | 0.0 | 100.0 | 56.6 | 73.2 | 72.7 | 75.7 | 70.5 |
| agent[gpt-5.1-2025-11-13] | 73.6 | 70.3 to 76.8 | 1 | 0.0 | 100.0 | 36.2 | 73.3 | 75.4 | 66.9 | 80.6 |
| qwen3-8b[0-shot] | 75.4 | 72.9 to 77.7 | 1 | 0.0 | 100.0 | 22.4 | 75.8 | 72.8 | 72.5 | 78.3 |
| suffix_table[seed_100] | 84.8 | 81.7 to 87.8 | 1 | 0.0 | 100.0 | 82.8 | 85.0 | 83.6 | 85.6 | 84.0 |
| llama3.1-8b[5-shot] | 85.8 | 83.7 to 87.7 | 1 | 0.0 | 100.0 | 47.6 | 85.7 | 86.4 | 79.9 | 91.9 |
| agent[gpt-5.1-2025-11-13, no loop] | 88.4 | 86.6 to 90.1 | 1 | 0.0 | 100.0 | 56.0 | 89.9 | 79.6 | 87.3 | 89.6 |
| qwen3-8b[5-shot] | 88.8 | 86.9 to 90.5 | 1 | 0.0 | 100.0 | 54.2 | 88.9 | 88.6 | 83.9 | 94.0 |
| rule_table[expert] | 97.9 | 96.9 to 98.9 | 1 | 0.0 | 100.0 | 96.6 | 98.4 | 95.1 | 99.7 | 96.1 |
| suffix_table[seed_all] | 98.1 | 96.9 to 99.0 | 1 | 0.0 | 100.0 | 96.4 | 98.5 | 96.0 | 98.1 | 98.1 |
| gpt-5[5-shot] | 99.4 | 98.8 to 99.9 | 1 | 0.0 | 100.0 | 97.6 | 99.3 | 100.0 | 99.3 | 99.5 |
| gpt-5[0-shot] | 99.6 | 99.1 to 99.9 | 1 | 0.0 | 100.0 | 98.0 | 99.8 | 98.5 | 99.6 | 99.6 |
| rule_table[reference] | 99.8 | 99.4 to 100.0 | 1 | 0.0 | 100.0 | 99.8 | 100.0 | 98.6 | 99.8 | 99.8 |
| rules | 99.8 | 99.4 to 100.0 | 1 | 0.0 | 100.0 | 99.8 | 100.0 | 98.6 | 99.8 | 99.8 |

## nonce (108 lemmas, 1404 items)

| System | Acc. | 95% CI | Runs | Std | Stable | Paradigms | Easy | Hard | SG | PL |
|---|---|---|---|---|---|---|---|---|---|---|
| copy | 0.0 | 0.0 to 0.0 | 1 | 0.0 | 100.0 | 0.0 | 0.0 |  | 0.0 | 0.0 |
| rule_table[none] | 45.3 | 37.9 to 52.7 | 1 | 0.0 | 100.0 | 25.9 | 45.3 |  | 55.9 | 36.2 |
| suffix_table[seed_10] | 45.7 | 37.2 to 54.5 | 1 | 0.0 | 100.0 | 33.3 | 45.7 |  | 50.5 | 41.7 |
| qwen3-8b[0-shot] | 51.3 | 44.2 to 58.2 | 1 | 0.0 | 100.0 | 13.0 | 51.3 |  | 48.0 | 54.1 |
| llama3.1-8b[0-shot] | 52.6 | 46.4 to 58.8 | 1 | 0.0 | 100.0 | 2.8 | 52.6 |  | 51.7 | 53.4 |
| agent[qwen3-8b, no loop] | 55.1 | 46.6 to 63.7 | 3 | 0.0 | 100.0 | 45.4 | 55.1 |  | 59.9 | 50.9 |
| suffix_table[seed_25] | 55.6 | 47.0 to 64.1 | 1 | 0.0 | 100.0 | 47.2 | 55.6 |  | 59.0 | 52.8 |
| agent[qwen3-8b] | 71.9 | 64.8 to 78.6 | 3 | 0.0 | 100.0 | 38.9 | 71.9 |  | 76.9 | 67.6 |
| llama3.1-8b[5-shot] | 77.3 | 70.8 to 83.2 | 1 | 0.0 | 100.0 | 44.4 | 77.3 |  | 75.0 | 79.2 |
| suffix_table[seed_100] | 78.3 | 70.3 to 85.3 | 1 | 0.0 | 100.0 | 75.0 | 78.3 |  | 80.1 | 76.9 |
| agent[gpt-5.1-2025-11-13] | 78.8 | 72.4 to 84.9 | 1 | 0.0 | 100.0 | 35.2 | 78.8 |  | 71.3 | 85.2 |
| qwen3-8b[5-shot] | 80.3 | 74.1 to 86.0 | 1 | 0.0 | 100.0 | 43.5 | 80.3 |  | 78.2 | 82.0 |
| agent[gpt-5.1-2025-11-13, no loop] | 85.9 | 82.3 to 89.2 | 1 | 0.0 | 100.0 | 41.7 | 85.9 |  | 88.9 | 83.3 |
| suffix_table[seed_all] | 93.8 | 89.4 to 98.0 | 1 | 0.0 | 100.0 | 90.7 | 93.8 |  | 94.1 | 93.5 |
| rule_table[expert] | 96.2 | 93.4 to 98.4 | 1 | 0.0 | 100.0 | 89.8 | 96.2 |  | 99.4 | 93.5 |
| gpt-5[5-shot] | 98.4 | 96.1 to 99.6 | 1 | 0.0 | 100.0 | 92.6 | 98.4 |  | 97.7 | 98.9 |
| gpt-5[0-shot] | 98.6 | 96.5 to 99.8 | 1 | 0.0 | 100.0 | 93.5 | 98.6 |  | 98.1 | 99.1 |
| rule_table[reference] | 100.0 | 100.0 to 100.0 | 1 | 0.0 | 100.0 | 100.0 | 100.0 |  | 100.0 | 100.0 |
| rules | 100.0 | 100.0 to 100.0 | 1 | 0.0 | 100.0 | 100.0 | 100.0 |  | 100.0 | 100.0 |

## Process (means over runs)

| System | Runs | Iterations | Model calls | Tool calls | Failed | Tokens | Rules | Seed acc. first / best / final |
|---|---|---|---|---|---|---|---|---|
| agent[gpt-5.1-2025-11-13] | 1 | 12 | 12 | 14 | 14% | 35888 | 77.0 | 46.3 / 91.3 / 81.3 |
| agent[gpt-5.1-2025-11-13, no loop] | 1 | 1 | 1 | 2 | 0% | 2463 |  |  |
| agent[qwen3-8b] | 3 | 4 | 4 | 4 | 50% | 8380 | 91.0 | 72.4 / 72.4 / 72.4 |
| agent[qwen3-8b, no loop] | 3 | 1 | 1 | 2 | 0% | 699 |  |  |

## Iterations of gpt-5.1-2025-11-13_run0

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| 1 | аоуұы | әөүеіи | аеёиоуыіөүяюәбвгғдъжзйлрмнң пфсчцтшщхһ қ к | 46.3 | 53.1 |
| 2 | аоуұы | әөүеіи | аәеёиоуыіөүяюйлрмнң бвгғдъжз пфсчцтшщхһ қ к | 63.3 | 66.9 |
| 3 | аоуұы | әөүеіи | аәеёиоуыіөүяюърй злмн бвгғдж пфсчцтшщхһ қ к ң | 91.3 | 74.2 |
| 4 | аоуұы | әөүеіи | аәеёиоуыіөүяю йлрмнң з бвгғдъж пфсчцтшщхһк қ | 83.6 | 78.8 |
| 5 | аоуұы | әөүеіи | аәеёиоуыіөүяюърй лмн з бвгғдж пфсчцтшщхһк қ ң | 87.8 | 81.1 |
| 6 | аоуұы | әөүеіи | аәеёиоуыіөүяю рлй м н з бвгғдж пфсчцтшщхһ қ к ң | 73.6 | 75.3 |
| 7 | аоуұы | әөүеіи | аәеёиоуыіөүяюърй злн м бвгғдж пфсчцтшщхһ қ к ң | 88.8 | 74.4 |
| 8 | аоуұы | әөүеіи | аәеёиоуыіөүяюърймн л з бвгғдж пфсчцтшщхһ қ к ң | 81.3 | 68.8 |
| saved | аоуұы | әөүеіи | аәеёиоуыіөүяюърй злмн бвгғдж пфсчцтшщхһ қ к ң | 91.3 | 74.2 |

Notes of the agent: Saved by the loop, not by the model.

## Iterations of gpt-5.1-2025-11-13_run0_noloop

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| saved | аоұуы | әеёиіөүэюя | аәеёиіоуыөұүэюя бвгғдъжзлмнңрйь пфкқстхһцчшщ | 84.6 | 90.0 |

Notes of the agent: Working only from general knowledge of Kazakh phonology (no access to the seed), I assume:

1. Vowel harmony
- Back vowels: а, о, ұ, у, ы. I include у as back (Kazakh /u, ʊw/ historically back; it does not co-occur with front vowels in native roots). The duplication of ы/і in the fields is just to ensure they are covered; the intended sets are:
  • back_vowels: а, о, ұ, у, ы
  • front_vowels: ә, е, ө, ü (ү), і, и, э plus the Russian front-like letters ё, ю, я, which I tentatively treat as front for harmony.

2. Plural and case allomorphy
The main alternations in native Kazakh suffixes are:
- Initial consonant of suffix: л ~ д ~ т (e.g. plural -лар/-лер, -дар/-дер, -тар/-тер; locative -да/-де, -та/-те, etc.).
- Harmony of the suffix vowel: back vs front, determined by the last vowel of the stem.
- The choice between l/d/t is conditioned largely by the last segment of the stem (vowel vs type of consonant).

3. Final segment classes ("classes" field)
I propose three practical classes that would drive the choice of suffix-initial consonant for plurals and cases:

Class 1: Vowel-final stems – use -лар/-лер type.
- Letters: а ә е ё и і о у ы ө ұ ү э ю я
- Rationale: In native Kazakh, vowel-final stems typically take -лар/-лер for plural (e.g. бала-лар, қала-лар). For case suffixes with initial consonant, the pattern generally matches the "vowel/sonorant" behaviour, but for the plural specifically there is a special -лар/-лер series after vowels.

Class 2: "Voiced or sonorant" consonant-final stems – use -дар/-дер type.
- Letters: б в г ғ д ж з л м н ң р й ъ ь
- Rationale:
  • Voiced obstruents: б, в, г, ғ, д, ж, з prefer a voiced suffix-initial [d] rather than [t].
  • Sonorants: л, м, н, ң, р, й pattern with voiced context in plural and many case suffixes (e.g. адам-дар, ауыл-дар, ән-дер).
  • Russian signs ъ, ь are included here as they are orthographic only and do not change voicing; effectively they allow the preceding segment to condition the suffix, but for a simple letter-based model they can safely be grouped with voiced/neutral symbols.

Class 3: "Voiceless" consonant-final stems – use -тар/-тер type.
- Letters: п ф к қ с т х һ ц ч ш щ
- Rationale: These are voiceless obstruents or affricates; they condition a voiceless initial in the suffix (plural -тар/-тер, locative -та/-те, etc.).

4. Coverage of letters not typically Kazakh
- ф, х, һ, ц, ч, щ come from Russian/other loans but behave phonologically as voiceless obstruents for suffix alternations, so they are in the voiceless class.
- ё, ю, я are treated as front-vowel letters for harmony, consistent with their /jo, ju, ja/ realization and general Turkic tendencies in loans spelled with these.

5. Expected mapping to suffixes (informal)
- If the last vowel is in back_vowels, use back suffix vowels (-лар/-дар/-тар, -да/-та, etc.).
- If the last vowel is in front_vowels, use front suffix vowels (-лер/-дер/-тер, -де/-те, etc.).
- If the last letter is in Class 1 (vowel), use the -лар/-лер series of plural.
- If the last letter is in Class 2 (voiced/sonorant), use the -дар/-дер series.
- If the last letter is in Class 3 (voiceless), use the -тар/-тер series.

6. Doubts / edge cases
- The exact treatment of и and у in the harmony sets can be subtle (historically diphthongs), but in a purely orthographic model they must be forced into either front or back; I follow the usual pedagogical rule: и = front, у = back.
- For ъ and ь, a more phonologically accurate implementation would ignore them and look to the preceding vowel or consonant; here they are simply parked in the voiced/neutral class as a technical compromise.
- Some loans with я, ю, ё may not strictly follow native harmony, but treating them as front is the least misleading default without seed data.

Without access to the actual seed and testing tools, this is my best phonologically motivated grouping that should work reasonably well for native Kazakh vocabulary and many loans.

## Iterations of qwen3-8b_run0

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| 1 | аыұ | еіүө | злмнрс кқ тфх дгжчш вбп йц һ аеиоуыөүә | 72.4 | 74.9 |
| saved | аыұ | еіүө | злмнрс кқ тфх дгжчш вбп йц һ аеиоуыөүә | 72.4 | 74.9 |

Notes of the agent: Saved by the loop, not by the model.

## Iterations of qwen3-8b_run0_noloop

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| saved | аоуұү | әеыіэ | б в г ғ д ж з к қ л м н ң п р с т ф х һ ц ч ш щ ъ ь й | 38.3 | 70.8 |

Notes of the agent: The grouping is based on vowel harmony and the last letter of the word. Back vowels include а, о, у, ұ, ү, and front vowels include ә, е, ы, і, э. The classes are based on the last letter of the word, which determines the suffix used. This grouping covers all letters in the Kazakh alphabet and is consistent with the rules of vowel harmony and suffix application.

## Iterations of qwen3-8b_run1

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| 1 | аыұ | еіүө | злмнрс кқ тфх дгжчш вбп йц һ аеиоуыөүә | 72.4 | 74.9 |
| saved | аыұ | еіүө | злмнрс кқ тфх дгжчш вбп йц һ аеиоуыөүә | 72.4 | 74.9 |

Notes of the agent: Saved by the loop, not by the model.

## Iterations of qwen3-8b_run1_noloop

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| saved | аоуұү | әеыіэ | б в г ғ д ж з к қ л м н ң п р с т ф х һ ц ч ш щ ъ ь й | 38.3 | 70.8 |

Notes of the agent: The grouping is based on vowel harmony and the last letter of the word. Back vowels include а, о, у, ұ, ү, and front vowels include ә, е, ы, і, э. The classes are based on the last letter of the word, which determines the suffix used. This grouping covers all letters in the Kazakh alphabet and is consistent with the rules of vowel harmony and suffix application.

## Iterations of qwen3-8b_run2

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| 1 | аыұ | еіүө | злмнрс кқ тфх дгжчш вбп йц һ аеиоуыөүә | 72.4 | 74.9 |
| saved | аыұ | еіүө | злмнрс кқ тфх дгжчш вбп йц һ аеиоуыөүә | 72.4 | 74.9 |

Notes of the agent: Saved by the loop, not by the model.

## Iterations of qwen3-8b_run2_noloop

| Test | Back | Front | Classes | Seed, held out | Dev |
|---|---|---|---|---|---|
| saved | аоуұү | әеыіэ | б в г ғ д ж з к қ л м н ң п р с т ф х һ ц ч ш щ ъ ь й | 38.3 | 70.8 |

Notes of the agent: The grouping is based on vowel harmony and the last letter of the word. Back vowels include а, о, у, ұ, ү, and front vowels include ә, е, ы, і, э. The classes are based on the last letter of the word, which determines the suffix used. This grouping covers all letters in the Kazakh alphabet and is consistent with the rules of vowel harmony and suffix application.

## Accuracy per reference rule, test

| Rule | n | copy | suffix_table[seed_10] | rule_table[none] | llama3.1-8b[0-shot] | agent[qwen3-8b, no loop] | suffix_table[seed_25] | agent[qwen3-8b] | agent[gpt-5.1-2025-11-13] | qwen3-8b[0-shot] | suffix_table[seed_100] | llama3.1-8b[5-shot] | agent[gpt-5.1-2025-11-13, no loop] | qwen3-8b[5-shot] | rule_table[expert] | suffix_table[seed_all] | gpt-5[5-shot] | gpt-5[0-shot] | rule_table[reference] | rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ABL-01 | 644 | 0.0 | 55.6 | 60.1 | 78.6 | 74.8 | 77.2 | 80.3 | 87.0 | 86.5 | 88.0 | 93.5 | 92.4 | 92.4 | 97.5 | 97.8 | 99.5 | 99.5 | 99.8 | 99.8 |
| ABL-02 | 64 | 0.0 | 51.6 | 62.5 | 56.2 | 60.9 | 64.1 | 7.8 | 4.7 | 85.9 | 76.6 | 21.9 | 4.7 | 68.8 | 100.0 | 87.5 | 96.9 | 96.9 | 100.0 | 100.0 |
| ABL-03 | 205 | 0.0 | 56.1 | 56.1 | 82.0 | 55.1 | 56.1 | 56.1 | 56.1 | 71.2 | 73.2 | 82.9 | 98.5 | 77.6 | 99.5 | 99.0 | 98.0 | 100.0 | 99.5 | 99.5 |
| ACC-01 | 147 | 0.0 | 49.0 | 98.6 | 55.8 | 98.6 | 98.6 | 98.6 | 0.0 | 66.7 | 98.6 | 91.8 | 34.0 | 95.9 | 98.6 | 100.0 | 98.6 | 100.0 | 100.0 | 100.0 |
| ACC-02 | 561 | 0.0 | 50.1 | 50.3 | 59.0 | 67.9 | 70.1 | 75.4 | 85.2 | 66.7 | 84.3 | 79.3 | 91.3 | 83.8 | 97.1 | 97.1 | 99.6 | 99.6 | 99.8 | 99.8 |
| ACC-03 | 205 | 0.0 | 56.1 | 56.1 | 69.8 | 55.1 | 56.1 | 56.1 | 56.1 | 82.0 | 73.2 | 70.2 | 98.5 | 76.6 | 99.5 | 99.0 | 99.5 | 100.0 | 99.5 | 99.5 |
| DAT-01 | 708 | 0.0 | 56.5 | 60.6 | 71.5 | 74.6 | 76.3 | 81.8 | 88.1 | 74.0 | 87.6 | 88.3 | 92.9 | 90.4 | 97.7 | 97.7 | 99.4 | 99.2 | 99.9 | 99.9 |
| DAT-02 | 205 | 0.0 | 56.1 | 56.1 | 66.3 | 55.1 | 56.1 | 56.1 | 56.1 | 90.7 | 73.2 | 75.6 | 98.5 | 89.3 | 99.5 | 99.0 | 99.5 | 100.0 | 99.5 | 99.5 |
| GEN-01 | 211 | 0.0 | 48.3 | 87.7 | 46.9 | 86.7 | 88.2 | 69.7 | 0.0 | 70.6 | 93.8 | 80.6 | 23.7 | 84.8 | 99.1 | 99.1 | 99.5 | 99.1 | 100.0 | 100.0 |
| GEN-02 | 497 | 0.0 | 48.1 | 48.3 | 30.2 | 67.4 | 70.4 | 72.6 | 83.3 | 71.6 | 84.5 | 86.7 | 90.3 | 93.0 | 96.8 | 97.2 | 99.6 | 99.4 | 99.8 | 99.8 |
| GEN-03 | 205 | 0.0 | 56.1 | 56.1 | 11.7 | 55.1 | 56.1 | 56.1 | 56.1 | 72.7 | 73.2 | 66.3 | 98.5 | 70.7 | 99.5 | 99.0 | 99.5 | 99.0 | 99.5 | 99.5 |
| INST-01 | 692 | 0.0 | 67.2 | 80.6 | 73.1 | 80.6 | 81.6 | 82.4 | 88.4 | 61.1 | 90.5 | 92.8 | 93.8 | 91.5 | 97.7 | 98.8 | 99.6 | 99.9 | 99.9 | 99.9 |
| INST-02 | 16 | 0.0 | 100.0 | 100.0 | 93.8 | 87.5 | 100.0 | 0.0 | 0.0 | 43.8 | 100.0 | 93.8 | 0.0 | 87.5 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| INST-03 | 205 | 0.0 | 56.1 | 56.1 | 72.2 | 55.1 | 56.1 | 56.1 | 56.1 | 55.1 | 81.5 | 76.1 | 100.0 | 81.0 | 100.0 | 100.0 | 99.5 | 100.0 | 100.0 | 100.0 |
| LOC-01 | 708 | 0.0 | 56.5 | 60.6 | 83.8 | 74.6 | 76.3 | 81.8 | 88.1 | 84.5 | 87.6 | 92.9 | 92.9 | 94.2 | 97.7 | 97.7 | 99.6 | 99.7 | 99.9 | 99.9 |
| LOC-02 | 205 | 0.0 | 56.1 | 56.1 | 75.1 | 55.1 | 56.1 | 56.1 | 56.1 | 88.8 | 73.2 | 83.4 | 98.5 | 91.2 | 99.5 | 99.0 | 98.5 | 100.0 | 99.5 | 99.5 |
| NOM-01 | 413 | 0.0 | 45.0 | 67.6 | 87.4 | 67.6 | 69.2 | 70.5 | 80.6 | 86.2 | 84.0 | 93.2 | 89.6 | 94.9 | 96.1 | 98.1 | 99.5 | 99.8 | 99.8 | 99.8 |
| PL-01 | 1253 | 0.0 | 48.0 | 61.5 | 78.5 | 84.9 | 87.7 | 79.3 | 99.4 | 79.0 | 95.0 | 94.7 | 78.2 | 95.8 | 91.6 | 98.9 | 99.4 | 99.2 | 100.0 | 100.0 |
| PL-02 | 595 | 0.0 | 65.9 | 59.7 | 69.9 | 67.1 | 68.2 | 91.8 | 98.8 | 69.4 | 88.2 | 93.3 | 97.6 | 88.6 | 100.0 | 96.5 | 100.0 | 100.0 | 100.0 | 100.0 |
| PL-03 | 1043 | 0.0 | 29.5 | 34.7 | 67.4 | 47.0 | 47.7 | 47.7 | 47.7 | 82.6 | 68.5 | 87.7 | 98.7 | 94.9 | 99.3 | 98.0 | 99.3 | 99.8 | 99.3 | 99.3 |
| STR-03 | 2478 | 0.0 | 45.0 | 48.8 | 70.3 | 67.6 | 69.2 | 70.5 | 80.6 | 77.0 | 84.0 | 91.7 | 89.6 | 93.9 | 96.1 | 98.1 | 99.5 | 99.6 | 99.8 | 99.8 |
| VH-back | 3445 | 0.0 | 60.9 | 74.4 | 69.3 | 70.8 | 74.1 | 73.6 | 74.2 | 80.4 | 88.6 | 87.9 | 85.5 | 92.0 | 97.2 | 99.1 | 99.6 | 99.4 | 100.0 | 100.0 |
| VH-front | 1946 | 0.0 | 37.8 | 36.3 | 61.8 | 67.1 | 66.1 | 70.8 | 71.3 | 71.6 | 76.3 | 82.1 | 91.4 | 83.8 | 98.7 | 95.8 | 99.0 | 99.8 | 99.4 | 99.4 |

## Error types, test (wrong items per run)

| System | consonant | copy_lemma | empty | harmony | harmony+consonant | other_suffix | stem_changed | wrong_slot |
|---|---|---|---|---|---|---|---|---|
| copy | 0 | 5891 | 0 | 0 | 0 | 0 | 0 | 0 |
| suffix_table[seed_10] | 1180 | 0 | 0 | 616 | 853 | 0 | 0 | 0 |
| rule_table[none] | 793 | 0 | 0 | 1010 | 408 | 0 | 0 | 0 |
| llama3.1-8b[0-shot] | 106 | 67 | 0 | 64 | 0 | 942 | 671 | 83 |
| agent[qwen3-8b, no loop] | 931 | 0 | 0 | 448 | 362 | 0 | 0 | 0 |
| suffix_table[seed_25] | 793 | 0 | 0 | 441 | 408 | 0 | 0 | 0 |
| agent[qwen3-8b] | 1485 | 0 | 0 | 53 | 46 | 0 | 0 | 0 |
| agent[gpt-5.1-2025-11-13] | 1507 | 0 | 0 | 32 | 14 | 0 | 0 | 0 |
| qwen3-8b[0-shot] | 52 | 234 | 75 | 21 | 0 | 472 | 214 | 382 |
| suffix_table[seed_100] | 320 | 0 | 0 | 425 | 148 | 0 | 0 | 0 |
| llama3.1-8b[5-shot] | 94 | 25 | 0 | 80 | 0 | 397 | 171 | 70 |
| agent[gpt-5.1-2025-11-13, no loop] | 583 | 0 | 0 | 95 | 4 | 0 | 0 | 0 |
| qwen3-8b[5-shot] | 105 | 23 | 1 | 28 | 0 | 327 | 92 | 81 |
| rule_table[expert] | 109 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| suffix_table[seed_all] | 6 | 0 | 0 | 104 | 2 | 0 | 0 | 0 |
| gpt-5[5-shot] | 2 | 0 | 12 | 0 | 0 | 3 | 18 | 0 |
| gpt-5[0-shot] | 3 | 0 | 0 | 12 | 2 | 5 | 2 | 0 |
| rule_table[reference] | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| rules | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |

## Accuracy per reference rule, nonce

| Rule | n | copy | rule_table[none] | suffix_table[seed_10] | qwen3-8b[0-shot] | llama3.1-8b[0-shot] | agent[qwen3-8b, no loop] | suffix_table[seed_25] | agent[qwen3-8b] | llama3.1-8b[5-shot] | suffix_table[seed_100] | agent[gpt-5.1-2025-11-13] | qwen3-8b[5-shot] | agent[gpt-5.1-2025-11-13, no loop] | suffix_table[seed_all] | rule_table[expert] | gpt-5[5-shot] | gpt-5[0-shot] | rule_table[reference] | rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ABL-01 | 180 | 0.0 | 43.9 | 46.7 | 57.2 | 65.0 | 57.2 | 58.9 | 80.6 | 84.4 | 80.6 | 91.1 | 83.9 | 90.0 | 93.9 | 96.1 | 98.9 | 98.9 | 100.0 | 100.0 |
| ABL-02 | 18 | 0.0 | 33.3 | 22.2 | 55.6 | 16.7 | 38.9 | 33.3 | 0.0 | 5.6 | 61.1 | 0.0 | 50.0 | 0.0 | 66.7 | 100.0 | 83.3 | 83.3 | 100.0 | 100.0 |
| ABL-03 | 18 | 0.0 | 11.1 | 11.1 | 77.8 | 72.2 | 11.1 | 11.1 | 11.1 | 72.2 | 50.0 | 11.1 | 77.8 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| ACC-01 | 18 | 0.0 | 100.0 | 61.1 | 22.2 | 27.8 | 100.0 | 100.0 | 100.0 | 77.8 | 100.0 | 0.0 | 66.7 | 50.0 | 100.0 | 100.0 | 94.4 | 83.3 | 100.0 | 100.0 |
| ACC-02 | 180 | 0.0 | 38.9 | 45.0 | 49.4 | 47.8 | 53.9 | 53.9 | 80.6 | 70.0 | 77.8 | 91.1 | 77.8 | 90.0 | 92.2 | 96.1 | 98.9 | 99.4 | 100.0 | 100.0 |
| ACC-03 | 18 | 0.0 | 11.1 | 11.1 | 72.2 | 50.0 | 11.1 | 11.1 | 11.1 | 66.7 | 50.0 | 11.1 | 66.7 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| DAT-01 | 198 | 0.0 | 44.4 | 47.5 | 47.0 | 54.0 | 58.1 | 58.1 | 82.3 | 80.8 | 79.8 | 91.9 | 81.8 | 90.9 | 92.9 | 96.5 | 98.5 | 99.0 | 100.0 | 100.0 |
| DAT-02 | 18 | 0.0 | 11.1 | 11.1 | 83.3 | 33.3 | 11.1 | 11.1 | 11.1 | 61.1 | 50.0 | 11.1 | 66.7 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| GEN-01 | 36 | 0.0 | 66.7 | 41.7 | 58.3 | 33.3 | 69.4 | 66.7 | 50.0 | 72.2 | 86.1 | 0.0 | 75.0 | 25.0 | 91.7 | 100.0 | 97.2 | 97.2 | 100.0 | 100.0 |
| GEN-02 | 162 | 0.0 | 37.7 | 43.8 | 39.5 | 25.3 | 52.5 | 54.3 | 78.4 | 75.9 | 78.4 | 90.1 | 85.8 | 88.9 | 93.2 | 95.7 | 99.4 | 99.4 | 100.0 | 100.0 |
| GEN-03 | 18 | 0.0 | 11.1 | 11.1 | 38.9 | 5.6 | 11.1 | 11.1 | 11.1 | 66.7 | 50.0 | 11.1 | 66.7 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| INST-01 | 180 | 0.0 | 68.9 | 65.0 | 40.6 | 56.7 | 70.6 | 71.7 | 80.6 | 80.0 | 86.1 | 91.1 | 78.9 | 90.0 | 96.1 | 96.1 | 98.3 | 98.3 | 100.0 | 100.0 |
| INST-02 | 18 | 0.0 | 77.8 | 77.8 | 11.1 | 83.3 | 77.8 | 77.8 | 0.0 | 94.4 | 100.0 | 0.0 | 72.2 | 0.0 | 100.0 | 77.8 | 100.0 | 100.0 | 100.0 | 100.0 |
| INST-03 | 18 | 0.0 | 11.1 | 11.1 | 50.0 | 61.1 | 11.1 | 11.1 | 11.1 | 72.2 | 61.1 | 11.1 | 55.6 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| LOC-01 | 198 | 0.0 | 44.4 | 47.5 | 59.6 | 65.2 | 58.1 | 58.1 | 82.3 | 82.3 | 79.8 | 91.9 | 84.8 | 90.9 | 92.9 | 96.5 | 97.0 | 99.0 | 100.0 | 100.0 |
| LOC-02 | 18 | 0.0 | 11.1 | 11.1 | 77.8 | 61.1 | 11.1 | 11.1 | 11.1 | 66.7 | 50.0 | 11.1 | 77.8 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| NOM-01 | 108 | 0.0 | 48.1 | 41.7 | 65.7 | 65.7 | 50.9 | 52.8 | 67.6 | 79.6 | 76.9 | 85.2 | 83.3 | 83.3 | 93.5 | 93.5 | 99.1 | 99.1 | 100.0 | 100.0 |
| PL-01 | 252 | 0.0 | 36.1 | 44.4 | 52.0 | 65.5 | 75.0 | 72.2 | 61.1 | 84.9 | 80.6 | 100.0 | 77.8 | 50.0 | 88.9 | 80.6 | 100.0 | 97.2 | 100.0 | 100.0 |
| PL-02 | 378 | 0.0 | 46.0 | 51.9 | 50.5 | 45.5 | 48.1 | 53.7 | 90.7 | 79.6 | 83.3 | 100.0 | 82.5 | 100.0 | 94.4 | 100.0 | 98.1 | 100.0 | 100.0 | 100.0 |
| PL-03 | 126 | 0.0 | 7.1 | 5.6 | 69.0 | 53.2 | 11.1 | 11.1 | 11.1 | 66.7 | 50.0 | 11.1 | 88.9 | 100.0 | 100.0 | 100.0 | 99.2 | 100.0 | 100.0 | 100.0 |
| STR-03 | 648 | 0.0 | 34.3 | 41.7 | 52.2 | 51.4 | 50.9 | 52.8 | 67.6 | 79.2 | 76.9 | 85.2 | 81.8 | 83.3 | 93.5 | 93.5 | 98.9 | 99.1 | 100.0 | 100.0 |
| VH-back | 648 | 0.0 | 69.0 | 64.4 | 49.8 | 48.0 | 58.6 | 69.9 | 72.7 | 75.5 | 79.3 | 79.6 | 74.5 | 84.7 | 99.5 | 96.8 | 99.5 | 98.0 | 100.0 | 100.0 |
| VH-front | 648 | 0.0 | 15.6 | 21.1 | 54.5 | 55.1 | 47.1 | 37.0 | 71.6 | 78.4 | 74.8 | 79.6 | 86.3 | 87.5 | 87.0 | 95.7 | 97.2 | 99.4 | 100.0 | 100.0 |

## Error types, nonce (wrong items per run)

| System | consonant | copy_lemma | harmony | harmony+consonant | other_suffix | stem_changed | wrong_slot |
|---|---|---|---|---|---|---|---|
| copy | 0 | 1404 | 0 | 0 | 0 | 0 | 0 |
| rule_table[none] | 143 | 0 | 493 | 132 | 0 | 0 | 0 |
| suffix_table[seed_10] | 167 | 0 | 405 | 190 | 0 | 0 | 0 |
| qwen3-8b[0-shot] | 29 | 132 | 8 | 0 | 193 | 217 | 105 |
| llama3.1-8b[0-shot] | 48 | 6 | 12 | 1 | 246 | 337 | 15 |
| agent[qwen3-8b, no loop] | 225 | 0 | 319 | 87 | 0 | 0 | 0 |
| suffix_table[seed_25] | 143 | 0 | 348 | 132 | 0 | 0 | 0 |
| agent[qwen3-8b] | 395 | 0 | 0 | 0 | 0 | 0 | 0 |
| llama3.1-8b[5-shot] | 31 | 2 | 19 | 3 | 124 | 138 | 2 |
| suffix_table[seed_100] | 21 | 0 | 211 | 72 | 0 | 0 | 0 |
| agent[gpt-5.1-2025-11-13] | 298 | 0 | 0 | 0 | 0 | 0 | 0 |
| qwen3-8b[5-shot] | 41 | 2 | 4 | 0 | 85 | 145 | 0 |
| agent[gpt-5.1-2025-11-13, no loop] | 198 | 0 | 0 | 0 | 0 | 0 | 0 |
| suffix_table[seed_all] | 3 | 0 | 84 | 0 | 0 | 0 | 0 |
| rule_table[expert] | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| gpt-5[5-shot] | 2 | 0 | 0 | 0 | 3 | 18 | 0 |
| gpt-5[0-shot] | 3 | 0 | 0 | 0 | 3 | 13 | 0 |
| rule_table[reference] | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rules | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
