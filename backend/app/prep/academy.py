"""Study modules use stable topic/title IDs. Only return solutions after an attempt."""

from pathlib import Path
from random import Random
from .catalog import BANK, EXERCISES, LESSONS

COURSES = {}
CHECKS = {}


def add(topic, unit, correct, why):
    key = topic + "|" + unit["title"]
    if key in CHECKS:
        raise ValueError(f"Duplicate module {key}")
    unit["key"] = key
    CHECKS[key] = (str(correct), why)
    COURSE = COURSES[topic]
    COURSE["units"].append(unit)


for line in (
    Path(__file__).with_name("curriculum.txt").read_text(encoding="utf-8").splitlines()
):
    if not line:
        continue
    if line.startswith("#"):
        subject, area, project = line[1:].split("|")
        COURSES[subject] = dict(area=area, project=project, units=[])
    else:
        title, lesson, sample, apply, question, correct, b, c, why = line.split("|")
        opts = [correct, b, c]
        Random(subject + title).shuffle(opts)
        add(
            subject,
            dict(
                title=title,
                lesson=lesson,
                sample=sample,
                apply=apply,
                question=question,
                options=opts,
            ),
            correct,
            why,
        )


for line in (
    Path(__file__).with_name("workshops.txt").read_text(encoding="utf-8").splitlines()
):
    if not line.strip():
        continue
    if line.startswith("#"):
        subject = line[1:]
        continue
    title, lesson, sample, apply, question, correct, b, c, why = line.split("|")
    opts = [correct, b, c]
    Random(subject + title).shuffle(opts)
    add(
        subject,
        dict(
            title=title,
            lesson=lesson,
            sample=sample,
            apply=apply,
            question=question,
            options=opts,
            workshop=True,
        ),
        correct,
        why,
    )


def textbook():
    chapters = {}
    text = Path(__file__).with_name("readings.txt").read_text(encoding="utf-8")
    for block in text.strip().removeprefix("#").split("\n#"):
        header, lesson, concept, example, code, tradeoff, trap, practice, quiz = (
            block.strip().splitlines()
        )
        subject, title, language = header.split("|")
        question, correct, b, c, why = quiz.split("|")
        opts = [correct, b, c]
        Random(subject + title).shuffle(opts)
        unit = dict(
            title=title,
            reading=True,
            language=language,
            lesson=lesson,
            concept=concept,
            sample=example,
            snippet=code.replace("\\n", "\n"),
            tradeoff=tradeoff,
            trap=trap,
            apply=practice,
            question=question,
            options=opts,
        )
        chapters.setdefault(subject, []).append((unit, correct, why))
    return chapters


chapters = textbook()
for subject in COURSES:
    # Preserve existing exercise order and keys. The reader groups lessons first.
    for unit, correct, why in chapters[subject]:
        add(subject, unit, correct, why)
for subject, keys in BANK.items():
    COURSES[subject] = dict(
        area="Coding",
        project=f"Choose two unsolved {subject} problems. Implement both in the lab, then explain your invariants, runtime and memory costs. Add one test case that defeats your first approach. Record the two titles, results and what you changed.",
        units=[],
    )
    for unit, correct, why in chapters[subject]:
        add(subject, unit, correct, why)
    for k in keys:
        problem = EXERCISES[k]
        a, expected = problem["cases"][0]
        b, answer = max(
            problem["cases"][1:], key=lambda case: (case[1] != expected, len(case[0]))
        )
        steps = [
            dict(
                reason=x["reason"].replace(". Predict the current value.", ""),
                state=x["state"],
                at=x["at"],
            )
            for x in problem["frames"]
        ]
        add(
            subject,
            dict(
                title=problem["algorithm"],
                task=k,
                level=problem["level"],
                lesson=problem["method"],
                sample=problem["title"] + " · " + problem["desc"],
                apply="Implement this challenge and test one more edge case. "
                + problem["cost"]
                + ".",
                question="Apply the same rule to ["
                + ", ".join(map(str, b))
                + "]. What single integer should the program print?",
                options=[],
                values=a,
                expected=expected,
                steps=steps,
            ),
            answer,
            problem["method"]
            + " Check the examples and compare your result in the lab.",
        )


def catalogue():
    return {name: dict(**c, has_intro=name in LESSONS) for name, c in COURSES.items()}
