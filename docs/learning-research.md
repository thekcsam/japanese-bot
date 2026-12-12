# What language-learning research says, and what it means for this bot

Research notes from 2026-12-12, to discuss before changing the lesson design.
Each finding shows its evidence strength, what the bot does today, and a suggested change.
"Evidence" means published studies. "Teacher judgment" means my own reasoning, not a study.

## The short version

The bot already does three things the research supports: it makes you produce
Japanese in the conversation, it adapts the difficulty, and it targets false friends.
It has three gaps, ranked by how much they likely cost:

1. **Nothing ever comes back.** Words and patterns are taught once and then *banned* for
   14 lessons. Memory research says the opposite: learning sticks when the same item is
   retrieved again after growing gaps. This is the biggest gap.
2. **Kanji does the work for you.** Chinese speakers read Japanese kanji well and listen to
   Japanese poorly. Translating written sentences tests the strength and hides the weakness.
3. **The answer comes before the effort.** The conversation shows the target word up front
   and gives the corrected sentence right away. Studies favour making the learner try
   again first.

Your own data (read from `data/bot.db`):

| Lesson | Date | Level | Average | Skipped |
|---|---|---|---|---|
| 1 | 11-19 | N2 | 54 | 0 |
| 2 | 11-19 | N3 | 31 | 6 of 10 |
| 3 | 11-19 | N3- | 67 | 0 |
| 4 | 11-20 | N3- | 58 | 0 |
| 5 | 11-21 | N4+ | not started | — |

Conversations ran 9 and 13 replies, averaging 61. The level fell from N2 to N4+ in four
lessons, three of them on the first day, and practice stopped after 11-21. Inferred, not
measured: the start was too hard and moved too fast, and that likely did more damage than
any of the gaps above. Consistency beats every technique in this file.

---

## 1. Spacing and retrieval: bring items back, after growing gaps

**Evidence (strong).** Studying the same thing again after a gap beats studying it in one
block. The best gap grows with how long you want to remember it: around 20–40% of the
retention period for a one-week test, falling to 5–10% for a one-year test
(Cepeda et al. 2008, including foreign vocabulary). Being *tested* matters more than
re-reading: in Karpicke & Roediger (2008), repeated retrieval of foreign word pairs gave a
large gain in delayed recall, and repeated restudy gave none. Reported effect sizes for
retrieval practice are around g = 0.5–0.6.

**How many times?** Studies disagree. Webb (2007) looked at 1, 3, 7 and 10 encounters:
10 gave large gains in *recognizing* a word but were not enough to *use* it. Reviews put
learning from reading at roughly 6–12 encounters.

**Today.** Each focus item appears about 2–3 times in the 10 sentences, a few times in the
conversation, and then never again for 14 lessons (`db.recent_focus`). The weak-points list
tracks error *types*, not the items you got wrong.

**Suggestion.** Keep a review queue of past focus items, and words you got wrong, due on
an expanding schedule (for example 1, 3, 7, 21 days). Make about 3 of the 10 sentences
review items from earlier lessons, mixed in rather than grouped. Keep the 14-lesson ban for
*new* picks only.

## 2. Make retrieval effortful: try first, then see the answer

**Evidence (medium–strong).** In a meta-analysis of 15 classroom studies (Lyster & Saito
2010), *prompts* (signalling the error so the learner fixes it) worked better than
*recasts* (just giving the correct form), especially on free-production tests.
Low-proficiency learners gained more from prompts; high-proficiency learners gained about
equally from both (Ammar & Spada 2006).

**Today.** Each conversation reply gets a score, the corrected sentence (`natural_ja`) and
the errors, all at once. Every question shows the target word in plain text
(💡 试着用：…), so you never have to recall which word fits.

**Suggestion.**
- On the first mistake, give a prompt such as "助词有一处不对，再试一次？" (one particle is
  wrong, try again?). Show the corrected sentence after the second try, or on `/skip`.
- Put the 💡 hint behind a spoiler, like the translation is now, so you try to recall the
  word first.

## 3. Aim for about 85% success

**Evidence (medium; extrapolated).** Wilson et al. (2019) show that for a broad class of
learning algorithms the fastest learning happens at about 85% accuracy. It was tested on
models and simple right/wrong tasks, not on language learners, so treat it as a rule of
thumb.

**Today.** The level goes up at an average of ≥85 and down below 60, by one step after each
lesson. Three steps happened on the first day.

