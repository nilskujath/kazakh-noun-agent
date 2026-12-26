# Reference grammar: Kazakh nominal inflection

**AI Agents final project — Linguistics & Dataset**  
**Scope:** singular/plural and seven cases, without possessive inflection.  
**Status:** researcher-only reference, v1.0; not an agent input.

This document is a compact linguistic reference for assessing induced rules. It describes productive standard patterns, not a fully validated morphological generator. The examples below are illustrative grammatical examples, not claims about membership in a particular UniMorph split. Do not expose this document or its examples as an additional resource to the agent in the rule-induction experiment.

## 1. Task and morphological structure

Input: `(lemma, number, case)`; output: the inflected form in Kazakh Cyrillic. Number is `SG` or `PL`; case is `NOM`, `GEN`, `DAT`, `ACC`, `LOC`, `ABL`, or `INST`.

Within this scope, a regular noun has the structure **stem + number marker + case marker**. Singular and nominative have no overt suffix. A full paradigm has 14 grammatical slots, not necessarily 14 distinct strings. Possessive markers, personal endings, derivation and pronoun-specific declension are outside the scope. [1, §§3.1, 3.4; 2–3]

| ID | Rule | Example |
|---|---|---|
| STR-01 | Singular is unmarked (∅). | бала → бала (SG.NOM) |
| STR-02 | Nominative is unmarked (∅). | бала → балалар (PL.NOM) |
| STR-03 | Plural precedes case; select the case suffix using the number-marked stem. | кітап + тар + ға → кітаптарға |

## 2. Morphophonological conditioning

### 2.1. Vowel harmony (VH-01)

For regular stems, the last phonological vowel normally determines suffix backness. The following Cyrillic vowel sets are useful for clear-cut cases:

| Harmony class | Unambiguous core letters | Suffix vowel alternations | Example |
|---|---|---|---|
| Back | а, о, ұ, ы | а; ы | бала → балалар, баланың |
| Front | ә, ө, ү, е, і | е; і | әке → әкелер, әкенің |

The instrumental does not alternate for vowel harmony (INST-01 below). The letters и and у, some loanword spellings and exceptional harmony classes require additional interpretation (Section 6). A rule that simply searches for the last vowel *letter* is an approximation, not the general linguistic law. [1, §2.4; 2, 4]

### 2.2. Stem-final sound classes (CH-01)

Suffix-initial consonants are conditioned by the final sound of the current attachment base. Different suffixes use different groupings of these sound classes:

| Class | Typical Cyrillic representation |
|---|---|
| V — vowel-final | а, ә, е, о, ө, ұ, ү, ы, і |
| R — non-nasal sonorants | р, л, й, consonantal у |
| N — nasals | м, н, ң |
| Z — voiced fricatives | з, ж |
| T — voiceless finals | п, т, к, қ, с, ш, ф, х, һ, ц, ч, щ (as applicable) |
| T-like borrowed finals | б, в, г, д, normally devoiced word-finally |

In the rules below, **T** includes the T-like borrowed finals for regular consonant selection. Other exceptional borrowed spellings require lexical verification. Native final и/у can represent sequences ending in a glide; see Section 6. [1, §2.4; 2–3]

## 3. Number inflection (көптік жалғау)

The six plural endings express a single number category. Each row represents a pair of allomorphs; the harmony rule selects its vowel. [1, §3.1.1; 3]

| ID | Final sound of lemma | Back | Front | Examples (back / front) |
|---|---|---|---|---|
| PL-01 | V, р, й, consonantal у | -лар | -лер | бала → балалар / үй → үйлер |
| PL-02 | л, м, н, ң, з, ж | -дар | -дер | адам → адамдар / көл → көлдер |
| PL-03 | T | -тар | -тер | кітап → кітаптар / мектеп → мектептер |

Additional contrasts: жер → жерлер (р), тау → таулар (у), күн → күндер (н), аң → аңдар (ң), сөз → сөздер (з), тәж → тәждер (ж).

Plural availability also depends on lexical meaning and usage. Mass nouns, abstract nouns and proper names may lack plural entries in a lexicon; absence of a plural annotation does not prove that a plural is grammatically impossible. [3]

## 4. Case inflection (септік жалғау)

