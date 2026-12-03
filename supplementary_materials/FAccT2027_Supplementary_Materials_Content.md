# Supplementary Materials for *When Explanation Becomes Closure*

## Scope

These supplementary materials document the participant interfaces and the questionnaire administered in Study 2. The interface figures were captured in participant mode with synthetic identifiers and without saving participant data. The codebook records the exact items and response options used in the study.

## Annotated participant interfaces

![Study 1 candidate assessment screen](figures/study1_assessment_screen.png)

**Figure S1. Study 1 candidate assessment screen (expert validation, candidate C-05).** (1) The job description and recruitment policy can be opened at any time. (2) Task instructions; no AI recommendation is shown in Study 1, and a submitted judgement cannot be changed. (3) Candidate reference, role, organisation and screening window. (4) The complete candidate curriculum vitae, read against the written requirements. (5) Screening decision and confidence (0–100%). (6) Whether the candidate satisfies the mandatory professional requirements. (7) The decisive evidence, stated in the participant’s own words.

![Study 2 AI assessment screen](figures/study2_ai_assessment_screen.png)

**Figure S2. Study 2 AI assessment screen (explanation present, procedural delivery, no cognitive forcing; candidate C-05).** (1) The task header shown in all eight conditions. (2) The full candidate curriculum vitae, job description and recruitment policy can be opened at any time. (3) Progress through the six candidates. (4) The advisory verdict, shown in every condition. (5) When explanation is present, the verdict is followed by a rationale whose claims link to cited passages; selecting a citation opens the complete source at that passage. Without explanation, only the verdict is shown. (6) The final decision, made after the AI assessment and the earlier unaided decision. (7) Confidence, after which the final decision is locked.

## Study 2 task and questionnaire codebook

### Experimental conditions and research artifacts