**Suggestion.** Aim lessons at a 75–90 average instead of "anything from 60 to 85 is
fine". Change the level at most once per day, and require two lessons in a row outside the
band before moving.

## 4. Kanji helps reading but hides listening

**Evidence (medium, consistent across small studies).** Kanji knowledge carries over into
reading for Chinese-speaking learners. Hatasa (1992, reported in Matsunaga) found that
Chinese and Korean learners had *weaker* listening than English speakers. When listening,
Chinese meanings and sounds activate fast and interfere with Chinese-Japanese homographs
(Fei, Zhao & Liu 2019), while similar-sounding words help (Wang & Seki 2026).

**Today.** Every sentence is shown in kanji. You can often guess the meaning from the
Chinese reading of the characters without processing the Japanese, so the score can
overstate how well you understand.

**Suggestion (largest change).** Add a listening mode: the sentence is sent as audio first
(TTS), with the text behind a spoiler, and you translate what you heard. This targets the
weakness the research points to, and it matters more than the pronunciation feedback in
Phase 2b. A cheaper step in the meantime: send the reading (kana) first and reveal the
kanji after your answer.

## 5. Mix topics, but not everything

**Evidence (mixed).** For grammar, interleaving (mixing types) often beats blocking (one
type at a time) on accuracy and delayed tests, but not always. Some studies find no
difference, and blocking seems better for pronunciation (Suzuki, Pan and others).
Hybrid schedules, with a short block first and then mixing, did best in several studies.

**Today.** Each lesson is blocked by topic and focus items. That's a reasonable *first*
exposure.

**Suggestion.** The review sentences from section 1 give you the mixing. Nothing else
needs to change.

## 6. Shadowing for rhythm and fluency

**Evidence (weak–medium).** Shadowing (repeating audio as you hear it) shows gains for
listening, prosody and fluency, but not clearly for individual sounds. The studies are
small, and many rely on self-reports.

**Suggestion.** This is optional and later. Once there is TTS, a "shadow these 2 sentences"
voice step could reuse the Whisper transcription you already have.

---

## What I'd weigh as your Japanese teacher

These are teacher judgment, informed by the findings above.

**Frequency.**
- One short session a day beats long sessions now and then. Spacing only works if you
  come back. A day off shouldn't feel like failure, so the bot should welcome you back
  without a lecture.
- 08:00 is fine for new material. I'd add an optional evening review of 3–5 items, the
  same day's words retrieved once more after a gap of hours.
- Missing days shouldn't pile up a backlog. Show what's due, capped at about 5 reviews.

**How many questions.**
- **Translation:** 10 is a good size (about 10 minutes). I'd change the mix rather than the
  count: 7 new and 3 review.
- **Conversation:** open-ended has no finish line. Your chats ran 9–13 replies, which is
  long for one day's 6 items. I'd end on a clear point, either when all 6 items are used
  correctly or after about 6 replies, and close with "今天就到这里 ✅". `/chat` stays
  available for extra practice.

**How to explain.**
- One main point per answer, in Chinese, with the Chinese trap named explicitly. For
  example, "勉強 here means 学习, not 勉强". Contrasting with your first language works
  better than an abstract grammar rule.
- Show the error in place (mark the wrong particle) instead of only rewriting the whole
  sentence.
- In the summary, give the 3 items you got wrong most rather than every weak-point count.

**How to design questions.**
- Personal questions ("你自己会…吗？") make retrieval stick. The conversation already does this.
- Hide the target hint, as in section 2. Let the learner try to recall the word first.
- Use some questions that *require* a structure, e.g. "you want to change the plan —
  how do you ask?" for 〜てもいいですか, instead of questions that only allow it.

## Open questions to discuss

1. Listening mode: is TTS audio first, then translation, worth building before
   pronunciation (Phase 2b)?
2. Review mix: 3 review sentences out of 10, and which gaps?
3. Conversation: end after all items are used or about 6 replies, or keep it open-ended?
4. Feedback: prompt and retry once before showing the answer, or keep answers instant?
5. Level: a 75–90 target band, at most one change per day?
6. Restart point: reset your level to N3- or N3, the level of the lesson you scored best
   on (67), when you come back?

## What was built (2026-12-12)

