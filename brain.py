import json
import os
import random
import re

BRAIN_FILE = "brain.json"
FACTS_FILE = "facts.json"

def load_brain():
    if os.path.exists(BRAIN_FILE):
        with open(BRAIN_FILE, "r") as f:
            return json.load(f)
    return {"unigram": {}, "bigram": {}}

def save_brain(brain):
    with open(BRAIN_FILE, "w") as f:
        json.dump(brain, f)

def tokenize(text):
    return re.sub(r"[^a-zA-Z0-9\s]", "", text.lower()).split()

def learn(text: str):
    brain = load_brain()
    words = tokenize(text)
    if len(words) < 2:
        return
    for i in range(len(words) - 1):
        k = words[i]
        n = words[i + 1]
        if k not in brain["unigram"]:
            brain["unigram"][k] = {}
        brain["unigram"][k][n] = brain["unigram"][k].get(n, 0) + 1
    for i in range(len(words) - 2):
        k = words[i] + " " + words[i + 1]
        n = words[i + 2]
        if k not in brain["bigram"]:
            brain["bigram"][k] = {}
        brain["bigram"][k][n] = brain["bigram"][k].get(n, 0) + 1
    save_brain(brain)

def generate(seed: str = None, length: int = 18):
    brain = load_brain()
    if not brain["unigram"]:
        return None
    words = tokenize(seed) if seed else []
    if words:
        start = words[-1]
        if start not in brain["unigram"]:
            start = random.choice(list(brain["unigram"].keys()))
    else:
        start = random.choice(list(brain["unigram"].keys()))
    result = [start]
    current = start
    for _ in range(length):
        if len(result) >= 2:
            bk = result[-2] + " " + result[-1]
            if bk in brain["bigram"]:
                opts = brain["bigram"][bk]
                nxt = random.choices(list(opts.keys()), weights=list(opts.values()))[0]
                result.append(nxt)
                current = nxt
                continue
        if current not in brain["unigram"]:
            break
        opts = brain["unigram"][current]
        nxt = random.choices(list(opts.keys()), weights=list(opts.values()))[0]
        result.append(nxt)
        current = nxt
    if not result:
        return None
    result[0] = result[0].capitalize()
    return " ".join(result)

def load_facts():
    if os.path.exists(FACTS_FILE):
        with open(FACTS_FILE, "r") as f:
            return json.load(f)
    return []

def save_facts(facts):
    with open(FACTS_FILE, "w") as f:
        json.dump(facts, f)

def learn_fact(text: str):
    facts = load_facts()
    clean = text.strip().lower()
    if clean and clean not in facts:
        facts.append(clean)
    if len(facts) > 500:
        facts = facts[-500:]
    save_facts(facts)

def recall_fact(seed: str = None):
    facts = load_facts()
    if not facts:
        return None
    if seed:
        words = tokenize(seed)
        matches = [f for f in facts if any(w in f for w in words)]
        if matches:
            return random.choice(matches)
    return random.choice(facts)

def brain_size():
    brain = load_brain()
    facts = load_facts()
    return len(brain["unigram"]), len(brain["bigram"]), len(facts)
