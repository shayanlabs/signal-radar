# 📚 Learn Signal Radar: a read-along guide

You can read this project like a book. Each part below is **one idea**, explained in plain words,
then five questions so you can check you really got it. Answers are hidden under the arrows.

Read the parts in order. Open the file named in each part next to this guide.

---

## Part 1 · The sources file (`pipeline/sources.yaml`)

**What it is:** a list. Each entry says _"read this website's feed, it is about this topic"._

**The idea:** the list is **data**, not code. To add a news source you add one entry, and you never touch
Python. This is a very common design: keep the things that change in a data file.

```yaml
- id: hackaday
  name: Hackaday
  topic: tiny
  type: rss
  url: https://hackaday.com/blog/feed/
```

**Questions**

1. What is the difference between code and data?
2. Which field tells the pipeline _how_ to read a source?
3. Why must every `id` be unique?
4. What does `weight` do, and when would you lower it?
5. Why does the file say "tried and left out" about some sources?

<details><summary>Answers</summary>

1. Code does things; data is the information the code reads.
2. `type` (rss, hn, spaceflight or github).
3. The `id` is how items remember where they came from, and the loader rejects duplicates.
4. It makes a source count for more or less in ranking; lower it for a noisy source.
5. So nobody wastes time retrying feeds that were already tested and failed.
</details>

---

## Part 2 · Fetchers (`pipeline/signal_radar/fetchers/`)

**What they are:** small functions that go and get the news. **One function per kind of source.**

**The idea:** one `fetch_rss` function reads _any_ RSS feed, so dozens of sources need only one function.
Every fetcher has the same shape: it takes a source and returns a list of `Item`s. That sameness is
what lets the rest of the program ignore where an item came from.

Read `rss.py` first, then `hn.py`. Look for the line that handles Ask HN posts that have no link.

**Questions**

1. What does a fetcher return?
2. Why can `fetch_rss` serve 40+ sources?
3. In `hn.py`, why is `story.get("url")` used instead of `story["url"]`?
4. What happens to a feed entry with no title or a strange link like `javascript:`?
5. Why are the parsing functions separate from the functions that download?

<details><summary>Answers</summary>

1. A list of `Item` objects.
2. RSS is a standard format, so the same code reads every feed.
3. `.get` returns nothing instead of crashing when the key is missing.
4. It is skipped, so one bad entry cannot break the run.
5. So the parsing can be tested with saved text and no internet.
</details>

---

## Part 3 · Cleaning and de-duplicating (`normalise.py`, `dedupe.py`)

**The idea:** the same story shows up on five sites with five slightly different links and titles.
Before ranking, we clean the text and remove repeats.

- `canonical_url` removes tracking junk like `?utm_source=...`, so equal links compare equal.
- `dedupe` also compares **titles**: two titles that share 85% of their words count as the same story.
  This uses a score called **Jaccard similarity**: (words in both) ÷ (words in either).

**Questions**

1. Why remove `utm_` parameters from a link?
2. Two titles share 4 words out of 5 total different words. What is their Jaccard score?
3. Why is the list sorted best-first _before_ de-duplicating?
4. Why does `title_tokens` ignore words shorter than 3 letters?
5. What could go wrong if the threshold were 0.3 instead of 0.85?

<details><summary>Answers</summary>

1. They change the link without changing the page, so the same story would look different.
2. 4 ÷ 5 = 0.8.
3. The first copy is kept, so the best-scored copy survives.
4. Little words like "a" and "of" carry no meaning and would make unrelated titles look similar.
5. Different stories would be merged and you would lose real news.
</details>

---

## Part 4 · Ranking (`rank.py`)

**The idea:** a score is just a sum of reasons to care. Signal Radar adds up:

- the source's **weight**
- **freshness**, which halves every 36 hours (this is called _exponential decay_)
- **popularity** (points or stars), squashed with `log10` so 10,000 points is not 100 times better than 100
- small **keyword** boosts, and a big boost for 🔥 tiny-AI words like `quantization` and `esp32`

**Questions**

1. What does "half-life of 36 hours" mean for a story that is 72 hours old?
2. Why use `log10` on popularity?
3. Which words make an item a 🔥 tiny-AI item?
4. Why is the keyword boost capped?
5. Where would you change what counts as tiny-AI?

<details><summary>Answers</summary>

1. Its freshness score has halved twice, so it is worth a quarter of a new story's.
2. So very popular items do not drown out everything else.
3. The words in `TINY_AI_KEYWORDS` in `rank.py`.
4. So one story stuffed with keywords cannot beat everything.
5. In `TINY_AI_KEYWORDS`, and add a test.
</details>

---

## Part 5 · The idea engine (`pipeline/signal_radar/ideas/`)

**The idea:** a language model is unreliable, so we never trust it blindly.

1. `prompts.py` builds the request and asks for **JSON only**.
2. `provider.py` talks to the model (Ollama by default, any OpenAI-style API if you switch).
3. `engine.py` **validates every idea** against a strict shape. Bad ones are dropped.
4. If the model returns too few ideas, it asks again for the missing ones.
5. If it fails completely, **template ideas** fill in, so the site never goes empty.

**Questions**

1. Why does the engine map `evidence` numbers back to real links itself?
2. What is a "provider", and why have more than one?
3. What happens if the model replies with chatter around the JSON?
4. Why is a fallback better than an error?
5. Which file would you edit to change what ideas the model is asked for?

<details><summary>Answers</summary>

1. A model can invent a link; we only accept numbers that point at real stories.
2. A class that talks to one kind of model; so you can swap models with one setting.
3. `extract_json` finds the first `{` and last `}` and reads only that.
4. A daily site should degrade gracefully, not break.
5. `prompts.py`.
</details>

---

## Part 6 · The runner and the website (`runner.py`, `web/`)

**The idea:** the pipeline writes plain JSON files into `data/`. The website reads those files while it
**builds** and becomes static pages. No server, no database, nothing to hack.

`fetch_one` wraps every source in a try/except so **one broken feed never stops the run**.

**Questions**

1. Why write JSON files instead of using a database?
2. What does `fetch_one` do when a source fails?
3. Why are saved ideas stored in the browser (`localStorage`)?
4. What is `latest.json` for, and what is `index.json` for?
5. Why does the daily job run on your computer and not in GitHub's cloud?

<details><summary>Answers</summary>

1. It is simple, free, versioned in git and needs no running server.
2. It records the error in the result and returns no items; the run continues.
3. There is no database and no accounts, so tracking stays private to each visitor.
4. `latest.json` is today's report; `index.json` lists all dates for the archive.
5. The local Ollama model lives on your computer, and GitHub's servers cannot reach it.
</details>

---

## 🛠️ Your first contributions

Do these in order. Each one is something **you write**, so you really own it.

1. **Easy: add a source.** Find a news site with an RSS feed, add one entry to `sources.yaml`, run
   `signal-radar check-sources`, and open a pull request.
2. **Medium: teach the ranker something.** Add three new keywords to `TREND_KEYWORDS`, then write a test in
   `tests/test_rank.py` that proves a story with those words ranks higher.
3. **Hard: write a new fetcher.** Pick a site with a JSON API, write `fetch_yourthing` in
   `fetchers/`, register it in `fetchers/__init__.py`, and add a test with a saved sample reply.

> Tip: run the tests after every small change with `pytest -q`. A red test is information, not failure.
