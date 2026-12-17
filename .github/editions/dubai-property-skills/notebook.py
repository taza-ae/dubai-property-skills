# %% [markdown]
# # Dubai property skills: starter notebook
#
# The dated rule records behind five agent skills that answer Dubai home purchase and rent questions, and 40 test
# questions for checking an assistant, 13 of them traps. Made by [Taza](https://taza.ae/).
#
# GitHub (the skills and their scripts): [taza-ae/dubai-property-skills](https://github.com/taza-ae/dubai-property-skills) ·
# Map of Dubai homes: [taza.ae](https://taza.ae/)
#
# *Information from public sources, not legal, tax or investment advice.*

# %%
import glob
import json

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.max_colwidth", 90)
RELEASE = "v1.0.1"
RAW = f"https://raw.githubusercontent.com/taza-ae/dubai-property-skills/{RELEASE}"


def find(name, folder="data/"):
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else f"{RAW}/{folder}{name}"


rules = pd.read_csv(find("rules.csv"), dtype=str).fillna("")
questions = pd.read_csv(find("questions.csv"), dtype=str).fillna("")
used = rules[rules["skills"] != ""]
print(len(rules), "rule records of", rules["id"].nunique(), "rules;", len(used), "records of", used["id"].nunique(),
      "rules used by the skills;", len(questions), "questions,", (questions["trap"] != "").sum(), "traps")
rules[["id", "title", "value", "unit", "effective_from", "until"]].head(10)

# %% [markdown]
# ## Which rules applied on a given day
#
# A rule that changed has one row per version. `effective_from` is the first day a version applies and `until` the
# first day it no longer does, so the version in force on a day is the one whose window contains it.

# %%
def in_force(day):
    r = rules
    ok = ((r["effective_from"] == "") | (r["effective_from"] <= day)) & ((r["until"] == "") | (r["until"] > day))
    return r[ok]


for day in ["2019-01-01", "2024-06-01", "2026-12-17"]:
    print(day, len(in_force(day)), "records in force")
in_force("2026-12-17")[["id", "value", "unit"]].head(15)

# %% [markdown]
# ## When the rules started to apply
#
# Most fees date from a law or resolution years ago; a few changed recently, such as the DEWA tariff move to cubic
# metres and the 2026 shared housing law.

# %%
dated = rules[rules["effective_from"] != ""].copy()
dated["year"] = dated["effective_from"].str[:4].astype(int)
ax = dated.groupby("year").size().plot.bar(figsize=(9, 3), color="#3a9e83", rot=0)
ax.yaxis.get_major_locator().set_params(integer=True)
ax.set_xlabel("year the record applies from")
ax.set_ylabel("records")
plt.title("Source: Taza (https://taza.ae), dubai-property-skills", fontsize=9, loc="left")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## The rent increase bands
#
# Decree 43/2013: how much a landlord may raise the rent at renewal, by how far the rent is below the average rent
# of similar homes in the official Rental Index.

# %%
bands = json.loads(in_force("2026-12-17").set_index("id").loc["rent.increase_cap", "value"])
pd.DataFrame(bands)

# %% [markdown]
# ## The test questions
#
# Each question names the skill that should answer it, the command to run, what the answer must contain and how the
# expected figure follows from the cited text. Traps are built on an outdated or a common wrong rule.

# %%
counts = questions.assign(kind=questions["trap"].map(lambda t: "trap" if t else "ordinary")) \
    .groupby(["skill", "kind"]).size().unstack(fill_value=0)
ax = counts.plot.barh(stacked=True, figsize=(9, 3), color=["#4878b8", "#d06a3c"])
ax.set_xlabel("questions")
ax.invert_yaxis()
plt.title("Source: Taza (https://taza.ae), dubai-property-skills", fontsize=9, loc="left")
plt.tight_layout()
plt.show()
questions[questions["trap"] != ""][["question", "trap", "why"]]

# %% [markdown]
# Credit: `Source: Taza (https://taza.ae), dubai-property-skills`. Rule records and questions CC BY 4.0.
