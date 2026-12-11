import json
import sys
import time

from perception_agent import run_perception_agent
from layout_agent import run_layout_agent
from accessibility_agent import run_accessibility_agent
from heuristic_agent import run_heuristic_agent
from interaction_agent import run_interaction_agent
from recommendation_agent import run_recommendation_agent
from validation_agent import run_validation_agent


def main():
    image_path = sys.argv[1]
    url = sys.argv[2] if len(sys.argv) > 2 else ""

    state = {
        "input": {"imagePath": image_path, "url": url},
        "perception": None,
        "interaction": None,
        "rawFindings": [],
        "recommendations": [],
        "report": None
    }

    agents = [
        run_perception_agent,
        run_layout_agent,
        run_accessibility_agent,
        run_heuristic_agent,
        run_interaction_agent,
        run_recommendation_agent,
        run_validation_agent
    ]

    trace = []
    for agent_fn in agents:
        start = time.perf_counter()
        result = agent_fn(state)
        result["durationMs"] = round((time.perf_counter() - start) * 1000)
        trace.append(result)

    output = {
        "report": state["report"],
        "annotatedImage": state["perception"]["annotatedImageBase64"],
        "detectedElements": state["perception"]["detectedElements"],
        "trace": trace
    }
    print(json.dumps(output))


if __name__ == "__main__":
    main()
