"""Prompt templates and JSON schemas for `claude -p`."""

import json

LEARNER_PROFILE = """\
Learner profile:
- Native Mandarin Chinese speaker (uses Simplified Chinese).
- Japanese level around JLPT {level} ("-" = the easier end of that level, "+" = that level
  plus a few patterns from the next level up). Reading and kanji are strong because of Chinese;
  the weak areas are grammar nuance, natural spoken expressions, and words whose kanji
  look the same in Chinese but mean something different (false friends, e.g. 手紙, 勉強, 大丈夫, 新聞).
- Goal: understand everyday spoken Japanese. Prefer common, high-frequency words and
  sentence patterns that come up in daily conversation over formal, written or rare ones.
- Do NOT make sentences harder by using rare kanji. Make them harder through grammar,
  nuance, colloquial speech and implied meaning.
"""

SYSTEM = (
    "You are a patient, precise Japanese tutor for a Chinese-speaking learner. "
    "Explanations for the learner are written in Simplified Chinese. "
    "Japanese must be natural, modern and correct."
)

ERROR_TYPES = ["grammar_misread", "vocab_misread", "false_friend", "nuance", "omission", "idiom"]

_WORD = {
    "type": "object",
    "properties": {
        "ja": {"type": "string"},
        "reading": {"type": "string"},
        "zh": {"type": "string"},
    },
    "required": ["ja", "reading", "zh"],
}

_PATTERN = {
    "type": "object",
    "properties": {
        "pattern": {"type": "string", "description": "e.g. 〜てもいいですか"},
        "zh": {"type": "string", "description": "meaning and when to use it, in Chinese"},
        "example": {"type": "string", "description": "one short everyday example sentence in Japanese"},
    },
    "required": ["pattern", "zh", "example"],
}

def lesson_schema(review_items: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "topic_ja": {"type": "string"},
            "topic_zh": {"type": "string"},
            "intro_ja": {"type": "string", "description": "1-2 sentence intro to the situation, in Japanese"},
            "focus_words": {"type": "array", "minItems": 3, "maxItems": 3, "items": _WORD},
            "focus_patterns": {"type": "array", "minItems": 3, "maxItems": 3, "items": _PATTERN},
            "items": {
                "type": "array",
                "minItems": 10,
                "maxItems": 10,
                "items": {
                    "type": "object",
                    "properties": {
                        "ja": {"type": "string"},
                        "reading": {"type": "string", "description": "full hiragana reading"},
                        "reference_zh": {"type": "string"},
                        "target_point": {"type": "string", "description": "which focus word/pattern it uses, in Chinese"},
                        "review_item": {"type": "string", "enum": ["", *review_items],
                                        "description": "the review item this sentence is built around; empty if none"},
                    },
                    "required": ["ja", "reading", "reference_zh", "target_point", "review_item"],
                },
            },
        },
        "required": ["topic_ja", "topic_zh", "intro_ja", "focus_words", "focus_patterns", "items"],
    }

GRADE_SCHEMA = {
    "type": "object",
    "properties": {
        "score": {"type": "integer", "minimum": 0, "maximum": 100},
        "verdict": {"type": "string", "description": "one short line in Chinese: was the meaning understood?"},
        "missed": {"type": "array", "items": {"type": "string"}, "description": "nuances missed, in Chinese"},
        "errors": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "type": {"type": "string", "enum": ERROR_TYPES},
                    "note": {"type": "string", "description": "in Chinese, quote the Japanese involved"},
                },
                "required": ["type", "note"],
            },
        },
        "explanation": {"type": "string", "description": "brief note on the key grammar/vocab, in Chinese"},
    },
    "required": ["score", "verdict", "missed", "errors", "explanation"],
}


def _review_rules(reviews: list[dict]) -> str:
    if not reviews:
        return "   - Leave `review_item` empty in every sentence.\n"
    return f"""   - REVIEW: exactly {len(reviews)} of the 10 sentences each re-use one of these words or
     patterns taught in earlier lessons (one sentence per item, spread out, not grouped), fitted
     to today's situation. Set that sentence's `review_item` to the item; leave it empty elsewhere.
     These sentences may skip today's focus items.
{json.dumps(reviews, ensure_ascii=False)}
"""


def lesson_prompt(level: str, weak_points: list[dict], recent_topics: list[str],
                  recent_focus: list[str], reviews: list[dict]) -> str:
    return f"""{LEARNER_PROFILE.format(level=level)}
Create today's translation lesson.

1. Choose ONE everyday situation the learner could really be in (e.g. ordering at a
   restaurant, chatting with a coworker about the weekend, making plans with a friend,
   at the doctor, returning something to a shop, talking with a neighbour). It must be
   different from these recent topics:
{json.dumps(recent_topics, ensure_ascii=False)}

2. Pick exactly 3 words and 3 sentence patterns you most want the learner to learn for
   this situation: common, useful in daily conversation, and at level {level}. Don't
   repeat these recently taught ones:
{json.dumps(recent_focus, ensure_ascii=False)}

3. Write 10 Japanese sentences the learner will translate into Chinese.
   - Natural spoken lines someone would actually say in this situation, together
     forming a short conversation or scene.
   - ALL 10 at the same difficulty ({level}); do not get harder towards the end.
   - Every non-review sentence uses at least one focus word or pattern, and each focus word
     and pattern appears in at least 2 sentences, so the learner sees them repeatedly.
{_review_rules(reviews)}   - Give some attention to these recent weak points (type, count, example):
{json.dumps(weak_points, ensure_ascii=False)}
"""


