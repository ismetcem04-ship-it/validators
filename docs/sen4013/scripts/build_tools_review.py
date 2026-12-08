"""Build the SEN4013 Part 1 deliverable: a general review of automated V&V and testing tools.

    ../.venv/bin/python scripts/build_tools_review.py      (from the project root)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from reportlab.platypus import CondPageBreak, NextPageTemplate, PageBreak  # noqa: E402

from pdfstyle import Doc, KeepTogether, P, Spacer, bullets, cm, table, toc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables" / "SEN4013_Part1_Review_of_Automated_VV_Tools.pdf"
MEMBERS = [("", "Abdulaziz Abdukhamidov"), ("", "İsmet Cem Gökçe"), ("", "Koray Karadağ")]

story = []
A = story.append


def H1(t):
    A(P(t, "h1"))


def H2(t):
    A(CondPageBreak(3 * cm))
    A(P(t, "h2"))


def B(t):
    A(P(t))


def L(items):
    A(KeepTogether(bullets(items)))


def T(rows, widths, caption):
    A(table(rows, widths))
    A(P(caption, "caption"))


# ------------------------------------------------------------------------------ title
A(Spacer(1, 2.2 * cm))
A(P("SEN4013 Software Verification and Validation - Project Part 1", "subtitle"))
A(P("A Review of Automated Software Verification, Validation and Testing Tools", "title"))
A(P("Concepts, tool families, key findings and current developments", "subtitle"))
A(Spacer(1, 0.6 * cm))
A(table([["Student ID", "Name"]] + [[i, n] for i, n in MEMBERS], [4 * cm, 9 * cm]))
A(Spacer(1, 0.8 * cm))
A(table([["Course", "SEN4013 Software Verification and Validation, Fall 2026-2027"],
         ["Instructor", "Derya Bodur"], ["Date", "December 2026"]], [4 * cm, 12.6 * cm], header=False))
A(Spacer(1, 1.0 * cm))
A(P("<b>Abstract.</b> Software is verified and validated by a growing family of automated tools, from unit-test "
    "frameworks that every developer uses daily to model checkers and proof assistants used for safety-critical "
    "systems. This review organises these tools by the V&amp;V question they answer and the guarantee they give, "
    "describes the main tool families with representative examples, and summarises what research and industrial "
    "experience have taught about their strengths and limits. Three findings run through the whole field: no "
    "single tool is sufficient, so effective quality assurance combines several; the hardest problem is usually "
    "not generating inputs but deciding whether an output is correct (the oracle problem); and the tools that "
    "succeed in practice are the ones that fit into developers' daily workflow. We close with current "
    "developments, in particular coverage-guided fuzzing at scale, mutation testing in industry and test "
    "generation with large language models.", "body"))
A(NextPageTemplate("rest"))
A(PageBreak())
A(P("Contents", "h1nt"))
A(toc())
A(PageBreak())

# ------------------------------------------------------------------------------ 1
H1("1. Introduction")
B("Verification asks whether software is built right - whether it conforms to its specification. Validation asks "
  "whether the right software is built - whether it serves its users' real purpose (Boehm, 1984). Both are "
  "expensive: testing and analysis commonly consume a large share of development effort, and defects that escape "
  "into production cost far more to fix than those found early. Automation attacks this cost in two ways. It "
  "makes repetitive activities - executing tests, measuring coverage, checking coding rules - cheap enough to run on "
  "every change, and it performs analyses that no human could do by hand, such as exploring millions of inputs or "
  "every reachable state of a concurrent protocol.")
B("This review is a general survey of automated V&amp;V and testing tools; it is not tied to a particular project. "
  "Section 2 recalls the concepts needed to compare tools. Section 3 proposes a taxonomy. Sections 4 to 12 describe "
  "the tool families, from dynamic testing to formal verification, each with representative tools and key findings "
  "from the literature. Section 13 compares the families, Section 14 summarises the main findings and current "
  "developments, and Section 15 concludes.")
B("<b>Method.</b> We selected tools that are (a) widely used in industry or open-source practice, or (b) frequently "
  "cited as representative of a technique in research. For each family we report what is automated, what guarantee "
  "the result provides, and what the family requires from its user. Sources are the tools' documentation, the "
  "course textbook (Pezzè &amp; Young, 2008), surveys and published industrial experience reports.")

# ------------------------------------------------------------------------------ 2
H1("2. Concepts for Comparing Tools")
H2("2.1 Static and dynamic techniques")
B("<b>Dynamic</b> techniques execute the program: testing, fuzzing, runtime verification. They can show the "
  "presence of a failure on a concrete input but, as Dijkstra observed, never its absence. <b>Static</b> techniques "
  "analyse the program without running it: linters, type checkers, abstract interpretation, model checking, "
  "deductive verification. They can reason about all executions but must approximate, because exact reasoning about "
  "arbitrary programs is undecidable.")
H2("2.2 Soundness, completeness and false alarms")
B("An analysis is <b>sound</b> for a property if it never misses a violation (no false negatives) and <b>complete</b> "
  "if every reported violation is real (no false positives). Practical tools must give up one of the two. Sound "
  "static analysers such as Astrée prove the absence of run-time errors but may raise false alarms; bug finders such "
  "as SpotBugs or Infer deliberately accept missed bugs to keep false alarms low, because developers stop reading "
  "reports that are often wrong (Sadowski et al., 2018). Testing is complete for the failures it shows and unsound "
  "for everything it does not try.")
H2("2.3 Test adequacy and the oracle problem")
B("An <b>adequacy criterion</b> decides when a test suite is 'enough': statement, branch, condition, MC/DC or path "
  "coverage on the code; equivalence classes and boundaries on the specification; killed mutants for fault-based "
  "testing. Tools make adequacy measurable, but coverage is only a proxy - a large study found coverage is not "
  "strongly correlated with fault detection once suite size is controlled for (Inozemtseva &amp; Holmes, 2014). The "
  "<b>oracle problem</b> - deciding whether an observed output is correct - remains the main obstacle to full "
  "automation (Barr et al., 2015). Tools address it with explicit assertions, specifications and contracts, implicit "
  "oracles (crashes, sanitizer reports, timeouts), properties that must always hold, and differential or "
  "metamorphic comparison between related executions.")

# ------------------------------------------------------------------------------ 3
H1("3. A Taxonomy of Automated V&amp;V Tools")
B("Table 1 organises the families covered in this review by what they automate and the kind of evidence they "
  "produce. The families are complementary: they address different classes of faults at different costs.")
T([["Family", "What is automated", "Evidence produced", "Representative tools"],
   ["Test execution frameworks", "running, organising and reporting tests", "pass/fail per test", "JUnit 5, pytest, NUnit, TestNG, Jest, GoogleTest"],
   ["Coverage analysers", "measuring which code the tests execute", "adequacy (proxy)", "JaCoCo, coverage.py, gcov/lcov, Istanbul, Coverlet"],
   ["Mutation testing", "injecting faults, checking they are detected", "fault-detection power of a suite", "PIT, Stryker, Major, mutmut, cosmic-ray, Mull"],
   ["Static analysis", "checking code without running it", "warnings, type errors, rule violations", "SonarQube, SpotBugs, Error Prone, Infer, CodeQL, Semgrep, mypy"],
   ["Test generation", "creating inputs (and sometimes assertions)", "new tests, coverage", "Randoop, EvoSuite, Pynguin, KLEE, Pex, Hypothesis"],
   ["Fuzzing", "massive input generation with feedback", "crashing / misbehaving inputs", "AFL++, libFuzzer, honggfuzz, Jazzer, Atheris, OSS-Fuzz"],
   ["Model checking", "exploring all states of a model or program", "proof of property or counterexample", "SPIN, NuSMV/nuXmv, UPPAAL, TLA+/TLC, CBMC, JPF"],
   ["Deductive verification", "proving code meets a formal contract", "machine-checked proof", "Frama-C, Dafny, KeY, Why3, SPARK, Coq, Isabelle, Lean"],
   ["Model-based / combinatorial", "deriving tests from models or parameter spaces", "systematic test suites", "GraphWalker, Spec Explorer, fMBT, ACTS, PICT"],
   ["Runtime verification", "monitoring executions against properties", "violations at run time", "JavaMOP, LARVA, sanitizers, Valgrind, Daikon"],
   ["System-level automation", "driving UIs, APIs, load and attacks", "end-to-end pass/fail, metrics", "Selenium, Playwright, Cypress, Postman, JMeter, Gatling, k6, OWASP ZAP"],
   ["CI and regression", "running all of the above on each change", "continuous quality signal", "Jenkins, GitHub Actions, GitLab CI, Ekstazi, Bazel"]],
  [3.3 * cm, 4.2 * cm, 3.6 * cm, 5.5 * cm], "Table 1 - Families of automated V&amp;V tools.")

# ------------------------------------------------------------------------------ 4
H1("4. Test Execution Frameworks")
B("The xUnit family, which descends from Kent Beck's SUnit for Smalltalk and JUnit for Java, is the foundation of "
  "automated testing. A framework discovers test methods, runs each in isolation with set-up and tear-down "
  "(fixtures), compares results through assertions and reports failures. Modern frameworks add parametrised tests "
  "(one test body, many inputs), tags and selection, parallel execution and machine-readable reports such as JUnit "
  "XML that every CI server understands.")
L(["<b>JUnit 5</b> (Java) separates the platform from the 'Jupiter' programming model and supports extensions, "
   "nested and parametrised tests; <b>TestNG</b> adds dependency ordering and data providers.",
   "<b>pytest</b> (Python) replaces boiler-plate with plain <i>assert</i> statements that it rewrites to show "
   "detailed differences, and offers dependency-injected fixtures, parametrisation, expected failures "
   "(<i>xfail</i>) and a large plug-in ecosystem (coverage, parallelism, randomised order).",
   "<b>NUnit / xUnit.net</b> (.NET), <b>GoogleTest</b> (C++), <b>Jest</b> and <b>Vitest</b> (JavaScript) follow the "
   "same model; Jest popularised <i>snapshot testing</i>, which stores an output once and flags any later change.",
   "<b>Test doubles</b>: Mockito, unittest.mock and Sinon replace collaborators with mocks or stubs so that units "
   "can be tested in isolation and interactions can be verified.",
   "<b>Behaviour-driven development</b> tools such as Cucumber and Behave execute scenarios written in "
   "Given-When-Then form, linking acceptance criteria written with users (validation) to automated checks."])
B("<b>Key finding.</b> Frameworks themselves are mature; the recurring problem is the quality of the tests written "
  "with them. Flaky tests - tests that pass and fail on the same code - erode trust in automation. In an empirical "
  "study of flaky tests in open-source projects, asynchronous waits, concurrency and test-order dependency were the "
  "most common causes (Luo et al., 2014). Frameworks now help by randomising test order and re-running failures, and "
  "large companies quarantine flaky tests automatically.")

# ------------------------------------------------------------------------------ 5
H1("5. Coverage Analysers")
B("Coverage tools instrument the program (at source, bytecode or binary level) and record which elements the tests "
  "execute. <b>JaCoCo</b> instruments Java bytecode on the fly and reports instruction, line, branch and cyclomatic "
  "coverage; <b>coverage.py</b> uses Python's tracing hooks and supports branch measurement; <b>gcov/lcov</b> and "
  "LLVM's source-based coverage serve C and C++; <b>Istanbul/nyc</b> and V8's built-in coverage serve JavaScript. "
  "For avionics, automotive and other safety standards (DO-178C, ISO 26262), qualified commercial tools such as "
  "VectorCAST, LDRA or BullseyeCoverage measure MC/DC, which requires showing that each condition independently "
  "affects its decision.")
B("<b>Key findings.</b> Coverage is an excellent <i>inadequacy</i> indicator: uncovered code is certainly untested. "
  "It is a poor <i>adequacy</i> indicator: covered code may be executed without any assertion checking its effect, "
  "and branch coverage ignores the individual operands of compound conditions, so infeasible or redundant "
  "conditions can hide behind 100% branch coverage. Studies therefore recommend using coverage to find gaps, not "
  "as a target to maximise (Inozemtseva &amp; Holmes, 2014). Google's experience with code coverage across its "
  "monorepo showed that developers find coverage most useful at code-review time, when it is shown for the changed "
  "lines only (Ivanković et al., 2019).")

# ------------------------------------------------------------------------------ 6
H1("6. Mutation Testing Tools")
B("Mutation testing evaluates a test suite by seeding small syntactic faults - <i>mutants</i> - into the program, "
  "for example replacing <i>&lt;</i> with <i>&lt;=</i>, negating a condition or deleting a statement, and running "
  "the tests against each mutant. A mutant is <i>killed</i> if some test fails; the proportion of killed mutants is "
  "the <b>mutation score</b>. Two hypotheses justify the approach: programmers write programs that are nearly "
  "correct (competent programmer), and tests that detect simple faults also detect complex ones (coupling effect) "
  "(Jia &amp; Harman, 2011). Just et al. (2014) found that mutant detection is significantly correlated with real "
  "fault detection, independently of code coverage.")
T([["Tool", "Language", "Notable characteristics"],
   ["PIT (Pitest)", "Java / JVM", "Bytecode mutation, runs only the tests that cover each mutant, Maven/Gradle integration; de-facto standard on the JVM"],
   ["Major", "Java", "Compiler-integrated mutation used widely in research (e.g. with the Defects4J benchmark)"],
   ["Stryker", "JavaScript/TypeScript, C#, Scala", "Mutant schemata (all mutants compiled once), HTML reports, dashboards"],
   ["mutmut, cosmic-ray, MutPy", "Python", "Source-level mutation; mutmut is simple to adopt, cosmic-ray supports distributed execution"],
   ["Mull, Dextool", "C / C++", "LLVM-IR based mutation, avoiding recompilation per mutant"],
   ["Google's mutation system", "many", "Mutants reported as code-review comments on changed lines only (Petrovic &amp; Ivankovic, 2018)"]],
  [3.6 * cm, 3.4 * cm, 9.6 * cm], "Table 2 - Representative mutation testing tools.")
B("<b>Key findings and challenges.</b> (1) <i>Cost</i>: every mutant needs a test run. Tools reduce it by running "
  "only the tests that cover the mutated line, compiling all mutants at once (mutant schemata), selecting a subset "
  "of operators or sampling mutants, and analysing only changed code. (2) <i>Equivalent mutants</i>: some mutants "
  "behave exactly like the original program and can never be killed; deciding equivalence is undecidable in "
  "general, so a human must inspect survivors. (3) <i>Tool blind spots</i>: a tool may silently skip constructs it "
  "cannot instrument safely (for example decorated functions, generated code or constructors), so a high score can "
  "describe less code than the user assumes; reading the tool's report of what was mutated is essential. "
  "(4) <i>Industrial adoption</i>: Google showed mutation testing can scale when it is incremental and presented "
  "as actionable review comments, and that developers find surviving mutants useful for improving tests "
  "(Petrovic &amp; Ivankovic, 2018).")

# ------------------------------------------------------------------------------ 7
H1("7. Static Analysis Tools")
B("Static analysis tools range from fast syntactic checks to deep semantic reasoning:")
L(["<b>Linters and style checkers</b> - ESLint, Pylint, Ruff, Checkstyle - enforce conventions and catch simple "
   "mistakes such as unused variables or shadowed names in milliseconds.",
   "<b>Type checkers</b> - the TypeScript compiler, mypy, Pyright - add static typing to dynamic languages and catch "
   "whole classes of errors (calling a string method on an integer, missing None checks) before run time.",
   "<b>Bug-pattern finders</b> - SpotBugs, PMD, Error Prone - match known faulty patterns such as ignored return "
   "values, wrong equals/hashCode pairs or format-string mismatches.",
   "<b>Deep semantic analysers</b> - Meta's <b>Infer</b> uses separation logic and bi-abduction to find null "
   "dereferences, resource leaks and data races compositionally, i.e. procedure by procedure, so it scales to "
   "millions of lines and analyses only what a change touches (Distefano et al., 2019). <b>Astrée</b> and "
   "<b>Polyspace</b> use abstract interpretation to prove the absence of run-time errors in embedded C.",
   "<b>Security analysers (SAST)</b> - GitHub's <b>CodeQL</b> treats code as a database queried for vulnerable "
   "data flows; <b>Semgrep</b> matches code-like patterns; <b>Bandit</b> checks Python; <b>SonarQube</b> combines "
   "rules, metrics and 'quality gates' that can block a merge."])
B("<b>Key findings.</b> Adoption depends less on analytical power than on developer experience. Google's "
  "experience shows that checks must have a low effective false-positive rate, give actionable messages and appear "
  "at the right moment - in the compiler or the code review, not in a separate report nobody reads (Sadowski et al., "
  "2018). Meta reports the same: findings reported at code review on the changed code were fixed at a high rate, "
  "while the same findings in batch reports were largely ignored (Distefano et al., 2019).")

# ------------------------------------------------------------------------------ 8
H1("8. Automated Test Generation")
B("Test generation tools create test inputs - and sometimes assertions - without a human writing them. The main "
  "approaches are:")
L(["<b>Random and feedback-directed generation.</b> <b>Randoop</b> builds sequences of method calls for Java "
   "classes, extends only sequences that executed without errors and keeps those that reveal contract violations "
   "(Pacheco et al., 2007).",
   "<b>Search-based generation.</b> <b>EvoSuite</b> evolves whole test suites with a genetic algorithm guided by "
   "coverage goals and produces JUnit tests with assertions describing the observed behaviour (Fraser &amp; Arcuri, "
   "2011). <b>Pynguin</b> brings the approach to Python (Lukasczyk &amp; Fraser, 2022).",
   "<b>Symbolic and concolic execution.</b> These tools treat inputs as symbols, collect the path conditions along "
   "each path and ask a constraint solver for inputs that take new paths. <b>KLEE</b> generated tests reaching high "
   "coverage of GNU Coreutils and found serious bugs in that heavily tested code (Cadar et al., 2008). DART and CUTE "
   "introduced concolic (concrete + symbolic) execution; Microsoft's <b>SAGE</b> applied whitebox fuzzing to file "
   "parsers in Windows (Godefroid et al., 2012); Pex became Visual Studio's IntelliTest. Path explosion and "
   "constraints the solver cannot handle (floating point, hashing, native calls) limit these tools (Cadar &amp; Sen, "
   "2013).",
   "<b>Property-based testing.</b> QuickCheck for Haskell (Claessen &amp; Hughes, 2000), <b>Hypothesis</b> for Python "
   "(MacIver et al., 2019) and jqwik for Java generate many inputs for a property that must always hold (e.g. "
   "'decode(encode(x)) == x') and shrink a failing input to a minimal example. They partially solve the oracle "
   "problem by turning the specification into executable properties.",
   "<b>Generation with large language models (LLMs).</b> Since 2023, LLMs have been used to write unit tests "
   "directly from code and documentation. TestPilot generated tests for npm packages with coverage competitive with "
   "earlier tools (Schäfer et al., 2024); CodaMosa used an LLM to help a search-based generator escape coverage "
   "plateaus (Lemieux et al., 2023); Meta's TestGen-LLM only proposes generated tests that compile, pass reliably and "
   "increase coverage, and engineers accepted most of its recommendations (Alshahwan et al., 2024)."])
B("<b>Key findings.</b> Generators readily achieve high coverage, but generated assertions describe what the code "
  "<i>does</i>, not what it <i>should</i> do: they are excellent regression oracles and weak correctness oracles. "
  "Generated tests are also harder to read and maintain than hand-written ones. LLM-based tools write more natural "
  "tests but can produce tests that do not compile, are flaky or assert wrong behaviour, which is why industrial "
  "deployments filter every candidate automatically before a human sees it.")

# ------------------------------------------------------------------------------ 9
H1("9. Fuzzing")
B("Fuzzing feeds a program with large numbers of generated inputs and watches for crashes, hangs or sanitizer "
  "reports. <i>Black-box</i> fuzzers mutate inputs blindly; <i>grammar-based</i> fuzzers generate syntactically valid "
  "inputs from a grammar; <i>coverage-guided grey-box</i> fuzzers - pioneered by <b>American Fuzzy Lop (AFL)</b> and "
  "continued by <b>AFL++</b>, <b>libFuzzer</b> and <b>honggfuzz</b> - keep any input that reaches new code and mutate "
  "it further, which lets them discover deep input structure without a specification. <b>Jazzer</b> (JVM) and "
  "<b>Atheris</b> (Python) bring the same approach to managed languages.")
B("Because fuzzers have no functional oracle, they rely on implicit ones. Compiler-inserted <b>sanitizers</b> turn "
  "silent memory errors into immediate, reported failures: AddressSanitizer detects out-of-bounds accesses and "
  "use-after-free (Serebryany et al., 2012); UndefinedBehaviorSanitizer and ThreadSanitizer cover undefined behaviour "
  "and data races. Assertions and differential comparison between two implementations add functional checks.")
B("<b>Key findings.</b> Fuzzing is one of the most productive automated techniques in industry. Google's "
  "<b>OSS-Fuzz</b> continuously fuzzes more than a thousand open-source projects and has reported tens of thousands "
  "of bugs, many of them security vulnerabilities. The survey by Manès et al. (2021) identifies seed selection, "
  "input structure, crash triage and deduplication as the main remaining challenges; integrating fuzz targets into "
  "CI, as is now common, turns fuzzing from a one-off audit into a regression activity.")

# ------------------------------------------------------------------------------ 10
H1("10. Model Checking and Formal Verification")
B("Formal tools give the strongest guarantees: for every input and every interleaving, a property holds - or a "
  "concrete counterexample shows how it fails.")
L(["<b>Explicit-state model checkers</b> explore all reachable states of a model. <b>SPIN</b> checks models written "
   "in Promela against linear temporal logic properties (Holzmann, 1997); <b>TLC</b> checks <b>TLA+</b> "
   "specifications (Lamport, 2002); <b>UPPAAL</b> verifies networks of timed automata for real-time systems; "
   "<b>Java PathFinder</b> model-checks Java bytecode.",
   "<b>Symbolic model checkers</b> such as NuSMV/nuXmv represent state sets with BDDs or SAT/SMT formulas; "
   "<b>bounded model checkers</b> such as <b>CBMC</b> unroll C programs up to a bound and use a SAT/SMT solver to "
   "find assertion violations, overflows and memory errors (Clarke et al., 2004).",
   "<b>Deductive verifiers</b> prove that code satisfies pre- and post-conditions and loop invariants written by "
   "the developer: <b>Frama-C</b> (C, ACSL contracts), <b>KeY</b> (Java), <b>SPARK</b> (Ada), <b>Why3</b>, and "
   "verification-aware languages such as <b>Dafny</b>, whose compiler checks proofs with an SMT solver as the program "
   "is written (Leino, 2010).",
   "<b>Proof assistants</b> - Coq (now Rocq), Isabelle/HOL, Lean - check proofs of arbitrary mathematical depth; "
   "landmark results include the verified C compiler CompCert (Leroy, 2009) and the seL4 microkernel, proved to "
   "implement its specification (Klein et al., 2009)."])
B("<b>Key findings.</b> The classic obstacle of model checking is <i>state explosion</i>; abstraction, partial-order "
  "reduction, symbolic representations and bounding keep it manageable. Deductive verification shifts the cost to "
  "writing specifications and invariants, which requires expertise. Industrial experience nevertheless shows that "
  "lightweight formal methods pay off for the hardest parts of a system: Amazon Web Services engineers used TLA+ to "
  "find subtle design bugs in distributed protocols that testing had not found (Newcombe et al., 2015). The trend "
  "is toward 'push-button' tools (CBMC in CI, Infer's compositional proofs, Dafny's integrated checking) that hide "
  "most of the formalism.")

# ------------------------------------------------------------------------------ 11
H1("11. Model-Based and Combinatorial Testing Tools")
B("<b>Model-based testing</b> derives tests from a behavioural model - typically a finite state machine, UML state "
  "chart or a program in a modelling language - and uses the same model as oracle (Utting et al., 2012). "
  "<b>GraphWalker</b> generates paths through state graphs to drive web or API tests; Microsoft's <b>Spec Explorer</b> "
  "explored C# model programs and was used to test protocol documentation; <b>fMBT</b> and <b>Modbat</b> offer "
  "similar capabilities. Coverage criteria are defined on the model: all states, all transitions, all transition "
  "pairs. The cost lies in building and maintaining the model; the benefit is that a model change regenerates the "
  "whole test suite.")
B("<b>Combinatorial testing</b> tools address systems with many configuration parameters. Empirical work at NIST "
  "found that the faults studied were triggered by interactions of at most six parameters, most by one or two "
  "(Kuhn et al., 2004). Covering arrays therefore test all t-way combinations with a tiny fraction of the full "
  "Cartesian product. <b>ACTS</b> (NIST) and <b>PICT</b> (Microsoft; Czerwonka, 2006) generate such arrays and "
  "support constraints between parameters - for example, five boolean options need only six tests for pairwise "
  "coverage instead of 32.")

# ------------------------------------------------------------------------------ 12
H1("12. Runtime Verification and System-Level Automation")
H2("12.1 Runtime verification and dynamic analysis")
B("Runtime verification monitors an executing system against formally specified properties. <b>JavaMOP</b> "
  "generates efficient monitors from parametric specifications such as 'an iterator must not be used after its "
  "collection is modified' (Jin et al., 2012); <b>LARVA</b> monitors Java programs against automata-based "
  "properties. Lighter-weight dynamic analysis includes <b>Valgrind</b> (memory errors and leaks), the sanitizers "
  "mentioned in Section 9, and <b>Daikon</b>, which infers likely invariants from executions that can then become "
  "assertions (Ernst et al., 2007). Runtime verification complements testing in production-like environments, where "
  "states occur that no test anticipated.")
H2("12.2 GUI, API, performance and security test automation")
L(["<b>Web and mobile UI</b>: <b>Selenium WebDriver</b> (a W3C standard) drives real browsers; <b>Playwright</b> and "
   "<b>Cypress</b> add automatic waiting, tracing and network control, which reduces flakiness; <b>Appium</b> extends "
   "the WebDriver model to mobile apps.",
   "<b>API and contract testing</b>: <b>Postman</b>/Newman and <b>REST Assured</b> test HTTP services; <b>Pact</b> "
   "verifies that consumers and providers of a service agree on a contract, catching integration breaks early.",
   "<b>Performance and load</b>: <b>Apache JMeter</b>, <b>Gatling</b>, <b>Locust</b> and <b>k6</b> simulate many users "
   "and report latency and throughput; they validate non-functional requirements that functional tests ignore.",
   "<b>Dynamic security testing (DAST)</b>: <b>OWASP ZAP</b> and <b>Burp Suite</b> crawl and attack running web "
   "applications to find injection, cross-site scripting and configuration weaknesses."])
B("<b>Key finding.</b> End-to-end tests give the most realistic validation evidence but are slow and the most "
  "prone to flakiness, which is why the 'test pyramid' recommends many unit tests, fewer integration tests and few "
  "end-to-end tests. Newer UI tools address brittleness with auto-waiting and resilient element locators.")
H2("12.3 Continuous integration and regression testing")
B("CI servers - <b>Jenkins</b>, <b>GitHub Actions</b>, <b>GitLab CI</b> - run builds, tests, coverage, static analysis "
  "and fuzzing on every change and block merges that violate quality gates. As suites grow, re-running everything "
  "becomes too slow, so <b>regression test selection</b> runs only the tests affected by a change: <b>Ekstazi</b> "
  "tracks file-level dependencies of each test and substantially reduced test time in open-source projects "
  "(Gligoric et al., 2015); build systems such as Bazel provide the same at scale. Test prioritisation orders tests so "
  "that likely failures are reported first.")

# ------------------------------------------------------------------------------ 13
H1("13. Comparative Discussion")
T([["Family", "Guarantee", "Main cost", "Oracle needed", "Typical use"],
   ["Unit testing + coverage", "failures on chosen inputs; gaps", "writing tests", "explicit assertions", "every project, every change"],
   ["Mutation testing", "strength of a test suite", "CPU time, equivalent mutants", "the existing tests", "critical modules, test improvement"],
   ["Static analysis", "rule / pattern / type violations", "false positives, tuning", "rules or types", "every change, in review"],
   ["Test generation", "coverage, regression oracles", "readability, oracle quality", "implicit or observed", "legacy code, coverage gaps"],
   ["Fuzzing", "crashes on unusual inputs", "CPU time, harnesses, triage", "crashes, sanitizers", "parsers, security-relevant code"],
   ["Model checking", "property holds for all states (of a model)", "modelling, state explosion", "temporal properties", "protocols, concurrency, designs"],
   ["Deductive verification", "proof for all inputs", "specification and proof effort", "formal contracts", "safety-/security-critical cores"],
   ["Model-based / combinatorial", "systematic coverage of model / parameters", "building models", "the model", "protocols, configurable systems"],
   ["Runtime verification", "violations in real executions", "run-time overhead", "monitored properties", "production, long-running systems"],
   ["System-level automation", "end-to-end and non-functional behaviour", "slowness, flakiness", "assertions, SLAs", "acceptance, release gates"]],
  [3.4 * cm, 3.8 * cm, 3.2 * cm, 2.8 * cm, 3.4 * cm], "Table 3 - Comparison of the tool families.")
B("Two dimensions explain most of Table 3. Moving down the table, guarantees become stronger - from 'this input "
  "worked' to 'every input works' - and the human effort needed to state <i>what</i> must hold rises sharply. "
  "Orthogonally, tools differ in how early they apply: static analysis and formal methods can run before the code "
  "executes or even before it exists (on models), while testing, fuzzing and runtime verification need a running "
  "system. A sound strategy therefore combines a cheap, broad layer (unit tests, coverage, linters, type checking in "
  "CI) with targeted deep techniques where failure is costly (mutation testing for critical logic, fuzzing for "
  "parsers, model checking for protocols, proofs for kernels).")

# ------------------------------------------------------------------------------ 14
H1("14. Key Findings and Current Developments")
H2("14.1 Key findings")
L(["<b>Combination beats any single tool.</b> Each family finds faults the others miss: coverage finds unexecuted "
   "code, mutation testing finds unchecked code, fuzzing finds unexpected inputs, formal methods find "
   "design errors that no test reaches.",
   "<b>The oracle is the bottleneck.</b> Generating inputs is largely solved; deciding correctness is not. Properties, "
   "contracts, sanitizers and differential testing are the practical answers.",
   "<b>Metrics are proxies.</b> Coverage and even mutation scores measure test suites, not software quality; they are "
   "most valuable for finding what is missing.",
   "<b>Workflow integration decides adoption.</b> Tools that report on changed code during review, with few false "
   "alarms, are used; batch reports are ignored.",
   "<b>Tools have blind spots.</b> Every tool silently ignores something - code it cannot instrument, constructs its "
   "parser does not model, paths its solver cannot handle - so tool output must be read critically."])
H2("14.2 Current developments")
L(["<b>Continuous, large-scale fuzzing</b> as a service (OSS-Fuzz, ClusterFuzz) and fuzzing in CI pipelines.",
   "<b>Mutation testing in industry</b>, made affordable by incremental, diff-based analysis and review integration.",
   "<b>LLM-assisted testing and verification</b>: generating unit tests, fuzz harnesses, property specifications "
   "and even proof steps; the open problems are hallucinated assertions, flakiness and trust, which current systems "
   "address by automatically filtering every generated artefact.",
   "<b>Verification-aware programming</b>: languages and tools such as Dafny, Rust's ownership system with verifiers "
   "like Kani and Prusti, and SPARK bring proofs closer to everyday development.",
   "<b>Shift-left and shift-right together</b>: more checks before merge (static analysis, contracts) and more "
   "monitoring after release (runtime verification, observability, canary analysis)."])

# ------------------------------------------------------------------------------ 15
H1("15. Conclusion")
B("Automated V&amp;V tools now cover the whole spectrum from executing hand-written unit tests to machine-checked "
  "proofs of operating-system kernels. They differ in the guarantee they provide and the effort they demand, and the "
  "literature consistently shows that they are complementary rather than competing. For practitioners, the most "
  "important lessons are to use cheap tools broadly and expensive tools where failures are costly, to treat coverage "
  "and similar metrics as guides rather than goals, to invest in oracles, and to integrate tools into the daily "
  "development workflow so that their findings are acted upon. With fuzzing at scale, industrial mutation testing "
  "and language-model assistance, the degree of automation is still growing - but deciding what the software "
  "<i>should</i> do remains a human responsibility.")

# ------------------------------------------------------------------------------ refs
A(P("References", "h1"))
REFS = [
    "Alshahwan, N., Chheda, J., Finegenova, A., Gokkaya, B., Harman, M., Harper, I., Marginean, A., Sengupta, S., &amp; Wang, E. (2024). Automated unit test improvement using large language models at Meta. In <i>Companion Proceedings of the 32nd ACM International Conference on the Foundations of Software Engineering</i> (pp. 185-196). ACM.",
    "Barr, E. T., Harman, M., McMinn, P., Shahbaz, M., &amp; Yoo, S. (2015). The oracle problem in software testing: A survey. <i>IEEE Transactions on Software Engineering, 41</i>(5), 507-525.",
    "Boehm, B. W. (1984). Verifying and validating software requirements and design specifications. <i>IEEE Software, 1</i>(1), 75-88.",
    "Cadar, C., Dunbar, D., &amp; Engler, D. (2008). KLEE: Unassisted and automatic generation of high-coverage tests for complex systems programs. In <i>Proceedings of the 8th USENIX Symposium on Operating Systems Design and Implementation</i> (pp. 209-224).",
    "Cadar, C., &amp; Sen, K. (2013). Symbolic execution for software testing: Three decades later. <i>Communications of the ACM, 56</i>(2), 82-90.",
    "Claessen, K., &amp; Hughes, J. (2000). QuickCheck: A lightweight tool for random testing of Haskell programs. In <i>Proceedings of the 5th ACM SIGPLAN International Conference on Functional Programming</i> (pp. 268-279).",
    "Clarke, E., Kroening, D., &amp; Lerda, F. (2004). A tool for checking ANSI-C programs. In <i>Tools and Algorithms for the Construction and Analysis of Systems (TACAS 2004)</i> (pp. 168-176). Springer.",
    "Czerwonka, J. (2006). Pairwise testing in the real world: Practical extensions to test-case scenarios. In <i>Proceedings of the 24th Pacific Northwest Software Quality Conference</i> (pp. 419-430).",
    "Distefano, D., Fähndrich, M., Logozzo, F., &amp; O'Hearn, P. W. (2019). Scaling static analyses at Facebook. <i>Communications of the ACM, 62</i>(8), 62-70.",
    "Ernst, M. D., Perkins, J. H., Guo, P. J., McCamant, S., Pacheco, C., Tschantz, M. S., &amp; Xiao, C. (2007). The Daikon system for dynamic detection of likely invariants. <i>Science of Computer Programming, 69</i>(1-3), 35-45.",
    "Fraser, G., &amp; Arcuri, A. (2011). EvoSuite: Automatic test suite generation for object-oriented software. In <i>Proceedings of the 19th ACM SIGSOFT Symposium on the Foundations of Software Engineering</i> (pp. 416-419).",
    "Gligoric, M., Eloussi, L., &amp; Marinov, D. (2015). Practical regression test selection with dynamic file dependencies. In <i>Proceedings of the 2015 International Symposium on Software Testing and Analysis</i> (pp. 211-222).",
    "Godefroid, P., Levin, M. Y., &amp; Molnar, D. (2012). SAGE: Whitebox fuzzing for security testing. <i>Communications of the ACM, 55</i>(3), 40-44.",
    "Holzmann, G. J. (1997). The model checker SPIN. <i>IEEE Transactions on Software Engineering, 23</i>(5), 279-295.",
    "Inozemtseva, L., &amp; Holmes, R. (2014). Coverage is not strongly correlated with test suite effectiveness. In <i>Proceedings of the 36th International Conference on Software Engineering</i> (pp. 435-445).",
    "Ivanković, M., Petrović, G., Just, R., &amp; Fraser, G. (2019). Code coverage at Google. In <i>Proceedings of the 27th ACM Joint Meeting on European Software Engineering Conference and Symposium on the Foundations of Software Engineering</i> (pp. 955-963).",
    "Jia, Y., &amp; Harman, M. (2011). An analysis and survey of the development of mutation testing. <i>IEEE Transactions on Software Engineering, 37</i>(5), 649-678.",
    "Jin, D., Meredith, P. O., Lee, C., &amp; Roşu, G. (2012). JavaMOP: Efficient parametric runtime monitoring framework. In <i>Proceedings of the 34th International Conference on Software Engineering</i> (pp. 1427-1430).",
    "Just, R., Jalali, D., Inozemtseva, L., Ernst, M. D., Holmes, R., &amp; Fraser, G. (2014). Are mutants a valid substitute for real faults in software testing? In <i>Proceedings of the 22nd ACM SIGSOFT International Symposium on Foundations of Software Engineering</i> (pp. 654-665).",
    "Klein, G., Elphinstone, K., Heiser, G., Andronick, J., Cock, D., Derrin, P., Elkaduwe, D., Engelhardt, K., Kolanski, R., Norrish, M., Sewell, T., Tuch, H., &amp; Winwood, S. (2009). seL4: Formal verification of an OS kernel. In <i>Proceedings of the 22nd ACM Symposium on Operating Systems Principles</i> (pp. 207-220).",
    "Kuhn, D. R., Wallace, D. R., &amp; Gallo, A. M. (2004). Software fault interactions and implications for software testing. <i>IEEE Transactions on Software Engineering, 30</i>(6), 418-421.",
    "Lamport, L. (2002). <i>Specifying systems: The TLA+ language and tools for hardware and software engineers</i>. Addison-Wesley.",
    "Leino, K. R. M. (2010). Dafny: An automatic program verifier for functional correctness. In <i>Logic for Programming, Artificial Intelligence, and Reasoning (LPAR-16)</i> (pp. 348-370). Springer.",
    "Lemieux, C., Inala, J. P., Lahiri, S. K., &amp; Sen, S. (2023). CodaMosa: Escaping coverage plateaus in test generation with pre-trained large language models. In <i>Proceedings of the 45th International Conference on Software Engineering</i> (pp. 919-931).",
    "Leroy, X. (2009). Formal verification of a realistic compiler. <i>Communications of the ACM, 52</i>(7), 107-115.",
    "Lukasczyk, S., &amp; Fraser, G. (2022). Pynguin: Automated unit test generation for Python. In <i>Proceedings of the 44th International Conference on Software Engineering: Companion Proceedings</i> (pp. 168-172).",
    "Luo, Q., Hariri, F., Eloussi, L., &amp; Marinov, D. (2014). An empirical analysis of flaky tests. In <i>Proceedings of the 22nd ACM SIGSOFT International Symposium on Foundations of Software Engineering</i> (pp. 643-653).",
    "MacIver, D. R., Hatfield-Dodds, Z., &amp; many other contributors. (2019). Hypothesis: A new approach to property-based testing. <i>Journal of Open Source Software, 4</i>(43), 1891.",
    "Manès, V. J. M., Han, H., Han, C., Cha, S. K., Egele, M., Schwartz, E. J., &amp; Woo, M. (2021). The art, science, and engineering of fuzzing: A survey. <i>IEEE Transactions on Software Engineering, 47</i>(11), 2312-2331.",
    "Newcombe, C., Rath, T., Zhang, F., Munteanu, B., Brooker, M., &amp; Deardeuff, M. (2015). How Amazon Web Services uses formal methods. <i>Communications of the ACM, 58</i>(4), 66-73.",
    "Pacheco, C., Lahiri, S. K., Ernst, M. D., &amp; Ball, T. (2007). Feedback-directed random test generation. In <i>Proceedings of the 29th International Conference on Software Engineering</i> (pp. 75-84).",
    "Petrović, G., &amp; Ivanković, M. (2018). State of mutation testing at Google. In <i>Proceedings of the 40th International Conference on Software Engineering: Software Engineering in Practice</i> (pp. 163-171).",
    "Pezzè, M., &amp; Young, M. (2008). <i>Software testing and analysis: Process, principles, and techniques</i>. Wiley.",
    "Sadowski, C., Aftandilian, E., Eagle, A., Miller-Cushon, L., &amp; Jaspan, C. (2018). Lessons from building static analysis tools at Google. <i>Communications of the ACM, 61</i>(4), 58-66.",
    "Schäfer, M., Nadi, S., Eghbali, A., &amp; Tip, F. (2024). An empirical evaluation of using large language models for automated unit test generation. <i>IEEE Transactions on Software Engineering, 50</i>(1), 85-105.",
    "Serebryany, K., Bruening, D., Potapenko, A., &amp; Vyukov, D. (2012). AddressSanitizer: A fast address sanity checker. In <i>Proceedings of the 2012 USENIX Annual Technical Conference</i> (pp. 309-318).",
    "Utting, M., Pretschner, A., &amp; Legeard, B. (2012). A taxonomy of model-based testing approaches. <i>Software Testing, Verification and Reliability, 22</i>(5), 297-312.",
]
for r in REFS:
    A(P(r, "ref"))

OUT.parent.mkdir(exist_ok=True)
doc = Doc(str(OUT), "SEN4013 - Part 1 - Review of Automated V&V and Testing Tools",
          title="SEN4013 Part 1 - Review of Automated V&V Tools", author="Abdukhamidov, Gökçe, Karadağ")
doc.multiBuild(story)
print("written", OUT)
