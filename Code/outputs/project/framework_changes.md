# Framework changes during the project

Built on 28 November 2026 for the Discussion of `Whole-Project Report.md`, which takes its counts from this file. Sources: the version note of `ML Guide.md`; `Notes/Davids Changes.md`; `Notes/Florentine's Changes.md`; the git log; and the `Analysis Log` of Sepsis (rows 11, 18–20, 27–28), Mobile Price (row 34) and Student Dropout (rows 20, 22–23).

Scope: changes made from 16 October 2026, the period the two Notes files cover. Not counted: the building of the contract between 23 September and 16 October 2026; the merge of the two branches on 10 November 2026, which combined rules but was not a change of its own; and the version-note entries of 15–16 October 2026, which moved folders and left the formats unchanged. David's log-loss rule for the expected-goals analysis (commit `670f1f1`) is counted inside M7, as in the Methods of `Whole-Project Report.md`. The expected-goals (xG) analysis is David's and is outside the six analyses of the report.

## A. The nine changes to the method (`ML Guide.md` Part II)

| # | Date | Change | Prompted by | Basis | Problem it fixed | Theme |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 18 Oct | When one class is rare, diagnosis errors are 1 − the deciding metric, not the misclassification rate (`ddda293`) | Sepsis | [B→I SML p. 91] | With 3 % positives the misclassification rate stays near 3 % whatever the model, so the diagnosis saw nothing | Outcome measured correctly |
| M2 | 27 Oct | Folds stratified by the same variables as the test split (`531ec49`) | Sepsis | [I] | The user's choice to stratify by hospital had to be recorded as UNLISTED | Validation protocol |
| M3 | 27 Oct | Test uncertainty is the spread across the outer folds, with its limit stated (`0c2aac4`, `ba78a84`) | Open item in `Note for Florentine.md` | [B→I SML pp. 71–73] | The guide called it an open decision while the contract had fixed it; the method did not change | Validation protocol |
| M4 | 27 Oct | With rare classes, underfitting also requires the training error to be worse than the application needs (`0d68044`) | Sepsis | [B→I SML pp. 331, 333, 335] | On the 1 − metric scale every configuration counted as underfitting, a side effect of M1 | Outcome measured correctly |
| M5 | 28 Oct | A configuration made by an input drop that was not kept cannot be recommended (`e1a2ed3`) | Mobile Price | [I] | The tie-break would have recommended dropping `wifi`, a drop the user had not agreed | Which configurations may be chosen |
| M6 | 30 Oct | The F_β of flagging every case is reported beside a tuned F_β, as a reference only (`2a821ed`) | The two Heart Failure analyses | [I] | A tuned F2 had no simple reference beside it | Outcome measured correctly |
| M7 | 10 Nov | Diagnosis errors combine two rules: an error function such as log-loss is used as it is; 1 − metric when a class is rare (`670f1f1`, merge `bb79a8c`) | Expected-goals analysis (David), with M1 | [B→I SML pp. 67, 91] + [I] | With goals at 10 % of shots the same blindness as M1; the two branches had changed the same rule independently | Outcome measured correctly |
| M8 | 10 Nov | Unregularised logistic regression excluded when inputs exactly duplicate others (`8f6b1df`) | Student Dropout | [B→I SML pp. 46–47, 61, 63, 65] | Its parameters are not well defined; the rule already covered the other regression models | Which configurations may be chosen |
| M9 | 10 Nov | For F_β, the threshold is tuned inside each configuration's cross-validation (`ded1bdf`) | Student Dropout | [B→I SML pp. 53–54, 92–93] | Configurations compared on F2 should each be at their own best threshold; the analysis had already departed from the rule (DR-19) | Outcome measured correctly |

"Outcome measured correctly" is short for measuring the outcome correctly when one class is rare (M1, M4, M7) or one error costs more than the other (M6, M9: the F2 score and its threshold).

## B. The 28 other FRAMEWORK changes (contract, templates, workspace)