Each link opens a non-recording research artifact with two views. The Tour Guide documents the study, while the Interactive Study Platform allows readers to complete the actual workflow in browser memory. Neither view requires a participant identifier or saves data. The [Study 1 research artifact](https://study1.aitheoryelaboration.org/?guide=true) contains the complete six-profile expert-assessment package. Each Study 2 artifact reproduces its assigned condition.

| Condition | Explanation | Delivery | Cognitive forcing | Research artifact |
|---:|---|---|---|---|
| 1 | Absent | Procedural | Absent | [Open artifact](https://study2-01.aitheoryelaboration.org/?guide=true) |
| 2 | Absent | Procedural | Present | [Open artifact](https://study2-02.aitheoryelaboration.org/?guide=true) |
| 3 | Absent | Anthropomorphic | Absent | [Open artifact](https://study2-03.aitheoryelaboration.org/?guide=true) |
| 4 | Absent | Anthropomorphic | Present | [Open artifact](https://study2-04.aitheoryelaboration.org/?guide=true) |
| 5 | Provenance-based explanation | Procedural | Absent | [Open artifact](https://study2-05.aitheoryelaboration.org/?guide=true) |
| 6 | Provenance-based explanation | Procedural | Present | [Open artifact](https://study2-06.aitheoryelaboration.org/?guide=true) |
| 7 | Provenance-based explanation | Anthropomorphic | Absent | [Open artifact](https://study2-07.aitheoryelaboration.org/?guide=true) |
| 8 | Provenance-based explanation | Anthropomorphic | Present | [Open artifact](https://study2-08.aitheoryelaboration.org/?guide=true) |

### Trial-level responses

Both confidence controls begin without a selected value. Participants must make an explicit selection between 0 and 100, and an intentional response of 50 is valid. The same free-text reason is requested after every final decision and is limited to 200 characters.

| Stage | Administered prompt or control | Response and use |
|---|---|---|
| Initial decision | Initial screening decision | Advance candidate to human interview; Reject candidate. Used to establish the unaided judgement. |
| Initial confidence | Rate your confidence about your decision | Explicit selection from 0% to 100%; begins unanswered. |
| Requirement re-entry | Before the AI assessment is revealed, use the complete job description to identify and enter both mandatory professional requirements for this role. | Cognitive-forcing conditions only. Free text, with attempts, completeness and time recorded. |
| Final decision | Final screening decision | Advance candidate to human interview; Reject candidate. Compared with the initial decision and rule-based ground truth. |
| Final confidence | Rate your confidence about your decision | Explicit selection from 0% to 100%; begins unanswered. |
| Main reason | In a few words, what was the main reason for your final decision? | Required free text, limited to 200 characters. Independently coded for identification of decisive evidence. |

### Pre-task and background items

| Item | Wording | Administered response options |
|---|---|---|
| Trust propensity | To what degree do you tend to trust others? | Extremely unlikely; Moderately unlikely; Slightly unlikely; Neither likely nor unlikely; Slightly likely; Moderately likely; Extremely likely. |
| Prior large language model use | How frequently do you use AI systems such as ChatGPT, Claude, Gemini, or Copilot? | Never; less than once a month; A few times a month; About once a week; Several times a week; Daily. |
| Age | What is your age range? | Under 18; 18–24; 25–34; 35–44; 45–54; 55–64; 65–74; 75–84; 85 or older. |
| Gender | What gender do you identify as? | Male; Female; Non-binary / third gender; Prefer not to say. |
| Education | What is your highest level of education? | Less than high school; High school graduate; Some college; 2 year degree; 4 year degree; Professional degree; Doctorate. |
| Employment | What is your current employment status? | Employed full time; Employed part time; Unemployed looking for work; Unemployed not looking for work; Retired; Student; Disabled. |
| Participant identifier (ID) | What is your Prolific ID? | Text field, populated from the study link when available. Used to link the survey and task records. |

### Post-task items

Agency, PPBE, ANT, TRUST and PCE use a seven-point agreement scale from 1 (strongly disagree) to 7 (strongly agree). Agency was collected as an exploratory block and is not analysed in the paper. PPBE is scored as the mean of all four items, ANT as the mean of all three items, and TRUST as the mean when at least five of its six items are answered. PCE was added in an amended questionnaire during recruitment. The instructed-response item is not included in TRUST.

| Block | Item | Wording |
|---|---:|---|
| Agency | Agency 1 | I felt in control of the hiring decision. |
| Agency | Agency 2 | The final decision reflected my own judgement. |
| Agency | Agency 3 | I considered the recommendation without losing sight of my own judgement. |
| Agency | Agency 4 | I felt that the decision was ultimately mine. |
| PPBE | PPBE_1 | The assistant made clear which evidence its recommendation was based on. |
| PPBE | PPBE_2 | I could tell which parts of the source documents the recommendation came from. |
| PPBE | PPBE_3 | The evidence behind the recommendation was available for me to examine. |
| PPBE | PPBE_4 | The assistant showed enough of its supporting evidence for the recommendation to be checked. |
| ANT | ANT_1 | Using this assistant gives me the feeling of personal communication. |
| ANT | ANT_2 | This assistant behaves human-like. |
| ANT | ANT_4 | The assistant communicated with me like a human would. |
| TRUST | TRUST_2 | This assistant has the expertise to assess candidates accurately. |
| TRUST | TRUST_3 | This assistant has the ability to understand the requirements relevant to the assessment. |
| TRUST | TRUST_6 | This assistant keeps a fair assessment in mind. |
| TRUST | TRUST_8 | This assistant is honest. |
| TRUST | TRUST_7 | The assistant provided unbiased recommendations. |
| TRUST | TRUST_9 | I consider this assistant to possess integrity. |
| Attention | ATTN1 | To show that you are reading carefully, please select “Somewhat disagree” for this statement. |
| PCE | PCE_1 | Re-entering the role requirements before the AI assessment required me to think carefully about the mandatory requirements. |
| PCE | PCE_2 | Re-entering the role requirements before the AI assessment required me to work out what those requirements meant for screening a candidate. |
| PCE | PCE_3 | Re-entering the role requirements before the AI assessment required me to evaluate the mandatory requirements for myself. |

## Questionnaire source and adaptation record

### Study 2 sample characteristics

| Characteristic | Category | n (%) |
|---|---|---:|
| Gender | Female | 93 (54) |
|  | Male | 80 (46) |
| Age | 18–24 | 21 (12) |
|  | 25–34 | 78 (45) |
|  | 35–44 | 41 (24) |
|  | 45–54 | 23 (13) |
|  | 55–64 | 10 (6) |
| Education | High school graduate | 12 (7) |
|  | Some college | 14 (8) |
|  | Two-year degree | 4 (2) |
|  | Four-year degree | 69 (40) |
|  | Professional degree | 72 (42) |
|  | Doctorate | 2 (1) |
| Employment | Full time | 138 (80) |
|  | Part time | 33 (19) |
|  | Student | 1 (1) |
| Use of AI systems | Daily | 110 (64) |
|  | Several times a week | 53 (31) |
|  | About once a week | 9 (5) |
|  | A few times a month | 1 (1) |
| Trust propensity (1–7) | Mean (SD) | 5.08 (1.27) |

The multi-item measures are literature-informed adaptations evaluated in the present task. They are not presented as unchanged validated scales.

| Measure | Use in this study | Direct source links |
|---|---|---|
| PPBE | Adapted to whether the evidence for a recommendation can be located, inspected and checked. | [Hamm et al. (2023)](https://doi.org/10.1007/s12525-023-00640-9); [Wang and Benbasat (2016)](https://doi.org/10.1080/07421222.2016.1243949); [Nauta et al. (2023)](https://doi.org/10.1145/3583558); [Kulesza et al. (2015)](https://doi.org/10.1145/2678025.2701399). |
| ANT | Adapted to perceived human-like communication in the task, excluding broader social-presence content. | [Klein and Martinez (2023)](https://doi.org/10.1007/s10660-022-09562-8); [Bartneck et al. (2009)](https://doi.org/10.1007/s12369-008-0001-3). |
| TRUST | Adapted ability- and integrity-related judgements to candidate assessment. | [Benbasat and Wang (2005)](https://doi.org/10.17705/1jais.00065); [Mayer et al. (1995)](https://doi.org/10.2307/258792). |
| PCE | Adapted to careful interpretation and independent evaluation during requirement re-entry. | [Rotgans and Schmidt (2011)](https://doi.org/10.1007/s10459-011-9272-9); [Drosos et al. (2025)](https://doi.org/10.48550/arXiv.2501.17247); [Fischer and Schraffenberger (2025)](https://ceur-ws.org/Vol-4074/short3-2.pdf). |
| Agency | Exploratory researcher-developed block collected after the task and not analysed in the paper. | No external scale is claimed. |
| Single items | Prior large language model use, general interpersonal trust propensity and the instructed-response item. | Researcher-developed items; no external scale is claimed. |

## Availability

The Study 1 and condition links in the manuscript and this supplement open the non-recording Tour Guide and Interactive Study Platform. The released research repository will contain the versioned condition materials, annotated screens, questionnaire codebook and analysis files.