| Recommendation | Status |
|---|---|
| Review queue: 3 of 10 sentences, gaps 1, 3, 7, 21 days | Built (#12) |
| Listening first: sentences as audio, text behind a spoiler | Built (#13), macOS `say` voice Kyoko |
| One retry with a hint before the answer; 💡 hint behind a spoiler | Built (#11, #10) |
| Conversation ends after 6 replies or all items used | Built (#10) |
| Level band 75–90, two lessons in a row, once a day | Built (#9) |
| One-point explanations against Chinese, error in 【】, questions that need the target | Built (#14) |
| Reset level on return | Not done: the current N4+ is consistent with the new band (your N3- lessons scored 67 and 58, both below 75), so the band decides from here |
| Optional evening review | Deferred: the in-lesson review covers spacing; add it if mornings alone don't stick |
| Shadowing | Deferred until there is a reason to practise prosody |

## Sources

- Cepeda, Vul, Rohrer, Wixted & Pashler (2008). Spacing effects in learning: a temporal ridgeline of optimal retention. *Psychological Science* 19(11). [PubMed](https://pubmed.ncbi.nlm.nih.gov/19076480/) · [PDF](https://escholarship.org/content/qt0kp5q19x/qt0kp5q19x.pdf?t=lnry4n)
- Karpicke & Roediger (2008). The critical importance of retrieval for learning. *Science*. [PubMed](https://pubmed.ncbi.nlm.nih.gov/18276894/) · replication critique: [Soderstrom & Kerr](https://sites.lifesci.ucla.edu/psych-bjorklab/wp-content/uploads/sites/13/2016/11/soderstorm_kerr.pdf)
- Webb (2007). The effects of repetition on vocabulary knowledge. *Applied Linguistics* 28(1). Summaries: [Hulme et al. 2019](https://publications.aston.ac.uk/id/eprint/39642/1/Hulme_et_al_2019_Language_Learning.pdf) · [PMC5024562](https://pmc.ncbi.nlm.nih.gov/articles/PMC5024562)
- Lyster & Saito (2010). Oral feedback in classroom SLA: a meta-analysis. *SSLA*. [Cambridge](https://www.cambridge.org/core/product/4999EE1C8379B2BF026B148EAF373CA1)
- Ammar & Spada (2006). One size fits all? Recasts, prompts and L2 learning. [PDF](https://www.researchgate.net/profile/Ahlem-Ammar-2/publication/232021519_One_size_fits_all_Recasts_prompts_and_L2_learning/links/590885a0458515ebb49088ac/One-size-fits-all-Recasts-prompts-and-L2-learning.pdf)
- Wilson, Shenhav, Straccia & Cohen (2019). The Eighty Five Percent Rule for optimal learning. *Nature Communications*. [PMC6831579](https://pmc.ncbi.nlm.nih.gov/articles/PMC6831579)
- Matsunaga, on kanji transfer and Hatasa (1992). [PDF](https://jpf.repo.nii.ac.jp/record/284/files/Sekai09_matsunaga.pdf)
- Fei et al., Chinese-Japanese homographs in listening. [Hiroshima](https://ir.lib.hiroshima-u.ac.jp/42683/files/12122) · [J-STAGE](https://www.jstage.jst.go.jp/article/csssej/11/0/11_1/_article/-char/en)
- Wang & Seki (2026). Phonological similarity and recall in Chinese learners of Japanese. *Second Language*. [J-STAGE](https://www.jstage.jst.go.jp/article/secondlanguage/25/0/25_85/_article/-char/en)
- Interleaved vs blocked grammar practice: [Suzuki et al., SSLA](https://www.cambridge.org/core/journals/studies-in-second-language-acquisition/article/dynamic-interplay-between-practice-type-and-practice-schedule-in-a-second-language/C01D682D82EDBD00AF29965FCA57BAF3) · [Pan et al. 2019](https://sc-pan.github.io/pdf/PLPR_2019.pdf) · [working memory study](https://sage.figshare.com/collections/The_role_of_working_memory_in_blocked_and_interleaved_grammar_practice_Proceduralization_of_L2_syntax/4925595)
- Shadowing: [Oxford systematic review](https://ora.ox.ac.uk/objects/uuid:3104cae1-3a6b-400a-b173-de44384238d2/files/r1z40kv86w) · [Sumiyoshi & Svetanant 2017](https://link.springer.com/article/10.1186/s40862-017-0039-6) · [Xu 2026, Japanese prosody](https://journal.unnes.ac.id/journals/chie/article/view/39904)

Most findings above come from abstracts and secondary summaries, not full-text reads.
Check the original paper before relying on a specific number.
