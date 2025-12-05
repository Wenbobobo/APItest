import json
import random

INPUT_JSON = "rag_benchmark/data/artifacts.json"
OUTPUT_TEST_SET = "rag_benchmark/data/test_set.json"

def generate_questions(artifact):
    name = artifact['name']
    questions = [
        f"请介绍一下{name}。",
        f"{name}的历史背景是什么？",
        f"我想看{name}的图片。",
        f"{name}有什么特别之处？",
        f"关于{name}，你知道些什么？"
    ]
    # Randomly select 3 questions per artifact to avoid too many requests
    return random.sample(questions, 3)

def main():
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        artifacts = json.load(f)
        
    test_set = []
    for artifact in artifacts:
        questions = generate_questions(artifact)
        for q in questions:
            test_set.append({
                "artifact_id": artifact['id'],
                "artifact_name": artifact['name'],
                "question": q
            })
            
    with open(OUTPUT_TEST_SET, 'w', encoding='utf-8') as f:
        json.dump(test_set, f, indent=2, ensure_ascii=False)
        
    print(f"Generated {len(test_set)} test questions. Saved to {OUTPUT_TEST_SET}")

if __name__ == "__main__":
    main()