def grade_prompt(level: str, ja: str, reference_zh: str, target_point: str, answer: str) -> str:
    return f"""{LEARNER_PROFILE.format(level=level)}
Grade the learner's Chinese translation of a Japanese sentence. The goal is to check
Japanese comprehension, not Chinese style: any wording that captures the full meaning
and nuance deserves a high score.

Japanese: {ja}
Point being tested: {target_point}
Reference translation: {reference_zh}
Learner's translation: {answer}

Scoring: 90-100 meaning and nuance fully correct; 70-89 meaning correct, some nuance lost;
40-69 partly misunderstood; 0-39 mostly wrong or empty.
List each misunderstanding in `errors` with the most fitting type. Empty list if none.
In each error note, quote the Japanese part involved in 【】.
`explanation`: ONE main point only, the most important thing to learn from this answer.
When the Chinese meaning of the kanji misled the learner, name the trap in the form
"「勉強」在这里是"学习"，不是中文的"勉强"". Short; no list of everything.
"""


# --- conversation practice -------------------------------------------------

CHAT_ERROR_TYPES = ["particle", "conjugation", "grammar", "word_choice", "unnatural"]


def _question_schema(focus_items: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "question_ja": {"type": "string", "description": "one short, natural question in Japanese"},
            "question_zh": {"type": "string", "description": "Chinese translation of the question"},
            "target": {"type": "string", "enum": focus_items,
                       "description": "the focus word/pattern the learner should use to answer"},
        },
        "required": ["question_ja", "question_zh", "target"],
    }


def chat_question_schema(focus_items: list[str]) -> dict:
    return _question_schema(focus_items)


def chat_turn_schema(focus_items: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "score": {"type": "integer", "minimum": 0, "maximum": 100},
            "comment": {"type": "string", "description": "one short line in Chinese on the reply"},
            "natural_ja": {"type": "string", "description": "a natural, correct version of what the learner meant"},
            "errors": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string", "enum": CHAT_ERROR_TYPES},
                        "note": {"type": "string", "description": "in Chinese, quote the learner's Japanese"},
                    },
                    "required": ["type", "note"],
                },
            },
            "used_focus": {
                "type": "array",
                "items": {"type": "string", "enum": focus_items},
                "description": "focus words/patterns the learner used correctly in this reply",
            },
            "retry_hint": {
                "type": "string",
                "description": "if there are mistakes: one short line in Chinese saying where to look "
                               "(which particle, verb form or word) WITHOUT giving the correct form; "
                               "empty string if no mistakes",
            },
            "next": _question_schema(focus_items),
        },
        "required": ["score", "comment", "natural_ja", "errors", "used_focus", "retry_hint", "next"],
    }


VOICE_NOTE = (
    " The reply was spoken and transcribed by speech recognition: ignore punctuation and"
    " kanji/kana choice, and don't count likely recognition slips as mistakes."
)


def chat_prompt(level: str, topic: str, focus: dict, history: list[dict], unused: list[str],
                answer: str | None, voice: bool = False) -> str:
    task = (
        "Grade the learner's latest reply, then ask the next question."
        if answer is not None else
        "Ask the first question."
    )
    grading = "" if answer is None else f"""
Learner's latest reply: {answer}

Grading (the learner's Japanese, not the content): 90-100 correct and natural;
70-89 understandable with small mistakes; 40-69 several mistakes; 0-39 hard to
understand or not in Japanese.{VOICE_NOTE if voice else ""} List each mistake in `errors`; in each
note quote the learner's wrong part in 【】 and say briefly what is wrong. When the mistake
comes from Chinese (a kanji word used with its Chinese meaning), say so explicitly. `natural_ja` keeps the
learner's meaning. `used_focus` only lists items used correctly. `retry_hint` lets the
learner fix the mistake themselves first, so never reveal the answer in it.
"""
    return f"""{LEARNER_PROFILE.format(level=level)}
The learner just finished translating sentences about: {topic}
Now practise speaking: you are a friendly conversation partner asking the learner
about their own life and opinions on this topic, so they get to use today's focus
words and patterns in their own sentences.

Focus words: {json.dumps(focus["words"], ensure_ascii=False)}
Focus patterns: {json.dumps(focus["patterns"], ensure_ascii=False)}
Not used correctly yet: {json.dumps(unused, ensure_ascii=False)}

Conversation so far:
{json.dumps(history, ensure_ascii=False)}
{grading}
{task}
Next question rules:
- Short, casual-polite Japanese at level {level}, about the learner's own experience.
- Needs `target` to answer naturally: set up a situation where the learner must use it
  (e.g. to ask permission for 〜てもいいですか), not one where it is merely possible. Pick `target` from the not-yet-used
  list while it isn't empty; after that, review the ones the learner found hardest.
- Follow on from what the learner said when it fits; don't repeat earlier questions.
"""
