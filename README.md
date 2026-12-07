# Agentic ML Advisor: step-by-step guidance through the ML workflow

A folder for working through a machine learning problem with an agent, one step at a time, and coming out with a recommended model and a report you can defend.

It is an Obsidian vault with [Claudian](https://github.com/YishenTu/claudian) installed, so the conversation happens beside the documents it is writing. The agent's working contract is [instructions.md](instructions.md), which it reads automatically. The agent's knowledge of machine learning comes from chapters 2, 3, 4 and 13 of Lindholm et al., [*Machine Learning – A First Course for Engineers and Scientists*](https://smlbook.org/), distilled into [ML Guide.md](ML%20Guide.md) with page references.

## What makes this different from just asking

Ask an agent to solve a prediction problem and it will hand you a finished model in one pass: a model picked, trained, charts drawn, conclusions written. It will look right. You will have no idea which choices were made on your behalf.

This folder is built to stop that. The agent does one step per request and then stops. It does not add analysis, findings or prose you did not ask for. It agrees the method with you before applying it, works through one sub-task at a time, and asks before it touches the held-out test data, which it uses once. The parts that require judgement stay with you, which is the whole point.

A first comparison with general-purpose AI chats, on one dataset and one request, is summarised under Progress.

Every model choice is recorded as it is made. Each decision gets a Decision Record that names the evidence and the rule it rests on, with the book page — or says plainly that the rule is our own inference. The mechanical parts — which models are admissible, how they rank, how confident the choice is, which one is recommended — are computed by code, not argued by the agent.

## Start here

1. **Install** the environment: [Setup.md](Setup.md) covers Obsidian, `uv` and Python.
2. **Put your data** in `Attachments/`.
3. **Ask for step 1** in a Claudian conversation: import and describe the data. The agent asks for a name for the analysis and sets up two files at the top of the workspace, [Project Report.md](Project%20Report.md) and [Appendix.md](Appendix.md). **You work in those two files throughout.**
4. **Work through the five steps**, one request at a time (below). To see the criteria the agent works through, open [Glossary.md](Glossary.md).
5. **When the analysis is finished**, say so: the agent submits it to `Demonstration/<Name>/` and resets the two files for the next one.

## Example analyses

Seven finished examples, each worked through steps 1–5:

- [xG/](Demonstration/xG/): an expected-goals model for football shots from StatsBomb open data, and whether knowing the team improves it. [Report](Demonstration/xG/Report.md), [Appendix](Demonstration/xG/Appendix.md).
- [Demonstration/Heart Failure/](Demonstration/Heart%20Failure/) predicts death during follow-up from the Heart Failure Clinical Records data. Its [Demonstration Report.md](Demonstration/Heart%20Failure/Demonstration%20Report.md) is the argument; its [Demonstration Appendix.md](Demonstration/Heart%20Failure/Demonstration%20Appendix.md) is the full record behind it, including every decision record.
- [Demonstration/Sepsis/](Demonstration/Sepsis/) predicts, from the first six hours in intensive care, whether a patient's sepsis label switches on within the next 48 hours, using the PhysioNet/Computing in Cardiology Challenge 2019 data. Its [Report.md](Demonstration/Sepsis/Report.md) and [Appendix.md](Demonstration/Sepsis/Appendix.md) follow the same pattern.
- [Demonstration/Mobile Price/](Demonstration/Mobile%20Price/) places phones in one of four price bands from their specifications, using the Kaggle Mobile Price Classification data. Its [Report.md](Demonstration/Mobile%20Price/Report.md) and [Appendix.md](Demonstration/Mobile%20Price/Appendix.md) follow the same pattern.
- [Demonstration/Heart Failure rerun/](Demonstration/Heart%20Failure%20rerun/) is the first problem again, on the same test patients, with the method as revised during the project. Its [Report.md](Demonstration/Heart%20Failure%20rerun/Report.md) and [Appendix.md](Demonstration/Heart%20Failure%20rerun/Appendix.md) follow the same pattern.
- [Demonstration/Student%20Dropout/](Demonstration/Student%20Dropout/) predicts, from the enrolment information and the first- and second-semester results of 4,424 students, whether a student drops out, using the UCI Predict Students' Dropout and Academic Success data. Its [Report.md](Demonstration/Student%20Dropout/Report.md) and [Appendix.md](Demonstration/Student%20Dropout/Appendix.md) follow the same pattern.
- [Demonstration/Auto%20MPG/](Demonstration/Auto%20MPG/) predicts the fuel use, in litres per 100 km, of a car that has not yet been tested on the road, from its design, model year and country of origin, using the UCI Auto MPG data for cars from model years 1970 to 1982. Its [Report.md](Demonstration/Auto%20MPG/Report.md) and [Appendix.md](Demonstration/Auto%20MPG/Appendix.md) follow the same pattern.

Each finished analysis's code, outputs and data stay in `Code/` and `Attachments/`, so the file paths and checksums recorded in it stay valid; [Code/README.md](Code/README.md) says which files belong to which analysis.

## Progress

| Part of the brief | Status |
| --- | --- |
| Agentic system that guides users through ML problem-solving | Done: the five-step workflow in [instructions.md](instructions.md). |
| Uses smlbook.org chapters 2, 3, 4 and 13 | Done: [ML Guide.md](ML%20Guide.md), with page references. |
| Helps users choose ML techniques | Demonstrated on seven analyses of six datasets: heart failure (binary, twice), sepsis (binary), Mobile Price (four classes), StatsBomb football shots (binary, xG) and UCI student dropout (binary) and Auto MPG (fuel use, numeric), each with its own interim core (`Code/core.py`, `Code/sepsis/core.py`, `Code/mobile/core.py`, `Code/hf2/core.py`, `Code/xg/core.py`, and for student dropout `Code/dropout/cv.py` with its supporting cores, and for Auto MPG `Code/Auto_MPG/core.py` with its supporting programs). The reusable `Code/advisor/` is not yet built. |
| Step-by-step guidance from formulation to evaluation | Demonstrated end to end, steps 1–5, on all seven analyses: [Heart Failure](Demonstration/Heart%20Failure/), [Sepsis](Demonstration/Sepsis/), [Mobile Price](Demonstration/Mobile%20Price/), the [Heart Failure rerun](Demonstration/Heart%20Failure%20rerun/), [xG](Demonstration/xG/), [Student Dropout](Demonstration/Student%20Dropout/) and [Auto MPG](Demonstration/Auto%20MPG/). |
| Project report | Finished: [Whole-Project Report.md](Whole-Project%20Report.md), titled "An Agentic AI Workspace for Guided Development of Supervised Machine Learning Models: Supporting Explained Decision-Making, Model Selection, and Traceable Reporting", covers the six analyses of five datasets (the xG analysis is David's and is not part of it) and the evaluation of the workspace against two general-purpose AI chats. It has its Title, Abstract, Introduction, Methods, Results, Discussion, Limitations, Disclaimer, Appendix and References, with an overview figure of the workflow's parts (Figure 1) at the start of Methods. Methods and Results share three headings: Book-Grounded AI Agent Decision Framework, Development of an Agentic AI Workspace, and Evaluation of Workspace Effectiveness. |
| Evaluation of workspace effectiveness | Done on one dataset: the Auto MPG data and one single request were given to Claude and Gemini, and the three reports were scored against eleven criteria fixed before the chat reports were read ([scoring_checklist.md](Code/outputs/evaluation/scoring_checklist.md), [scores.md](Code/outputs/evaluation/scores.md)). The workspace report met all eleven; neither chat report set a success criterion or cited a source, and both used the test data more than once. Limits: one dataset and one request, scored by the AI agent that helped build the workspace, with no blind second scorer yet. On the workspace's own split of 78 test cars, the test errors were also compared ([shared_split.md](Code/outputs/evaluation/shared_split.md)): Gemini's extra trees, as we reconstructed it, had a root mean squared error of 0.93 litres per 100 km against 1.08 for the workspace's k-nearest neighbours, with an interval for the difference that includes zero; its settings were tuned on Gemini's own split, which may have included some of these test cars. |
| Available online through GitHub | Done. |

The method changed nine times during the project, each change recorded in the version note of [ML Guide.md](ML%20Guide.md). Another 28 changes altered the working contract, the templates and the workspace, that is, how the agent works with the user; 13 of them concern plain words and communication, including the rule that every decision that is the user's is offered as two to four numbered options. [framework_changes.md](Code/outputs/project/framework_changes.md) lists all 37, each with its date, what prompted it, whether it rests on the book or is ours, and its theme.

Summaries of the framework changes, with the reason for each, are in [Davids Changes.md](Notes/Davids%20Changes.md) and [Florentine's Changes.md](Notes/Florentine's%20Changes.md).

### Next steps

See [Notes/Note for Florentine.md](Notes/Note%20for%20Florentine.md) for how the method is to be improved by working through the datasets, and [Notes/Davids Changes.md](Notes/Davids%20Changes.md) for the framework changes made since.

- Build `Code/advisor/`, one reviewed core, and check that it reproduces the six analyses' recorded outputs.
- Test more problems with a numerical or count output: Auto MPG is the only one so far, its units are not verified, and no analysis has had a count output.
- Have the comparison with general-purpose AI chats scored by a second scorer, blind to which report is which, on more datasets and runs.
- Try the workflow on data that are newer, larger and more varied than the five datasets of the report, which are narrow, and some of them old.

## The five steps

| Step | What happens | What it fills in |
| --- | --- | --- |
| 1 | Import and scope the data | `Data Summary` in the appendix |
| 2 | Define the machine learning problem | `Problem Definition` in the appendix; the problem and sub-tasks go into the report |
| 3 | Explore and visualise the training data | Figures into the report's `Results` |
| 4 | Select, train and evaluate | `Decision Records` and `Recommendation` in the appendix; `Methods` and `Results` in the report |
| 5 | Conclusions and limitations | `Discussion` and then `Abstract` in the report |

Nothing enters a section before the step that owns it. The report is built up as the work proceeds rather than written at the end, and the workflow ends with model selection and evaluation: the `Discussion` and then the `Abstract` in step 5 are its last part.

The report also carries a standing disclaimer, between `Discussion` and `Appendix`, saying it was written with the help of agentic AI at every stage. It is in the template from the outset rather than added at the end, and the agent will not remove it.

## What is in the folder

| Location | What it is |
| --- | --- |
| [CLAUDE.md](CLAUDE.md) | Imports the contract so the agent picks it up automatically. Nothing to edit here. |
| [instructions.md](instructions.md) | The working contract. The agent reads this; you change it by prefixing a message with `FRAMEWORK`. |
| [ML Guide.md](ML%20Guide.md) | What the book says (Part I), the procedure the agent follows for every model decision (Part II), and the formats of its decision records and recommendation reports (Part III). Changed only with `FRAMEWORK`. |
| [Glossary.md](Glossary.md) | The checks and properties the advisor works through (Admissibility 1–4, Property 1–10), in plain words, with what each one changes, plus the other labels you will see in the decision records. Start here to see what criteria an analysis follows. Changed only with `FRAMEWORK`, together with the guide. |
| [Templates/](Templates/) | The empty [Report.md](Templates/Report.md) and [Appendix.md](Templates/Appendix.md), copied to the top of the workspace when an analysis starts; and [Whole-Project Report.md](Templates/Whole-Project%20Report.md), the template for a report on the project as a whole. Not edited by an analysis. |
| [Project Report.md](Project%20Report.md) and [Appendix.md](Appendix.md) | The analysis in progress: the report, built up through the five steps, and the running record (data, problem, workings, decision records, recommendation, log, code guide), filled from step 1. This is where you work. |
| [Demonstration/](Demonstration/) | Finished analyses, one folder each, submitted from the top of the workspace when an analysis is finished: [xG/](Demonstration/xG/), [Heart Failure/](Demonstration/Heart%20Failure/), [Heart Failure rerun/](Demonstration/Heart%20Failure%20rerun/), [Sepsis/](Demonstration/Sepsis/), [Mobile Price/](Demonstration/Mobile%20Price/), [Student Dropout/](Demonstration/Student%20Dropout/) and [Auto MPG/](Demonstration/Auto%20MPG/), each with its own `Report.md` and `Appendix.md`, and [Whole-Project Report.md](Whole-Project%20Report.md), the report on the project as a whole. A finished analysis is not edited by a new one. |
| `Attachments/` | Your data. Never modified. Holds the data of the example analyses, with checksums in [Attachments/SOURCE.md](Attachments/SOURCE.md). The heart failure, Student Dropout and Auto MPG data are committed; all three are licensed CC BY 4.0. The sepsis and Mobile Price data are kept locally under their licence terms, and the StatsBomb xG data is downloaded by its script and not committed. `Evaluation/` holds the Auto MPG data as the CSV file given to the AI chats, and the chats' reports. A local copy of the book in `smlbook/` is not committed either. |
| [Notes/](Notes/) | Notes for collaborators: [Davids Changes.md](Notes/Davids%20Changes.md), a running summary of every framework change; [Florentine's Changes.md](Notes/Florentine's%20Changes.md), a summary of Florentine's framework changes; and [Note for Florentine.md](Notes/Note%20for%20Florentine.md), the handover note. |
| `Code/` | The Python environment, the figure styles (`viz_style.py` for Heart Failure, `sml_style.py` for the book's style, `xg_style.py` for xG), and each analysis's scripts, interim core and outputs. `advisor/` will hold the deterministic core the agent calls for ranking, cross-validation, confidence and the recommendation (not yet implemented). Until then, each analysis has its own interim core, not reviewed: `Code/core.py` (Heart Failure; never changed, and `Code/advisor/` will replace it), `Code/sepsis/core.py` (Sepsis), `Code/mobile/core.py` (Mobile Price), `Code/hf2/core.py` (Heart Failure rerun), `Code/xg/core.py` (xG), `Code/dropout/` (Student Dropout: `cv.py`, with `core.py`, `admissible.py`, `prior.py` and `recommend.py`) and `Code/Auto_MPG/core.py` (Auto MPG, with its supporting programs). `Code/outputs/project/` holds the provenance tally behind the Whole-Project Report, made by `Code/project_01_provenance_tally.py`, and the table of framework changes, `framework_changes.md`. `Code/evaluation/make_auto_mpg_csv.py` makes the CSV used in the evaluation, and `Code/outputs/evaluation/` holds its scoring checklist and scores. [Code/README.md](Code/README.md) says which scripts, cores and outputs belong to which analysis. |
| [Setup.md](Setup.md) | Installation and the everyday commands. |

## Report and appendix

Two documents, two readers.

`Project Report.md` is the argument: what was asked, what was done, what was found, and what it does not support. It stays short, carries no diagnostic detail, and every number in it comes from generated output rather than from anyone's memory.

`Appendix.md` is the record, and it fills up from the first step. Every decision with its reasoning and what it cost, every workings, every check that changed nothing, and every decision that was later reversed — marked superseded rather than deleted, because a reader cannot judge a choice without seeing the alternatives.

## Changing the contract

Prefix a message with `FRAMEWORK` and the agent treats it as a change to `instructions.md` rather than a request about the analysis. It applies the rule, applies it retrospectively to work already done, and commits it on its own so the rule can travel to another project without the analysis coming with it. The same applies to Parts II and III of `ML Guide.md` and to the code that implements them, which change together.

That is how the current contract was built: most rules were written when the agent did something that was not wanted, or when an analysis met a problem the rules did not cover. [framework_changes.md](Code/outputs/project/framework_changes.md) lists the changes made from 16 October 2026.

## Version control

Commit as you go. The agent stages named files rather than everything, so an unfinished edit of yours is never swept into its commit, and it will not commit or push unless you ask.

## Licence

This workspace is based on the [human-agentic-data-analysis](https://github.com/Vivid-Insights/human-agentic-data-analysis) template by Vivid-Insights, licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Changes in this repository are shared under the same licence; see [LICENSE](LICENSE).

The included datasets are the UCI Heart Failure Clinical Records, Student Dropout and Auto MPG datasets, each under CC BY 4.0 and credited in [Attachments/SOURCE.md](Attachments/SOURCE.md). Any other data you analyse remains under its owners' terms.

The book the guide is based on is read at [smlbook.org](https://smlbook.org/) and remains under its owners' terms.