| # | Date | Change | Prompted by | Basis | Problem it fixed | Theme |
| --- | --- | --- | --- | --- | --- | --- |
| W1 | 16 Oct | Purpose section; report template with matching Methods and Results sub-headings | David | ours | The aim of the report was not stated | Order of work and report |
| W2 | 27 Oct | Agent writes all code; user decides between 2–4 numbered options (`492bfea`) | Florentine, during Sepsis | ours | The user should not code, and decisions were not put as clear choices | User's control |
| W3 | 30 Oct | Report gains an Abstract, a data-and-split Methods paragraph and a criterion stated as met or not met (`2ebdf24`, `34bf9d9`) | The two Heart Failure analyses | ours | Reports did not say plainly whether the goal was met | Order of work and report |
| W4 | 3 Nov | Messages of about five lines (`f725bf9`) | Feedback at Florentine's presentation | ours | Answers were too long | Communication |
| W5 | 9 Nov | ADM-1…4 renamed *Admissibility 1–4* with short names (`f117f48`) | David, xG | ours | "ADM" meant nothing to the user | Communication |
| W6 | 10 Nov | Pages written "SML p. x" (`879affb`) | David, xG | ours | "p. 5" read like property P5 | Communication |
| W7 | 10 Nov | Properties written with their names; `Glossary.md` added (`c100768`, `2b71d3f`, `81bc900`, `cea92c3`) | David, xG | ours | The user had no list of the criteria | Communication |
| W8 | 10 Nov | Draft Abstract from step 1; Methods drafted at 4b (`a6226c3`) | David, xG | ours | The report did not show work in progress | Order of work and report |
| W9 | 10 Nov | Work at the root, then submit to `Demonstration/` (`aa07116`) | David, xG | ours | The user's work was not where the vault opens | Order of work and report |
| W10 | 10 Nov | *Data and evaluation* written at the end of step 2 (`0e78355`) | David, xG | book SML pp. 327, 330 | The problem definition was not fixed in the report | Order of work and report |
| W11 | 10 Nov | Open the book when asked about it (`7374d79`) | David, xG | ours | Answers came from the guide alone; the first check corrected one tag from [I] to [B→I] | Checking against the book |
| W12 | 10 Nov | Local copy of the book (`8061a8f`) | David, xG | ours | To make W11 quick and use the right version | Checking against the book |
| W13 | 10 Nov | Say in plain words what an action will do (`cae72bf`) | David, xG | ours | "Run the core" was unclear | Communication |
| W14 | 10 Nov | `Davids Changes.md` log (`9b864b3`) | David | ours | A record of changes for Florentine | Record-keeping and layout |
| W15 | 10 Nov | No file-change boxes in answers (`bced066`) | David | ours | User request | Communication |
| W16 | 10 Nov | Book pages given when presenting a plan (`e8a0cc8`) | David, xG | ours | The step 4 overview had no pages | Checking against the book |
| W17 | 10 Nov | Step 4f′: write up the selection before the test (`242070d`) | David, xG | book SML pp. 74, 328 | The selection was not fixed before the test result was known | Order of work and report |
| W18 | 10 Nov | Figures in the book's style (`6cdfa32`) | David, xG | ours (style taken from the book's figures) | Figures did not match the book | Checking against the book |
| W19 | 10 Nov | Check the title against the content, with the user (`149c2f5`) | David, xG | ours | A title could promise more than the report shows | User's control |
| W20 | 10 Nov | Tidier workspace; `Notes/` folder (`fa14a9f`) | David | ours | The workspace was hard to navigate | Record-keeping and layout |
| W21 | 10 Nov | Whole-project report moved to the root (`329e555`) | Florentine | ours | The root `Project Report.md` was needed for the next analysis | Order of work and report |
| W22 | 11 Nov | List of technical words to explain; at most two numbers per message (`cce610c`, `58f3c88`) | Florentine, beginner use | ours | Messages were hard for a beginner | Communication |
| W23 | 11 Nov | Each decision opens with one plain sentence; no codes in options (`2a00272`) | Florentine, beginner use | ours | Same | Communication |
| W24 | 11 Nov | Explain the user's own analysis, not the general procedure (`07f2203`) | Florentine, beginner use | ours | Same | Communication |
| W25 | 12 Nov | Welcome message with four options (`46520d0`) | Florentine, during Auto MPG | ours | A new user did not know where to start | Communication |
| W26 | 15 Nov | Options give name, meaning and why; Glossary rewritten for beginners (`6f1ca1c`) | Florentine, during Auto MPG | ours | Options were hard for a beginner | Communication |
| W27 | 15 Nov | Glossary entry "typical error" (`460a6e9`) | Florentine, during Auto MPG | ours | A beginner needed a word for it | Communication |
| W28 | 17 Nov | User approves each calculation program; one message per piece of work; no code words (`cdd7fa0`) | Florentine, during Auto MPG | ours | Same | Communication |

## Counts

- **Method changes by theme (9):** outcome measured correctly 5 (M1, M4, M7 for a rare class; M6, M9 for the F2 score and its threshold); validation protocol 2 (M2, M3); which configurations may be chosen 2 (M5, M8).
- **Method changes by what prompted them:** Sepsis 3 (M1, M2, M4); Student Dropout 2 (M8, M9); Mobile Price 1 (M5); the two Heart Failure analyses together 1 (M6); the expected-goals analysis with M1 1 (M7); the open item in the notes 1 (M3).
- **Method changes by basis:** [B→I] 6 (M1, M3, M4, M7, M8, M9; M7 with an [I] part); [I] 3 (M2, M5, M6); [B] 0.
- **Method changes that wrote down a choice already made:** 3 (M2, M5, M9). Guide aligned with the contract, method unchanged: 1 (M3). Work re-run under the new rule: 2 (M4 in Sepsis, M8 in Student Dropout).
- **Method changes by date:** all nine between 18 October and 10 November 2026; six before 10 November, three on 10 November.
- **Workspace changes by theme (28):** communication 13 (W4–W7, W13, W15, W22–W28); order of the work and a report built as it goes 7 (W1, W3, W8, W9, W10, W17, W21); checking against the book 4 (W11, W12, W16, W18); the user's control over decisions 2 (W2, W19); record-keeping and layout 2 (W14, W20).
- **Workspace changes by basis:** cite a book page 2 (W10, W17); ours 26.
- **Workspace changes by author:** David 17 (W1, W5–W20), 16 of them on 9–10 November during the expected-goals analysis; Florentine 11 (W2, W3, W4, W21–W28). Of the 13 communication changes, David 5 (W5, W6, W7, W13, W15) and Florentine 8 (W4, W22–W28).
- **Workspace changes after 10 November:** 7 (W22–W28), all communication; 4 of them during Auto MPG (W25–W28).
- **Later changes to earlier ones:** none reversed. M1 amended by M4 and M7; the message rule tightened four times (W4, W22–W23, W26, W28); the Glossary added (W7) and rewritten (W26); the report layout reorganised (W1, W9, W21).
