#!/usr/bin/env python3
"""
Pretrain-Index Micro-Engine (Data-as-a-Service Nucleus)
A zero-dependency Python implementation providing knowledge-graph querying 
for AI pre-training specifications and hardware optimization recommendations.
"""

import sys
import json
import argparse

# Embedded Knowledge Base representing the pretrain-index concept
DATASTORE = {
    "technologies": {
        "flash_attention_2": {
            "type": "Attention Optimization",
            "impact": "Reduces memory footprint by 2-4x, speeds up training by 2x.",
            "status": "Recommended",
            "tags": ["cuda", "memory", "speed"]
        },
        "rope_embeddings": {
            "type": "Positional Encoding",
            "impact": "Enables long-context extrapolations efficiently.",
            "status": "Standard",
            "tags": ["architecture", "context-extension"]
        },
        "zero_stage_3": {
            "type": "Distributed Optimizer",
            "impact": "Shards model states across GPUs, enabling massive parameter training.",
            "status": "Production-Ready",
            "tags": ["deepspeed", "scaling", "multi-gpu"]
        }
    },
    "architectures": {
        "llama_7b_standard": {
            "parameters": "7B",
            "recommended_stack": ["flash_attention_2", "rope_embeddings", "zero_stage_3"],
            "min_vram_per_gpu_gb": 24,
            "target_usecase": "General LLM Pre-training"
        }
    }
}


class KnowledgeGraphEngine:
    def __init__(self, datastore):
        self.db = datastore

    def search_tech(self, keyword):
        keyword = keyword.lower()
        results = {}
        for key, details in self.db["technologies"].items():
            if keyword in key or keyword in details["type"].lower() or any(keyword in t for t in details["tags"]):
                results[key] = details
        return results

    def get_architecture_recipe(self, arch_name):
        arch = self.db["architectures"].get(arch_name)
        if not arch:
            return None
        
        recipe = {
            "architecture": arch_name,
            "details": arch,
            "resolved_technologies": []
        }
        for tech_id in arch["recommended_stack"]:
            if tech_id in self.db["technologies"]:
                recipe["resolved_technologies"].append({
                    "id": tech_id,
                    "info": self.db["technologies"][tech_id]
                })
        return recipe


def run_self_test():
    """Executes verification tests without altering system state."""
    print("[SELF-TEST] Starting Data-as-a-Service Engine Verification...")
    try:
        engine = KnowledgeGraphEngine(DATASTORE)

        # Test 1: Search Functionality
        search_res = engine.search_tech("memory")
        assert "flash_attention_2" in search_res, "Search test failed: 'flash_attention_2' expected."
        print("  ✓ Search module test: PASSED")

        # Test 2: Recipe Resolution Functionality
        recipe = engine.get_architecture_recipe("llama_7b_standard")
        assert recipe is not None, "Recipe resolution test failed: Null response."
        assert len(recipe["resolved_technologies"]) == 3, "Recipe resolution test failed: Stack count mismatch."
        print("  ✓ Recipe resolution module test: PASSED")

        print("[SELF-TEST] Status: ALL TESTS PASSED SUCCESSFULLY.")
        return 0
    except Exception as e:
        print(f"[SELF-TEST] Status: FAILED - Reason: {str(e)}", file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(description="Pretrain-Index Knowledge Graph CLI")
    parser.add_argument("--search", type=str, help="Search technologies by keyword or tag")
    parser.add_argument("--recipe", type=str, help="Fetch optimized training recipe for target architecture")
    parser.add_argument("--self-test", action="store_true", help="Run automated internal tests")

    args = parser.parse_args()

    if args.self_test:
        sys.exit(run_self_test())

    engine = KnowledgeGraphEngine(DATASTORE)

    if args.search:
        results = engine.search_tech(args.search)
        print(json.dumps({"query": args.search, "results": results}, indent=2, ensure_ascii=False))
    elif args.recipe:
        recipe = engine.get_architecture_recipe(args.recipe)
        if recipe:
            print(json.dumps(recipe, indent=2, ensure_ascii=False))
        else:
            print(json.dumps({"error": f"Architecture '{args.recipe}' not found."}, indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
