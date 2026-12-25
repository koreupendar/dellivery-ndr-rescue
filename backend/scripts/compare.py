"""Grouped synthetic diagnostic. Scores are never used for live routing."""

from .benchmark import cases
from app import ai, config
from google import genai
from pydantic import BaseModel, Field
import time, json, sys, statistics, argparse, random


class Answers(BaseModel):
    responses: list[ai.Proposal] = Field(min_length=5, max_length=5)


def run(model):
    data = list(cases())
    random.Random(20261225).shuffle(data)
    correct = valid = tokens = 0
    latency = []
    with genai.Client(
        api_key=config.get("GEMINI_API_KEY"),
        http_options={"timeout": 20000, "retry_options": {"attempts": 1}},
    ) as client:
        for k in range(0, len(data), 5):
            group = data[k : k + 5]
            if k:
                time.sleep(16)
            start = time.monotonic()
            for attempt in range(3):
                try:
                    result = client.models.generate_content(
                        model=model,
                        contents=json.dumps(
                            [json.loads(x[2]) for x in group], ensure_ascii=False
                        ),
                        config={
                            "system_instruction": ai.PROMPT.split("Only return")[0]
                            + " Return responses for the five independent inputs in their original order.",
                            "temperature": 0,
                            "response_mime_type": "application/json",
                            "response_json_schema": Answers.model_json_schema(),
                            "max_output_tokens": 1500,
                        },
                    )
                    break
                except Exception as e:
                    status = getattr(e, "code", None)
                    if status not in (500, 503, 504) or attempt == 2:
                        sys.exit(f"HTTP {status} after {k} examples")
                    time.sleep(20 * (attempt + 1))
            latency.append(round(1000 * (time.monotonic() - start)))
            tokens += result.usage_metadata.total_token_count
            try:
                answers = Answers.model_validate_json(result.text).responses
            except ValueError:
                continue
            for answer, (lang, label, _) in zip(answers, group, strict=True):
                valid += 1
                correct += int(
                    answer.language == lang
                    and answer.intent == label
                    and answer.confidence >= 0.85
                )
            print("scored", valid, "correct", correct, flush=True)
    print(
        dict(
            model=model,
            valid=valid,
            correct=correct,
            total=len(data),
            tokens=tokens,
            median_batch_ms=statistics.median(latency),
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--free-plan-confirmed", action="store_true", required=True)
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    run(parser.parse_args().model)