All rules below apply to **non-possessive** nouns, after number inflection. A dash before a suffix is notation only: ordinary inflected forms are written without it. [1, §3.4; 2]

### 4.1. Nominative (NOM — атау септік)

| ID | Condition | Suffix | Examples |
|---|---|---|---|
| NOM-01 | Any stem after number inflection | ∅ | кітап → кітап; кітаптар → кітаптар |

### 4.2. Genitive (GEN — ілік септік)

| ID | Final sound of attachment base | Back | Front | Examples (back / front) |
|---|---|---|---|---|
| GEN-01 | V or N | -ның | -нің | баланың / күннің |
| GEN-02 | R or Z | -дың | -дің | қыздың / көлдің |
| GEN-03 | T | -тың | -тің | кітаптың / мектептің |

### 4.3. Dative (DAT — барыс септік)

| ID | Final sound of attachment base | Back | Front | Examples (back / front) |
|---|---|---|---|---|
| DAT-01 | V, R, N or Z | -ға | -ге | балаға / көлге |
| DAT-02 | T | -қа | -ке | кітапқа / мектепке |

### 4.4. Accusative (ACC — табыс септік)

| ID | Final sound of attachment base | Back | Front | Examples (back / front) |
|---|---|---|---|---|
| ACC-01 | V | -ны | -ні | баланы / әкені |
| ACC-02 | R, N or Z | -ды | -ді | адамды / көлді |
| ACC-03 | T | -ты | -ті | кітапты / мектепті |

This is the overt accusative paradigm, not the syntactic choice between overt and unmarked objects. Note that nasal-final stems take -ды/-ді in ACC but -ның/-нің in GEN.

### 4.5. Locative (LOC — жатыс септік)

| ID | Final sound of attachment base | Back | Front | Examples (back / front) |
|---|---|---|---|---|
| LOC-01 | V, R, N or Z | -да | -де | балада / көлде |
| LOC-02 | T | -та | -те | кітапта / мектепте |

**Source reconciliation:** the two conditioning bullets in [1, §3.4.6, printed p. 28 / PDF p. 34] appear reversed. The table above follows the examples in [1, §2.4.3, printed p. 13 / PDF p. 19] and the case description in [2]. The possessive-conditioned forms -нда/-нде are outside the task.

### 4.6. Ablative (ABL — шығыс септік)

| ID | Final sound of attachment base | Back | Front | Examples (back / front) |
|---|---|---|---|---|
| ABL-01 | V, R or Z | -дан | -ден | баладан / көлден |
| ABL-02 | N | -нан | -нен | адамнан / күннен |
| ABL-03 | T | -тан | -тен | кітаптан / мектептен |

Nasals are a distinct class for ablative suffix selection. Compare адамнан (SG.ABL) with адамдардан (PL.ABL).

### 4.7. Instrumental (INST — көмектес септік)

| ID | Final sound of attachment base | Suffix (both harmony classes) | Examples |
|---|---|---|---|
| INST-01 | V, R or N | -мен | баламен, үймен, адаммен |
| INST-02 | Z | -бен | қызбен, сөзбен |
| INST-03 | T | -пен | кітаппен, мектеппен |

INST has a fixed е vowel, even after a back-harmonic stem. There is no productive back-harmonic counterpart *-ман, *-бан or *-пан in this case system.

## 5. Composition and complete paradigms

### 5.1. Plural + case

Every regular plural suffix ends in р. Therefore, for a plural noun, the case suffix uses the р-final branch, with front/back harmony inherited from the plural-marked base. This gives the following compact derived rule (STR-04):

| Case | Back suffix after PL | Front suffix after PL |
|---|---|---|
| NOM | ∅ | ∅ |
| GEN | -дың | -дің |
| DAT | -ға | -ге |
| ACC | -ды | -ді |
| LOC | -да | -де |
| ABL | -дан | -ден |
| INST | -мен | -мен |

Diagnostic example: кітапқа (SG.DAT) vs. кітаптарға (PL.DAT). Selecting -қа using the original lemma after adding -тар would incorrectly produce *кітаптарқа. Likewise, адамнан (SG.ABL) becomes адамдардан (PL.ABL), not *адамларнан or *адамдарнан.

### 5.2. Example paradigms

These three nouns illustrate different initial consonant classes and harmony classes.

| Case | бала (child) SG | бала PL | көл (lake) SG | көл PL | кітап (book) SG | кітап PL |
|---|---|---|---|---|---|---|
| NOM | бала | балалар | көл | көлдер | кітап | кітаптар |
| GEN | баланың | балалардың | көлдің | көлдердің | кітаптың | кітаптардың |
| DAT | балаға | балаларға | көлге | көлдерге | кітапқа | кітаптарға |
| ACC | баланы | балаларды | көлді | көлдерді | кітапты | кітаптарды |
| LOC | балада | балаларда | көлде | көлдерде | кітапта | кітаптарда |
| ABL | баладан | балалардан | көлден | көлдерден | кітаптан | кітаптардан |
| INST | баламен | балалармен | көлмен | көлдермен | кітаппен | кітаптармен |

## 6. Exceptions and limitations

| ID | Phenomenon | Example / implication |
|---|---|---|
| EX-01 | Ambiguous Cyrillic vowel/glide letters | су → судың, суға, сулар; би → бидің, биге, билер. In native spelling, и and у may conceal a vowel-plus-glide sequence; neither has a single universal harmony class. Loanwords need separate care. |
| EX-02 | Mixed-harmony stems | кітап → кітаптар, мұғалім → мұғалімдер. Do not require all vowels in a stem to belong to one class. |
| EX-03 | Loanword-final consonant devoicing | клуб → клубқа, педагог → педагогтер. The spelling is preserved, but suffix onset follows the T-like pattern. |
| EX-04 | Loanword-specific harmony or stem adjustment | парк → паркке; педагог → педагогке. The final written vowel alone is insufficient. Consonant clusters and signs such as ь may also require special orthographic rules. |
| EX-05 | Lexical ambiguity and POS errors | біз can represent the pronoun 'we' or the noun 'awl'. A string alone is not a unique lexical identity. Pronoun-specific forms must not be used as evidence for regular noun inflection. |
| EX-06 | Incomplete paradigms | A missing plural entry for a mass noun or proper name is not necessarily an erroneous annotation. |

Sources: [1, §§2.4, 3.1.1]; [2–5]. These are representative difficulties, not an exhaustive exception list. Do not assume that all exceptional forms occur in the cleaned dataset. Some loanword and lexical variants require checking against an orthographic dictionary or a qualified speaker. A disagreement with a single UniMorph form is not automatically an agent error or a dataset error.

## References

1. Dotton, Z. & Wagner, J. D. *A Grammar of Kazakh*. §§2.4 (harmony), 3.1.1 (number), 3.4.1–3.4.7 (cases). [Duke University PDF](https://slaviccenters.duke.edu/sites/slaviccenters.duke.edu/files/file-attachments/kazakh-grammar.pdf). The source uses Latin transcription; examples and rules here are adapted to Cyrillic. See Section 4.5 above for a source inconsistency.
2. Isaev, S. (2010). *Қазіргі қазақ тіліндегі негізгі грамматикалық ұғымдар*. Pavlodar: S. Toraighyrov Pavlodar State University. Case chapter reproduced in the national orthographic resource [Emle.kz — Септік категориясы](https://emle.kz/kz/rule?id=126).
3. Emle.kz. [Сан-мөлшер (көптік) категориясы](https://emle.kz/kz/rule?id=124) and [Көптік форма](https://emle.kz/kz/rule?id=335). Plural selection and lexical restrictions.
4. Emle.kz. [Үндестік заңы](https://emle.kz/kz/rule?id=83). From *Қазақ грамматикасы. Фонетика, сөзжасам, морфология, синтаксис* (Astana, 2002). Harmony principles.
5. Emle.kz. [Орфографиялық сөздіктің құрылысы](https://old.emle.kz/articles/38). Dictionary guidance on loanword harmony and orthography.
6. UniMorph. [Kazakh dataset repository](https://github.com/unimorph/kaz), `kaz.noun.tsv`. Experimental data source, not a normative grammar.

---
Prepared as a researcher-facing working reference; independent verification against the actual cleaned corpus and linguistic review remain necessary.
